"""Étape 5 : reconstitue la facture exemple et simule les factures du test.

Python standard uniquement. Le scénario reprend les lignes lisibles de la
facture MT 09/2026 ; il ne prétend pas définir toute la grille STEG.
"""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import csv, json, math

from tarification_steg import CONFIG as STEG_CONFIG
from tarification_steg import calculate_published_bill, expected_period_counts, time_period

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
PREDICTIONS=PROJECT/'PHASE2_ETAPE4_RANDOM_FOREST'/'predictions_tous_modeles.csv'
ADDITIONAL_PREDICTIONS=PROJECT/'PHASE2_ETAPE4_RANDOM_FOREST'/'predictions_familles_complementaires.csv'
RATE=Decimal('0.291')                    # 291 millimes/kWh
CREDIT_RATE=Decimal('0.00582')           # crédit observé / kWh, arrondi au millime sur facture
MUNICIPAL_RATE=Decimal('0.010')          # 10 millimes/kWh
VAT_RATE=Decimal('0.19')
POWER_PRIME=Decimal('3000.000')           # exemple de la facture mensuelle
RTI=Decimal('3.500')
SUBSCRIBED_KW=Decimal('600')
INVOICE_MAX_KW=Decimal('358')
INVOICE_POWER_FACTOR=Decimal('0.94')
INVOICE_K_COEFFICIENT=Decimal('0.0200')
COMPLETE_COVERAGE=0.95

def money(x):return Decimal(str(x)).quantize(Decimal('0.001'),rounding=ROUND_HALF_UP)
def fnum(v):return '' if v is None else float(v)
def write_csv(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(header);w.writerows(rows)
def calculate_bill(kwh):
    kwh=Decimal(str(kwh))
    energy=money(kwh*RATE)
    credit=money(kwh*CREDIT_RATE)
    taxable_energy=money(energy-credit)
    power=money(POWER_PRIME)
    vat_energy=money(taxable_energy*VAT_RATE)
    vat_power=money(power*VAT_RATE)
    rti=money(RTI)
    municipal=money(kwh*MUNICIPAL_RATE)
    total=money(taxable_energy+power+vat_energy+vat_power+rti+municipal)
    return {'energie_brute_tnd':energy,'bonification_tnd':-credit,'energie_apres_bonification_tnd':taxable_energy,'prime_puissance_tnd':power,'tva_energie_tnd':vat_energy,'tva_redevance_tnd':vat_power,'contribution_rti_tnd':rti,'surtaxe_municipale_tnd':municipal,'total_simule_tnd':total}
def fmt(x,d=3):return f'{float(x):,.{d}f}'.replace(',',' ').replace('.',',')
def main():
    # Reconstitution numérique de la facture jointe (pas d'identifiants client conservés).
    invoice_kwh=Decimal('101065')
    bill=calculate_bill(invoice_kwh)
    invoice_expected=Decimal('38881.993')
    diff=money(bill['total_simule_tnd']-invoice_expected)
    inv_rows=[
        ['Consommation active',invoice_kwh,'kWh','Valeur lue sur la facture'],
        ['Prix unitaire actif',RATE*1000,'millimes/kWh','P.U. imprimé : 291'],
        ['Puissance souscrite',SUBSCRIBED_KW,'kW','Valeur indiquée'],
        ['Puissance maximale appelée',INVOICE_MAX_KW,'kW','Valeur indiquée'],
        ['Facteur de puissance cos phi',INVOICE_POWER_FACTOR,'sans unité','Valeur indiquée'],
        ['Coefficient K',INVOICE_K_COEFFICIENT,'sans unité','Valeur indiquée'],
        ['Bonification',bill['bonification_tnd'],'TND','Reconstituée au taux 5,82 millimes/kWh'],
        ['Prime de puissance',bill['prime_puissance_tnd'],'TND','Montant lu sur la facture'],
        ['TVA consommation',bill['tva_energie_tnd'],'TND','19 % de l’énergie après bonification'],
        ['TVA redevance',bill['tva_redevance_tnd'],'TND','19 % de la prime'],
        ['Contribution RTI',bill['contribution_rti_tnd'],'TND','Montant lu sur la facture'],
        ['Surtaxe municipale',bill['surtaxe_municipale_tnd'],'TND','Reconstituée à 10 millimes/kWh'],
        ['Net à payer recalculé',bill['total_simule_tnd'],'TND','Somme des lignes reconstituées'],
        ['Net à payer imprimé',invoice_expected,'TND','Montant imprimé'],
        ['Écart de reconstitution',diff,'TND','Après arrondi de chaque ligne au millime'],
    ]
    write_csv(ROOT/'reconstitution_facture_exemple.csv',['element','valeur','unite','commentaire'],inv_rows)
    config={'source':'Facture STEG moyenne tension 09/2026, fournie par l’utilisatrice','tarif_energie_tnd_kwh':str(RATE),'bonification_tnd_kwh':str(CREDIT_RATE),'prime_puissance_tnd_mois':str(POWER_PRIME),'tva':str(VAT_RATE),'municipal_tnd_kwh':str(MUNICIPAL_RATE),'rti_tnd_mois':str(RTI),'puissance_souscrite_kw':str(SUBSCRIBED_KW),'puissance_max_facture_kw':str(INVOICE_MAX_KW),'cos_phi_facture':str(INVOICE_POWER_FACTOR),'coefficient_K_facture':str(INVOICE_K_COEFFICIENT),'regle_penalite_facteur_puissance':'non modélisée : formule absente de la facture','grille_horaires':'simulée séparément selon le tarif MT publié STEG; contrat et période horaire à confirmer','tarif_publie_source':STEG_CONFIG['source_url'],'tarif_publie_depuis':STEG_CONFIG['published_from'],'scenario_horaire':'3 postes horaires, temps local naïf, postes tarifaires et taxes publiés hors taxes','hypothese_puissance_scenario':STEG_CONFIG['contract_assumptions'],'exclusions_tarif_publie':STEG_CONFIG['excluded']}
    (ROOT/'parametres_scenario.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')

    # Agréger les prévisions par mois et algorithme pour l’énergie active.
    groups=defaultdict(lambda:{'actual_sum':0.0,'pred_sum':0.0,'n':0,'timestamps':set(),'actual_periods':defaultdict(float),'pred_periods':defaultdict(float),'period_counts':defaultdict(int)})
    model_names=set();primary_model_names=set()
    for prediction_path in (PREDICTIONS,ADDITIONAL_PREDICTIONS):
        if not prediction_path.exists():
            if prediction_path==PREDICTIONS:raise FileNotFoundError(f'Résultats de prédiction absents : {prediction_path}')
            continue
        with prediction_path.open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f,delimiter=';'):
                if row['segment'] not in ('validation','test') or row['cible']!='energie_active_kwh':continue
                model=row['modele']
                if prediction_path==ADDITIONAL_PREDICTIONS and model in primary_model_names:continue
                if prediction_path==PREDICTIONS:primary_model_names.add(model)
                model_names.add(model)
                ym=row['horodatage_cible'][:7];g=groups[(row['segment'],ym,model)]
                actual_value=float(row['valeur_reelle']);predicted_value=float(row['valeur_predite'])
                period=time_period(row['horodatage_cible'])
                g['actual_sum']+=actual_value;g['pred_sum']+=predicted_value;g['n']+=1;g['timestamps'].add(row['horodatage_cible'])
                g['actual_periods'][period]+=actual_value;g['pred_periods'][period]+=predicted_value;g['period_counts'][period]+=1
    monthly=[];bill_errors=defaultdict(list);published_monthly=[];published_bill_errors=defaultdict(list)
    for (segment,ym,model),g in sorted(groups.items()):
        year,month=map(int,ym.split('-'))
        if month==12:next_month=(year+1,1)
        else:next_month=(year,month+1)
        import calendar
        expected=calendar.monthrange(year,month)[1]*96
        coverage=g['n']/expected
        # Mise à l’échelle seulement pour estimer l’énergie mensuelle sur les petits trous.
        scale=expected/g['n'] if g['n'] else 0
        actual_kwh=g['actual_sum']*scale if g['n'] else 0
        pred_kwh=g['pred_sum']*scale if g['n'] else 0
        actual_bill=calculate_bill(actual_kwh);pred_bill=calculate_bill(pred_kwh)
        reliable=coverage>=COMPLETE_COVERAGE
        if reliable:bill_errors[(segment,model)].append((float(pred_bill['total_simule_tnd']),float(actual_bill['total_simule_tnd'])))
        monthly.append([segment,ym,model,g['n'],expected,coverage,actual_kwh,pred_kwh,actual_bill['total_simule_tnd'],pred_bill['total_simule_tnd'],pred_bill['total_simule_tnd']-actual_bill['total_simule_tnd'],'oui' if reliable else 'non'])
        expected_periods=expected_period_counts(year,month)
        actual_by_period={};predicted_by_period={};complete_period_coverage=True
        for tariff_period,expected_count in expected_periods.items():
            observed_count=g['period_counts'][tariff_period]
            if expected_count and not observed_count:
                complete_period_coverage=False
                actual_by_period[tariff_period]=0.0;predicted_by_period[tariff_period]=0.0
            elif observed_count:
                scale_period=expected_count/observed_count
                actual_by_period[tariff_period]=g['actual_periods'][tariff_period]*scale_period
                predicted_by_period[tariff_period]=g['pred_periods'][tariff_period]*scale_period
        for tariff in ('uniforme','postes_horaires'):
            if tariff=='uniforme':
                actual_energy_by_period={'total':actual_kwh};predicted_energy_by_period={'total':pred_kwh}
            else:
                actual_energy_by_period=actual_by_period;predicted_energy_by_period=predicted_by_period
            actual_published=calculate_published_bill(actual_energy_by_period,tariff)
            predicted_published=calculate_published_bill(predicted_energy_by_period,tariff)
            complete_tariff_coverage=reliable and (tariff=='uniforme' or complete_period_coverage)
            if complete_tariff_coverage:
                published_bill_errors[(segment,model,tariff)].append((float(predicted_published['total_tnd']),float(actual_published['total_tnd'])))
            published_monthly.append([
                segment,ym,model,tariff,g['n'],expected,coverage,
                'oui' if complete_tariff_coverage else 'non',actual_kwh,pred_kwh,
                actual_by_period.get('jour',0.0),actual_by_period.get('pointe_soir',0.0),actual_by_period.get('nuit',0.0),
                predicted_by_period.get('jour',0.0),predicted_by_period.get('pointe_soir',0.0),predicted_by_period.get('nuit',0.0),
                actual_published['energy_charge_tnd'],predicted_published['energy_charge_tnd'],
                actual_published['power_charge_tnd'],predicted_published['power_charge_tnd'],
                actual_published['municipal_surtax_tnd'],predicted_published['municipal_surtax_tnd'],
                actual_published['vat_tnd'],predicted_published['vat_tnd'],
                actual_published['total_tnd'],predicted_published['total_tnd'],
                predicted_published['total_tnd']-actual_published['total_tnd'],
            ])
    write_csv(ROOT/'simulation_factures_mensuelles.csv',['segment','mois','modele','intervalles_evalues','intervalles_attendus','couverture_pct','energie_reelle_estimee_kwh','energie_predite_estimee_kwh','facture_reelle_scenario_tnd','facture_predite_scenario_tnd','ecart_facture_tnd','mois_couverture_suffisante'],monthly)
    write_csv(ROOT/'simulation_factures_tarifs_steg.csv',['segment','mois','modele','tarif','intervalles_evalues','intervalles_attendus','couverture_pct','couverture_tarif_suffisante','energie_reelle_kwh','energie_predite_kwh','energie_jour_reelle_kwh','energie_pointe_soir_reelle_kwh','energie_nuit_reelle_kwh','energie_jour_predite_kwh','energie_pointe_soir_predite_kwh','energie_nuit_predite_kwh','cout_energie_reel_tnd','cout_energie_predit_tnd','redevance_puissance_reelle_tnd','redevance_puissance_predite_tnd','surtaxe_municipale_reelle_tnd','surtaxe_municipale_predite_tnd','tva_reelle_tnd','tva_predite_tnd','facture_reelle_tnd','facture_predite_tnd','ecart_facture_tnd'],published_monthly)
    metric_rows=[]
    for (segment,model),pairs in sorted(bill_errors.items()):
        errors=[p-a for p,a in pairs];abses=[abs(e) for e in errors]
        denom=sum(abs(a) for _,a in pairs)
        metric_rows.append([segment,model,len(pairs),sum(abses)/len(abses),math.sqrt(sum(e*e for e in errors)/len(errors)),sum(errors)/len(errors),sum(abses)/denom*100 if denom else None])
    write_csv(ROOT/'erreur_facture_par_modele.csv',['segment','modele','mois_couverture_suffisante','MAE_facture_tnd','RMSE_facture_tnd','biais_moyen_tnd','WAPE_facture_pct'],metric_rows)
    tariff_metric_rows=[]
    for (segment,model,tariff),pairs in sorted(published_bill_errors.items()):
        errors=[pred-actual for pred,actual in pairs];absolute=[abs(error) for error in errors]
        denominator=sum(abs(actual) for _,actual in pairs)
        tariff_metric_rows.append([segment,tariff,model,len(pairs),sum(absolute)/len(absolute),math.sqrt(sum(error*error for error in errors)/len(errors)),sum(errors)/len(errors),sum(absolute)/denominator*100 if denominator else None])
    write_csv(ROOT/'erreur_facture_tarifs_steg.csv',['segment','tarif','modele','mois_couverture_suffisante','MAE_facture_tnd','RMSE_facture_tnd','biais_moyen_tnd','WAPE_facture_pct'],tariff_metric_rows)
    def metric_table(segment):
        subset=sorted((r for r in metric_rows if r[0]==segment),key=lambda r:r[3])
        return '\n'.join([f"| {r[1]} | {r[2]} | {fmt(r[3])} | {fmt(r[4])} | {fmt(r[6],2)} % |" for r in subset])
    selected=next((r[1] for r in sorted((x for x in metric_rows if x[0]=='validation'),key=lambda x:x[3])), 'non déterminé')
    expected_invoice='38 881,993'
    report=f'''# Étape 5 — Modélisation tarifaire et estimation de facturation

## Facture exemple : données lues

La pièce jointe est une facture STEG moyenne tension de septembre 2026. Les valeurs retenues pour la reconstitution sont 101 065 kWh facturés, un prix unitaire de 291 millimes/kWh, une bonification de 588,198 TND, une prime de puissance de 3 000 TND, une TVA à 19 %, une contribution RTI de 3,500 TND et une surtaxe municipale de 10 millimes/kWh. La puissance souscrite indiquée est 600 kW, la puissance maximale appelée 358 kW, le facteur de puissance 0,94 et le coefficient K 0,0200.

## Contrôle de cohérence de la reconstitution

| Ligne | Montant recalculé (TND) |
|---|---:|
| Énergie brute (101 065 × 0,291) | {fmt(bill['energie_brute_tnd'])} |
| Bonification | {fmt(bill['bonification_tnd'])} |
| Énergie après bonification | {fmt(bill['energie_apres_bonification_tnd'])} |
| Prime de puissance | {fmt(bill['prime_puissance_tnd'])} |
| TVA consommation | {fmt(bill['tva_energie_tnd'])} |
| TVA redevance | {fmt(bill['tva_redevance_tnd'])} |
| Contribution RTI | {fmt(bill['contribution_rti_tnd'])} |
| Surtaxe municipale | {fmt(bill['surtaxe_municipale_tnd'])} |
| Net à payer recalculé | **{fmt(bill['total_simule_tnd'])}** |
| Net à payer imprimé | **{expected_invoice}** |
| Écart après arrondi au millime | **{fmt(diff)} TND** |

Les lignes reconstituées reproduisent le montant imprimé à l’arrondi près. Le montant des factures antérieures impayées mentionné sur la pièce n’est pas inclus dans le net de cette facture.

## Simulation avec les prévisions du projet

Le même barème **simplifié et fixe** (0,291 TND/kWh) est appliqué aux consommations actives réelles et prédites sur validation et test. Les prévisions proviennent des résultats étape 4. Les kWh mensuels sont estimés à partir des intervalles évalués ; les mois où la couverture est inférieure à {COMPLETE_COVERAGE:.0%} sont marqués insuffisants et exclus du classement d’erreur financière. La mise à l’échelle vers le mois complet suppose que les mesures manquantes ont une consommation moyenne comparable aux mesures disponibles. Les modèles se choisissent sur validation ; le test reste l’évaluation finale.

<<<<<<< HEAD
La facture de septembre 2026 sert à calibrer la formule mais **n’est pas une facture de référence utilisée pour l’évaluation**. Les intervalles de compteur du test couvrent septembre 2026, mais ne représentent pas cette pièce de facturation ; la comparaison reste une simulation simplifiée.
=======
La facture de septembre 2026 sert à calibrer la formule et son mois se trouve dans la période de données du nouveau jeu. Elle ne constitue toutefois pas une validation indépendante : les paramètres tarifaires ont été relevés sur cette même facture, et le scénario reste simplifié.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

### Erreur des factures mensuelles simulées

Le modèle est choisi sur les mois complets de validation, puis mesuré sur les mois complets du test. Le meilleur sur validation est **{selected}**.

| Modèle | Mois complets | MAE (TND) | RMSE (TND) | WAPE |
|---|---:|---:|---:|---:|
{metric_table('validation')}

Résultats test après ce choix, pour information :

| Modèle | Mois complets | MAE (TND) | RMSE (TND) | WAPE |
|---|---:|---:|---:|---:|
{metric_table('test')}

La persistance peut mieux préserver la somme mensuelle même si un modèle d’arbres a une MAE plus basse sur chaque intervalle de 15 minutes. L’agrégation de facturation évalue donc une autre qualité du modèle que l’erreur ponctuelle.

## Scénarios distincts au tarif moyenne tension publié par STEG

En complément de la reconstitution de la facture et du scénario simplifié ci-dessus, une simulation séparée utilise la page officielle STEG, qui indique des prix hors taxes à compter du 1er octobre 2022. Les modes proposés sont le tarif uniforme (291 millimes/kWh et 5 000 millimes/kVA/mois) et le tarif à postes horaires (jour 290, pointe soir 377 et nuit 222 millimes/kWh, redevance 11 000 millimes/kW/mois). La surtaxe municipale publiée est 5 millimes/kWh et la TVA est 19 % pour les usages non-irrigation.

Les horaires suivent l'image « Voir le régime horaire » de la même page : octobre–mars, jour 06:30–17:30 et pointe soir 17:30–21:30; avril–septembre, jour 06:30–19:00 et pointe soir 19:00–23:00; la nuit couvre le reste. La colonne « pointe matin été » à 417 millimes/kWh est documentée dans la configuration, mais non appliquée au scénario trois postes. Les horodatages des exports n'indiquent pas de fuseau; leur interprétation comme heure locale est une hypothèse.

La simulation publiée utilise 600 comme puissance souscrite par défaut, reprise de la facture exemple, mais l'unité kW/kVA doit être confirmée sur le contrat. La mise à l'échelle mensuelle est faite séparément par poste pour éviter de reporter les heures manquantes vers d'autres tranches. Les résultats restent une comparaison de barèmes publiés, pas une facture réglementaire : coefficient K/bonification, RTI, pénalité ou bonus cos φ et frais propres au contrat sont exclus. La formule PF n'est pas calculée faute de source contractuelle vérifiée.

## Résultats produits

- `reconstitution_facture_exemple.csv` : lignes et montants reconstruits de la facture.
- `parametres_scenario.json` : hypothèses de reconstitution de la facture et source du scénario STEG publié.
- `tarifs_steg_publies.json` : tarifs publiés, horaires utilisés, hypothèses et exclusions modifiables.
- `simulation_factures_mensuelles.csv` : factures réelles et prédites par mois, segment et modèle.
- `erreur_facture_par_modele.csv` : MAE, RMSE, biais et WAPE des montants sur les mois dont la couverture est suffisante.
- `simulation_factures_tarifs_steg.csv` : comparaison mensuelle réelle/prédite en tarifs uniforme et postes horaires publiés, avec kWh ventilés par tranche.
- `erreur_facture_tarifs_steg.csv` : métriques financières séparées par modèle et scénario tarifaire.
- `modeliser_facture.py` : code Python reproductible.

## Limites à respecter

La grille STEG utilisée est celle publiée à compter du 01/10/2022; vérifier le tarif en vigueur, le type de contrat et l'unité de puissance souscrite auprès du fournisseur. La source publique ne résout pas la formule contractuelle du coefficient K ni la pénalité de facteur de puissance; ces lignes ne sont donc pas extrapolées. Les résultats ne doivent pas être présentés comme une facture officielle.
'''
    (ROOT/'bilan_etape5.md').write_text(report,encoding='utf-8')
    print(f'Reconstitution facture: {fmt(bill["total_simule_tnd"])} TND vs {expected_invoice} TND imprimé (écart {fmt(diff)}).')
    print(f'Simulations mensuelles: {len(monthly)} lignes; modèles évalués: {len(model_names)}; mois complets comparables par modèle: {sum(1 for x in monthly if x[-1]=="oui")} lignes.')
if __name__=='__main__':main()
