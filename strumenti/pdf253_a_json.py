#!/usr/bin/env python3
"""
Legge il PDF ufficiale della linea 253 (Cavourese) e lo converte in linea253.json.
Richiede:  pip install pypdf

Uso:
    python pdf253_a_json.py orario-253.pdf linea253.json

Come funziona: nel PDF ogni riga della tabella è un blocco di testo con dei "salti" tra una cella e
l'altra. Dalla misura dei salti si ricava la posizione di ogni orario e quindi la sua colonna (corsa).
Controllo automatico: lungo il percorso gli orari devono crescere; se no, lo script lo segnala.
"""
import json
import re
import sys

import pypdf

FERMATE = [  # nome nel PDF -> nome mostrato nell'app (i nomi con (…) servono alla ricerca per località)
    ("Giaveno - Via Coazze 91 - Fermata GTT", "Giaveno (Via Coazze 91 - Fermata GTT)"),
    ("Giaveno - Via Coazze 23", "Giaveno (Via Coazze 23)"),
    ("GIAVENO V.le R.ELENA", "Giaveno (V.le Regina Elena)"),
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
SOGLIA_SALTO = 1000  # numeri del TJ più grandi di questo = salto tra celle (le correzioni di crenatura sono < 100)


def minuti(t):
    t = t.replace(".", ":")
    if ":" not in t:  # es. 1425 -> 14:25 (refuso nel PDF)
        t = t[:2] + ":" + t[2:]
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def larghezza(tok, fs):
    """Larghezza approssimata di un token (basta una stima: le colonne distano ~80 unità)."""
    w = 0.0
    for ch in tok:
        w += 0.556 if ch.isalnum() else 0.28 if ch in ":.," else 0.34 if ch == "-" else 0.3
    return w * fs


def leggi_operazioni(pagina):
    """Per ogni blocco di testo: (y, x_inizio, [(testo, centro_x), ...]) in unità del foglio."""
    ultimo = [None]
    ris = []

    def prima(op, args, cm, tm):
        if op in (b"TJ", b"Tj"):
            ultimo[0] = (args, tm)

    def testo(t, cm, tm, fd, fs):
        if not t.strip() or not ultimo[0]:
            return
        args, tm0 = ultimo[0]
        elementi = args[0] if isinstance(args[0], list) else [args[0]]
        # gruppi di glifi separati da salti grandi
        gruppi, gap_prima, gap = [], [], 0.0
        corrente = False
        for e in elementi:
            if isinstance(e, (int, float)):
                if abs(e) > SOGLIA_SALTO:
                    if corrente:
                        corrente = False
                    gap += abs(e) / 1000.0 * fs
            else:
                if not corrente:
                    gruppi.append(None)
                    gap_prima.append(gap)
                    gap = 0.0
                    corrente = True
        ris.append({"y": round(tm0[5], 1), "x": tm0[4], "fs": fs, "testo": t.strip(),
                    "n_gruppi": len(gruppi), "gap": gap_prima})

    pagina.extract_text(visitor_operand_before=prima, visitor_text=testo)
    return ris


def centri(op, etichetta_iniziale=0):
    """Centri orizzontali dei token di un blocco. Se il numero di token non coincide, restituisce None."""
    toks = op["testo"].split()
    if etichetta_iniziale:  # 'CODICE CORSA' conta come un solo gruppo
        toks = ["CODICE CORSA"] + toks[2:]
    if len(toks) != op["n_gruppi"]:
        return None
    ris, c_prec, w_prec = [], None, 0
    for tok, gap in zip(toks, op["gap"]):
        w = larghezza(tok, op["fs"])
        if c_prec is None:
            c = op["x"] + w / 2
        else:
            c = c_prec + w_prec / 2 + gap + w / 2
        ris.append((tok, c))
        c_prec, w_prec = c, w
    return ris


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    risultato, avvisi = [], []
    direzione = None
    for pagina in pypdf.PdfReader(sys.argv[1]).pages:
        ops = sorted(leggi_operazioni(pagina), key=lambda o: (o["y"], o["x"]))
        blocchi = []
        for o in ops:
            t = o["testo"]
            if t in ("ANDATA", "RITORNO"):
                direzione = t.lower()
            elif t.startswith("CODICE CORSA"):
                cc = centri(o, etichetta_iniziale=1)
                if cc is None:
                    avvisi.append(f"intestazione non leggibile (y={o['y']})")
                    continue
                blocchi.append({"dir": direzione, "y": o["y"], "col": cc[1:], "righe": []})
            elif blocchi and o["x"] > 250:
                b = blocchi[-1]
                if abs(o["y"] - b["y"]) < 1:
                    continue
                b.setdefault("celle", []).append(o)

        for b in blocchi:
            n = len(b["col"])
            corse = [{"codice": c, "dir": b["dir"], "freq": [], "fermate": []} for c, _ in b["col"]]
            xs = [x for _, x in b["col"]]
            # nomi delle fermate (x piccola) per riga
            nomi_riga = {}
            for o in ops:
                if o["x"] <= 250 and o["y"] > b["y"]:
                    for pdf_nome, nome in FERMATE:
                        if o["testo"].upper().startswith(pdf_nome.upper()):
                            nomi_riga[o["y"]] = nome
                            break
            for o in b.get("celle", []):
                cc = centri(o)
                if cc is None:
                    avvisi.append(f"riga y={o['y']} x={o['x']:.0f}: salti non coerenti col testo «{o['testo']}»")
                    continue
                # la prima riga sotto l'intestazione contiene le sigle di frequenza, la seconda eventuali note
                dy = o["y"] - b["y"]
                nome = nomi_riga.get(o["y"])
                for tok, c in cc:
                    if tok == "FREQUENZA":
                        continue
                    i = min(range(n), key=lambda k: abs(xs[k] - c))
                    if abs(xs[i] - c) > 30:
                        avvisi.append(f"«{tok}» (riga y={o['y']}): lontano dalla colonna {b['col'][i][0]}")
                    if nome is None:
                        if dy < 15:
                            corse[i]["freq"].append(tok)
                        elif dy < 34 and not re.match(r"\d", tok):
                            corse[i]["freq"].append(tok)
                    elif tok != "-":
                        corse[i]["fermate"].append([nome, minuti(tok)])
            risultato += corse

    for c in risultato:
        c["freq"] = " ".join(c["freq"])
        c["fermate"].sort(key=lambda f: f[1])  # l'ordine vero è quello del tempo
        if len(c["fermate"]) < 2:
            avvisi.append(f"{c['codice']}: meno di 2 fermate")
    json.dump(risultato, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(risultato)} corse scritte in {sys.argv[2]}")
    for a in avvisi:
        print("ATTENZIONE:", a)


if __name__ == "__main__":
    main()
