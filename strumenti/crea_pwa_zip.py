#!/usr/bin/env python3
"""Crea lo ZIP PWA pronto da pubblicare con «Pubblica» (GitHub Pages). by Lollo ®2026

Uso:
  python crea_pwa_zip.py --nome "Giaveno Turismo" --versione 1.0 \
      --src CARTELLA --slug giaveno-turismo [--colore "#14213d"] \
      [--descrizione "..."] [--out CARTELLA_OUTPUT]

Cosa fa (in una cartella temporanea: --src non viene mai modificata):
  1. copia il progetto (--src); se manca index.html usa il modello incorporato;
  2. aggiunge alla pagina manifest, theme-color, icona, versione.js, pwa.js e il marchio (solo se mancano);
  3. scrive versione.js, versione.json, sw.js, manifest.webmanifest, icone/, .nojekyll;
  4. controlla tutto (percorsi relativi, file mancanti, chiavi segrete, versione non più vecchia);
  5. crea  <slug>-v<versione>.zip  con i file direttamente nella radice.
Esce con codice 1 e un messaggio in italiano se qualcosa non va.

Nota: rispetto allo script originale della procedura il manifest NON contiene "id": "./"
(con l'id Chrome scambia tra loro le app sullo stesso github.io).
"""
import argparse, json, os, re, shutil, sys, tempfile, zipfile
from pathlib import Path

# ---- file incorporati: pagina modello, pulsanti Installa/Aggiorna, service worker ----
MODELLO_HTML = r'''<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITOLO__</title>
<style>
:root{--carta:#eef1f7;--foglio:#fff;--inchiostro:#1b2233;--tenue:#5a6478;--linea:#cdd4e2;--prim:__COLORE__}
@media (prefers-color-scheme:dark){:root{--carta:#10141f;--foglio:#1a2030;--inchiostro:#e7ecf8;--tenue:#a9b4cc;--linea:#34405a}}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--carta);color:var(--inchiostro);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;padding-bottom:90px}
header{background:var(--prim);color:#fff;padding:16px}
header h1{margin:0;font-size:22px}
main{max-width:720px;margin:0 auto;padding:14px 16px}
.card{background:var(--foglio);border:1px solid var(--linea);border-radius:14px;padding:14px;margin-bottom:12px}
button{min-height:48px;padding:10px 18px;border:0;border-radius:12px;background:var(--prim);color:#fff;font:600 16px system-ui,sans-serif}
footer{text-align:center;color:var(--tenue);font-size:13px;padding:12px}
</style>
</head>
<body>
<header><h1>__TITOLO__</h1></header>
<main>
  <section class="card">
    <p>Sostituisci questo blocco con la tua app. I dati vanno salvati sul dispositivo (localStorage, dentro try/catch).</p>
    <button type="button" id="btn-prova">Prova</button>
    <p id="esito"></p>
  </section>
</main>
<footer>by Lollo ®2026 · v<span class="num-versione"></span></footer>
<script>
document.getElementById('btn-prova').addEventListener('click', function () {
  document.getElementById('esito').textContent = 'Funziona, anche senza rete.';
});
</script>
</body>
</html>
'''

PWA_JS = r'''/* pwa.js — installazione e aggiornamento dell'app. by Lollo ®2026
   Costruisce da solo i suoi pulsanti (nessun markup richiesto nella pagina):
   - «📲 Installa» quando Chrome permette l'installazione;
   - «⬆ Aggiorna alla X» quando è pronta una versione nuova (cambia versione.js).
   Funziona solo da https:// (GitHub Pages); aperta come file resta una pagina normale. */
(function () {
  'use strict';
  var VERSIONE = self.VERSIONE || '?';
  var barra = null;

  function creaBarra() {
    if (barra) return barra;
    barra = document.createElement('div');
    barra.setAttribute('role', 'status');
    barra.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:99999;display:none;' +
      'gap:8px;flex-wrap:wrap;justify-content:center;font:600 16px system-ui,sans-serif';
    document.body.appendChild(barra);
    return barra;
  }
  function pulsante(testo, azione) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = testo;
    b.style.cssText = 'min-height:48px;padding:10px 18px;border:0;border-radius:12px;' +
      'background:#1c3270;color:#fff;font:inherit;box-shadow:0 2px 10px rgba(0,0,0,.35)';
    b.addEventListener('click', azione);
    creaBarra().appendChild(b); barra.style.display = 'flex';
    return b;
  }

  // Installazione: al posto del banner di Chrome si mostra un pulsante nostro.
  var richiesta = null, btnInstalla = null;
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault(); richiesta = e;
    if (!btnInstalla) btnInstalla = pulsante('📲 Installa', async function () {
      richiesta.prompt(); await richiesta.userChoice;
      richiesta = null; btnInstalla.remove(); btnInstalla = null;
    });
  });
  window.addEventListener('appinstalled', function () {
    if (btnInstalla) { btnInstalla.remove(); btnInstalla = null; }
  });

  // Il numero di versione, dove la pagina ha un elemento con classe «num-versione».
  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.num-versione').forEach(function (e) { e.textContent = VERSIONE; });
  });

  if (!('serviceWorker' in navigator) || location.protocol === 'file:') return;

  var btnAggiorna = null, ricaricato = false;
  function offriAggiornamento(sw) {
    if (btnAggiorna || !sw) return;
    var canale = new MessageChannel();
    var mostra = function (v) {
      if (btnAggiorna) return;
      btnAggiorna = pulsante('⬆ Aggiorna' + (v ? ' alla ' + v : ''), function () {
        btnAggiorna.textContent = 'Aggiorno…';
        sw.postMessage({ tipo: 'attiva' });
      });
    };
    var scadenza = setTimeout(function () { mostra(''); }, 2000);
    canale.port1.onmessage = function (e) { clearTimeout(scadenza); mostra(String(e.data || '')); };
    try { sw.postMessage({ tipo: 'versione' }, [canale.port2]); } catch (x) { clearTimeout(scadenza); mostra(''); }
  }

  navigator.serviceWorker.addEventListener('controllerchange', function () {
    if (ricaricato) return; ricaricato = true; location.reload();
  });

  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(function (reg) {
    // Versione già scaricata e in attesa (es. alla riapertura dell'app).
    if (reg.waiting && navigator.serviceWorker.controller) offriAggiornamento(reg.waiting);
    reg.addEventListener('updatefound', function () {
      var nuovo = reg.installing;
      if (!nuovo) return;
      nuovo.addEventListener('statechange', function () {
        if (nuovo.state === 'installed' && navigator.serviceWorker.controller) offriAggiornamento(nuovo);
      });
    });
    // Controlla all'apertura e quando l'app torna in primo piano.
    reg.update().catch(function () {});
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'visible') reg.update().catch(function () {});
    });
  }).catch(function () {});
})();
'''

SW_JS = r'''/* Service worker — by Lollo ®2026
   1. tiene sul telefono i file dell'app: si apre anche senza rete;
   2. si accorge delle nuove versioni (cambia versione.js) e aspetta il pulsante «Aggiorna».
   L'elenco dei file qui sotto lo scrive crea_pwa_zip.py a ogni versione. */
importScripts('versione.js'); // definisce self.VERSIONE

const CACHE = '__SLUG__-' + self.VERSIONE;
const FILE = __FILE__;

self.addEventListener('install', (e) => {
  // cache: 'reload' = scarica davvero i file nuovi, saltando la cache del browser
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILE.map((f) => new Request(f, { cache: 'reload' })))));
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const nome of await caches.keys()) {
      if (nome.startsWith('__SLUG__-') && nome !== CACHE) await caches.delete(nome);
    }
    await self.clients.claim();
  })());
});

self.addEventListener('message', (e) => {
  const tipo = e.data && e.data.tipo;
  if (tipo === 'versione' && e.ports[0]) e.ports[0].postMessage(self.VERSIONE);
  if (tipo === 'attiva') self.skipWaiting();
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return; // altri siti: rete normale
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const inCache = await cache.match(req, { ignoreSearch: true })
      || (req.mode === 'navigate' ? await cache.match('index.html') : undefined);
    return inCache || fetch(req);
  })());
});
'''

MARCHIO = "by Lollo ®2026"
SALTA_DIR = {".git", "__pycache__", ".buildozer", "node_modules", "__MACOSX", ".venv", "venv"}
# Pubblica rifiuta questi file: meglio fermarsi qui che a metà pubblicazione.
SEGRETI = re.compile(r"(^|/)(\.env(\..*)?|credentials\.json|token\.json|client_secret.*\.json|id_rsa.*|.*\.(keystore|jks|pem|key))$", re.I)
SEGRETI_OK = re.compile(r"\.env\.(example|sample|template|dist)$", re.I)
NON_IN_CACHE = {"sw.js", ".nojekyll", "README.md", "versione.json"}


def esci(msg):
    print("✗ " + msg, file=sys.stderr)
    sys.exit(1)


def num(v):
    return [int(x) for x in v.split(".")]


def piu_vecchia(a, b):
    x, y = num(a), num(b)
    n = max(len(x), len(y))
    x += [0] * (n - len(x)); y += [0] * (n - len(y))
    return x < y


def slugifica(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace("à", "a").replace("è", "e").replace("é", "e")
               .replace("ì", "i").replace("ò", "o").replace("ù", "u"))
    return s.strip("-") or "app"


def lettere(titolo):
    parole = re.findall(r"[^\W_]+", titolo)
    return (parole[0][0] + (parole[1][0] if len(parole) > 1 else "")).upper() if parole else "?"


def icona(path, dim, colore, testo, maschera=False):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGBA", (dim, dim), colore)
    d = ImageDraw.Draw(img)
    # Le icone «maskable» vengono ritagliate da Android: il disegno resta nel 60% centrale.
    area = dim * (0.6 if maschera else 0.8)
    corpo = int(area * (0.62 if len(testo) > 1 else 0.85))
    font = None
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
              "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            font = ImageFont.truetype(f, corpo); break
    if font is None:
        font = ImageFont.load_default()
    box = d.textbbox((0, 0), testo, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    d.text(((dim - w) / 2 - box[0], (dim - h) / 2 - box[1]), testo, font=font, fill="#ffffff")
    img.save(path, "PNG")


def inietta(html, titolo, colore):
    """Aggiunge alla pagina solo ciò che manca. Restituisce (html, elenco di cosa è stato aggiunto)."""
    add = []
    tag = []
    if not re.search(r"<link[^>]+rel=[\"']?manifest", html, re.I):
        tag.append('<link rel="manifest" href="manifest.webmanifest">'); add.append("manifest")
    if not re.search(r"<meta[^>]+name=[\"']theme-color", html, re.I):
        tag.append(f'<meta name="theme-color" content="{colore}">'); add.append("theme-color")
    if not re.search(r"<link[^>]+rel=[\"']?(apple-touch-icon|icon)", html, re.I):
        tag.append('<link rel="icon" type="image/png" href="icone/icona-192.png">')
        tag.append('<link rel="apple-touch-icon" href="icone/icona-192.png">'); add.append("icona")
    if not re.search(r"<meta[^>]+name=[\"']viewport", html, re.I):
        tag.append('<meta name="viewport" content="width=device-width,initial-scale=1">'); add.append("viewport")
    if not re.search(r"<title", html, re.I):
        tag.append(f"<title>{titolo}</title>"); add.append("title")
    if not re.search(r"src=[\"']versione\.js", html):
        tag.append('<script src="versione.js"></script>'); add.append("versione.js")
    if tag:
        m = re.search(r"<head[^>]*>", html, re.I)
        blocco = "\n" + "\n".join(tag) + "\n"
        if m:
            # il charset deve restare tra i primi byte: si inserisce dopo di lui, se c'è
            cs = re.search(r"<meta[^>]+charset[^>]*>", html[m.end():], re.I)
            if cs:
                punto = m.end() + cs.end()
            else:
                blocco = '\n<meta charset="utf-8">' + blocco; punto = m.end()
            html = html[:punto] + blocco + html[punto:]
        else:
            html = "<!doctype html><html lang=\"it\"><head><meta charset=\"utf-8\">" + blocco + "</head><body>\n" + html + "\n</body></html>"
    fine = []
    if not re.search(r"src=[\"']pwa\.js", html):
        fine.append('<script src="pwa.js"></script>'); add.append("pwa.js")
    if MARCHIO not in html and "by Lollo" not in html:
        fine.insert(0, f'<div style="text-align:center;font:13px system-ui,sans-serif;opacity:.7;padding:10px 0 80px">{MARCHIO} · v<span class="num-versione"></span></div>')
        add.append("marchio")
    if fine:
        fine_body = list(re.finditer(r"</body\s*>", html, re.I))
        i = fine_body[-1].start() if fine_body else -1
        s = "\n".join(fine) + "\n"
        html = html[:i] + s + html[i:] if i >= 0 else html + "\n" + s
    return html, add


def controlla_pagine(radice, avvisi):
    for p in radice.rglob("*.html"):
        t = p.read_text(encoding="utf-8", errors="replace")
        rel = p.relative_to(radice)
        for m in re.finditer(r"""(?:src|href)\s*=\s*["'](/[^/"'][^"']*)["']""", t):
            avvisi.append(f"{rel}: «{m.group(1)}» parte da / e su GitHub Pages punta fuori dal progetto: togli la barra iniziale.")
        esterni = sorted(set(re.findall(r"""<(?:script|link)[^>]+(?:src|href)\s*=\s*["'](https?://[^"']+)["']""", t)))
        for u in esterni:
            if "githubusercontent" not in u:
                avvisi.append(f"{rel}: usa «{u}» da internet: senza rete l'app non funziona. Metti la libreria nel progetto.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nome", required=True, help="Titolo dell'app (es. «Calcolatore Trekking»)")
    ap.add_argument("--versione", required=True, help="Versione, solo numeri e punti (es. 1.0 o 2.3.1)")
    ap.add_argument("--src", help="Cartella con i file del progetto (se manca index.html si usa il modello)")
    ap.add_argument("--slug", help="Nome del repository / dello ZIP (default: dal nome)")
    ap.add_argument("--colore", default="#1c3270", help="Colore tema esadecimale (default #1c3270)")
    ap.add_argument("--breve", help="Nome breve sotto l'icona (default: il nome, tagliato a 12 caratteri)")
    ap.add_argument("--descrizione", default="", help="Descrizione breve per il manifest")
    ap.add_argument("--out", default=".", help="Cartella dove salvare lo ZIP")
    a = ap.parse_args()

    if not re.fullmatch(r"\d+(\.\d+)*", a.versione):
        esci(f"Versione «{a.versione}» non valida: usa solo numeri e punti, es. 1.0 o 2.3.1.")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", a.colore):
        esci("Il colore deve essere esadecimale a 6 cifre, es. #1c3270.")
    slug = slugifica(a.slug or a.nome)
    src = Path(a.src).resolve() if a.src else None
    if src and not src.is_dir():
        esci(f"La cartella {src} non esiste.")

    lavoro = Path(tempfile.mkdtemp(prefix="pwa-"))
    try:
        # 1. copia del progetto (la sorgente resta intatta)
        if src:
            for p in src.rglob("*"):
                rel = p.relative_to(src)
                if p.is_dir() or any(x in SALTA_DIR for x in rel.parts) or rel.name == ".DS_Store" or rel.suffix == ".zip":
                    continue
                if p.is_symlink():
                    esci(f"Collegamento simbolico non ammesso: {rel}")
                nome = rel.as_posix()
                if SEGRETI.search(nome) and not SEGRETI_OK.search(nome):
                    esci(f"Il progetto contiene un file riservato ({nome}): Pubblica lo rifiuterebbe. Toglilo dalla cartella.")
                dest = lavoro / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest)
        precedente = None
        vj = (src / "versione.json") if src else None
        if vj and vj.exists():
            try:
                precedente = str(json.loads(vj.read_text(encoding="utf-8-sig")).get("versione"))
            except Exception:
                precedente = None
        if precedente and re.fullmatch(r"\d+(\.\d+)*", precedente) and piu_vecchia(a.versione, precedente):
            esci(f"La versione {a.versione} è più vecchia della {precedente} già nel progetto: Pubblica bloccherebbe la pubblicazione.")
        if precedente and precedente == a.versione:
            print(f"! La versione {a.versione} è uguale a quella precedente: i telefoni non vedranno «Aggiorna». Aumentala se è un aggiornamento.")

        # 2. pagina principale
        index = lavoro / "index.html"
        if not index.exists():
            html = MODELLO_HTML
            html = html.replace("__TITOLO__", a.nome).replace("__COLORE__", a.colore)
            print("• index.html non presente: uso il modello base.")
        else:
            html = index.read_text(encoding="utf-8")
        html, aggiunto = inietta(html, a.nome, a.colore)
        index.write_text(html, encoding="utf-8")
        if aggiunto:
            print("• Aggiunto alla pagina: " + ", ".join(aggiunto))

        # 3. file PWA
        (lavoro / "versione.js").write_text(
            f"/* Numero di versione: è L'UNICO posto in cui va cambiato.\n"
            f"   Lo leggono la pagina e il service worker. {MARCHIO} */\n"
            f"self.VERSIONE = '{a.versione}';\n", encoding="utf-8")
        (lavoro / "versione.json").write_text(json.dumps({"versione": a.versione}, ensure_ascii=False) + "\n", encoding="utf-8")
        (lavoro / "pwa.js").write_text(PWA_JS, encoding="utf-8")
        (lavoro / ".nojekyll").write_bytes(b"")

        ic = lavoro / "icone"; ic.mkdir(exist_ok=True)
        L = lettere(a.nome)
        for nome, dim, mask in (("icona-192.png", 192, False), ("icona-512.png", 512, False), ("icona-maskable-512.png", 512, True)):
            if not (ic / nome).exists():
                icona(ic / nome, dim, a.colore, L, mask)

        manifest = {
            "name": a.nome, "short_name": a.breve or (a.nome if len(a.nome) <= 12 else a.nome[:12].rstrip()),
            "description": (a.descrizione or a.nome) + " " + MARCHIO, "lang": "it", "dir": "ltr",
            "start_url": "./", "scope": "./", "display": "standalone",
            "background_color": "#eef1f7", "theme_color": a.colore,
            "icons": [
                {"src": "icone/icona-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                {"src": "icone/icona-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                {"src": "icone/icona-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            ]}
        (lavoro / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        # in cache solo ciò che serve all'app (non gli strumenti, i dati grezzi e l'automazione GitHub)
        NON_PREFISSI = (".github/", "strumenti/", "dati-253/")
        elenco = sorted(p.relative_to(lavoro).as_posix() for p in lavoro.rglob("*")
                        if p.is_file() and p.relative_to(lavoro).as_posix() not in NON_IN_CACHE
                        and not p.relative_to(lavoro).as_posix().startswith(NON_PREFISSI))
        elenco = ["./"] + elenco
        sw = SW_JS.replace("__SLUG__", slug).replace(
            "__FILE__", json.dumps(elenco, ensure_ascii=False, indent=2))
        (lavoro / "sw.js").write_text(sw, encoding="utf-8")

        # README del progetto (solo se manca)
        if not (lavoro / "README.md").exists():
            (lavoro / "README.md").write_text(
                f"# {a.nome}\n\n{a.descrizione or 'App installabile (PWA).'} {MARCHIO}\n\n"
                f"Versione: **{a.versione}** (si cambia solo in `versione.js` e `versione.json`).\n", encoding="utf-8")

        # 4. controlli
        avvisi = []
        controlla_pagine(lavoro, avvisi)
        for f in elenco[1:]:
            if not (lavoro / f).is_file():
                esci(f"File nell'elenco della cache ma assente: {f}")
        for r in manifest["icons"]:
            if not (lavoro / r["src"]).is_file():
                esci(f"Icona del manifest mancante: {r['src']}")
        peso = sum((lavoro / f).stat().st_size for f in elenco[1:])
        if peso > 25 * 1024 * 1024:
            avvisi.append(f"I file in cache pesano {peso/1048576:.0f} MB: il telefono li scarica tutti a ogni versione.")

        # 5. ZIP con i file nella radice
        out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
        zpath = out / f"{slug}-v{a.versione}.zip"
        if zpath.exists():
            zpath.unlink()
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(lavoro.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(lavoro).as_posix())
        with zipfile.ZipFile(zpath) as z:
            if z.testzip() is not None:
                esci("Lo ZIP creato risulta danneggiato.")
            nomi = set(z.namelist())
        for obbligatorio in ("index.html", "sw.js", "manifest.webmanifest", "versione.js", "versione.json", "pwa.js", ".nojekyll"):
            if obbligatorio not in nomi:
                esci(f"Nello ZIP manca {obbligatorio}.")

        print(f"✓ ZIP pronto: {zpath}  ({zpath.stat().st_size/1024:.0f} KB, {len(nomi)} file)")
        for v in avvisi:
            print("! " + v)
    finally:
        shutil.rmtree(lavoro, ignore_errors=True)


if __name__ == "__main__":
    main()
