"""Étape 2 : statistiques descriptives et graphiques HTML, sans dépendances externes."""
from pathlib import Path
from collections import defaultdict
from datetime import datetime, date, timedelta
from statistics import mean, median
import csv, math, html

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'PHASE2_ETAPE1_TRAITEMENT' / 'donnees_preparees_15min.csv'
FMT = '%Y-%m-%dT%H:%M:%S'
TARGETS = [('energie_active_kwh','Énergie active (kWh)'),('energie_reactive_kvarh','Énergie réactive (kvarh)'),('puissance_active_max_kw','Puissance active maximale (kW)'),('puissance_apparente_max_kva','Puissance apparente maximale (kVA)'),('puissance_moyenne_kw_intervalle','Puissance moyenne (kW)')]

def number(v):
    try: return float(v.replace(',', '.')) if v else None
    except ValueError: return None
def percentile(vals, p):
    a=sorted(vals)
    if not a:return None
    return a[min(len(a)-1, int((len(a)-1)*p))]
def stats(vals):
    a=[x for x in vals if x is not None and math.isfinite(x)]
    return {'n':len(a),'mean':mean(a) if a else None,'median':median(a) if a else None,'p95':percentile(a,.95),'min':min(a) if a else None,'max':max(a) if a else None}
def fmt(x,d=2): return '—' if x is None else f'{x:,.{d}f}'.replace(',',' ').replace('.',',')
def countfmt(n): return f'{n:,}'.replace(',',' ')
def write_csv(name, header, rows):
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(header);w.writerows(rows)
def season(m): return 'Hiver' if m in (12,1,2) else 'Printemps' if m in (3,4,5) else 'Ete' if m in (6,7,8) else 'Automne'
def profile_row(label, records):
    e=[r['energie_active_kwh'] for r in records if r['energie_active_kwh'] is not None]
    p=[r['puissance_moyenne_kw_intervalle'] for r in records if r['puissance_moyenne_kw_intervalle'] is not None]
    peak=max(((r['puissance_active_max_kw'],r['timestamp']) for r in records if r['puissance_active_max_kw'] is not None),default=(None,''))
    es,ps=stats(e),stats(p)
    return [label,len(records),len(e),sum(e) if e else '',es['mean'],ps['mean'],ps['max'],peak[0],peak[1]]
def bars_svg(items, unit, color, title):
    w,h=920,300;left,right,top,bottom=64,18,28,54;iw,ih=w-left-right,h-top-bottom
    vals=[max(0,x[1] or 0) for x in items];mx=max(vals+[1]);slot=iw/max(1,len(items));bw=slot*.68
    s=[f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}"><text x="{left}" y="18" class="axis">{unit}</text>']
    for j in range(5):
        y=top+ih*j/4;v=mx*(1-j/4);s.append(f'<line x1="{left}" y1="{y}" x2="{w-right}" y2="{y}" class="grid"/><text x="{left-8}" y="{y+4}" text-anchor="end" class="axis">{fmt(v,0)}</text>')
    for i,(label,val) in enumerate(items):
        v=max(0,val or 0);bar=v/mx*ih;x=left+i*slot+(slot-bw)/2;y=top+ih-bar
        shown=label[5:] if len(label)==7 and label[4]=='-' else label
        s.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bar}" rx="3" fill="{color}"><title>{html.escape(label)} : {fmt(val)} {unit}</title></rect><text x="{left+i*slot+slot/2}" y="{h-27}" text-anchor="middle" class="label">{html.escape(shown)}</text>')
    return ''.join(s)+'</svg>'
def line_svg(items):
    w,h=1040,330;left,right,top,bottom=72,20,26,56;iw,ih=w-left-right,h-top-bottom
    vals=[x['value'] for x in items];lo,hi=min(vals),max(vals);span=max(hi-lo,1);t0,t1=items[0]['date'],items[-1]['date']
    xx=lambda t:left+(t-t0).total_seconds()/max((t1-t0).total_seconds(),1)*iw
    yy=lambda v:top+(hi-v)/span*ih
    s=[f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Puissance moyenne par jour">']
    for j in range(5):
        v=lo+span*(1-j/4);y=top+ih*j/4;s.append(f'<line x1="{left}" y1="{y}" x2="{w-right}" y2="{y}" class="grid"/><text x="{left-8}" y="{y+4}" text-anchor="end" class="axis">{fmt(v,0)}</text>')
    seg=[];last=None
    def flush():
        if len(seg)>1:s.append('<polyline fill="none" stroke="#147d92" stroke-width="2" points="'+' '.join(f'{xx(i["date"]):.1f},{yy(i["value"]):.1f}' for i in seg)+'"/>')
    for item in items:
        if last and (item['date']-last).total_seconds()>36*3600:flush();seg=[]
        seg.append(item);last=item['date']
        s.append(f'<circle cx="{xx(item["date"]):.1f}" cy="{yy(item["value"]):.1f}" r="2.2" fill="#147d92"><title>{item["date"]:%Y-%m-%d}: {fmt(item["value"])} kW ({item["n"]} mesures)</title></circle>')
    flush()
    for i in range(6):
        t=t0+(t1-t0)*i/5;s.append(f'<text x="{xx(t)}" y="{h-25}" text-anchor="middle" class="label">{t:%Y-%m}</text>')
    return ''.join(s)+'</svg>'

def main():
    records=[]
    with SOURCE.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f,delimiter=';'):
            try:d=datetime.strptime(row['timestamp'],FMT)
            except ValueError:continue
            rec={'timestamp':row['timestamp'],'date':d.date(),'hour':d.hour,'weekday':d.weekday(),'month':d.month}
            for col,_ in TARGETS:rec[col]=number(row.get(col,''))
            records.append(rec)
    if not records:raise ValueError('Aucune donnée lisible.')
    by_hour=defaultdict(list);by_weekday=defaultdict(list);by_season=defaultdict(list);by_month=defaultdict(list);by_year=defaultdict(list);by_day=defaultdict(list)
    for r in records:
        by_hour[r['hour']].append(r);by_weekday[r['weekday']].append(r);by_season[season(r['month'])].append(r)
        by_month[r['date'].strftime('%Y-%m')].append(r);by_year[str(r['date'].year)].append(r);by_day[r['date']].append(r)
    agghead=['periode','intervalles_15min','mesures_energie_active_valides','energie_active_totale_kwh','energie_active_moyenne_kwh_intervalle','puissance_moyenne_kw','puissance_moyenne_max_observee_kw','puissance_active_max_kw','horodatage_pointe_kw']
    summary=[]
    for c,label in TARGETS:
        s=stats([r[c] for r in records]);summary.append([label,s['n'],len(records)-s['n'],s['mean'],s['median'],s['p95'],s['min'],s['max']])
    write_csv('statistiques_globales.csv',['grandeur','mesures_valides','mesures_manquantes','moyenne','mediane','p95','minimum','maximum'],summary)
    weekdays=['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche']
    hourly=[profile_row(f'{h:02d}h',by_hour[h]) for h in range(24)]
    weekday_rows=[profile_row(weekdays[i],by_weekday[i]) for i in range(7)]
    seasons=['Hiver','Printemps','Ete','Automne'];season_rows=[profile_row(s,by_season[s]) for s in seasons]
    months=[profile_row(k,by_month[k]) for k in sorted(by_month)]
    years=[profile_row(k,by_year[k]) for k in sorted(by_year)]
    write_csv('profil_horaire.csv',agghead,hourly);write_csv('profil_jour_semaine.csv',agghead,weekday_rows);write_csv('profil_saison.csv',agghead,season_rows);write_csv('consommation_mensuelle.csv',agghead,months);write_csv('consommation_annuelle.csv',agghead,years)
    daily=[]
    for d,rs in sorted(by_day.items()):
        p=stats([r['puissance_moyenne_kw_intervalle'] for r in rs]);e=[r for r in rs if r['energie_active_kwh'] is not None]
        peak=max((r for r in rs if r['puissance_active_max_kw'] is not None),key=lambda x:x['puissance_active_max_kw'],default=None)
        daily.append([d.isoformat(),len(rs),len(e),sum(r['energie_active_kwh'] for r in e) if e else '',p['mean'],peak['puissance_active_max_kw'] if peak else '',peak['timestamp'][11:16] if peak else ''])
    write_csv('indicateurs_journaliers.csv',['date','intervalles_attendus','mesures_energie_valides','energie_active_kwh','puissance_moyenne_kw','puissance_max_kw','heure_pointe'],daily)
    valid=[r['energie_active_kwh'] for r in records if r['energie_active_kwh'] is not None];power=stats([r['puissance_moyenne_kw_intervalle'] for r in records]);p_active=max((r for r in records if r['puissance_active_max_kw'] is not None),key=lambda r:r['puissance_active_max_kw'])
    complete=sum(1 for rs in by_day.values() if len(rs)==96 and sum(r['energie_active_kwh'] is not None for r in rs)==96)
    missing='\n'.join(f'| {label} | {countfmt(len(records)-stats([r[c] for r in records])["n"])} |' for c,label in TARGETS[:4])
    wk_e=sum(sum(r['energie_active_kwh'] for r in by_weekday[i] if r['energie_active_kwh'] is not None) for i in range(5));wk_n=sum(sum(r['energie_active_kwh'] is not None for r in by_weekday[i]) for i in range(5))
    we_e=sum(sum(r['energie_active_kwh'] for r in by_weekday[i] if r['energie_active_kwh'] is not None) for i in (5,6));we_n=sum(sum(r['energie_active_kwh'] is not None for r in by_weekday[i]) for i in (5,6))
    hrmeans=[stats([r['puissance_moyenne_kw_intervalle'] for r in by_hour[h]])['mean'] for h in range(24)];hi=max(range(24),key=lambda h:hrmeans[h]);lo=min(range(24),key=lambda h:hrmeans[h])
    sezmeans={s:stats([r['puissance_moyenne_kw_intervalle'] for r in by_season[s]])['mean'] for s in seasons}
    report=f'''# Étape 2 — Analyse exploratoire des données

Analyse du compteur agrégé `EM_VIRTUAL` à partir des données traitées à l’étape 1. Les horodatages gardent l’heure inscrite dans la source ; le fuseau horaire n’est pas fourni. Les valeurs absentes ne sont pas imputées.

## Résumé

- Créneaux sur la grille : **{countfmt(len(records))}**
- Énergie active valide : **{countfmt(len(valid))}** intervalles ; moyenne **{fmt(mean(valid),3)} kWh/15 min**, médiane **{fmt(median(valid),3)}**, P95 **{fmt(percentile(valid,.95),3)}**.
- Puissance moyenne (champ de la source) : **{fmt(power['mean'],3)} kW**.
- Pointe active observée : **{fmt(p_active['puissance_active_max_kw'])} kW**, le **{p_active['timestamp']}**.
- Jours avec 96 valeurs d’énergie : **{countfmt(complete)} / {countfmt(len(by_day))}**.
- Puissance moyenne semaine : **{fmt(wk_e/wk_n*4)} kW** ; week-end : **{fmt(we_e/we_n*4)} kW**.
- Profil horaire moyen : maximum à **{hi:02d} h ({fmt(hrmeans[hi])} kW)**, minimum à **{lo:02d} h ({fmt(hrmeans[lo])} kW)**.
- Saison la plus élevée : **{max(sezmeans,key=sezmeans.get)} ({fmt(max(sezmeans.values()))} kW)** ; plus basse : **{min(sezmeans,key=sezmeans.get)} ({fmt(min(sezmeans.values()))} kW)**.

## Valeurs manquantes

| Grandeur | Manquantes |
|---|---:|
{missing}

Les comparaisons de périodes doivent être lues avec leur nombre de mesures valides. À titre d’exemple, août 2025 ne contient qu’une mesure d’énergie ; son total n’est pas un mois représentatif.

## Fichiers de résultats

- `statistiques_globales.csv`, `profil_horaire.csv`, `profil_jour_semaine.csv`, `profil_saison.csv`.
- `consommation_mensuelle.csv`, `consommation_annuelle.csv`, `indicateurs_journaliers.csv`.
- `visualisations_analyse.html` et `visualisations_complementaires.html` : graphiques exploratoires.

Ces constats décrivent uniquement le compteur agrégé. Ils ne prouvent pas une cause et ne constituent pas des résultats de prédiction.
'''
    (ROOT/'bilan_etape2.md').write_text(report,encoding='utf-8')
    css='<style>body{font:16px system-ui;max-width:1050px;margin:32px auto;padding:0 18px;color:#183047;background:#f5f8fb}h1,h2{color:#12385a}.card{background:white;border:1px solid #dce6ee;border-radius:14px;padding:20px;margin:18px 0}svg{width:100%;height:auto}.grid{stroke:#e5edf3}.axis{font-size:11px;fill:#64788b}.label{font-size:11px;fill:#53677a}.note{color:#5b6e7f;font-size:14px}</style>'
    kpis=f'<div class="card"><b>{countfmt(len(records))}</b> créneaux &nbsp; <b>{fmt(power["mean"])} kW</b> puissance moyenne &nbsp; <b>{fmt(p_active["puissance_active_max_kw"])} kW</b> pointe observée</div>'
    html1=f'<!doctype html><html lang="fr"><meta charset="utf-8"><title>Analyse exploratoire — Étape 2</title>{css}<h1>Étape 2 — Analyse exploratoire</h1><p class="note">Compteur agrégé EM_VIRTUAL. Aucune imputation.</p>{kpis}<div class="card"><h2>Puissance moyenne par heure</h2>{bars_svg([(f"{h:02d}h",hrmeans[h]) for h in range(24)],"kW","#147d92","Profil horaire")}</div><div class="card"><h2>Énergie active mensuelle</h2>{bars_svg([(r[0],float(r[3] or 0)) for r in months],"kWh","#4476ba","Énergie mensuelle")}<p class="note">Les mois incomplets peuvent sous-estimer le total.</p></div><div class="card"><a href="visualisations_complementaires.html">Ouvrir les visualisations complémentaires</a></div></html>'
    (ROOT/'visualisations_analyse.html').write_text(html1,encoding='utf-8')
    dailyline=[]
    for d,rs in sorted(by_day.items()):
        p=[r['puissance_moyenne_kw_intervalle'] for r in rs if r['puissance_moyenne_kw_intervalle'] is not None]
        if len(p)>=90:dailyline.append({'date':datetime.combine(d,datetime.min.time()),'value':mean(p),'n':len(p)})
    cov=[]
    for key,rs in sorted(by_month.items()):
        y,m=map(int,key.split('-'));expected=(date(y+1,1,1)-date(y,m,1)).days*96 if m==12 else (date(y,m+1,1)-date(y,m,1)).days*96
        n=sum(r['energie_active_kwh'] is not None for r in rs);cov.append((key,n/expected*100))
    htm2=f'<!doctype html><html lang="fr"><meta charset="utf-8"><title>Visualisations complémentaires — Étape 2</title>{css}<h1>Visualisations complémentaires</h1><p class="note">Compteur agrégé EM_VIRTUAL, trous non imputés.</p><div class="card"><h2>Évolution journalière de puissance moyenne</h2>{line_svg(dailyline)}<p class="note">Jours avec au moins 90 mesures sur 96 ; courbe coupée en cas de trou supérieur à 36 h.</p></div><div class="card"><h2>Comparaison par jour de semaine</h2>{bars_svg([(weekdays[i],stats([r["puissance_moyenne_kw_intervalle"] for r in by_weekday[i]])["mean"]) for i in range(7)],"kW","#4476ba","Profil semaine")}</div><div class="card"><h2>Comparaison saisonnière</h2>{bars_svg([(s,sezmeans[s]) for s in seasons],"kW","#d17a36","Profil saisonnier")}</div><div class="card"><h2>Couverture mensuelle des mesures d’énergie</h2>{bars_svg(cov,"%","#6b8e45","Couverture mensuelle")}</div><a href="visualisations_analyse.html">Retour aux visualisations initiales</a></html>'
    (ROOT/'visualisations_complementaires.html').write_text(htm2,encoding='utf-8')
    print(f'Analyse Python terminée : {len(records)} créneaux ; puissance moyenne {fmt(power["mean"],3)} kW ; pointe {fmt(p_active["puissance_active_max_kw"])} kW.')

if __name__=='__main__':main()
