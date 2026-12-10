"""Étape 1 : régularise les horodatages à 15 minutes sans imputer les mesures."""
from pathlib import Path
import csv
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'PHASE1_RESULTATS' / 'serie_15min_nettoyee.csv'
OUT = ROOT / 'donnees_preparees_15min.csv'
SUMMARY = ROOT / 'bilan_etape1.md'
TARGETS = ['energie_active_kwh', 'energie_reactive_kvarh', 'puissance_active_max_kw', 'puissance_apparente_max_kva']
FMT = '%Y-%m-%dT%H:%M:%S'

def main():
    rows, duplicates, invalid = {}, 0, 0
    with SOURCE.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        header = reader.fieldnames
        for row in reader:
            try: stamp = datetime.strptime(row['timestamp'], FMT)
            except (ValueError, TypeError): invalid += 1; continue
            if stamp in rows: duplicates += 1; continue
            rows[stamp] = row
    times = sorted(rows)
    if not times: raise ValueError('Aucune ligne valide dans le fichier source.')
    first, last = times[0], times[-1]
    counts = {c: [0, 0] for c in TARGETS}
    missing_slots = 0
    out_header = header + ['ligne_source_presente']
    with OUT.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out_header, delimiter=';', extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        t = first
        while t <= last:
            row = rows.get(t)
            present = row is not None
            if not present:
                missing_slots += 1
                row = {name: '' for name in header}
                row['timestamp'] = t.isoformat(timespec='seconds')
            row['ligne_source_presente'] = '1' if present else '0'
            for c in TARGETS:
                value = (row.get(c) or '').strip()
                if value:
                    counts[c][0] += 1
                else:
                    counts[c][1] += 1
            writer.writerow(row)
            t += timedelta(minutes=15)
    slots = int((last-first).total_seconds()/900)+1
    labels = {'energie_active_kwh':'Énergie active (kWh)', 'energie_reactive_kvarh':'Énergie réactive (kvarh)', 'puissance_active_max_kw':'Puissance active maximale (kW)', 'puissance_apparente_max_kva':'Puissance apparente maximale (kVA)'}
    count = lambda n: f'{n:,}'.replace(',', ' ')
    summary = f'''# Étape 1 — Traitement et préparation des données

## Traitements

- Source : `PHASE1_RESULTATS/serie_15min_nettoyee.csv`.
- Vérification des dates, tri chronologique et élimination des doublons.
- Régularisation à un pas de 15 minutes ; mesures absentes laissées vides.
- Aucune imputation. `ligne_source_presente` vaut 1 pour une ligne source et 0 pour un créneau ajouté.

## Résultat

- Horodatages source valides : **{count(len(rows))}**
- Doublons écartés : **{duplicates}** ; horodatages invalides : **{invalid}**
- Période : **{first:%Y-%m-%d %H:%M}** à **{last:%Y-%m-%d %H:%M}**
- Créneaux réguliers attendus : **{count(slots)}** ; créneaux absents ajoutés : **{count(missing_slots)}**

| Grandeur | Présentes | Manquantes |
|---|---:|---:|
'''
    for c in TARGETS:
        summary += f'| {labels[c]} | {count(counts[c][0])} | {count(counts[c][1])} |\n'
    summary += '\nFichier obtenu : `donnees_preparees_15min.csv`.\n'
    SUMMARY.write_text(summary, encoding='utf-8')
    print(f'Python: {slots} créneaux; {missing_slots} ajoutés; doublons={duplicates}.')

if __name__ == '__main__': main()
