#!/usr/bin/env python3
"""
Converte il feed GTFS di GTT in un file leggero (dati.js) per l'app.

Uso:
    python gtfs_a_dati.py <cartella_gtfs_estratta> <file_dati.js> [linea253.json]

Esempio:
    python gtfs_a_dati.py ../dati-gtfs/estratto ../dati.js ../dati-253/linea253.json

Il terzo argomento (facoltativo) aggiunge la linea 253 Cavourese, letta dal PDF con pdf253_a_json.py.

Tiene solo le corse che passano da una fermata il cui nome contiene
la località scelta (di default GIAVENO).
Dati: GTT S.p.A. - https://www.gtt.to.it/gtt_gtfs_license.html
"""
import csv
import json
import os
import re
import sys
import tempfile
from datetime import date

LOCALITA = "GIAVENO"


def leggi(cartella, nome):
    with open(os.path.join(cartella, nome), encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def semplifica(punti, tolleranza):
    """Douglas-Peucker (senza ricorsione): toglie i punti che non cambiano il tracciato di più di ~tolleranza gradi."""
    n = len(punti)
    if n < 3:
        return punti
    k = 0.71  # la longitudine "pesa" meno della latitudine, a questa latitudine

    def dist(p, a, b):
        px, py, ax, ay, bx, by = p[1] * k, p[0], a[1] * k, a[0], b[1] * k, b[0]
        dx, dy = bx - ax, by - ay
        if dx == 0 and dy == 0:
            return ((px - ax) ** 2 + (py - ay) ** 2) ** 0.5
        t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** 0.5

    tieni = [False] * n
    tieni[0] = tieni[-1] = True
    pila = [(0, n - 1)]
    while pila:
        a, b = pila.pop()
        dmax, idx = 0, -1
        for i in range(a + 1, b):
            d = dist(punti[i], punti[a], punti[b])
            if d > dmax:
                dmax, idx = d, i
        if idx > 0 and dmax > tolleranza:
            tieni[idx] = True
            pila.append((a, idx))
            pila.append((idx, b))
    return [p for p, t in zip(punti, tieni) if t]


def codifica_polilinea(punti):
    """Formato 'encoded polyline' (precisione 1e-5 gradi): molto più compatto di una lista di coordinate."""
    out, pla, plo = [], 0, 0
    for la, lo in punti:
        a, b = round(la * 1e5), round(lo * 1e5)
        for v in (a - pla, b - plo):
            v = ~(v << 1) if v < 0 else v << 1
            while v >= 0x20:
                out.append(chr((0x20 | (v & 0x1F)) + 63))
                v >>= 5
            out.append(chr(v + 63))
        pla, plo = a, b
    return "".join(out)


def pulisci_nome(nome):
    """'Fermata 13651 - GIAVENO (VIA COAZZE)' -> 'Giaveno (Via Coazze)'"""
    nome = re.sub(r"^Fermata\s+\S+\s*-\s*", "", nome).strip()
    nome = nome.title().replace("(V.Le", "(V.le").replace("(P.Le", "(P.le")
    return re.sub(r"\s+Cap$", " · capolinea", nome)


def minuti(hhmmss):
    h, m, _ = hhmmss.split(":")
    return int(h) * 60 + int(m)


L, M, E = [1, 1, 1, 1, 1, 0, 0], [1, 1, 1, 1, 1, 1, 0], None
# sigle di frequenza della linea 253 (legenda del PDF Cavourese) -> (giorni lun..dom, tipo, nota)
# tipo: fer = non nei festivi; fest = domenica e festivi; gior = tutti i giorni
FREQ_253 = {
    "fer5": (L, "fer", "Lun–Ven"),
    "fer5-A4": (L, "fer", "Lun–Ven, non nelle 4 settimane di agosto"),
    "fer5A4": (L, "fer", "Lun–Ven, solo ad agosto"),
    "fer5-SA4": (L, "fer", "Lun–Ven nei periodi di chiusura scuole, non ad agosto"),
    "fer5-S": (L, "fer", "Lun–Ven nei periodi di chiusura scuole"),
    "fer6": (M, "fer", "Lun–Sab"),
    "fer6-A4": (M, "fer", "Lun–Sab, non nelle 4 settimane di agosto"),
    "fer6-s": (M, "fer", "Lun–Sab, solo nei periodi non scolastici"),
    "fest": ([0, 0, 0, 0, 0, 0, 1], "fest", "festiva (domenica e festivi)"),
    "sab": ([0, 0, 0, 0, 0, 1, 0], "fer", "solo sabato non festivo"),
    "saba": ([0, 0, 0, 0, 0, 1, 0], "fer", "solo i sabati di agosto"),
    "gior": ([1] * 7, "gior", "tutti i giorni"),
    "sab-A4": ([0, 0, 0, 0, 0, 1, 0], "fer", "solo sabato, non ad agosto"),
    "sab-S": ([0, 0, 0, 0, 0, 1, 0], "fer", "sabato nei periodi di chiusura scuole"),
    "scol": (M, "fer", "scolastica Lun–Sab (solo giorni di scuola)"),
    "scol3": ([0, 0, 1, 0, 0, 0, 0], "fer", "scolastica, solo mercoledì"),
    "scol6": ([0, 0, 0, 0, 0, 1, 0], "fer", "scolastica, solo sabato"),
    "scolg2_1": ([0, 1, 0, 1, 0, 0, 0], "fer", "scolastica, martedì e giovedì"),
    "scolg3_9": ([1, 0, 1, 0, 1, 0, 0], "fer", "scolastica, lunedì mercoledì venerdì"),
    "scolg5": (L, "fer", "scolastica Lun–Ven (solo giorni di scuola)"),
}


def corse_253(percorso, nomi_fermate, id_loc, linea="253", titolo="Coazze - Giaveno - Avigliana - Ferriera/Rivoli"):
    """Trasforma linea253.json (da pdf253_a_json.py) in corse dell'app."""
    with open(percorso, encoding="utf-8") as f:
        grezze = json.load(f)
    corse = []
    for c in grezze:
        sigla = next((s for s in c["freq"].split() if s in FREQ_253), None)
        if sigla is None:
            raise SystemExit(f"Corsa {linea}/{c['codice']}: sigla di frequenza sconosciuta «{c['freq']}»")
        giorni, tipo, nota = FREQ_253[sigla]
        ferm = []
        for nome, ora in c["fermate"]:
            sid = "c:" + nome
            nomi_fermate[sid] = nome
            if nome.startswith("Giaveno"):
                id_loc.add(sid)
            ferm.append([sid, ora])
        corse.append({"l": linea, "n": titolo, "d": ferm and nomi_fermate[ferm[-1][0]],
                      "g": giorni, "t": tipo, "nota": f"{sigla}: {nota}", "vett": "Cavourese", "da": c["da"], "f": ferm})
    return corse


def aggiungi_252(percorso, corse, extra, nomi_fermate, id_loc):
    nuove = corse_253(percorso, nomi_fermate, id_loc, "252", "Coazze - Giaveno - Torino")
    corse += nuove
    dal = max(c["da"] for c in nuove)
    extra["252"] = {"vettore": "Cavourese S.p.A.", "valido_da": f"{dal[:4]}-{dal[4:6]}-{dal[6:]}", "corse": len(nuove),
                    "fonte": f"Orario ufficiale Cavourese linea 252 (PDF in vigore dal {dal[6:]}/{dal[4:6]}/{dal[:4]})"}


def main():
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        sys.exit(1)
    cartella, uscita = sys.argv[1], sys.argv[2]
    file_253 = sys.argv[3] if len(sys.argv) == 4 else None

    fermate = {s["stop_id"]: s for s in leggi(cartella, "stops.txt")}
    # solo fermate "Fermata NNNN - GIAVENO (...)": esclude vie intitolate a Giaveno altrove
    modello = re.compile(r"^Fermata\s+\S+\s*-\s*" + LOCALITA + r"\s*\(", re.I)
    id_loc = {i for i, s in fermate.items() if modello.match(s["stop_name"])}
    print(f"Fermate di {LOCALITA}: {len(id_loc)}")

    # 1) corse che toccano la località
    corse_loc = set()
    for r in leggi(cartella, "stop_times.txt"):
        if r["stop_id"] in id_loc:
            corse_loc.add(r["trip_id"])
    print(f"Corse che toccano {LOCALITA}: {len(corse_loc)}")

    # 2) tutte le fermate di quelle corse, in ordine
    passaggi = {t: [] for t in corse_loc}
    for r in leggi(cartella, "stop_times.txt"):
        if r["trip_id"] in corse_loc:
            passaggi[r["trip_id"]].append(
                (int(r["stop_sequence"]), r["stop_id"], minuti(r["departure_time"] or r["arrival_time"]))
            )

    rotte = {r["route_id"]: r for r in leggi(cartella, "routes.txt")}
    servizi_usati = set()
    corse = []
    nomi_fermate = {}
    for t in leggi(cartella, "trips.txt"):
        if t["trip_id"] not in corse_loc:
            continue
        seq = sorted(passaggi[t["trip_id"]])
        rotta = rotte[t["route_id"]]
        servizi_usati.add(t["service_id"])
        ferm = []
        for _, sid, ora in seq:
            nomi_fermate[sid] = pulisci_nome(fermate[sid]["stop_name"])
            ferm.append([sid, ora])
        corse.append({
            "l": rotta["route_short_name"],
            "n": rotta["route_long_name"],
            "d": t.get("trip_headsign", ""),
            "s": t["service_id"],
            "sh": t.get("shape_id", ""),
            "f": ferm,
        })

    calendario = {}
    for c in leggi(cartella, "calendar.txt"):
        if c["service_id"] in servizi_usati:
            giorni = [int(c[g]) for g in
                      ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")]
            calendario[c["service_id"]] = {"g": giorni, "a": c["start_date"], "b": c["end_date"]}
    eccezioni = {}
    for c in leggi(cartella, "calendar_dates.txt"):
        if c["service_id"] in servizi_usati:
            eccezioni.setdefault(c["service_id"], {})[c["date"]] = int(c["exception_type"])

    extra = {}
    if file_253:
        nuove = corse_253(file_253, nomi_fermate, id_loc)
        corse += nuove
        dal = max(c["da"] for c in nuove)
        extra["253"] = {"vettore": "Cavourese S.p.A.", "valido_da": f"{dal[:4]}-{dal[4:6]}-{dal[6:]}", "corse": len(nuove),
                        "fonte": f"Orari ufficiali Cavourese linea 253 (PDF, ultimo in vigore dal {dal[6:]}/{dal[4:6]}/{dal[:4]})"}
        print(f"Linea 253 (Cavourese): {len(nuove)} corse aggiunte")
        f252 = os.path.join(os.path.dirname(os.path.abspath(file_253)), "linea252.json")
        if os.path.exists(f252):
            aggiungi_252(f252, corse, extra, nomi_fermate, id_loc)

    # posizioni delle fermate (GTT: dal feed; 253: dal file fermate253.json accanto a linea253.json)
    coord = {sid: [round(float(fermate[sid]["stop_lat"]), 5), round(float(fermate[sid]["stop_lon"]), 5)]
             for sid in nomi_fermate if sid in fermate and fermate[sid].get("stop_lat")}
    if file_253:
        f253 = os.path.join(os.path.dirname(os.path.abspath(file_253)), "fermate253.json")
        if os.path.exists(f253):
            with open(f253, encoding="utf-8") as fp:
                for nome, v in json.load(fp).items():
                    if not nome.startswith("_") and ("c:" + nome) in nomi_fermate:
                        coord["c:" + nome] = v["pos"]
    # tracciati ufficiali delle corse (solo quelli usati), semplificati
    usati = {c["sh"] for c in corse if c.get("sh")}
    grezzi = {}
    for r in leggi(cartella, "shapes.txt"):
        if r["shape_id"] in usati:
            grezzi.setdefault(r["shape_id"], []).append(
                (int(r["shape_pt_sequence"]), float(r["shape_pt_lat"]), float(r["shape_pt_lon"])))
    forme = {sid: codifica_polilinea(semplifica([(la, lo) for _, la, lo in sorted(p)], 0.00006))
             for sid, p in grezzi.items()}
    print(f"Posizioni fermate: {len(coord)} · tracciati: {len(forme)}")

    info = next(leggi(cartella, "feed_info.txt"))
    dati = {
        "coord": coord,
        "forme": forme,
        "extra": extra,
        "localita": LOCALITA.title(),
        "fermate_loc": sorted(id_loc),
        "fermate": nomi_fermate,
        "corse": corse,
        "calendario": calendario,
        "eccezioni": eccezioni,
        "feed": {"da": info["feed_start_date"], "a": info["feed_end_date"],
                 "versione": info["feed_version"], "generato": date.today().isoformat()},
        "fonte": "GTT S.p.A. - feed GTFS (gtt.to.it/gtt_gtfs_license.html)",
    }
    testo = "window.DATI = " + json.dumps(dati, ensure_ascii=False, separators=(",", ":")) + ";\n"

    # scrittura atomica: file temporaneo, poi rinomina
    cart_out = os.path.dirname(os.path.abspath(uscita))
    fd, tmp = tempfile.mkstemp(dir=cart_out, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(testo)
    os.replace(tmp, uscita)
    print(f"Scritto {uscita} ({len(testo)/1024:.0f} KB): {len(corse)} corse, {len(nomi_fermate)} fermate")


if __name__ == "__main__":
    main()
