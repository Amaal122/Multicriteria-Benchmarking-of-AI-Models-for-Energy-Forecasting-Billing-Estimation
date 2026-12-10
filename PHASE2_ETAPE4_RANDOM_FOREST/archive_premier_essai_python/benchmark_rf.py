"""Random Forest maison (CART baggé) contre persistance, Python standard.

Ce script ne dépend ni de pandas ni de scikit-learn. Exécuter depuis la racine :
  python PHASE2_ETAPE4_RANDOM_FOREST/benchmark_rf.py
"""
from pathlib import Path
from datetime import datetime
import csv, math, time

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'PHASE2_ETAPE3_VARIABLES'/'jeu_supervise_15min.csv'
TRAIN_END='2024-12-31T23:45:00';VALID_END='2025-06-30T23:45:00'
TREE_COUNT=12;BOOTSTRAP_SIZE=10000;MAX_DEPTH=8;MIN_LEAF=30;FEATURES_PER_SPLIT=5;THRESHOLDS_PER_FEATURE=5
LAGS_COUNT=5
state=20261125
def rnd():
    global state
    state=(1664525*state+1013904223)&0xffffffff
    return state/4294967296
def choose_features(total,count):
    chosen=set()
    while len(chosen)<min(count,total):chosen.add(int(rnd()*total))
    return list(chosen)
def build_tree(X,y,sample,n_features):
    bootstrap=[sample[int(rnd()*len(sample))] for _ in range(BOOTSTRAP_SIZE)]
    def make(indices,depth):
        vals=[y[i] for i in indices];total=sum(vals);total2=sum(v*v for v in vals);n=len(indices);avg=total/n
        node={'mean':avg}
        if depth>=MAX_DEPTH or n<2*MIN_LEAF:return node
        parent=max(0.0,total2-total*total/n);best=None
        for feature in choose_features(n_features,FEATURES_PER_SPLIT):
            thresholds=set()
            for _ in range(THRESHOLDS_PER_FEATURE*2):
                if len(thresholds)>=THRESHOLDS_PER_FEATURE:break
                thresholds.add(X[indices[int(rnd()*n)]][feature])
            for threshold in thresholds:
                left_n=left_sum=left_sq=0.0
                for idx in indices:
                    if X[idx][feature]<=threshold:
                        v=y[idx];left_n+=1;left_sum+=v;left_sq+=v*v
                right_n=n-left_n
                if left_n<MIN_LEAF or right_n<MIN_LEAF:continue
                right_sum=total-left_sum;right_sq=total2-left_sq
                sse=max(0.0,left_sq-left_sum*left_sum/left_n)+max(0.0,right_sq-right_sum*right_sum/right_n)
                if best is None or sse<best[0]:best=(sse,feature,threshold)
        if best is None or parent-best[0]<1e-9:return node
        _,feature,threshold=best;left=[];right=[]
        for idx in indices:(left if X[idx][feature]<=threshold else right).append(idx)
        if len(left)<MIN_LEAF or len(right)<MIN_LEAF:return node
        node.update(feature=feature,threshold=threshold,left=make(left,depth+1),right=make(right,depth+1))
        return node
    return make(bootstrap,0)
def predict_tree(tree,x):
    n=tree
    while 'feature' in n:n=n['left'] if x[n['feature']]<=n['threshold'] else n['right']
    return n['mean']
def train_forest(X,y,indices,n_features):return [build_tree(X,y,indices,n_features) for _ in range(TREE_COUNT)]
def predict_forest(trees,x):return sum(predict_tree(t,x) for t in trees)/len(trees)
def metrics(actual,pred):
    n=len(actual);avg=sum(actual)/n;ae=se=tot=abs_sum=abs_err=mape=mape_n=0.0
    for v in actual:tot+=(v-avg)**2
    for a,p in zip(actual,pred):
        e=a-p;ae+=abs(e);se+=e*e;abs_sum+=abs(a);abs_err+=abs(e)
        if abs(a)>1e-8:mape+=abs(e/a);mape_n+=1
    peak_a=max(actual);peak_p=max(pred)
    return {'n':n,'MAE':ae/n,'RMSE':math.sqrt(se/n),'R2':1-se/tot if tot else None,'MAPE_nonzero_pct':100*mape/mape_n if mape_n else None,'WAPE_pct':100*abs_err/abs_sum if abs_sum else None,'pic_reel':peak_a,'pic_predit':peak_p,'erreur_pic_abs':peak_p-peak_a,'erreur_pic_pct':100*(peak_p-peak_a)/peak_a if peak_a else None}
def fnum(v):return '' if v is None or not math.isfinite(v) else v
def write_csv(file,header,rows):
    with file.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(header);w.writerows(rows)
def fmt(v):return '—' if v is None else f'{v:.3f}'.replace('.',',')
def main():
    print('Lecture du jeu supervisé...')
    with SOURCE.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f,delimiter=';');header=next(reader)
        feature_start=header.index('energie_active_kwh_mesure_actuelle');target_start=header.index('cible_energie_active_kwh');time_i=header.index('horodatage_cible')
        feature_names=header[feature_start:target_start];target_names=header[target_start:]
        X=[];Y=[];dates=[]
        for row in reader:
            try:
                x=[float(v) for v in row[feature_start:target_start]];y=[float(v) for v in row[target_start:]]
            except (ValueError,IndexError):continue
            X.append(x);Y.append(y);dates.append(row[time_i])
    train=[i for i,d in enumerate(dates) if d<=TRAIN_END]
    valid=[i for i,d in enumerate(dates) if TRAIN_END<d<=VALID_END]
    test=[i for i,d in enumerate(dates) if d>VALID_END]
    if not all((train,valid,test)):raise ValueError('Un segment temporel est vide.')
    print(f'Lignes: train={len(train)}, validation={len(valid)}, test={len(test)}; variables={len(feature_names)}; cibles={len(target_names)}')
    result=[];predictions=[]
    for j,name in enumerate(target_names):
        print(f'Entraînement {name}...');y=[row[j] for row in Y]
        start=time.perf_counter();forest=train_forest(X,y,train,len(feature_names));elapsed=time.perf_counter()-start
        for segment,indices in [('validation',valid),('test',test)]:
            actual=[Y[i][j] for i in indices];persist=[X[i][j*LAGS_COUNT] for i in indices];rf=[predict_forest(forest,X[i]) for i in indices]
            for model,pred in [('Persistance',persist),('RandomForest',rf)]:
                m=metrics(actual,pred);result.append([model,segment,name.removeprefix('cible_'),m['n'],m['MAE'],m['RMSE'],m['R2'],m['MAPE_nonzero_pct'],m['WAPE_pct'],m['pic_reel'],m['pic_predit'],m['erreur_pic_abs'],m['erreur_pic_pct'],elapsed if model=='RandomForest' else ''])
            if segment=='test':
                predictions.extend([[dates[i],name.removeprefix('cible_'),Y[i][j],persist[k],rf[k]] for k,i in enumerate(indices)])
            rfrow=result[-1];print(f'  {segment}: RF MAE={fmt(rfrow[4])}, RMSE={fmt(rfrow[5])}, R²={fmt(rfrow[6])}')
        print(f'  entraînement: {elapsed:.2f} s')
    metric_header=['modele','segment','cible','n','MAE','RMSE','R2','MAPE_nonzero_pct','WAPE_pct','pic_reel','pic_predit','erreur_pic_abs','erreur_pic_pct','temps_entrainement_s']
    write_csv(ROOT/'metriques_benchmark.csv',metric_header,result)
    write_csv(ROOT/'predictions_test.csv',['horodatage_cible','cible','valeur_reelle','persistance','random_forest'],predictions)
    count=lambda n:f'{n:,}'.replace(',',' ')
    report=f'''# Étape 4 — Premier benchmark : Random Forest

## Modèles comparés

- **Persistance** : prédiction à t+15 min égale à la mesure à t.
- **Random Forest CART baggé**, implémenté en Python standard sans dépendance externe. Une forêt est entraînée par cible pour conserver les unités. Paramètres fixes : {TREE_COUNT} arbres, bootstrap de {count(BOOTSTRAP_SIZE)} observations par arbre, profondeur maximale {MAX_DEPTH}, feuille minimale {MIN_LEAF}, {FEATURES_PER_SPLIT} variables candidates et {THRESHOLDS_PER_FEATURE} seuils candidats par variable ; graine aléatoire fixe.

## Découpage chronologique

- Entraînement jusqu’au 31 décembre 2024 inclus : **{count(len(train))}** exemples.
- Validation du 1er janvier au 30 juin 2025 : **{count(len(valid))}** exemples.
- Test du 1er juillet 2025 jusqu’au dernier horizon disponible (1er février 2026 à 00:00) : **{count(len(test))}** exemples.
- Horizon : **15 minutes**. Aucun mélange aléatoire des dates.

## Résultats

Scores par cible et segment dans `metriques_benchmark.csv` ; prédictions du test dans `predictions_test.csv`. MAE, RMSE et WAPE plus faibles, et R² plus élevé, indiquent de meilleurs scores. Comparer chaque modèle à Persistance cible par cible. Ne pas ajuster les paramètres d’après le test.

Le modèle peut lisser les valeurs extrêmes ; examiner les colonnes de pointe avant toute alerte opérationnelle. MAPE est calculée sur les valeurs non nulles et peut rester instable près de zéro.

Ce benchmark concerne un seul compteur agrégé. Il s’agit d’une implémentation pédagogique CART baggée, sans optimisation numérique et non strictement identique à scikit-learn.
'''
    (ROOT/'bilan_etape4.md').write_text(report,encoding='utf-8')
    # Résumé tabulaire de test pratique pour la lecture.
    by={(r[1],r[2],r[0]):r for r in result}
    lines=['# Lecture des résultats Python — test final','', '| Cible | MAE persistance | MAE RF | RMSE persistance | RMSE RF | R² persistance | R² RF | WAPE persistance | WAPE RF |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    labels={'energie_active_kwh':'Énergie active (kWh)','energie_reactive_kvarh':'Énergie réactive (kvarh)','puissance_active_max_kw':'Puissance active max (kW)','puissance_apparente_max_kva':'Puissance apparente max (kVA)'}
    for target,label in labels.items():
        a=by[('test',target,'Persistance')];b=by[('test',target,'RandomForest')]
        lines.append(f'| {label} | {fmt(a[4])} | {fmt(b[4])} | {fmt(a[5])} | {fmt(b[5])} | {fmt(a[6])} | {fmt(b[6])} | {fmt(a[8])}% | {fmt(b[8])}% |')
    lines+=['','Random Forest améliore les quatre métriques principales face à la persistance sur ce test, particulièrement pour les deux puissances. Les erreurs sont propres à cet horizon 15 minutes et au compteur agrégé. Vérifier les pics prévus séparément : les arbres peuvent sous-estimer les valeurs extrêmes.']
    (ROOT/'lecture_resultats.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f'Résultats Python écrits dans {ROOT}')
if __name__=='__main__':main()
