"""Benchmark multi-modèles du projet 2 avec scikit-learn.

Les paquets numpy/scikit-learn et leurs dépendances sont dans ./vendor.
Exécution depuis la racine du projet :
  python PHASE2_ETAPE4_RANDOM_FOREST/benchmark_modeles.py
"""
from pathlib import Path
import sys, csv, time, json

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'vendor'))
import numpy as np
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.linear_model import Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

SOURCE=ROOT.parent/'PHASE2_ETAPE3_VARIABLES'/'jeu_supervise_15min.csv'
TRAIN_END='2024-12-31T23:45:00'
VALID_END='2025-06-30T23:45:00'
MAX_TRAIN_ROWS=40000
SVR_MAX_TRAIN=2000
MLP_MAX_TRAIN_ROWS=10000
RANDOM_STATE=42

OPTIONAL_IMPORT_ERRORS={}
try:
    from xgboost import XGBRegressor
except ImportError as exc:
    XGBRegressor=None
    OPTIONAL_IMPORT_ERRORS['XGBoost']=str(exc)
try:
    from lightgbm import LGBMRegressor
except ImportError as exc:
    LGBMRegressor=None
    OPTIONAL_IMPORT_ERRORS['LightGBM']=str(exc)

def write_csv(path, header, rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(header);w.writerows(rows)
def metric_pack(y,p):
    y=np.asarray(y,dtype=float);p=np.asarray(p,dtype=float)
    nonzero=np.abs(y)>1e-8
    return {
        'n':len(y), 'MAE':mean_absolute_error(y,p),
        'RMSE':float(np.sqrt(mean_squared_error(y,p))), 'R2':r2_score(y,p),
        'MAPE_nonzero_pct':float(np.mean(np.abs((y[nonzero]-p[nonzero])/y[nonzero]))*100) if np.any(nonzero) else None,
        'WAPE_pct':float(np.sum(np.abs(y-p))/np.sum(np.abs(y))*100) if np.sum(np.abs(y)) else None,
        'pic_reel':float(np.max(y)), 'pic_predit':float(np.max(p)),
        'erreur_pic_abs':float(np.max(p)-np.max(y)),
        'erreur_pic_pct':float((np.max(p)-np.max(y))/np.max(y)*100) if np.max(y) else None,
    }
def fitted_model_complexity(name, model):
    """Compte un proxy de scalaires appris et estime le stockage des structures."""
    try:
        if name in ('RandomForest','ExtraTrees'):
            nodes=sum(t.tree_.node_count for t in model.estimators_)
            leaves=sum(t.tree_.n_leaves for t in model.estimators_)
            size=sum(t.tree_.children_left.nbytes+t.tree_.children_right.nbytes+t.tree_.feature.nbytes+t.tree_.threshold.nbytes+t.tree_.value.nbytes for t in model.estimators_)
            return {'parametres_appris_proxy':nodes,'noeuds':nodes,'feuilles':leaves,'taille_modele_proxy_octets':size}
        if name=='HistGradientBoosting':
            predictors=[predictor for iteration in model._predictors for predictor in iteration]
            nodes=sum(len(predictor.nodes) for predictor in predictors)
            leaves=sum(int(predictor.nodes['is_leaf'].sum()) for predictor in predictors)
            size=sum(predictor.nodes.nbytes for predictor in predictors)
            return {'parametres_appris_proxy':nodes,'noeuds':nodes,'feuilles':leaves,'taille_modele_proxy_octets':size}
        if name=='XGBoost':
            import json as _json
            dumps=model.get_booster().get_dump(dump_format='json')
            nodes=leaves=0
            def visit(node):
                nonlocal nodes,leaves
                nodes+=1
                if 'leaf' in node:leaves+=1
                else:
                    for child in node.get('children',[]):visit(child)
            for tree in dumps:visit(_json.loads(tree))
            size=len(model.get_booster().save_raw(raw_format='json'))
            return {'parametres_appris_proxy':nodes,'noeuds':nodes,'feuilles':leaves,'taille_modele_proxy_octets':size}
        if name=='LightGBM':
            forest=model.booster_.dump_model()['tree_info'];nodes=leaves=0
            def visit_lgb(node):
                nonlocal nodes,leaves
                nodes+=1
                if 'leaf_value' in node:leaves+=1
                else:visit_lgb(node['left_child']);visit_lgb(node['right_child'])
            for tree in forest:visit_lgb(tree['tree_structure'])
            size=len(model.booster_.model_to_string().encode('utf-8'))
            return {'parametres_appris_proxy':nodes,'noeuds':nodes,'feuilles':leaves,'taille_modele_proxy_octets':size}
        if name=='SVR_RBF_2000':
            svr=model.named_steps['svr']
            arrays=(svr.support_vectors_,svr.dual_coef_,svr.intercept_,model.named_steps['standardscaler'].mean_,model.named_steps['standardscaler'].scale_)
            count=sum(a.size for a in arrays);size=sum(a.nbytes for a in arrays)
            return {'parametres_appris_proxy':count,'noeuds':None,'feuilles':None,'taille_modele_proxy_octets':size}
        if name=='Ridge':
            ridge=model.named_steps['ridge']
            arrays=(np.asarray(ridge.coef_),np.asarray(ridge.intercept_))
            return {'parametres_appris_proxy':sum(a.size for a in arrays),'noeuds':None,'feuilles':None,'taille_modele_proxy_octets':sum(a.nbytes for a in arrays)}
        if name=='MLP':
            mlp=model.named_steps['mlpregressor']
            arrays=mlp.coefs_+mlp.intercepts_
            return {'parametres_appris_proxy':sum(a.size for a in arrays),'noeuds':None,'feuilles':None,'taille_modele_proxy_octets':sum(a.nbytes for a in arrays)}
    except Exception as exc:
        print(f'Avertissement : complexité non disponible pour {name}: {exc}',flush=True)
    return {'parametres_appris_proxy':None,'noeuds':None,'feuilles':None,'taille_modele_proxy_octets':None}
def make_models():
    models={
        'RandomForest': RandomForestRegressor(n_estimators=50,min_samples_leaf=2,max_features=0.8,max_samples=MAX_TRAIN_ROWS,n_jobs=4,random_state=RANDOM_STATE),
        'ExtraTrees': ExtraTreesRegressor(n_estimators=50,min_samples_leaf=2,max_features=0.8,n_jobs=4,random_state=RANDOM_STATE),
        'HistGradientBoosting': HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=31,l2_regularization=1.0,random_state=RANDOM_STATE),
        'SVR_RBF_2000': make_pipeline(StandardScaler(),SVR(C=10.0,epsilon=0.05,kernel='rbf')),
        'Ridge': make_pipeline(StandardScaler(),Ridge(alpha=1.0)),
        'MLP': make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(64,32),activation='relu',solver='adam',alpha=0.001,batch_size=256,learning_rate_init=0.001,max_iter=120,early_stopping=True,n_iter_no_change=5,random_state=RANDOM_STATE)),
    }
    if XGBRegressor is not None:
        models['XGBoost']=XGBRegressor(n_estimators=120,max_depth=6,learning_rate=0.05,subsample=0.8,colsample_bytree=0.8,objective='reg:squarederror',tree_method='hist',n_jobs=4,random_state=RANDOM_STATE)
    if LGBMRegressor is not None:
        models['LightGBM']=LGBMRegressor(n_estimators=120,num_leaves=31,learning_rate=0.05,max_bin=127,n_jobs=4,verbosity=-1,random_state=RANDOM_STATE)
    return models

def run_additional_families():
    """Train Ridge and MLP separately without rewriting the existing benchmark outputs."""
    print('Chargement compact des données pour Ridge et MLP...',flush=True)
    with SOURCE.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f,delimiter=';');header=next(reader)
        time_i=header.index('horodatage_cible')
        start=header.index('energie_active_kwh_mesure_actuelle')
        end=header.index('cible_energie_active_kwh')
        target_i=end
        target_names=header[target_i:]
        dates_list=[];features_list=[];targets_list=[]
        for row in reader:
            dates_list.append(row[time_i])
            features_list.append([float(value) for value in row[start:end]])
            targets_list.append([float(value) for value in row[target_i:]])
    dates=np.asarray(dates_list)
    X=np.asarray(features_list,dtype=np.float32)
    Y=np.asarray(targets_list,dtype=np.float32)
    train=np.flatnonzero(dates<=TRAIN_END)
    valid=np.flatnonzero((dates>TRAIN_END)&(dates<=VALID_END))
    test=np.flatnonzero(dates>VALID_END)
    if not len(train) or not len(valid) or not len(test):
        raise ValueError('Un segment temporel est vide.')

    metrics_rows=[];prediction_rows=[];run_metadata=[]
    for model_name,train_limit in (('Ridge',MAX_TRAIN_ROWS),('MLP',MLP_MAX_TRAIN_ROWS)):
        for target_index,target in enumerate(target_names):
            fit_indices=train[np.linspace(0,len(train)-1,min(train_limit,len(train)),dtype=int)]
            model=make_models()[model_name]
            started=time.perf_counter()
            model.fit(X[fit_indices],Y[fit_indices,target_index])
            fit_seconds=time.perf_counter()-started
            complexity=fitted_model_complexity(model_name,model)
            run_metadata.append({
                'modele':model_name,'cible':target,'n_train':len(fit_indices),
                'temps_entrainement_s':fit_seconds,
                'iterations':model.named_steps['mlpregressor'].n_iter_ if model_name=='MLP' else None,
                **{key:(None if value is None else int(value)) for key,value in complexity.items()},
            })
            for segment,indices in (('validation',valid),('test',test)):
                predictions=model.predict(X[indices])
                pack=metric_pack(Y[indices,target_index],predictions)
                metrics_rows.append([
                    model_name,segment,target.removeprefix('cible_'),*pack.values(),fit_seconds,
                ])
                prediction_rows.extend([
                    [dates[index],segment,target.removeprefix('cible_'),model_name,
                     float(Y[index,target_index]),float(predictions[position])]
                    for position,index in enumerate(indices)
                ])
            print(f'{model_name} / {target}: train {fit_seconds:.1f}s',flush=True)

    metric_header=['modele','segment','cible','n','MAE','RMSE','R2','MAPE_nonzero_pct','WAPE_pct','pic_reel','pic_predit','erreur_pic_abs','erreur_pic_pct','temps_entrainement_s']
    write_csv(ROOT/'metriques_familles_complementaires.csv',metric_header,metrics_rows)
    write_csv(ROOT/'predictions_familles_complementaires.csv',['horodatage_cible','segment','cible','modele','valeur_reelle','valeur_predite'],prediction_rows)
    config={
        'python':sys.version.split()[0],'numpy':np.__version__,
        'scikit_learn':__import__('sklearn').__version__,
        'train_end':TRAIN_END,'validation_end':VALID_END,
        'test_start_exclusive':VALID_END,'features':X.shape[1],
        'targets':target_names,
        'models':{
            'Ridge':'StandardScaler + régression linéaire régularisée L2 (alpha=1)',
            'MLP':'StandardScaler + MLP feed-forward (64, 32), arrêt anticipé, 120 itérations max',
        },
        'train_sample_limits':{'Ridge':MAX_TRAIN_ROWS,'MLP':MLP_MAX_TRAIN_ROWS},
        'fit_times':run_metadata,
    }
    (ROOT/'configuration_familles_complementaires.json').write_text(
        json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8'
    )
    report=[
        '# Familles statistique et neuronale — benchmark complémentaire','',
        'Les modèles sont entraînés séparément des résultats existants pour préserver les CSV du benchmark principal. Les deux utilisent les caractéristiques retardées existantes et prédisent chaque cible à 15 minutes.','',
        f'- Entraînement jusqu’au {TRAIN_END} : {len(train):,} observations.'.replace(',',' '),
        f'- Validation jusqu’au {VALID_END} : {len(valid):,} observations.'.replace(',',' '),
        f'- Test après le {VALID_END} : {len(test):,} observations.'.replace(',',' '),
        '- Ridge : famille statistique / régression linéaire régularisée.',
        '- MLP : réseau neuronal feed-forward, non récurrent; échantillon limité à 10 000 observations et arrêt anticipé.',
        '- Le MLP est un représentant neuronal mesurable; aucune conclusion n’est tirée sur les architectures GRU/LSTM, CNN/TCN ou Transformer.','',
        'Fichiers : `metriques_familles_complementaires.csv`, `predictions_familles_complementaires.csv` et `configuration_familles_complementaires.json`.',
    ]
    (ROOT/'bilan_familles_complementaires.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    print(f'Résultats complémentaires produits dans {ROOT}.')

def main():
    print('Chargement des données et de scikit-learn...',flush=True)
    for model_name,error in OPTIONAL_IMPORT_ERRORS.items():
        print(f'Modèle facultatif ignoré : {model_name} non disponible ({error})',flush=True)
    with SOURCE.open(encoding='utf-8-sig',newline='') as f:
        rd=csv.reader(f,delimiter=';');header=next(rd)
        time_i=header.index('horodatage_cible');start=header.index('energie_active_kwh_mesure_actuelle')
        end=header.index('cible_energie_active_kwh'); target_i=end
        feature_names=header[start:end];target_names=header[target_i:]
        rows=list(rd)
    dates=np.asarray([r[time_i] for r in rows])
    X=np.asarray([[float(v) for v in r[start:end]] for r in rows],dtype=np.float32)
    Y=np.asarray([[float(v) for v in r[target_i:]] for r in rows],dtype=np.float32)
    train=np.flatnonzero(dates<=TRAIN_END);valid=np.flatnonzero((dates>TRAIN_END)&(dates<=VALID_END));test=np.flatnonzero(dates>VALID_END)
    if not len(train) or not len(valid) or not len(test):raise ValueError('Un segment temporel est vide.')
    print(f'Jeu: {len(train)} entraînement, {len(valid)} validation, {len(test)} test; {X.shape[1]} entrées, {Y.shape[1]} cibles.',flush=True)
    model_defs=make_models();metrics_rows=[];prediction_rows=[];run_metadata=[]
    # Baselines : dernière mesure disponible et même quart d’heure la veille.
    persistence_cols=[];seasonal_cols=[]
    for j,target in enumerate(target_names):
        source_name=target.removeprefix('cible_')
        persistence_cols.append(feature_names.index(source_name+'_mesure_actuelle'))
        seasonal_cols.append(feature_names.index(source_name+'_meme_heure_veille'))
    for segment,indices in [('validation',valid),('test',test)]:
        for j,target in enumerate(target_names):
            for model_name,col in [('Persistance',persistence_cols[j]),('Persistance_24h',seasonal_cols[j])]:
                p=X[indices,col];m=metric_pack(Y[indices,j],p)
                metrics_rows.append([model_name,segment,target.removeprefix('cible_'),*m.values(),''])
                prediction_rows.extend([[dates[i],segment,target.removeprefix('cible_'),model_name,float(Y[i,j]),float(X[i,col])] for i in indices])
    for model_name in model_defs:
        for j,target in enumerate(target_names):
            model=make_models()[model_name]
            fit_indices=train[np.linspace(0,len(train)-1,min(MAX_TRAIN_ROWS,len(train)),dtype=int)]
            if model_name=='SVR_RBF_2000' and len(train)>SVR_MAX_TRAIN:
                # Sous-échantillonnage régulier pour contenir le coût mémoire du noyau RBF.
                fit_indices=train[np.linspace(0,len(train)-1,SVR_MAX_TRAIN,dtype=int)]
            if model_name=='MLP' and len(train)>MLP_MAX_TRAIN_ROWS:
                fit_indices=train[np.linspace(0,len(train)-1,MLP_MAX_TRAIN_ROWS,dtype=int)]
            started=time.perf_counter();model.fit(X[fit_indices],Y[fit_indices,j]);fit_s=time.perf_counter()-started
            complexity=fitted_model_complexity(model_name,model)
            complexity={key:(None if value is None else int(value)) for key,value in complexity.items()}
            run_metadata.append({'modele':model_name,'cible':target,'n_train':len(fit_indices),'temps_entrainement_s':fit_s,'iterations':model.named_steps['mlpregressor'].n_iter_ if model_name=='MLP' else None,**complexity})
            for segment,indices in [('validation',valid),('test',test)]:
                started=time.perf_counter();p=model.predict(X[indices]);inference_s=time.perf_counter()-started
                m=metric_pack(Y[indices,j],p)
                metrics_rows.append([model_name,segment,target.removeprefix('cible_'),*m.values(),fit_s])
                prediction_rows.extend([[dates[i],segment,target.removeprefix('cible_'),model_name,float(Y[i,j]),float(p[k])] for k,i in enumerate(indices)])
            print(f'{model_name} / {target}: train {fit_s:.1f}s',flush=True)
    metric_header=['modele','segment','cible','n','MAE','RMSE','R2','MAPE_nonzero_pct','WAPE_pct','pic_reel','pic_predit','erreur_pic_abs','erreur_pic_pct','temps_entrainement_s']
    write_csv(ROOT/'metriques_tous_modeles.csv',metric_header,metrics_rows)
    write_csv(ROOT/'predictions_tous_modeles.csv',['horodatage_cible','segment','cible','modele','valeur_reelle','valeur_predite'],prediction_rows)
    model_params={
        'RandomForest':'50 arbres, 40000 lignes, min_samples_leaf=2, max_features=0.8',
        'ExtraTrees':'50 arbres, 40000 lignes, min_samples_leaf=2, max_features=0.8',
        'HistGradientBoosting':'100 itérations, 40000 lignes, max_leaf_nodes=31, l2=1',
        'SVR_RBF_2000':'RBF, C=10, epsilon=0.05, StandardScaler, échantillon chronologique de 2000 lignes',
        'Ridge':'régression linéaire régularisée L2, StandardScaler, alpha=1',
        'MLP':'réseau neuronal feed-forward 64-32, StandardScaler, maximum 10000 lignes, arrêt anticipé, 120 itérations max',
    }
    if XGBRegressor is not None:model_params['XGBoost']='120 arbres, max_depth=6, learning_rate=0.05, sous-échantillonnage lignes/colonnes 0.8'
    if LGBMRegressor is not None:model_params['LightGBM']='120 arbres, 31 feuilles, learning_rate=0.05, max_bin=127'
    versions={'python':sys.version.split()[0],'numpy':np.__version__,'scikit_learn':__import__('sklearn').__version__}
    if XGBRegressor is not None:versions['xgboost']=__import__('xgboost').__version__
    if LGBMRegressor is not None:versions['lightgbm']=__import__('lightgbm').__version__
    config={**versions,'optional_model_import_errors':OPTIONAL_IMPORT_ERRORS,'train_end':TRAIN_END,'validation_end':VALID_END,'test_start_exclusive':VALID_END,'features':X.shape[1],'targets':target_names,'models':model_params,'train_sample_limit':MAX_TRAIN_ROWS,'svr_train_limit':SVR_MAX_TRAIN,'mlp_train_limit':MLP_MAX_TRAIN_ROWS,'fit_times':run_metadata}
    (ROOT/'configuration_benchmark.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
    # Tableau de comparaison test dans l’ordre souhaité.
    lookup={(r[0],r[1],r[2]):r for r in metrics_rows}
    models=['Persistance','Persistance_24h',*model_defs.keys()]
    targets=[(n.removeprefix('cible_'),n.removeprefix('cible_')) for n in target_names]
    compare=[]
    for target,label in targets:
        for model in models:
            r=lookup[(model,'test',target)]
            compare.append([target,model,r[4],r[5],r[6],r[7],r[8],r[9],r[10],r[11],r[12]])
    write_csv(ROOT/'comparaison_test.csv',['cible','modele','MAE','RMSE','R2','MAPE_nonzero_pct','WAPE_pct','pic_reel','pic_predit','erreur_pic_abs','erreur_pic_pct'],compare)
    # Report: retenir le modèle sur validation, score final test exposé à part.
    report=['# Benchmark multi-modèles — Projet 2','',
      'Comparaison Python avec scikit-learn : deux références temporelles, une régression Ridge (famille statistique), des modèles à arbres, SVR RBF et un réseau neuronal feed-forward MLP. XGBoost et LightGBM sont ajoutés lorsqu’ils sont installés. Chaque modèle appris est ajusté séparément pour les quatre cibles.','',
      '## Découpage chronologique','',
      f'- Entraînement jusqu’au 31 décembre 2024 : **{len(train):,}** lignes.'.replace(',',' '),
      f'- Validation du 1er janvier au 30 juin 2025 : **{len(valid):,}** lignes.'.replace(',',' '),
      f'- Test après le 30 juin 2025 : **{len(test):,}** lignes.'.replace(',',' '),
      '- Horizon : 15 minutes. Le test est gardé à part pour l’évaluation finale.','',
      '## Modèles','',
      '- Persistance : dernière mesure observée à t.','- Persistance saisonnière : valeur du même quart d’heure la veille.','- Random Forest et Extra Trees : ensembles de 50 arbres, entraînés sur le même échantillon chronologique de 40 000 lignes.','- HistGradientBoosting : 100 itérations sur le même échantillon.','- SVR RBF : machine à vecteurs de support avec standardisation, entraînée sur un échantillon chronologique de 2 000 lignes.','- Ridge : régression linéaire régularisée sur caractéristiques retardées, avec standardisation.','- MLP : réseau neuronal feed-forward de tailles 64 et 32, arrêt anticipé, échantillon de 10 000 lignes maximum.','- XGBoost/LightGBM : exécutés seulement si disponibles ; une dépendance manquante est indiquée dans la configuration.','',
      '## Fichiers de résultat','',
      '- `metriques_tous_modeles.csv` : métriques par cible et segment.','- `comparaison_test.csv` : scores du test au format condensé.','- `predictions_tous_modeles.csv` : valeurs réelles et prédites pour les deux références et tous les modèles.','- `configuration_benchmark.json` : versions, paramètres et temps d’entraînement.','',
      'Utiliser d’abord MAE, RMSE, WAPE et R² sur validation pour choisir un candidat ; consulter le test seulement pour le rapport final. Les cibles ont des unités différentes, donc comparer les modèles à l’intérieur de chaque cible. Vérifier les erreurs de pointe séparément. MAPE peut être instable près de zéro.','',
      'Limite : les données décrivent un seul compteur agrégé (`EM_VIRTUAL`), pas chaque client individuellement. Le benchmark porte sur un horizon de 15 minutes.']
    (ROOT/'bilan_comparaison.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    print(f'Benchmark terminé. Résultats dans {ROOT}')
if __name__=='__main__':
    if sys.argv[1:]==['--completer-familles']:
        run_additional_families()
    else:
        main()
