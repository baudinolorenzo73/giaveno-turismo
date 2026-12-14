#!/usr/bin/env python3
"""
Aggiorna dati.js dal feed GTT già scaricato ed estratto. Pensato per l'automazione settimanale
(.github/workflows/aggiorna-orari.yml), ma si può lanciare anche a mano.

Uso (dalla cartella del progetto):
    python strumenti/aggiorna_da_feed.py <cartella_gtfs_estratta>

Cosa fa:
  1. rigenera i dati con gtfs_a_dati.py (include la linea 253 da dati-253/linea253.json);
  2. confronta con il dati.js attuale, ignorando la sola data di conversione;
  3. se NON è cambiato nulla: non tocca niente;
  4. se è cambiato e i controlli passano: sostituisce dati.js e alza la versione
     (versione.js / versione.json, es. 1.1 -> 1.1.20261214), così i dispositivi vedono «Aggiorna»;
  5. se i controlli NON passano (es. meno della metà delle corse di prima): esce con errore e non cambia nulla.
Scrive «cambiato=true|false» nel file indicato da GITHUB_OUTPUT (se esiste).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
PREFISSO = "window.DATI = "


def leggi_dati(percorso):
    testo = Path(percorso).read_text(encoding="utf-8")
    if not testo.startswith(PREFISSO):
        raise ValueError(f"{percorso}: formato inatteso")
    return json.loads(testo[len(PREFISSO):].rstrip().rstrip(";"))


def senza_data(d):
    d = json.loads(json.dumps(d))
    d.get("feed", {}).pop("generato", None)
    return d


def nuova_versione(attuale):
    """1.1 -> 1.1.<aaaammgg>; se oggi non è più nuovo dell'ultima, aggiunge 1."""
    parti = [int(x) for x in attuale.split(".")]
    base = (parti + [0, 0])[:2]
    oggi = int(date.today().strftime("%Y%m%d"))
    ultima = parti[2] if len(parti) > 2 else 0
    return ".".join(str(x) for x in base + [max(oggi, ultima + 1)])


def esporta(cambiato):
    f = os.environ.get("GITHUB_OUTPUT")
    if f:
        with open(f, "a", encoding="utf-8") as o:
            o.write(f"cambiato={'true' if cambiato else 'false'}\n")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    gtfs = Path(sys.argv[1])
    dati_js = RADICE / "dati.js"
    j253 = RADICE / "dati-253" / "linea253.json"
    if not (gtfs / "stop_times.txt").exists():
        sys.exit(f"✗ {gtfs} non sembra un feed GTFS estratto (manca stop_times.txt).")

    with tempfile.TemporaryDirectory() as tmp:
        nuovo_js = Path(tmp) / "dati.js"
        comando = [sys.executable, str(RADICE / "strumenti" / "gtfs_a_dati.py"), str(gtfs), str(nuovo_js)]
        if j253.exists():
            comando.append(str(j253))
        r = subprocess.run(comando, capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0:
            sys.exit("✗ Conversione fallita:\n" + r.stderr)
        nuovo = leggi_dati(nuovo_js)

        # controlli di sicurezza prima di pubblicare qualunque cosa
        if not nuovo["fermate_loc"] or not nuovo["corse"]:
            sys.exit("✗ Il nuovo feed non contiene fermate o corse di Giaveno: non aggiorno.")
        if dati_js.exists():
            vecchio = leggi_dati(dati_js)
            if len(nuovo["corse"]) < 0.5 * len(vecchio["corse"]):
                sys.exit(f"✗ Corse scese da {len(vecchio['corse'])} a {len(nuovo['corse'])}: sembra un feed incompleto, non aggiorno.")
            if senza_data(vecchio) == senza_data(nuovo):
                print("= Nessuna novità negli orari: non cambio nulla.")
                esporta(False)
                return
        scad = nuovo["feed"]["a"]
        if scad < date.today().strftime("%Y%m%d"):
            sys.exit(f"✗ Il feed è già scaduto (valido fino al {scad}): non aggiorno.")

        # c'è una novità valida: scrivo dati.js (scrittura atomica) e alzo la versione
        tmp_out = dati_js.with_suffix(".js.tmp")
        tmp_out.write_text(nuovo_js.read_text(encoding="utf-8"), encoding="utf-8")
        os.replace(tmp_out, dati_js)

    vj = RADICE / "versione.json"
    attuale = json.loads(vj.read_text(encoding="utf-8-sig"))["versione"] if vj.exists() else "1.0"
    v = nuova_versione(attuale)
    vj.write_text(json.dumps({"versione": v}) + "\n", encoding="utf-8")
    (RADICE / "versione.js").write_text(
        "/* Numero di versione: è L'UNICO posto in cui va cambiato.\n"
        "   Lo leggono la pagina e il service worker. by Lollo ®2026 */\n"
        f"self.VERSIONE = '{v}';\n", encoding="utf-8")
    print(f"✓ Orari aggiornati: versione {attuale} → {v}")
    esporta(True)


if __name__ == "__main__":
    main()
