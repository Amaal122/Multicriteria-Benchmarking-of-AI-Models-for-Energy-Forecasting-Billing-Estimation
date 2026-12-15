"""Étape 6 : classement multicritère, choix sur validation puis lecture du test."""
from pathlib import Path
import csv, json, math

ROOT=Path(__file__).resolve().parent
PROJ=ROOT.parent
BENCH=PROJ/'PHASE2_ETAPE4_RANDOM_FOREST'
BILL=PROJ/'PHASE2_ETAPE5_FACTURATION'
TARGET_LABELS={'energie_active_kwh':'Énergie active (kWh)','energie_reactive_kvarh':'Énergie réactive (kvarh)','puissance_active_max_kw':'Puissance active maximale (kW)','puissance_apparente_max_kva':'Puissance apparente maximale (kVA)'}
WEIGHTS={'MAE':.18,'RMSE':.14,'WAPE_pct':.14,'R2':.14,'MAPE_nonzero_pct':.05,'pic_error_pct':.15,'facture_MAE_TND':.10,'temps_entrainement_s':.05,'parametres_appris_proxy':.05}

def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter=';'))
def write_csv(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(header);w.writerows(rows)
def parse_float(x):
    try:return float(x) if x not in ('',None) else None
    except ValueError:return None
def normalized_ranks(values,lower=True):
    usable=[(k,v) for k,v in values.items() if v is not None and math.isfinite(v)]
    ordered=sorted(usable,key=lambda kv:kv[1],reverse=not lower)
    if len(ordered)<=1:return {k:0.0 for k,_ in ordered}
    scores={}
    i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and ordered[j][1]==ordered[i][1]:j+=1
        avg_rank=(i+j-1)/2
        score=avg_rank/(len(ordered)-1)
        for k,_ in ordered[i:j]:scores[k]=score
        i=j
    return scores
def fr(x,n=3):return '—' if x is None else f'{x:,.{n}f}'.replace(',',' ').replace('.',',')

def main():
    raw=read_csv(BENCH/'metriques_tous_modeles.csv')
    configs=json.loads((BENCH/'configuration_benchmark.json').read_text(encoding='utf-8'))
    additional_metrics_path=BENCH/'metriques_familles_complementaires.csv'
    if additional_metrics_path.exists():
        existing_models={r['modele'] for r in raw}
        raw.extend(
            r for r in read_csv(additional_metrics_path)
            if r['modele'] not in existing_models
        )
    additional_config_path=BENCH/'configuration_familles_complementaires.json'
    if additional_config_path.exists():
        additional_config=json.loads(additional_config_path.read_text(encoding='utf-8'))
        new_models={name:params for name,params in additional_config.get('models',{}).items()
                    if name not in configs.get('models',{})}
        configs.setdefault('models',{}).update(new_models)
        configs.setdefault('fit_times',[]).extend(
            item for item in additional_config.get('fit_times',[])
            if item.get('modele') in new_models
        )
    bill=read_csv(BILL/'erreur_facture_tarifs_steg.csv')
    metrics={(r['segment'],r['cible'],r['modele']):r for r in raw}
    models=sorted({r['modele'] for r in raw if r['segment']=='validation'})
    selected_tariff='postes_horaires'
    bill_val={r['modele']:parse_float(r['MAE_facture_tnd']) for r in bill if r['segment']=='validation' and r['tarif']==selected_tariff}
    if not bill_val:
        raise ValueError('Aucune métrique financière de validation pour le tarif postes_horaires; exécuter modeliser_facture.py.')
    train_time={};complexity={};model_bytes={}
    for r in configs.get('fit_times',[]):
        train_time.setdefault(r['modele'],[]).append(float(r['temps_entrainement_s']))
        if r.get('parametres_appris_proxy') is not None:complexity.setdefault(r['modele'],[]).append(float(r['parametres_appris_proxy']))
        if r.get('taille_modele_proxy_octets') is not None:model_bytes.setdefault(r['modele'],[]).append(float(r['taille_modele_proxy_octets']))
    train_time={m:(sum(v)/len(v) if v else 0.0) for m,v in train_time.items()}
    for m in models:
        if m in ('Persistance','Persistance_24h'):train_time[m]=0.0;complexity[m]=[0.0];model_bytes[m]=[0.0]
    complexity={m:(sum(v)/len(v) if v else None) for m,v in complexity.items()}
    model_bytes={m:(sum(v)/len(v) if v else None) for m,v in model_bytes.items()}

    # Erreur de pointe = écart relatif absolu des maxima pour les demandes actives/apparentes.
    peak_targets=('puissance_active_max_kw','puissance_apparente_max_kva')
    criteria_by_target={}
    target_rows=[]
    for target in TARGET_LABELS:
        target_metrics={m:metrics.get(('validation',target,m)) for m in models}
        fields=['MAE','RMSE','WAPE_pct','R2','MAPE_nonzero_pct']
        ranks={field:normalized_ranks({m:parse_float(row[field]) if row else None for m,row in target_metrics.items()},lower=(field!='R2')) for field in fields}
        if target in peak_targets:
            peakvals={m:abs(parse_float(row['erreur_pic_pct'])) if row and parse_float(row.get('erreur_pic_pct')) is not None else None for m,row in target_metrics.items()}
            ranks['pic_error_pct']=normalized_ranks(peakvals)
        scores={m:sum(ranks[field].get(m,0)*weight for field,weight in WEIGHTS.items() if field in ranks) for m in models}
        # Pour chaque cible, ne pas inclure la facture pour les trois grandeurs non énergétiques.
        local=[]
        active_weights={k:v for k,v in WEIGHTS.items() if k!='facture_MAE_TND'}
        norm=sum(active_weights[k] for k in ranks)
        for m in models:
            score=sum(ranks[k].get(m,0)*w for k,w in active_weights.items() if k in ranks)/norm
            row=target_metrics[m]
            peak=abs(parse_float(row.get('erreur_pic_pct'))) if row and parse_float(row.get('erreur_pic_pct')) is not None else None
            local.append([target,m,score,parse_float(row.get('MAE')) if row else None,parse_float(row.get('RMSE')) if row else None,parse_float(row.get('R2')) if row else None,parse_float(row.get('WAPE_pct')) if row else None,peak,train_time.get(m,0)])
        criteria_by_target[target]=sorted(local,key=lambda x:x[2])
        for rank,row in enumerate(criteria_by_target[target],1):target_rows.append([row[0],rank,*row[1:]])
    write_csv(ROOT/'classement_par_cible.csv',['cible','rang','modele','score_multicritere','MAE','RMSE','R2','WAPE_pct','erreur_pic_absolue_pct','temps_moyen_entrainement_s'],target_rows)

    # Classement global : critères de prédiction moyens sur les 4 cibles, plus
    # performance financière et temps. Chaque métrique est classée à l'intérieur
    # de sa cible pour ne jamais additionner directement des unités incompatibles.
    criterion_values={k:{} for k in WEIGHTS}
    target_criteria=('MAE','RMSE','WAPE_pct','R2','MAPE_nonzero_pct')
    for metric in target_criteria:
        per_model={m:[] for m in models}
        for target in TARGET_LABELS:
            ranks=normalized_ranks({m:parse_float(metrics.get(('validation',target,m),{}).get(metric)) for m in models},lower=(metric!='R2'))
            for m,score in ranks.items():per_model[m].append(score)
        for m in models:criterion_values[metric][m]=sum(per_model[m])/len(per_model[m]) if per_model[m] else None
    peak_scores={m:[] for m in models}
    for target in peak_targets:
        ranks=normalized_ranks({m:(abs(parse_float(metrics.get(('validation',target,m),{}).get('erreur_pic_pct'))) if parse_float(metrics.get(('validation',target,m),{}).get('erreur_pic_pct')) is not None else None) for m in models})
        for m,score in ranks.items():peak_scores[m].append(score)
    for m in models:
        criterion_values['pic_error_pct'][m]=sum(peak_scores[m])/len(peak_scores[m]) if peak_scores[m] else None
        criterion_values['facture_MAE_TND'][m]=bill_val.get(m)
        criterion_values['temps_entrainement_s'][m]=train_time.get(m,0.0)
        criterion_values['parametres_appris_proxy'][m]=complexity.get(m)
    rank_scores={}
    for criterion,weight in WEIGHTS.items():
        normed=normalized_ranks(criterion_values[criterion],lower=(criterion!='R2'))
        rank_scores[criterion]=normed
    overall={m:sum(rank_scores[c].get(m,0)*w for c,w in WEIGHTS.items()) for m in models}
    overall_order=sorted(models,key=lambda m:overall[m])
    global_rows=[]
    for rank,m in enumerate(overall_order,1):
        global_rows.append([rank,m,overall[m],*[rank_scores[k].get(m) for k in WEIGHTS],bill_val.get(m),train_time.get(m,0),complexity.get(m),model_bytes.get(m)])
    write_csv(ROOT/'classement_global.csv',['rang','modele','score_global_0_meilleur','rang_MAE_normalise','rang_RMSE_normalise','rang_WAPE_normalise','rang_R2_normalise','rang_MAPE_normalise','rang_erreur_pic_normalise','rang_erreur_facture_normalise','rang_temps_normalise','rang_complexite_normalise','MAE_facture_validation_TND','temps_moyen_entrainement_s','proxy_parametres_appris','taille_proxy_octets'],global_rows)

    selected_global=overall_order[0]
    # Modèle séparément choisi par cible selon le score multicritère.
    selected_by_target={t:criteria_by_target[t][0][1] for t in TARGET_LABELS}
    test_summary=[]
    for target,model in selected_by_target.items():
        r=metrics.get(('test',target,model),{})
        test_summary.append([TARGET_LABELS[target],model,parse_float(r.get('MAE')),parse_float(r.get('RMSE')),parse_float(r.get('R2')),parse_float(r.get('WAPE_pct'))])
    # Bill score for the model selected on validation, measured on test.
    bill_test={r['modele']:r for r in bill if r['segment']=='test' and r['tarif']==selected_tariff}
    selected_bill_test=bill_test.get(selected_global,{})
    config_models=configs.get('models',{})

    lines=['# Étape 6 — Évaluation multicritère des modèles','',
      '## Méthode','',
      'Le classement et les choix sont construits uniquement avec les résultats de validation. Le test n’est consulté qu’après les choix, pour présenter l’estimation finale. Les métriques de grandeurs différentes sont d’abord classées à l’intérieur de chaque cible ; leurs unités ne sont donc jamais additionnées directement.','',
      'Le score combine des rangs normalisés (0 = meilleur modèle observé sur le critère) avec les poids suivants : MAE 18 %, RMSE 14 %, WAPE 14 %, R² 14 %, MAPE 5 %, erreur relative de pointe 15 %, MAE de facture 10 %, temps d’entraînement 5 %, proxy du nombre de paramètres appris 5 %. Le critère financier utilise le scénario STEG publié « postes horaires » (non contractuel), choisi uniquement sur validation. Pour les pics, le score utilise l’écart absolu entre les maxima prédits et réels pour les demandes active et apparente. Pour MAPE, les cibles nulles sont exclues comme au benchmark.','',
      '## Classement global sur validation','',
      '| Rang | Modèle | Score global (plus bas = meilleur) | MAE facture validation (TND) | Temps moyen apprentissage (s) | Paramètres proxy |','|---:|---|---:|---:|---:|---:|']
    for rank,m in enumerate(overall_order,1):lines.append(f"| {rank} | {m} | {fr(overall[m],3)} | {fr(bill_val.get(m),3)} | {fr(train_time.get(m,0),2)} | {fr(complexity.get(m),0)} |")
    lines+=['','### Modèle choisi par cible','', '| Cible | Choix multicritère sur validation | Score MAE (validation) | Score test (information finale) |','|---|---|---:|---:|']
    for target in TARGET_LABELS:
        chosen=selected_by_target[target];val=metrics[('validation',target,chosen)];te=metrics.get(('test',target,chosen),{})
        lines.append(f"| {TARGET_LABELS[target]} | {chosen} | MAE {fr(parse_float(val['MAE']))} | MAE {fr(parse_float(te.get('MAE')))} ; R² {fr(parse_float(te.get('R2')))} |")
    lines+=['','## Tableau détaillé par cible (validation)','']
    for target,items in criteria_by_target.items():
        lines += [f"### {TARGET_LABELS[target]}",'', '| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |','|---:|---|---:|---:|---:|---:|---:|---:|']
        for rank,r in enumerate(items,1):lines.append(f'| {rank} | {r[1]} | {fr(r[2])} | {fr(r[3])} | {fr(r[4])} | {fr(r[5])} | {fr(r[6])}% | {fr(r[7])}% |')
        lines.append('')
    lines+=['## Conclusion et choix pratique','',
      f'Le classement global retient **{selected_global}** avec les poids annoncés. Les meilleurs modèles ne sont pas identiques pour toutes les grandeurs ; le choix par cible est listé ci-dessus. La prévision active à 15 minutes et l’erreur de facture mensuelle mesurent des objectifs différents, ce qui explique qu’un modèle de persistance puisse mieux préserver un total mensuel.','',
      f"Sur le segment test, le modèle global choisi a une MAE de facture de **{fr(parse_float(selected_bill_test.get('MAE_facture_tnd')))} TND** sur **{selected_bill_test.get('mois_couverture_suffisante','—')}** mois complets comparables, avec le scénario de postes horaires publié STEG. Ce tarif est une hypothèse non contractuelle; les frais PF, K et RTI sont exclus.",'',
      '## Complexité et limites','',
      'Le temps moyen et le nombre de paramètres sont repris du benchmark réentraîné. Le nombre de paramètres est un proxy structurel : nombre total de nœuds pour les modèles à arbres et nombre de scalaires stockés (vecteurs de support, coefficients et standardisation) pour SVR. Il ne s’agit pas de paramètres strictement équivalents entre familles. La taille en octets du modèle est également fournie dans classement_global.csv. Configurations : 50 arbres RF/ExtraTrees, 100 itérations HistGradientBoosting, 120 arbres XGBoost/LightGBM, et échantillon d’apprentissage de 2 000 exemples pour SVR.','',
      'Le classement dépend des pondérations de décision choisies ici ; les scores globaux sont un outil de comparaison, pas une mesure universelle. Il concerne un seul compteur agrégé, un horizon de 15 minutes et le scénario STEG postes horaires publié. Les résultats de pics sont calculés sur les amplitudes maximales de la période, non sur l’alignement exact des horodatages de pointe.','',
      '## Fichiers produits','',
      '- `classement_global.csv` : score multicritère global et critères par modèle.','- `classement_par_cible.csv` : rangs et métriques locales pour chaque grandeur.','- `evaluation_multicritere.py` : code Python reproductible.']
    (ROOT/'bilan_etape6.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f'Évaluation terminée. Premier modèle global sur validation : {selected_global}.')

if __name__=='__main__':main()
