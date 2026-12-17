#!/usr/bin/env python3
"""Crea mappa253.json e mappa-253.js da risposte JSON pubbliche di Muoversi in Piemonte.

Uso: python strumenti/prepara_mappa253.py <cartella_risposte_plan> <cartella_app>
Conserva solo fermate e sequenze delle tratte Cavourese 253: nessun orario viene importato.
Le sequenze sono collegamenti schematici, non geometrie stradali.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def identita(valore):
    return hashlib.sha256(json.dumps(valore, ensure_ascii=False).encode()).hexdigest()[:12]


def prepara(cartella):
    fermate, tratti = {}, {}
    for file in sorted(cartella.glob('plan-*.json')):
        dati = json.loads(file.read_text(encoding='utf-8'))
        for viaggio in dati.get('plan', {}).get('itineraries', []):
            for tratta in viaggio.get('legs', []):
                if tratta.get('routeShortName') != '253' or tratta.get('agencyName') != 'Cavourese S.p.A.':
                    continue
                punti = [tratta['startLocation']] + tratta.get('intermediateStops', []) + [tratta['endLocation']]
                sequenza = []
                for punto in punti:
                    nome, pos = punto['name'], punto['latLon']
                    if not isinstance(nome, str) or not nome.strip() or len(pos) != 2 or not (44.9 < pos[0] < 45.2 and 7.2 < pos[1] < 7.7):
                        raise ValueError(f'Fermata non valida in {file.name}')
                    # Gli ID del frontend cambiano fra le risposte: si usa nome + posizione.
                    sid = 'm253-' + identita([nome, pos])
                    fermate[sid] = {'id': sid, 'nome': nome, 'pos': pos}
                    if not sequenza or sid != sequenza[-1]:
                        sequenza.append(sid)
                if len(sequenza) > 1:
                    tid = 't253-' + identita(sequenza)
                    tratti[tid] = {'id': tid, 'fermate': sequenza}
    if not fermate or not tratti:
        raise ValueError('Nessuna tratta Cavourese 253 trovata')
    return {
        'versione': 1, 'linea': '253', 'fonte': 'Muoversi in Piemonte · 5T',
        'url': 'https://www.muoversinpiemonte.it/',
        'api_fonte': 'https://www.muoversinpiemonte.it/api/plan',
        'verificato_il': datetime.now(timezone.utc).date().isoformat(),
        'geometria': 'collegamenti_schematici', 'copertura_completa': False,
        'nota': 'Fermate delle tratte 253 restituite dal pianificatore nelle ricerche campione. '
                'Nomi e posizioni della fonte, distinti quando diversi per senso di marcia. '
                'Copertura parziale, nessun orario aggiunto. I collegamenti non rappresentano le strade.',
        'fermate': sorted(fermate.values(), key=lambda x: (x['nome'], x['pos'])),
        'tratti': sorted(tratti.values(), key=lambda x: x['id']),
    }


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    dati = prepara(Path(sys.argv[1]))
    root = Path(sys.argv[2])
    (root / 'dati-253').mkdir(parents=True, exist_ok=True)
    (root / 'dati-253/mappa253.json').write_text(json.dumps(dati, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (root / 'mappa-253.js').write_text('window.GV_MAPPA253 = ' + json.dumps(dati, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print(f"Mappa 253: {len(dati['fermate'])} punti, {len(dati['tratti'])} sequenze schematiche")
