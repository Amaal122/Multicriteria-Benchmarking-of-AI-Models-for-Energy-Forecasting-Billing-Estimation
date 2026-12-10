"""Construit le rapport lisible depuis les métriques du benchmark multi-modèles."""
from pathlib import Path
import csv

ROOT=Path(__file__).resolve().parent
def read_metrics():
    with (ROOT/'metriques_tous_modeles.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f,delimiter=';'))
    for r in rows:
        for c in ('MAE','RMSE','R2','MAPE_nonzero_pct','WAPE_pct','pic_reel','pic_predit','erreur_pic_abs','erreur_pic_pct','temps_entrainement_s'):
            if r.get(c):r[c]=float(r[c])
        r['n']=int(r['n'])
    return rows
def main():
    rows=read_metrics();targets=[]
    for r in rows:
        if r['segment']=='validation' and r['cible'] not in targets:targets.append(r['cible'])
    models=[]
    for r in rows:
        if r['segment']=='validation' and r['modele'] not in models:models.append(r['modele'])
    names={'energie_active_kwh':'Énergie active (kWh)','energie_reactive_kvarh':'Énergie réactive (kvarh)','puissance_active_max_kw':'Puissance active maximale (kW)','puissance_apparente_max_kva':'Puissance apparente maximale (kVA)'}
    lookup={(r['segment'],r['cible'],r['modele']):r for r in rows}
    winners={t:min((lookup['validation',t,m] for m in models),key=lambda r:r['MAE'])['modele'] for t in targets}
    def f(v,n=3):return '—' if v is None else f'{v:.{n}f}'.replace('.',',')
    validation=[]
    for t in targets:
        validation.append(f'### {names.get(t,t)}\n')
        validation.append('| Modèle | MAE | RMSE | R² | WAPE |\n|---|---:|---:|---:|---:|')
        for m in sorted(models,key=lambda model:lookup['validation',t,model]['MAE']):
            r=lookup['validation',t,m];mark=' **← retenu**' if winners[t]==m else ''
            validation.append(f"| {m}{mark} | {f(r['MAE'])} | {f(r['RMSE'])} | {f(r['R2'])} | {f(r['WAPE_pct'])}% |")
        validation.append('')
    testlines=['| Cible | Modèle retenu sur validation | MAE test | RMSE test | R² test | WAPE test |','|---|---|---:|---:|---:|---:|']
    for t in targets:
        r=lookup['test',t,winners[t]]
        testlines.append(f"| {names.get(t,t)} | {winners[t]} | {f(r['MAE'])} | {f(r['RMSE'])} | {f(r['R2'])} | {f(r['WAPE_pct'])}% |")
    content='''# Comparaison des modèles — résultats Python

Les modèles sont sélectionnés d’après la **MAE de validation**, séparément pour chaque grandeur. Le jeu de test reste indépendant et n’est utilisé qu’après cette sélection pour présenter une estimation finale.

## Modèles comparés

Persistance, persistance saisonnière (même heure la veille), Random Forest, Extra Trees, HistGradientBoosting, XGBoost, LightGBM et SVR RBF. Les modèles entraînés utilisent un sous-échantillon chronologique de 40 000 exemples ; SVR utilise 2 000 exemples en raison de son coût mémoire quadratique. Les deux références utilisent toutes les lignes.

## Classement sur validation

'''+ '\n'.join(validation)+'''\n## Évaluation test des modèles retenus\n\n'''+ '\n'.join(testlines)+'''\n\n## Interprétation\n\nLe meilleur algorithme dépend de la grandeur : aucun modèle ne gagne sur toutes les cibles. La persistance saisonnière à 24 h est moins précise ici que la persistance immédiate et les modèles appris. Le SVR est compétitif pour certaines cibles, mais n’est pas le meilleur selon la MAE de validation. Les modèles d’arbres donnent globalement les plus faibles erreurs pour les puissances.\n\nLa MAE est le critère de sélection annoncé ; RMSE, WAPE et R² complètent la lecture. MAPE est dans le fichier détaillé, mais peut devenir instable lorsque les valeurs réelles sont proches de zéro. Les cibles ont des unités différentes : leurs erreurs brutes ne se comparent pas entre elles.\n\n**Limites :** le résultat concerne un seul compteur agrégé, un horizon de 15 minutes et un benchmark de modèles supervisés. Il ne prouve pas une précision sur plusieurs consommateurs ou sur des horizons plus longs. Vérifier la sous-estimation des pointes avant d’utiliser ces prévisions pour des alertes.\n'''
    (ROOT/'lecture_resultats.md').write_text(content,encoding='utf-8')
    # Sorties tabulaires validation pour pouvoir auditer le choix.
    with (ROOT/'comparaison_validation.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(['cible','modele','MAE','RMSE','R2','WAPE_pct','rang_MAE','retenu'])
        for t in targets:
            ordered=sorted(models,key=lambda m:lookup['validation',t,m]['MAE'])
            for rank,m in enumerate(ordered,1):
                r=lookup['validation',t,m];w.writerow([t,m,r['MAE'],r['RMSE'],r['R2'],r['WAPE_pct'],rank,'oui' if rank==1 else 'non'])
    print('Rapport multi-modèles produit ; choix établi sur validation uniquement.')
if __name__=='__main__':main()
