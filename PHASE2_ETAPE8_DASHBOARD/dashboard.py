"""Dashboard local du projet 2. Python standard library uniquement."""
from __future__ import annotations

import csv
import json
import math
import threading
import webbrowser
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
BENCH = PROJECT / "PHASE2_ETAPE4_RANDOM_FOREST"
BILLING = PROJECT / "PHASE2_ETAPE5_FACTURATION"
EVALUATION = PROJECT / "PHASE2_ETAPE6_EVALUATION"
MAX_POINTS = 1200
FORECAST_CACHE = None

TARGET_NAMES = {
    "energie_active_kwh": "Énergie active (kWh)",
    "energie_reactive_kvarh": "Énergie réactive (kvarh)",
    "puissance_active_max_kw": "Puissance active maximale (kW)",
    "puissance_apparente_max_kva": "Puissance apparente maximale (kVA)",
}

PAGE = r'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Smart Grid — Tableau de bord</title>
<style>
:root{font-family:Inter,Segoe UI,Arial,sans-serif;color:#142332;background:#f3f6fa;font-synthesis:none}*{box-sizing:border-box}body{margin:0}.hero{padding:28px max(24px,calc((100vw - 1240px)/2));background:linear-gradient(120deg,#102f4b,#176b75);color:white}.hero h1{margin:0 0 7px;font-size:28px}.hero p{margin:0;color:#d5e8ee}.wrap{max-width:1240px;margin:22px auto;padding:0 20px}.notice{padding:12px 15px;background:#fff9e9;border:1px solid #f1d99f;border-radius:10px;color:#684e13;font-size:13px;margin-bottom:18px}.filters{display:grid;grid-template-columns:repeat(4,minmax(150px,1fr));gap:12px;background:white;padding:16px;border:1px solid #e4eaf0;border-radius:12px;margin-bottom:16px}.filters label{font-size:12px;font-weight:700;color:#596c7d}.filters select{display:block;margin-top:7px;width:100%;padding:10px;border:1px solid #cbd6e0;border-radius:7px;background:#fff;color:#172c3c}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}.card,.panel{background:white;border:1px solid #e4eaf0;border-radius:12px;padding:16px}.card .label{font-size:12px;color:#697c8d}.card strong{display:block;font-size:22px;margin-top:7px}.panel{margin:14px 0}.panel h2{font-size:17px;margin:0 0 4px}.sub{font-size:12px;color:#718292;margin:0 0 12px}.chart{width:100%;height:300px;display:block}.legend{display:flex;gap:18px;font-size:12px;color:#526575;margin:7px 0}.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;background:#168b91}.dot.pred{background:#e18b43}.tablewrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:9px;border-bottom:1px solid #edf0f3;white-space:nowrap}th{color:#65798b;font-weight:600}.rank{font-weight:700;color:#14727a}.empty{padding:35px;text-align:center;color:#718292}.foot{font-size:12px;color:#718292;padding:8px 2px 30px}@media(max-width:760px){.filters{grid-template-columns:repeat(2,1fr)}.cards{grid-template-columns:repeat(2,1fr)}.hero h1{font-size:23px}}
</style>
<style>
:root{--ink:#14283b;--muted:#697f91;--line:#e1e9ef;--teal:#087f83;--teal-dark:#075f68;--orange:#e08c43;--surface:#fff;--wash:#f4f7fa}
html{scroll-behavior:smooth}body{background:radial-gradient(ellipse at 12% 8%,#e7f1f2 0,transparent 33%),var(--wash);color:var(--ink);line-height:1.45}
.hero{position:relative;isolation:isolate;overflow:hidden;padding:42px max(24px,calc((100vw - 1180px)/2));background:linear-gradient(115deg,#102b43 0%,#145966 58%,#148181 100%);box-shadow:0 10px 32px #15354b22}
.hero:before{content:"";position:absolute;z-index:-1;width:430px;height:430px;right:8%;top:-275px;border:1px solid #ffffff20;border-radius:50%;box-shadow:0 0 0 42px #ffffff0b,0 0 0 86px #ffffff08,0 0 0 130px #ffffff06}
.hero:after{content:"PRÉVISION · 15 MIN";position:absolute;right:max(24px,calc((100vw - 1180px)/2));top:42%;padding:9px 14px;border:1px solid #ffffff40;border-radius:999px;background:#ffffff12;color:#ecf8f7;font-size:11px;font-weight:700;letter-spacing:.11em}
.hero h1{position:relative;margin:0 0 8px;font-size:clamp(27px,3vw,36px);letter-spacing:-.035em}.hero p{position:relative;max-width:650px;color:#d5e9eb;font-size:14px}
.wrap{max-width:1180px;margin:28px auto;padding:0 22px 36px}.notice{padding:14px 17px;border:1px solid #eedba8;border-left:4px solid #e8b44e;border-radius:12px;background:#fffaf0;color:#685119;box-shadow:0 4px 14px #4c3d1010;line-height:1.55}
.filters{gap:14px;padding:19px;background:#ffffffd9;border:1px solid var(--line);border-radius:16px;box-shadow:0 8px 24px #18354b0a;backdrop-filter:blur(8px)}.filters label{color:#536a7c;font-size:11px;text-transform:uppercase;letter-spacing:.055em}.filters select,.panel label select{min-height:43px;padding:10px 12px;border:1px solid #d5e0e7;border-radius:9px;background-color:#fbfdfe;color:#21394a;font-size:14px;outline:none;transition:border-color .18s,box-shadow .18s,background .18s}.filters select:focus,.panel label select:focus{border-color:#13888b;background:#fff;box-shadow:0 0 0 3px #13888b20}
.cards{gap:13px;margin:15px 0}.card,.panel{border:1px solid var(--line);border-radius:16px;background:var(--surface);box-shadow:0 7px 22px #19384e0b}.card{position:relative;overflow:hidden;min-height:94px;padding:16px 17px;transition:transform .18s,box-shadow .18s}.card:hover{transform:translateY(-2px);box-shadow:0 11px 25px #19384e16}.cards .card:before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--teal)}.cards .card:nth-child(2):before{background:#398aa0}.cards .card:nth-child(3):before{background:var(--orange)}.cards .card:nth-child(4):before{background:#6c83bf}.card .label{color:#6b8090;font-size:10px;font-weight:700;letter-spacing:.075em;text-transform:uppercase}.card strong{margin-top:9px;color:#183448;font-size:clamp(18px,2vw,23px);font-variant-numeric:tabular-nums;letter-spacing:-.025em}
.panel{margin:16px 0;padding:22px 23px}.panel h2{display:flex;align-items:center;gap:10px;margin:0 0 5px;color:#19364b;font-size:17px;letter-spacing:-.015em}.panel h2:before{content:"";width:4px;height:19px;border-radius:3px;background:linear-gradient(var(--teal),#39a6a2)}.sub{margin:0 0 15px;color:var(--muted);font-size:12px}.chart{height:320px;border-radius:12px;background:linear-gradient(180deg,#fbfdfe,#fff)}.legend{gap:20px;margin:10px 2px;color:#607486;font-size:12px}.dot{width:9px;height:9px;background:var(--teal)}.dot.pred{background:var(--orange)}
.tablewrap{border:1px solid #e9eef2;border-radius:11px}table{font-size:12px}th,td{padding:11px 13px;border-bottom:1px solid #edf1f4}th{position:sticky;top:0;background:#f7fafb;color:#667d8e;font-size:10px;text-transform:uppercase;letter-spacing:.06em}tbody tr:nth-child(even){background:#fbfcfd}tbody tr:hover{background:#eef7f6}.rank{display:inline-block;min-width:25px;padding:3px 7px;border-radius:999px;background:#e7f4f2;color:#087778;text-align:center}
button{transition:transform .15s,box-shadow .15s,background .15s}button:hover{transform:translateY(-1px);background:#075d67!important;box-shadow:0 6px 15px #075d6733}button:focus-visible{outline:3px solid #f0bb62;outline-offset:2px}.foot{margin-top:18px;padding:14px 2px 26px;border-top:1px solid var(--line);color:#74899a;line-height:1.6}
@media(max-width:850px){.hero:after{right:22px;top:auto;bottom:19px;font-size:9px}.hero{padding-top:34px;padding-bottom:43px}.filters{grid-template-columns:repeat(2,minmax(0,1fr))}.panel{padding:18px}.chart{height:270px}}
@media(max-width:560px){.wrap{margin:18px auto;padding:0 13px 25px}.hero{padding-left:18px;padding-right:18px}.hero:after{display:none}.filters{grid-template-columns:1fr;padding:14px}.cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.card{padding:13px;min-height:82px}.card strong{font-size:18px}.panel{padding:15px 12px;border-radius:13px}.chart{height:240px}.legend{gap:12px;flex-wrap:wrap}table{font-size:11px}th,td{padding:9px 10px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*:before,*:after{transition:none!important}}
</style></head><body>
<header class="hero"><h1>Smart Grid · Projet 2</h1><p>Prévisions à 15 minutes · comparaison des modèles · estimation mensuelle</p></header>
<main class="wrap">
<div class="notice">Les modèles sont sélectionnés selon la validation. Le segment test sert à consulter les résultats finaux. La facture est une simulation avec un tarif fixe simplifié, pas un calcul STEG réglementaire.</div>
<section class="filters">
<label>Grandeur prévue<select id="target"></select></label>
<label>Modèle<select id="model"></select></label>
<label>Période d’évaluation<select id="segment"><option value="test">Test</option><option value="validation">Validation</option></select></label>
<label>Période de facturation<select id="billSegment"><option value="test">Test</option><option value="validation">Validation</option></select></label>
</section>
<section class="cards"><div class="card"><span class="label">Erreur MAE</span><strong id="mae">—</strong></div><div class="card"><span class="label">RMSE</span><strong id="rmse">—</strong></div><div class="card"><span class="label">WAPE</span><strong id="wape">—</strong></div><div class="card"><span class="label">R²</span><strong id="r2">—</strong></div></section>
<section class="panel"><h2>Valeurs mesurées et prédites</h2><p class="sub" id="chartSubtitle">Chargement…</p><div class="legend"><span><i class="dot"></i>Mesuré</span><span><i class="dot pred"></i>Prévu</span></div><svg id="forecastChart" class="chart" role="img" aria-label="Courbes des valeurs mesurées et prédites"></svg></section>
<section class="panel"><h2>Classement des modèles pour cette grandeur</h2><p class="sub">Classement multicritère calculé sur la validation.</p><div class="tablewrap"><table><thead><tr><th>Rang</th><th>Modèle</th><th>MAE</th><th>RMSE</th><th>R²</th><th>WAPE</th></tr></thead><tbody id="ranking"></tbody></table></div></section>
<section class="panel"><h2>Factures mensuelles simulées</h2><p class="sub" id="billSubtitle">Modèle et période sélectionnés · montants estimés en TND</p><div style="display:flex;gap:14px;flex-wrap:wrap"><label style="display:block;min-width:220px;margin:8px 0 14px;font-size:12px;font-weight:700;color:#596c7d">Modèle de prévision<select id="billModel" style="display:block;margin-top:7px;width:100%;padding:10px;border:1px solid #cbd6e0;border-radius:7px;background:#fff;color:#172c3c"></select></label><label style="display:block;min-width:220px;margin:8px 0 14px;font-size:12px;font-weight:700;color:#596c7d">Période de facture<select id="billMonth" style="display:block;margin-top:7px;width:100%;padding:10px;border:1px solid #cbd6e0;border-radius:7px;background:#fff;color:#172c3c"></select></label></div><div class="cards"><div class="card"><span class="label">Facture de référence</span><strong id="billActual">—</strong></div><div class="card"><span class="label">Facture estimée</span><strong id="billPredicted">—</strong></div><div class="card"><span class="label">Écart estimé</span><strong id="billDifference">—</strong></div><div class="card"><span class="label">Couverture des données</span><strong id="billCoverage">—</strong></div></div><button id="downloadBill" type="button" style="padding:10px 14px;border:0;border-radius:7px;background:#176b75;color:#fff;font-weight:700;cursor:pointer">Télécharger la comparaison CSV</button><div class="legend"><span><i class="dot"></i>Facture de référence</span><span><i class="dot pred"></i>Facture estimée</span></div><svg id="billChart" class="chart" role="img" aria-label="Comparaison des factures mensuelles"></svg><div class="tablewrap"><table><thead><tr><th>Mois</th><th>Référence (TND)</th><th>Estimation (TND)</th><th>Écart (TND)</th><th>Couverture</th></tr></thead><tbody id="monthlyBills"></tbody></table></div></section>
<section class="panel"><h2>Facture exemple STEG — septembre 2026</h2><p class="sub">Reconstitution de la facture jointe, séparée de la simulation mensuelle issue des prévisions.</p><div class="cards"><div class="card"><span class="label">Énergie facturée</span><strong id="invoiceEnergy">Chargement…</strong></div><div class="card"><span class="label">Net reconstitué</span><strong id="invoiceNet">Chargement…</strong></div><div class="card"><span class="label">Net imprimé</span><strong id="invoicePrinted">Chargement…</strong></div><div class="card"><span class="label">Écart</span><strong id="invoiceDiff">Chargement…</strong></div></div><div class="tablewrap"><table><thead><tr><th>Ligne de facture</th><th>Montant / valeur</th><th>Unité</th></tr></thead><tbody id="invoiceLines"></tbody></table></div></section>
<p class="foot">Source : résultats CSV des étapes 4, 5 et 6. Le serveur reste accessible uniquement sur cet ordinateur (127.0.0.1).</p>
</main><script>
const $=id=>document.getElementById(id);let opts=null;
function fmt(v,d=3){if(v===null||v===undefined||!Number.isFinite(Number(v)))return '—';return Number(v).toLocaleString('fr-FR',{maximumFractionDigits:d,minimumFractionDigits:d})}
async function get(path){const r=await fetch(path);if(!r.ok)throw new Error(await r.text());return r.json()}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function draw(svgId,series,labels){const svg=$(svgId),W=Math.max(620,svg.clientWidth||900),H=300,L=58,R=18,T=14,B=35;svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.innerHTML='';if(!series.length){svg.innerHTML='<text x="50%" y="50%" text-anchor="middle" fill="#718292">Aucune donnée pour ces filtres</text>';return}
const vals=series.flatMap(s=>s.values).filter(Number.isFinite);if(!vals.length)return;let lo=Math.min(...vals),hi=Math.max(...vals);if(lo===hi){lo-=1;hi+=1}const x=i=>L+(W-L-R)*i/Math.max(1,series[0].values.length-1),y=v=>T+(H-T-B)*(hi-v)/(hi-lo);const ns='http://www.w3.org/2000/svg';
for(let k=0;k<=4;k++){const yy=T+(H-T-B)*k/4,v=hi-(hi-lo)*k/4;let line=document.createElementNS(ns,'line');line.setAttribute('x1',L);line.setAttribute('x2',W-R);line.setAttribute('y1',yy);line.setAttribute('y2',yy);line.setAttribute('stroke','#e7edf2');svg.appendChild(line);let tx=document.createElementNS(ns,'text');tx.setAttribute('x',L-8);tx.setAttribute('y',yy+4);tx.setAttribute('text-anchor','end');tx.setAttribute('font-size','10');tx.setAttribute('fill','#718292');tx.textContent=fmt(v,1);svg.appendChild(tx)}
series.forEach((s,j)=>{let p=document.createElementNS(ns,'path');let d=s.values.map((v,i)=>`${i?'L':'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke',j?'#e18b43':'#168b91');p.setAttribute('stroke-width','1.7');p.setAttribute('vector-effect','non-scaling-stroke');svg.appendChild(p)});
for(let k=0;k<=4;k++){let i=Math.round((series[0].values.length-1)*k/4),tx=document.createElementNS(ns,'text');tx.setAttribute('x',x(i));tx.setAttribute('y',H-8);tx.setAttribute('text-anchor',k===0?'start':k===4?'end':'middle');tx.setAttribute('font-size','10');tx.setAttribute('fill','#718292');tx.textContent=labels[i]||'';svg.appendChild(tx)}}
function setSelect(id,values,label){$(id).innerHTML=values.map(v=>`<option value="${esc(v.value)}">${esc(v.label)}</option>`).join('')}
async function updateRanking(){const t=$('target').value;const data=await get(`/api/ranking?target=${encodeURIComponent(t)}`);$('ranking').innerHTML=data.rows.map(r=>`<tr><td class="rank">${r.rang}</td><td>${esc(r.modele)}</td><td>${fmt(r.MAE)}</td><td>${fmt(r.RMSE)}</td><td>${fmt(r.R2)}</td><td>${fmt(r.WAPE_pct,2)} %</td></tr>`).join('')||'<tr><td colspan="6">Aucun résultat</td></tr>';return data.rows}
async function updateForecast(){const target=$('target').value,model=$('model').value,segment=$('segment').value;const d=await get(`/api/forecast?target=${encodeURIComponent(target)}&model=${encodeURIComponent(model)}&segment=${segment}`);$('mae').textContent=fmt(d.metrics.MAE);$('rmse').textContent=fmt(d.metrics.RMSE);$('wape').textContent=fmt(d.metrics.WAPE_pct,2)+' %';$('r2').textContent=fmt(d.metrics.R2,4);$('chartSubtitle').textContent=`${d.count.toLocaleString('fr-FR')} intervalles · ${opts.targetLabels[target]} · ${model} · ${segment}`;draw('forecastChart',[{values:d.actual},{values:d.predicted}],d.labels)}
async function updateBill(){const seg=$('billSegment').value,previousModel=$('billModel').value,previousMonth=$('billMonth').value;const d=await get(`/api/billing?segment=${seg}&model=${encodeURIComponent(previousModel)}`);$('billSubtitle').textContent=`${d.model} · ${d.rows.length} mois avec couverture suffisante · segment ${seg} · tarif simplifié · TND`;const selected=d.models.includes(previousModel)?previousModel:d.model;$('billModel').innerHTML=d.models.map(m=>`<option value="${esc(m)}">${esc(m)}</option>`).join('');$('billModel').value=selected;const months=d.rows.map(x=>x.month);$('billMonth').innerHTML=months.map(m=>`<option value="${esc(m)}">${esc(m)}</option>`).join('')||'<option value="">Aucune période disponible</option>';if(months.includes(previousMonth))$('billMonth').value=previousMonth;else if(months.length)$('billMonth').value=months[months.length-1];draw('billChart',[{values:d.rows.map(x=>x.actual)},{values:d.rows.map(x=>x.predicted)}],months);$('monthlyBills').innerHTML=d.rows.map(x=>`<tr><td>${esc(x.month)}</td><td>${fmt(x.actual)}</td><td>${fmt(x.predicted)}</td><td>${fmt(x.predicted-x.actual)}</td><td>${fmt(x.coverage,1)} %</td></tr>`).join('')||'<tr><td colspan="5">Aucun mois avec une couverture suffisante pour cette période.</td></tr>';window.billRows=d.rows;showBillMonth()}
function showBillMonth(){const row=(window.billRows||[]).find(x=>x.month===$('billMonth').value);$('billActual').textContent=row?fmt(row.actual)+' TND':'—';$('billPredicted').textContent=row?fmt(row.predicted)+' TND':'—';$('billDifference').textContent=row?fmt(row.predicted-row.actual)+' TND':'—';$('billCoverage').textContent=row?fmt(row.coverage,1)+' %':'—'}
function downloadBillsCsv(){const rows=window.billRows||[];if(!rows.length)return;const model=$('billModel').value,segment=$('billSegment').value,selectedMonth=$('billMonth').value;const q=v=>`"${String(v).replaceAll('"','""')}"`;const lines=[['segment','modele','periode_selectionnee','mois','facture_reference_TND','facture_estimee_TND','ecart_estimation_TND','couverture_pct'].join(';'),...rows.map(r=>[q(segment),q(model),r.month===selectedMonth?'oui':'non',q(r.month),r.actual.toFixed(3),r.predicted.toFixed(3),(r.predicted-r.actual).toFixed(3),r.coverage.toFixed(2)].join(';'))];const blob=new Blob(['\uFEFF'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=`factures_${segment}_${model}_${selectedMonth||'comparaison'}.csv`;document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(a.href)}
async function updateInvoice(){const d=await get('/api/invoice');$('invoiceEnergy').textContent=fmt(d.energy,0)+' kWh';$('invoiceNet').textContent=fmt(d.net)+' TND';$('invoicePrinted').textContent=fmt(d.printed)+' TND';$('invoiceDiff').textContent=fmt(d.difference)+' TND';$('invoiceLines').innerHTML=d.rows.map(x=>`<tr><td>${esc(x.element)}</td><td>${fmt(x.value,3)}</td><td>${esc(x.unit)}</td></tr>`).join('')}
async function targetChanged(){const rows=await updateRanking();if(rows.length){$('model').value=rows[0].modele}await updateForecast()}
async function init(){opts=await get('/api/options');setSelect('target',opts.targets.map(x=>({value:x.id,label:x.name})));setSelect('model',opts.models.map(x=>({value:x,label:x})));$('target').addEventListener('change',targetChanged);$('model').addEventListener('change',updateForecast);$('segment').addEventListener('change',updateForecast);$('billSegment').addEventListener('change',updateBill);$('billModel').addEventListener('change',updateBill);$('billMonth').addEventListener('change',showBillMonth);$('downloadBill').addEventListener('click',downloadBillsCsv);await targetChanged();await updateBill();await updateInvoice()}
init().catch(e=>{document.querySelector('.wrap').insertAdjacentHTML('afterbegin',`<div class="notice">Erreur de chargement : ${esc(e.message)}</div>`)})
</script></body></html>'''


def read_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter=";")


def number(value):
    try:
        n = float(value)
        return n if math.isfinite(n) else None
    except (TypeError, ValueError):
        return None


def load_forecast_cache():
    """Read the large predictions file once, then serve dashboard filters from memory."""
    global FORECAST_CACHE
    if FORECAST_CACHE is not None:
        return FORECAST_CACHE

    groups = {}
    stride = max(1, math.ceil(20000 / MAX_POINTS))
    for row in read_rows(BENCH / "predictions_tous_modeles.csv"):
        y, p = number(row["valeur_reelle"]), number(row["valeur_predite"])
        if y is None or p is None:
            continue
        key = (row["cible"], row["modele"], row["segment"])
        entry = groups.setdefault(key, {
            "count": 0, "sum_abs": 0.0, "sum_sq": 0.0,
            "sum_abs_y": 0.0, "sum_y": 0.0, "sum_y2": 0.0,
            "actual": [], "predicted": [], "labels": [], "last": None,
        })
        n = entry["count"]
        entry["count"] += 1
        error = p - y
        entry["sum_abs"] += abs(error)
        entry["sum_sq"] += error * error
        entry["sum_abs_y"] += abs(y)
        entry["sum_y"] += y
        entry["sum_y2"] += y * y
        point = (row["horodatage_cible"].replace("T", " "), y, p)
        entry["last"] = point
        if n % stride == 0:
            entry["labels"].append(point[0])
            entry["actual"].append(y)
            entry["predicted"].append(p)

    for entry in groups.values():
        last = entry.pop("last")
        if entry["labels"] and entry["labels"][-1] != last[0]:
            entry["labels"].append(last[0])
            entry["actual"].append(last[1])
            entry["predicted"].append(last[2])
        n = entry["count"]
        mean_y = entry["sum_y"] / n if n else 0.0
        ss_tot = entry["sum_y2"] - n * mean_y * mean_y
        entry["metrics"] = {
            "MAE": entry["sum_abs"] / n if n else None,
            "RMSE": math.sqrt(entry["sum_sq"] / n) if n else None,
            "WAPE_pct": 100 * entry["sum_abs"] / entry["sum_abs_y"] if entry["sum_abs_y"] else None,
            "R2": 1 - entry["sum_sq"] / ss_tot if ss_tot > 0 else None,
        }
        for field in ("sum_abs", "sum_sq", "sum_abs_y", "sum_y", "sum_y2"):
            del entry[field]
    FORECAST_CACHE = groups
    return FORECAST_CACHE


def options():
    groups = load_forecast_cache()
    models = {model for _, model, _ in groups}
    targets = {target for target, _, _ in groups}
    return {"models": sorted(models), "targets": [{"id": t, "name": TARGET_NAMES.get(t, t)} for t in TARGET_NAMES if t in targets], "targetLabels": TARGET_NAMES}


def ranking(target):
    rows = []
    for r in read_rows(EVALUATION / "classement_par_cible.csv"):
        if r["cible"] == target:
            rows.append({"rang": int(r["rang"]), "modele": r["modele"], **{k: number(r.get(k)) for k in ("MAE", "RMSE", "R2", "WAPE_pct")}})
    return {"rows": sorted(rows, key=lambda x: x["rang"])}


def forecast(target, model, segment):
    entry = load_forecast_cache().get((target, model, segment))
    if entry is None:
        return {"count": 0, "actual": [], "predicted": [], "labels": [],
                "metrics": {"MAE": None, "RMSE": None, "WAPE_pct": None, "R2": None}}
    return {key: entry[key] for key in ("count", "actual", "predicted", "labels", "metrics")}


def billing(segment, selected_model=""):
    by_month = {}
    model_months = defaultdict(dict)
    for r in read_rows(BILLING / "simulation_factures_mensuelles.csv"):
        if r["segment"] != segment or r["mois_couverture_suffisante"] != "oui":
            continue
        actual, predicted = number(r["facture_reelle_scenario_tnd"]), number(r["facture_predite_scenario_tnd"])
        if actual is not None and predicted is not None:
            model_months[r["modele"]][r["mois"]] = {"month": r["mois"], "actual": actual, "predicted": predicted, "coverage": 100 * (number(r["couverture_pct"]) or 0.0)}
    models = sorted(model_months)
    model = selected_model if selected_model in model_months else ("Persistance" if "Persistance" in model_months else (models[0] if models else ""))
    by_month = model_months.get(model, {})
    return {"model": model, "models": models, "rows": [by_month[k] for k in sorted(by_month)]}


def invoice():
    rows = []
    for r in read_rows(BILLING / "reconstitution_facture_exemple.csv"):
        rows.append({"element": r["element"], "value": number(r["valeur"]), "unit": r["unite"], "comment": r["commentaire"]})
    values = {r["element"]: r["value"] for r in rows}
    net = values.get("Net à payer recalculé")
    printed = values.get("Net à payer imprimé")
    return {"rows": rows, "energy": values.get("Consommation active"), "net": net,
            "printed": printed, "difference": (net - printed) if net is not None and printed is not None else None}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Keep the local console quiet except for startup and errors.
        if args and str(args[1]).startswith("5"):
            super().log_message(fmt, *args)

    def send(self, status, content_type, body):
        payload = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        try:
            if url.path == "/":
                return self.send(200, "text/html; charset=utf-8", PAGE)
            if url.path == "/api/options":
                data = options()
            elif url.path == "/api/ranking":
                data = ranking(q.get("target", [""])[0])
            elif url.path == "/api/forecast":
                data = forecast(q.get("target", [""])[0], q.get("model", [""])[0], q.get("segment", ["test"])[0])
            elif url.path == "/api/billing":
                data = billing(q.get("segment", ["test"])[0], q.get("model", [""])[0])
            elif url.path == "/api/invoice":
                data = invoice()
            else:
                return self.send(404, "text/plain; charset=utf-8", "Introuvable")
            return self.send(200, "application/json; charset=utf-8", json.dumps(data, ensure_ascii=False, allow_nan=False))
        except (OSError, KeyError, ValueError) as exc:
            return self.send(500, "text/plain; charset=utf-8", f"Erreur de lecture des résultats : {exc}")


def main():
    address = ("127.0.0.1", 8765)
    print("Chargement des prévisions pour accélérer les filtres…")
    load_forecast_cache()
    server = ThreadingHTTPServer(address, Handler)
    url = f"http://{address[0]}:{address[1]}"
    print(f"Tableau de bord prêt : {url}")
    print("Pour arrêter le serveur, revenir ici et appuyer sur Ctrl+C.")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du tableau de bord.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
