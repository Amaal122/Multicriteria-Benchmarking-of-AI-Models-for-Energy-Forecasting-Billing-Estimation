"""Étape 3 : crée X et les quatre cibles à t+15 min, sans dépendance externe."""
from pathlib import Path
from datetime import datetime, timedelta
import csv, math

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'PHASE2_ETAPE1_TRAITEMENT'/'donnees_preparees_15min.csv'
FMT='%Y-%m-%dT%H:%M:%S'
TARGETS=[('energie_active_kwh','Énergie active (kWh)'),('energie_reactive_kvarh','Énergie réactive (kvarh)'),('puissance_active_max_kw','Puissance active maximale (kW)'),('puissance_apparente_max_kva','Puissance apparente maximale (kVA)')]
LAGS=[(0,'mesure_actuelle'),(1,'retard_15min'),(4,'retard_1h'),(95,'meme_heure_veille'),(671,'meme_heure_semaine_precedente')]

def num(s):
    try:return float(s.replace(',','.')) if s else None
    except ValueError:return None
def write(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(header);w.writerows(rows)
def calendar_features(t):
    minute=t.hour*60+t.minute; dow=t.weekday(); doy=t.timetuple().tm_yday
    return [math.sin(2*math.pi*minute/1440),math.cos(2*math.pi*minute/1440),math.sin(2*math.pi*dow/7),math.cos(2*math.pi*dow/7),math.sin(2*math.pi*doy/365.25),math.cos(2*math.pi*doy/365.25),int(dow>=5)]
def main():
    data={};duplicates=0
    with SOURCE.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f,delimiter=';'):
            t=datetime.strptime(r['timestamp'],FMT)
            if t in data:duplicates+=1;continue
            data[t]=[num(r[c]) for c,_ in TARGETS]
    times=sorted(data);step=timedelta(minutes=15)
    f_names=[f'{c}_{label}' for c,_ in TARGETS for _,label in LAGS]
    calendar_names=['heure_sin_cible','heure_cos_cible','jour_semaine_sin_cible','jour_semaine_cos_cible','jour_annee_sin_cible','jour_annee_cos_cible','weekend_cible']
    y_names=[f'cible_{c}' for c,_ in TARGETS];header=['horodatage_entree','horodatage_cible',*f_names,*calendar_names,*y_names]
    output=[];dropped_history=dropped_target=0
    for t in times:
        target_time=t+step
        if target_time not in data:continue
        features=[]
        for j in range(len(TARGETS)):
            for lag,_ in LAGS:
                at=t-step*lag
                features.append(data.get(at,[None]*len(TARGETS))[j])
        if any(v is None for v in features):dropped_history+=1;continue
        targets=data[target_time]
        if any(v is None for v in targets):dropped_target+=1;continue
        output.append([t.isoformat(timespec='seconds'),target_time.isoformat(timespec='seconds'),*features,*calendar_features(target_time),*targets])
    write(ROOT/'jeu_supervise_15min.csv',header,output)
    write(ROOT/'apercu_jeu_supervise.csv',header,output[:15])
    dictionary=[]
    desc={0:'Valeur mesurée à l’instant d’entrée t',1:'Valeur mesurée à t−15 minutes',4:'Valeur mesurée à t−1 heure',95:'Valeur du même quart d’heure la veille de la cible',671:'Valeur du même quart d’heure la semaine précédant la cible'}
    for c,label in TARGETS:
        for lag,name in LAGS:dictionary.append([f'{c}_{name}','Entrée X',label,desc[lag],'Valeur antérieure, unité d’origine'])
    caldesc=['Sinus de l’heure de la cible (période de 24 heures)','Cosinus de l’heure de la cible (période de 24 heures)','Sinus du jour de semaine de la cible (période de 7 jours)','Cosinus du jour de semaine de la cible (période de 7 jours)','Sinus du jour de l’année de la cible (période de 365,25 jours)','Cosinus du jour de l’année de la cible (période de 365,25 jours)','1 si la cible tombe samedi ou dimanche, sinon 0']
    dictionary += [[n,'Entrée X','Calendrier',d,'Variable calculée'] for n,d in zip(calendar_names,caldesc)]
    dictionary += [[f'cible_{c}','Cible y',label,'Mesure observée à t+15 minutes', 'Unité d’origine'] for c,label in TARGETS]
    write(ROOT/'dictionnaire_variables.csv',['variable','role','grandeur','definition','source_unite'],dictionary)
    count=lambda n:f'{n:,}'.replace(',',' ')
    report=f'''# Étape 3 — Construction des variables de prédiction

Chaque ligne utilise les mesures connues à l’instant t pour prédire les quatre grandeurs mesurées à t+15 minutes. X contient **{len(f_names)+len(calendar_names)} variables explicatives** ; y contient **4 cibles**.

## Entrées

Pour chaque grandeur physique : mesure actuelle, retard de 15 minutes, retard d’une heure, mesure au même quart d’heure la veille, et mesure au même quart d’heure la semaine précédente. Sept variables calendaires décrivent l’heure, le jour de semaine, le jour de l’année (encodages sinus/cosinus) et le week-end au moment de la cible.

Les retards sont pris sur la grille régulière de 15 minutes ; les grands trous restent des trous. Une ligne dont un historique ou une cible manque est exclue. Aucune imputation n’est faite.

## Résultat

- Exemples supervisés complets : **{count(len(output))}**.
- Exemples écartés pour historique incomplet : **{count(dropped_history)}**.
- Exemples écartés pour au moins une cible manquante : **{count(dropped_target)}**.
- Doublons ignorés : **{duplicates}**.

## Fichiers produits

- `jeu_supervise_15min.csv` : jeu complet prêt pour le découpage chronologique.
- `apercu_jeu_supervise.csv` : les quinze premières lignes.
- `dictionnaire_variables.csv` : rôle, unité et définition des variables.
- `construire_variables.py` : code Python reproductible.

Cette étape ne découpe pas les segments et n’entraîne aucun modèle. Le fuseau des horodatages n’étant pas documenté, les variables de calendrier suivent l’heure consignée dans la source.
'''
    (ROOT/'bilan_etape3.md').write_text(report,encoding='utf-8')
    print(f'Python : {len(output)} exemples ; {len(f_names)+len(calendar_names)} variables X et {len(y_names)} cibles.')
if __name__=='__main__':main()
