#!/usr/bin/env python3
"""
Legge il PDF ufficiale della linea 252 (Cavourese) e scrive dati-253/linea252.json.
Richiede:  pip install pypdf

Uso (dalla cartella del progetto):
    python -E strumenti/pdf252_a_json.py [pdf-originali/Cavourese-252.pdf]

Ogni riga di fermata deve avere una cella per ogni corsa (un orario oppure «-») e gli orari
di una corsa devono crescere scendendo lungo la tabella: altrimenti lo script si ferma senza
scrivere nulla. Dopo l'esecuzione rigenerare i dati (gtfs_a_dati.py legge il file da solo).
"""
import json
import pathlib
import re
import sys

import pypdf

from pdf253_a_json import compatta, in_vigore_dal, minuti, sigla_pulita

RADICE = pathlib.Path(__file__).resolve().parent.parent
FERMATE = [  # inizio della riga nel PDF -> nome nell'app
    ("CAPOLINEA - COAZZE", "Coazze"),
    ("FABBRICHE", "Fabbriche"),
    ("PONTE PIETRA", "Ponte Pietra"),
    ("CAPOLINEA - GIAVENO", "Giaveno (V.le Regina Elena)"),
    ("GIAVENO - parcheggio interscambio", "Giaveno (Interscambio)"),
    ("TRANA", "Trana"),
    ("SANGANO", "Sangano"),
    ("BRUINO", "Bruino"),
    ("ORBASSANO", "Orbassano"),
    ("BEINASCO", "Beinasco"),
    ("CAPOLINEA - TORINO", "Torino (C.so Stati Uniti / C.so Re Umberto)"),
    ("BERGERETTI", "Bergeretti"),
    ("SELVAGGIO", "Selvaggio"),
]
# caselle che nel PDF sono bianche invece di «-» (viste sul foglio): inizio riga -> corse
VUOTE = {("andata", n): ["01B"] for n in ("Coazze", "Fabbriche", "Ponte Pietra")}
VUOTE.update({("andata", n): ["22A", "23A", "24A"] for n in (
    "Giaveno (Interscambio)", "Trana", "Sangano", "Bruino", "Orbassano", "Beinasco",
    "Torino (C.so Stati Uniti / C.so Re Umberto)")})
SIGLA = re.compile(r"(?<![\w-])(fer[56](?:-A4|-a4|a4|-s)?|fest|scolg5|scol6|scol)(?![\w-])")


def leggi(percorso):
    testo = "\n".join(p.extract_text(extraction_mode="layout") for p in pypdf.PdfReader(percorso).pages)
    dal = in_vigore_dal(testo, percorso)
    corse, blocco, sigle, direzione, righe = [], [], [], None, 0

    def chiudi_intestazione():
        # «fest» del ritorno sta su una riga a parte ma sono le ultime colonne: vanno in fondo
        ordinate = [s for s in sigle if s != "fest"] + [s for s in sigle if s == "fest"]
        if len(ordinate) != len(blocco):
            raise SystemExit(f"{direzione}: {len(ordinate)} sigle per {len(blocco)} corse")
        for c, s in zip(blocco, ordinate):
            c["freq"] = sigla_pulita(s)

    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita.startswith(("ANDATA", "RITORNO")):
            direzione, blocco, sigle, righe = pulita.split()[0].lower(), [], [], 0
            continue
        if direzione is None:
            continue
        if pulita.startswith("Legenda"):
            break
        fermata = next(((p, n) for p, n in FERMATE if compatta(pulita).startswith(compatta(p))), None)
        if fermata is None:
            if righe == 0:
                codici = re.findall(r"\d{2}[AB]", pulita)
                if len(codici) > 6:
                    blocco = [{"codice": c, "dir": direzione, "da": dal, "fermate": []} for c in codici]
                    corse += blocco
                sigle += SIGLA.findall(pulita)
            continue
        if righe == 0:
            chiudi_intestazione()
        righe += 1
        # si toglie il nome della fermata (contiene trattini) e restano solo le celle
        celle = re.findall(r"(?<!\S)(\d{1,2}:\d{2}|-)(?!\S)", re.split(r"\s{5,}", pulita, maxsplit=1)[-1])
        # la riga di Giaveno compare due volte (arrivo e ripartenza): le celle bianche dipendono da quale
        bianche = VUOTE.get((direzione, fermata[1]), [])
        if direzione == "andata" and fermata[1] == "Giaveno (V.le Regina Elena)":
            bianche = ["01B"] if righe == 4 else ["22A", "23A", "24A"]
        if len(celle) == len(blocco) - len(bianche):
            for i, c in enumerate(blocco):
                if c["codice"] in bianche:
                    celle.insert(i, "-")
        if len(celle) != len(blocco):
            raise SystemExit(f"{len(celle)} celle per {len(blocco)} corse: «{pulita}»")
        for c, cella in zip(blocco, celle):
            if cella != "-":
                c["fermate"].append([fermata[1], minuti(cella)])
    for c in corse:
        orari = [o for _, o in c["fermate"]]
        nomi = [n for n, _ in c["fermate"]]
        if len(orari) < 2 or orari != sorted(orari) or len(set(nomi)) != len(nomi) or orari[-1] - orari[0] > 100:
            raise SystemExit(f"corsa {c['codice']}: orari non plausibili {c['fermate']}")
    if len({c["codice"] for c in corse}) != len(corse):
        raise SystemExit("codici corsa ripetuti")
    return corse


def main():
    pdf = sys.argv[1] if len(sys.argv) > 1 else RADICE / "pdf-originali" / "Cavourese-252.pdf"
    corse = leggi(pdf)
    uscita = RADICE / "dati-253" / "linea252.json"
    uscita.write_text(json.dumps(corse, ensure_ascii=False, indent=1), encoding="utf-8")
    andata = sum(c["dir"] == "andata" for c in corse)
    print(f"{len(corse)} corse ({andata} andata, {len(corse) - andata} ritorno) scritte in {uscita.name}")


if __name__ == "__main__":
    main()
