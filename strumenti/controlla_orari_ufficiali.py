#!/usr/bin/env python3
"""Controlla che i collegamenti agli orari ufficiali (orari.js) rispondano ancora e che Cavourese
non abbia pubblicato PDF nuovi per la Val Sangone. by Lollo ®2026
Scrive il resoconto in controllo-orari.txt ed esce con codice 2 se c'è qualcosa da aggiornare.
Legge solo il primo byte di ogni file (il server Cavourese non risponde alle richieste HEAD)."""
import json, pathlib, re, sys, urllib.parse, urllib.request

RADICE = pathlib.Path(__file__).resolve().parent.parent
UA = {"User-Agent": "controllo-orari/1.0"}


def apri(url, extra=None):
    return urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(extra or {})}), timeout=60)


def main():
    testo = (RADICE / "orari.js").read_text(encoding="utf-8")
    dati = json.loads(testo.split("\nwindow.ORARI =", 1)[1].strip().rstrip(";"))
    note, irraggiungibili, noti = [], [], set()
    for linea in dati["linee"]:
        for _, url in linea["link"]:
            noti.add(urllib.parse.unquote(url))
            try:
                with apri(url, {"Range": "bytes=0-0"}):
                    pass
            except urllib.error.HTTPError as e:
                note.append(f"Linea {linea['linea']}: il collegamento non risponde più ({e.code}): {url}")
            except OSError as e:
                irraggiungibili.append(f"{url}: {e}")
    try:
        with apri(dati["elenco_cavourese"]) as r:
            pagina = r.read().decode("utf-8", "replace")
        for href in sorted(set(re.findall(r'href="([^"]*(?:giaveno-val-sangone|Urbano(?:%20| )Giaveno)[^"]*\.pdf)"', pagina, re.I))):
            intero = urllib.parse.unquote(urllib.parse.urljoin(dati["elenco_cavourese"], href))
            vecchio = re.search(r"/(252/.*26-10-2026|386/Linea 386)", intero)  # orari già sostituiti
            if intero not in noti and not vecchio:
                note.append(f"PDF non presente nell'app (forse un orario nuovo): {intero}")
    except OSError as e:
        irraggiungibili.append(f"pagina Cavourese: {e}")
    for x in irraggiungibili:
        print("::warning::non raggiungibile " + x)
    if not note:
        print("Collegamenti agli orari ufficiali: " + (f"nessun problema trovato, ma {len(irraggiungibili)} controlli non sono riusciti." if irraggiungibili else "tutto in ordine."))
        return 0
    (RADICE / "controllo-orari.txt").write_text("Da aggiornare in orari.js:\n\n" + "\n".join("- " + n for n in note) + "\n", encoding="utf-8")
    print("\n".join(note))
    return 2


if __name__ == "__main__":
    sys.exit(main())
