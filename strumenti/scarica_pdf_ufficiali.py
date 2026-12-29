#!/usr/bin/env python3
"""
Scarica i PDF ufficiali indicati in orari.js e li incorpora in pdf-ufficiali.js,
così l'app li può allegare anche senza internet.

Uso (dalla cartella del progetto):
    python strumenti/scarica_pdf_ufficiali.py             (scarica e ricrea tutto)
    python strumenti/scarica_pdf_ufficiali.py --solo-js   (usa i file già scaricati)

Per ogni linea si prende il primo collegamento a un PDF (il pulsante «Scarica PDF»).
I due PDF della linea 253 sono quelli già usati per la ricerca (dati-253/pdf-2026).
Se un file non si scarica o non è un PDF, lo script si ferma senza toccare pdf-ufficiali.js.
"""
import base64
import json
import pathlib
import sys
import urllib.request

import ingrandisci_pdf

RADICE = pathlib.Path(__file__).resolve().parent.parent
CARTELLA = RADICE / "pdf-originali"
GIA_PRESENTI = [
    ("253", "Rivoli e Ferriera", "rivoli-ferriera.pdf", "Cavourese-253-Rivoli-Ferriera.pdf"),
    ("253", "Giaveno-Avigliana", "avigliana.pdf", "Cavourese-253-Giaveno-Avigliana.pdf"),
]


def linee():
    testo = (RADICE / "orari.js").read_text(encoding="utf-8")
    corpo = testo.split("\nwindow.ORARI =", 1)[1]
    return json.loads(corpo.strip().rstrip(";"))["linee"]


def main():
    CARTELLA.mkdir(exist_ok=True)
    voci = []
    for linea, etichetta, file, nome in GIA_PRESENTI:
        dati = (RADICE / "dati-253" / "pdf-2026" / file).read_bytes()
        voci.append((linea, etichetta, nome, dati))
    for voce in linee():
        linea = voce["linea"]
        if linea.startswith("253"):
            continue
        url = next((u for _, u in voce["link"] if u.lower().endswith(".pdf")), None)
        if not url:
            print(f"{linea}: nessun PDF in orari.js, salto")
            continue
        vettore = voce["vettore"].split()[0]
        nome = f"{vettore}-{linea.replace('/', '-').replace(' ', '')}.pdf"
        if "--solo-js" in sys.argv:
            dati = (CARTELLA / nome).read_bytes()
        else:
            richiesta = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (orari-bus)"})
            with urllib.request.urlopen(richiesta, timeout=90) as risposta:
                dati = risposta.read(5_000_000)
        if not dati.startswith(b"%PDF-"):
            sys.exit(f"{linea}: il file scaricato non è un PDF ({url})")
        (CARTELLA / nome).write_bytes(dati)
        voci.append((linea, "orario", nome, dati))
        print(f"{linea}: {len(dati) // 1024} KB  {nome}")
    uscita = [{"linea": l, "etichetta": e, "nome": n, "b64": base64.b64encode(d).decode()} for l, e, n, d in voci]
    # versioni «stampa grande» per gli orari scritti troppo piccoli
    ingrandisci_pdf.main()
    for linea, etichetta, nome, _ in voci:
        grande = ingrandisci_pdf.USCITA / nome
        if grande.exists():
            uscita.append({"linea": linea, "etichetta": etichetta, "grande": True,
                           "nome": nome.replace(".pdf", "-stampa-grande.pdf"),
                           "b64": base64.b64encode(grande.read_bytes()).decode()})
    # gli stessi PDF come file veri in pdf/: sono quelli collegati nei messaggi ai clienti
    pubblici = RADICE / "pdf"
    pubblici.mkdir(exist_ok=True)
    for vecchio in pubblici.glob("*.pdf"):
        vecchio.unlink()
    for v in uscita:
        (pubblici / v["nome"]).write_bytes(base64.b64decode(v["b64"]))
    (RADICE / "pdf-ufficiali.js").write_text(
        "/* PDF ufficiali dei vettori, da allegare. Creato da strumenti/scarica_pdf_ufficiali.py. by Lollo ®2026 */\n"
        "window.PDF_UFFICIALI = " + json.dumps(uscita) + ";\n", encoding="utf-8")
    print(f"pdf-ufficiali.js: {len(uscita)} PDF, {(RADICE / 'pdf-ufficiali.js').stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
