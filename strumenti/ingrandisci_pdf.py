#!/usr/bin/env python3
"""
Crea versioni «stampa grande» degli orari ufficiali che su un foglio A4 si leggono male.

Non ricopia nessun orario: ritaglia pezzi del PDF originale (quindi gli orari sono identici)
e li dispone ingranditi su più fogli A4 orizzontali, ripetendo la colonna delle fermate.

Uso:  python strumenti/ingrandisci_pdf.py      (lo esegue già scarica_pdf_ufficiali.py)

I ritagli valgono per QUEL file: se il vettore pubblica un orario nuovo l'impronta non
corrisponde più, il PDF grande non viene creato e le coordinate vanno rifatte.
by Lollo ®2026
"""
import hashlib
import json
import pathlib

import pypdf
from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, FloatObject, NameObject

RADICE = pathlib.Path(__file__).resolve().parent.parent
USCITA = RADICE / "pdf-grandi"
IMPRONTE = RADICE / "strumenti" / "impronte_pdf.json"
LARG, ALT, MARG = 842, 595, 18


def blocco(pagina, y0, y1, *pezzi):
    """Un pezzo di tabella: y dall'alto, poi (x0, x1, compressione orizzontale)."""
    return (pagina, y0, y1, [p if len(p) == 3 else (*p, 1.0) for p in pezzi])


def mezze(pagina, y0, y1, nomi, *tagli):
    return [blocco(pagina, y0, y1, nomi, (a, b)) for a, b in zip(tagli, tagli[1:])]


# ---------------------------------------------------------------- ritagli per ogni file
N252 = (23, 207.5)
L252 = blocco(0, 679, 792, (23, 540))
N386 = (40, 349.5, 0.75)
N1086 = (96, 167.3)
L1086 = blocco(0, 364, 516, (96, 535))
N1511 = (15, 126.3)
NR = (83, 287)
LR = blocco(0, 986, 1060, (236, 667))
NA = (33, 226.5)

LAVORI = {
    "Cavourese-252.pdf": ("pdf-originali", "Linea 252 Coazze - Giaveno - Torino, dal 09/12/2026", [
        ("Andata, feriale", mezze(0, 221, 434, N252, 207.5, 594.5, 984.5)),
        ("Ritorno, feriale", mezze(0, 461, 680, N252, 207.5, 594.5, 957.5)),
        ("Festivo (andata e ritorno)", [
            blocco(0, 221, 434, N252, (994, 1163)), blocco(0, 461, 680, N252, (994, 1163))]),
        ("Legenda dei codici", [L252]),
    ]),
    "Cavourese-386.pdf": ("pdf-originali", "Linea 386 Coazze - Giaveno - Pinerolo, dal 23/11/2026", [
        ("Andata (1 di 2)", [blocco(0, 156, 462, N386, (349.5, 709.5))]),
        ("Andata (2 di 2)", [blocco(0, 156, 462, N386, (709.5, 1011))]),
        ("Ritorno (1 di 2)", [blocco(0, 472, 735, N386, (349.5, 779.5))]),
        ("Ritorno (2 di 2)", [blocco(0, 472, 735, N386, (779.5, 1151))]),
    ]),
    "GTT-1086.pdf": ("pdf-originali", "Linea 1086 Rivoli - Trana - Giaveno (GTT), dal 04/08/2025", [
        ("Andata da Giaveno", mezze(0, 119, 246, N1086, 167.3, 401.3, 637.5)),
        ("Ritorno per Giaveno, con legenda", mezze(0, 252, 359, N1086, 167.3, 460.3, 720.5) + [L1086]),
    ]),
    "GTT-1511.pdf": ("pdf-originali", "Linea 1511 Torino - Orbassano - Giaveno (GTT), dal 10/09/2025", [
        ("Da Torino, mattina", mezze(0, 92, 257, N1511, 126.3, 476.3, 791.8)
         + [blocco(0, 445, 548, (85, 345))]),
        ("Da Torino, pomeriggio e sera", mezze(0, 272, 438, N1511, 126.3, 476.3, 791.8)
         + [blocco(0, 445, 548, (85, 345))]),
        ("Da Giaveno, mattina", mezze(1, 76, 246, (9, 132.3), 132.3, 443.3, 754.5)
         + [blocco(1, 444, 548, (85, 345))]),
        ("Da Giaveno, pomeriggio e sera", mezze(1, 263, 434, (9, 132.3), 132.3, 482.3, 793.8)
         + [blocco(1, 444, 548, (85, 345))]),
        ("Festivi", [blocco(2, 150, 478, (10, 835))]),
    ]),
    "Cavourese-253-Rivoli-Ferriera.pdf": ("dati-253/pdf-2026/rivoli-ferriera.pdf",
                                          "Linea 253 Coazze - Avigliana - Rivoli, dal 09/12/2026", [
        ("Andata", [blocco(0, 186, 571, NR, (287, 755.5)), LR]),
        ("Ritorno", [blocco(0, 589, 964, NR, (287, 697)), LR]),
    ]),
    "Cavourese-253-Giaveno-Avigliana.pdf": ("dati-253/pdf-2026/avigliana.pdf",
                                            "Linea 253 Giaveno - Avigliana FS, dal 26/10/2026", [
        ("Da Giaveno ad Avigliana", [blocco(0, 152, 316, NA, (226.5, 766.5)),
                                     blocco(0, 318, 484, NA, (226.5, 766.5))]),
        ("Da Avigliana a Giaveno", [blocco(0, 503, 701, NA, (226.5, 766.5)),
                                    blocco(0, 705, 899, NA, (226.5, 807.5))]),
        ("Legenda dei codici", [blocco(0, 903, 1070, (33, 440))]),
    ]),
}


def modulo(scrittore, pagina):
    """La pagina originale diventa un oggetto riutilizzabile (salvato una volta sola)."""
    f = DecodedStreamObject()
    f.set_data(pagina.get_contents().get_data())
    f.update({
        NameObject("/Type"): NameObject("/XObject"),
        NameObject("/Subtype"): NameObject("/Form"),
        NameObject("/BBox"): ArrayObject([FloatObject(v) for v in pagina.mediabox]),
        NameObject("/Resources"): pagina["/Resources"].clone(scrittore),
    })
    return scrittore._add_object(f.flate_encode())


def testo(x, y, dim, frase):
    frase = frase.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return f"BT /F1 {dim} Tf 0 0 0 rg {x} {y} Td ({frase}) Tj ET\n"


def impagina(sorgente, titolo, fogli, destinazione):
    lettore = pypdf.PdfReader(sorgente)
    scrittore = pypdf.PdfWriter()
    moduli = {}
    carattere = scrittore._add_object(DictionaryObject({
        NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica-Bold"),
        NameObject("/Encoding"): NameObject("/WinAnsiEncoding")}))
    for n, (sottotitolo, blocchi) in enumerate(fogli, 1):
        larghezza = max(sum((x1 - x0) * c for x0, x1, c in pz) for *_, pz in blocchi)
        altezza = sum(y1 - y0 for _, y0, y1, _ in blocchi)
        utile = ALT - 2 * MARG - 20 - 8 * (len(blocchi) - 1)
        sx = min((LARG - 2 * MARG) / larghezza, 2.4)
        sy = min(utile / altezza, sx * 1.5)
        sx = min(sx, sy * 1.4)
        codice = testo(MARG, ALT - MARG - 10, 12, f"{titolo}  -  {sottotitolo}  -  foglio {n} di {len(fogli)}")
        alto = ALT - MARG - 20
        usati = {}
        for p, y0, y1, pezzi in blocchi:
            if p not in moduli:
                moduli[p] = modulo(scrittore, lettore.pages[p])
            usati[NameObject(f"/P{p}")] = moduli[p]
            h_pagina = float(lettore.pages[p].mediabox.height)
            x = MARG
            alto -= (y1 - y0) * sy
            for x0, x1, c in pezzi:
                largo = (x1 - x0) * c * sx
                codice += (f"q {x:.2f} {alto:.2f} {largo:.2f} {(y1 - y0) * sy:.2f} re W n "
                           f"{c * sx:.5f} 0 0 {sy:.5f} {x - x0 * c * sx:.2f} {alto - (h_pagina - y1) * sy:.2f} cm "
                           f"/P{p} Do Q\n")
                x += largo
            alto -= 8
        foglio = scrittore.add_blank_page(LARG, ALT)
        flusso = DecodedStreamObject()
        flusso.set_data(codice.encode("cp1252"))
        foglio[NameObject("/Contents")] = scrittore._add_object(flusso.flate_encode())
        foglio[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): carattere}),
            NameObject("/XObject"): DictionaryObject(usati)})
    with open(destinazione, "wb") as f:
        scrittore.write(f)


def main():
    USCITA.mkdir(exist_ok=True)
    impronte = json.loads(IMPRONTE.read_text()) if IMPRONTE.exists() else {}
    for nome, (dove, titolo, fogli) in LAVORI.items():
        sorgente = RADICE / dove
        if sorgente.is_dir():
            sorgente = sorgente / nome
        impronta = hashlib.sha256(sorgente.read_bytes()).hexdigest()
        if impronte.setdefault(nome, impronta) != impronta:
            print(f"! {nome}: l'orario originale è cambiato, PDF grande NON creato (vanno rifatti i ritagli)")
            (USCITA / nome).unlink(missing_ok=True)
            continue
        impagina(sorgente, titolo, fogli, USCITA / nome)
        print(f"{nome}: {len(fogli)} fogli, {(USCITA / nome).stat().st_size // 1024} KB")
    IMPRONTE.write_text(json.dumps(impronte, indent=1) + "\n")


if __name__ == "__main__":
    main()
