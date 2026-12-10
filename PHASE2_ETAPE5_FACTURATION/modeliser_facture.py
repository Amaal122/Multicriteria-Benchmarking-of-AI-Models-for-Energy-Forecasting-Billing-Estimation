"""Étape 5 : reconstitue la facture exemple et simule les factures du test.

Python standard uniquement. Le scénario reprend les lignes lisibles de la
facture MT 09/2026 ; il ne prétend pas définir toute la grille STEG.
"""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import csv, json, math

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
PREDICTIONS=PROJECT/'PHASE2_ETAPE4_RANDOM_FOREST'/'predictions_tous_modeles.csv'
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
    config={'source':'Facture STEG moyenne tension 09/2026, fournie par l’utilisatrice','tarif_energie_tnd_kwh':str(RATE),'bonification_tnd_kwh':str(CREDIT_RATE),'prime_puissance_tnd_mois':str(POWER_PRIME),'tva':str(VAT_RATE),'municipal_tnd_kwh':str(MUNICIPAL_RATE),'rti_tnd_mois':str(RTI),'puissance_souscrite_kw':str(SUBSCRIBED_KW),'puissance_max_facture_kw':str(INVOICE_MAX_KW),'cos_phi_facture':str(INVOICE_POWER_FACTOR),'coefficient_K_facture':str(INVOICE_K_COEFFICIENT),'regle_penalite_facteur_puissance':'non modélisée : formule absente de la facture','grille_horaires':'non modélisée : facture exemple ne détaille pas les kWh par plage'}
    (ROOT/'parametres_scenario.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')

    # Agréger les prévisions par mois et algorithme pour l’énergie active.
    groups=defaultdict(lambda:{'actual_sum':0.0,'pred_sum':0.0,'n':0,'timestamps':set()})
    model_names=set()
    with PREDICTIONS.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f,delimiter=';'):
            if row['segment'] not in ('validation','test') or row['cible']!='energie_active_kwh':continue
            model=row['modele'];model_names.add(model)
            ym=row['horodatage_cible'][:7];g=groups[(row['segment'],ym,model)]
            g['actual_sum']+=float(row['valeur_reelle']);g['pred_sum']+=float(row['valeur_predite']);g['n']+=1;g['timestamps'].add(row['horodatage_cible'])
    monthly=[];bill_errors=defaultdict(list)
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
    write_csv(ROOT/'simulation_factures_mensuelles.csv',['segment','mois','modele','intervalles_evalues','intervalles_attendus','couverture_pct','energie_reelle_estimee_kwh','energie_predite_estimee_kwh','facture_reelle_scenario_tnd','facture_predite_scenario_tnd','ecart_facture_tnd','mois_couverture_suffisante'],monthly)
    metric_rows=[]
    for (segment,model),pairs in sorted(bill_errors.items()):
        errors=[p-a for p,a in pairs];abses=[abs(e) for e in errors]
        denom=sum(abs(a) for _,a in pairs)
        metric_rows.append([segment,model,len(pairs),sum(abses)/len(abses),math.sqrt(sum(e*e for e in errors)/len(errors)),sum(errors)/len(errors),sum(abses)/denom*100 if denom else None])
    write_csv(ROOT/'erreur_facture_par_modele.csv',['segment','modele','mois_couverture_suffisante','MAE_facture_tnd','RMSE_facture_tnd','biais_moyen_tnd','WAPE_facture_pct'],metric_rows)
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

La facture de septembre 2026 sert à calibrer la formule et son mois se trouve dans la période de données du nouveau jeu. Elle ne constitue toutefois pas une validation indépendante : les paramètres tarifaires ont été relevés sur cette même facture, et le scénario reste simplifié.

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

## Résultats produits

- `reconstitution_facture_exemple.csv` : lignes et montants reconstruits de la facture.
- `parametres_scenario.json` : hypothèses modifiables et limites du scénario.
- `simulation_factures_mensuelles.csv` : factures réelles et prédites par mois, segment et modèle.
- `erreur_facture_par_modele.csv` : MAE, RMSE, biais et WAPE des montants sur les mois dont la couverture est suffisante.
- `modeliser_facture.py` : code Python reproductible.

## Limites à respecter

La pièce jointe ne détaille pas le calendrier des tranches jour/soir/pointe/nuit, les kWh facturés dans chacune, la grille saisonnière, ni la formule de pénalité du facteur de puissance. Le scénario ne peut donc pas être présenté comme le modèle tarifaire STEG complet ou comme un calcul réglementaire de facture. Le coefficient K est relevé mais non utilisé faute de formule d’application visible. Les charges fixes et taux déduits d’une seule facture sont des hypothèses de simulation, à confirmer avant tout usage opérationnel.
'''
    (ROOT/'bilan_etape5.md').write_text(report,encoding='utf-8')
    print(f'Reconstitution facture: {fmt(bill["total_simule_tnd"])} TND vs {expected_invoice} TND imprimé (écart {fmt(diff)}).')
    print(f'Simulations mensuelles: {len(monthly)} lignes; modèles évalués: {len(model_names)}; mois complets comparables par modèle: {sum(1 for x in monthly if x[-1]=="oui")} lignes.')
if __name__=='__main__':main()
