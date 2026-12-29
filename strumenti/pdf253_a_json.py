#!/usr/bin/env python3
"""
Legge i PDF ufficiali della linea 253 (Cavourese) e li converte in linea253.json.
Richiede:  pip install pypdf

Uso:
    python pdf253_a_json.py linea253.json orario1.pdf [orario2.pdf ...]

Come funziona: il testo viene estratto conservando l'impaginazione; ogni riga di fermata ha
una cella per ogni corsa (un orario oppure «-»). Se il numero di celle non coincide con il
numero di corse, o se gli orari di una corsa non sono plausibili, lo script lo segnala ed
esce con errore senza scrivere il file.
La data «in vigore dal» è letta dal PDF stesso.
"""
import json
import re
import sys

import pypdf

FERMATE = [  # nome nel PDF -> nome mostrato nell'app (i nomi con (…) servono alla ricerca per località)
    ("Giaveno - Via Coazze 91 - Fermata GTT", "Giaveno (Via Coazze 91 - Fermata GTT)"),
    ("Giaveno - Via Coazze 23", "Giaveno (Via Coazze 23)"),
    ("GIAVENO V.le R. ELENA", "Giaveno (V.le Regina Elena)"),
    ("GIAVENO Interscambio", "Giaveno (Interscambio)"),
    ("GIAVENO P.zza Rosaz", "Giaveno (P.zza Rosaz)"),
    ("AVIGLIANA P.zza Del Popolo", "Avigliana (P.zza Del Popolo)"),
    ("AVIGLIANA Ist.to G.GALILEI", "Avigliana (Ist. G. Galilei)"),
    ("AVIGLIANA LAGHI", "Avigliana (Laghi)"),
    ("AVIGLIANA F.S.", "Avigliana (Stazione F.S.)"),
    ("FERRIERA (zona industriale)", "Ferriera (zona industriale)"),
    ("FERRIERA centro", "Ferriera (centro)"),
    ("RIVOLI Caserme", "Rivoli (Caserme)"),
    ("RIVOLI P.zza Martiri", "Rivoli (P.zza Martiri)"),
    ("PONTE PIETRA", "Ponte Pietra"),
    ("BENNA BIANCA", "Benna Bianca"),
    ("B.TA BUFFA", "Borgata Buffa"),
    ("BUTTIGLIERA", "Buttigliera"),
    ("BERGERETTI", "Bergeretti"),
    ("MADDALENA", "Maddalena"),
    ("FABBRICHE", "Fabbriche"),
    ("SELVAGGIO", "Selvaggio"),
    ("COAZZE", "Coazze"),
    ("ROSTA", "Rosta"),
]
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]
ORA = re.compile(r"^\d{1,2}[.:;]?\d{2}$")


def compatta(s):
    return re.sub(r"\s+", "", s).upper()


def minuti(t):
    cifre = re.sub(r"\D", "", t)  # accetta 7.20, 14;52, 1425
    return int(cifre[:-2]) * 60 + int(cifre[-2:])


def sigla_pulita(s):
    """Uniforma maiuscole/minuscole: fer5a4 -> fer5A4, fer5-s -> fer5-S (fer6-s resta)."""
    return s.replace("a4", "A4").replace("fer5-s", "fer5-S")


def in_vigore_dal(testo, percorso):
    m = re.search(r"in vigore dal\s+(\d{1,2})\s+(\w+)\s+(\d{4})", testo, re.I)
    if not m or m.group(2).lower() not in MESI:
        raise SystemExit(f"{percorso}: non trovo la data «in vigore dal»")
    return f"{m.group(3)}{MESI.index(m.group(2).lower()) + 1:02d}{int(m.group(1)):02d}"


def leggi_pdf(percorso, errori):
    testo = "\n".join(p.extract_text(extraction_mode="layout") for p in pypdf.PdfReader(percorso).pages)
    dal = in_vigore_dal(testo, percorso)
    corse, blocco, direzione = [], [], None
    for riga in testo.splitlines():
        pulita = riga.strip()
        if "ANDATA" in pulita:
            direzione = "andata"
        if "RITORNO" in pulita:
            direzione = "ritorno"
        if "CODICE CORSA" in pulita:
            blocco = [{"codice": c, "dir": direzione, "freq": "", "da": dal, "fermate": []}
                      for c in pulita.split("CODICE CORSA")[1].split()]
            corse += blocco
            continue
        if not blocco:
            continue
        if "FREQUENZA" in pulita:
            sigle = pulita.split("FREQUENZA")[1].split()
            if len(sigle) != len(blocco):
                errori.append(f"{percorso}: {len(sigle)} sigle per {len(blocco)} corse")
            for c, s in zip(blocco, sigle):
                c["freq"] = sigla_pulita(s)
            continue
        for nome_pdf, nome in FERMATE:
            chiave = compatta(nome_pdf)
            if not compatta(pulita).startswith(chiave):
                continue
            # celle = ciò che segue il nome della fermata
            resto, i = pulita, 0
            while compatta(resto[:i]) != chiave:
                i += 1
            celle = resto[i:].split()
            if not celle:
                break  # riga di solo titolo
            if len(celle) != len(blocco) or not all(c == "-" or ORA.match(c) for c in celle):
                errori.append(f"{percorso}: riga non leggibile «{pulita}»")
                break
            for c, cella in zip(blocco, celle):
                if cella != "-":
                    c["fermate"].append([nome, minuti(cella)])
            break
    return corse


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    corse, errori = [], []
    for percorso in sys.argv[2:]:
        corse += leggi_pdf(percorso, errori)
    for c in corse:
        c["fermate"].sort(key=lambda f: f[1])  # l'ordine vero è quello del tempo
        orari = [f[1] for f in c["fermate"]]
        if len(orari) < 2:
            errori.append(f"corsa {c['codice']}: meno di 2 fermate")
        elif orari[-1] - orari[0] > 100:
            errori.append(f"corsa {c['codice']}: durata sospetta ({orari[-1] - orari[0]} minuti)")
    if errori:
        print("\n".join("ERRORE: " + e for e in errori))
        sys.exit(1)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(corse, f, ensure_ascii=False, indent=1)
    print(f"{len(corse)} corse scritte in {sys.argv[1]}")


if __name__ == "__main__":
    main()
