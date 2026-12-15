"""Dashboard local du projet 2. Python standard library uniquement."""
from __future__ import annotations

import csv
import json
import math
import threading
import webbrowser
from collections import defaultdict
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
BENCH = PROJECT / "PHASE2_ETAPE4_RANDOM_FOREST"
BILLING = PROJECT / "PHASE2_ETAPE5_FACTURATION"
EVALUATION = PROJECT / "PHASE2_ETAPE6_EVALUATION"
TARIFF_CONFIG_PATH = BILLING / "tarifs_steg_publies.json"
MAX_POINTS = 1200
FORECAST_CACHE = None
HISTORY_PATH = PROJECT / "PHASE1_RESULTATS" / "serie_15min_nettoyee.csv"
HISTORY_CACHE = None
MAX_HISTORY_POINTS = 1200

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
<style>
:root{--ink:#172f42;--muted:#667d8e;--line:#dce7eb;--teal:#087f83;--teal-dark:#075d67;--orange:#dc8540;--wash:#f2f6f7;--surface:#fff}
html{scroll-behavior:smooth;scroll-padding-top:84px}body{background:var(--wash);color:var(--ink);font-family:Inter,"Segoe UI",Arial,sans-serif;line-height:1.5}
.hero{padding:30px 24px;background:linear-gradient(115deg,#102b43 0%,#145966 62%,#148181 100%);box-shadow:0 12px 30px #15354b20}
.hero:before{right:12%;top:-290px}.hero:after{display:none}.hero-inner{max-width:1180px;margin:auto;display:flex;align-items:center;gap:17px}
.brand-mark{display:grid;place-items:center;flex:none;width:52px;height:52px;border:1px solid #ffffff50;border-radius:16px;background:#ffffff16;color:#fff;font-size:17px;font-weight:800;letter-spacing:-.06em}
.hero-copy{flex:1}.hero .eyebrow,.eyebrow{margin:0 0 5px;color:#58c9bd;font-size:10px;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
.hero h1{margin:0;color:#fff;font-size:clamp(26px,3vw,34px);letter-spacing:-.04em}.hero h1 span{color:#b9d8db;font-weight:500}
.hero p:not(.eyebrow){margin:5px 0 0;color:#d4e7e9;font-size:13px}
.hero-status{display:flex;align-items:center;gap:9px;padding:9px 12px;border:1px solid #ffffff35;border-radius:999px;background:#ffffff12;color:#e5f3f2;font-size:11px;font-weight:650;white-space:nowrap}
.status-dot{width:8px;height:8px;border-radius:50%;background:#61d6a5;box-shadow:0 0 0 4px #61d6a522}.status-separator{opacity:.55}
.section-nav{position:sticky;z-index:5;top:0;border-bottom:1px solid var(--line);background:#ffffffeb;backdrop-filter:blur(12px)}
.nav-inner{max-width:1180px;margin:auto;padding:0 22px;display:flex;gap:7px;overflow-x:auto}
.section-nav a{display:block;padding:13px 15px;border-bottom:2px solid transparent;color:#607789;font-size:12px;font-weight:700;text-decoration:none;white-space:nowrap}
.section-nav a:hover,.section-nav a:focus-visible{border-bottom-color:var(--teal);color:var(--teal-dark);outline:none}
.wrap{max-width:1180px;margin:0 auto;padding:24px 22px 40px}.content-heading{display:flex;align-items:end;justify-content:space-between;gap:20px;margin:2px 0 19px}
.content-heading h2{margin:0;color:var(--ink);font-size:clamp(21px,2.4vw,27px);letter-spacing:-.035em}.content-heading>p{max-width:390px;margin:0;color:var(--muted);font-size:12px}
.notice{display:flex;align-items:flex-start;gap:11px;margin:0 0 18px;padding:13px 16px;border:1px solid #eadcae;border-left:4px solid #e8b44e;border-radius:12px;background:#fffaf0;color:#66531e;font-size:12px;line-height:1.55;box-shadow:none}
.notice-icon{display:grid;place-items:center;flex:none;width:22px;height:22px;border-radius:50%;background:#f8edc8;color:#8a6815;font-size:13px;font-weight:800}
.filters{grid-template-columns:repeat(4,minmax(0,1fr));gap:13px;padding:17px;margin:0 0 17px;border:1px solid var(--line);border-radius:15px;background:#fff;box-shadow:0 6px 20px #19384e08}
.filters-heading{grid-column:1/-1;display:flex;align-items:baseline;gap:10px;padding-bottom:2px}.filters-heading strong{font-size:13px}.filters-heading span{color:var(--muted);font-size:11px}
.filters label,.compact-field{display:block;color:#546c7d;font-size:10px;font-weight:750;letter-spacing:.055em;text-transform:uppercase}
.filters select,.compact-field select{display:block;width:100%;min-height:42px;margin-top:6px;padding:9px 34px 9px 11px;border:1px solid #d5e0e7;border-radius:9px;background:#fbfdfe;color:#21394a;font-family:inherit;font-size:13px;font-weight:600;letter-spacing:normal;text-transform:none;outline:none}
.filters select:focus,.compact-field select:focus{border-color:#13888b;background:#fff;box-shadow:0 0 0 3px #13888b20}
.cards{gap:12px;margin:14px 0}.card,.panel{border:1px solid var(--line);border-radius:15px;background:var(--surface);box-shadow:0 6px 20px #19384e08}
.card{position:relative;min-width:0;min-height:105px;padding:16px 17px;overflow:hidden}.cards .card:before{position:absolute;inset:0 auto 0 0;width:4px;background:var(--teal)}
.cards .card:nth-child(2):before{background:#438da4}.cards .card:nth-child(3):before{background:var(--orange)}.cards .card:nth-child(4):before{background:#7183bc}
.card .label{color:#718596;font-size:10px;font-weight:750;letter-spacing:.07em;text-transform:uppercase}
.card strong{display:block;margin-top:7px;color:#17364a;font-size:clamp(19px,2vw,24px);font-variant-numeric:tabular-nums;letter-spacing:-.035em;overflow-wrap:anywhere}
.card small{display:block;margin-top:4px;color:#8092a0;font-size:10px;line-height:1.35}
.panel{margin:14px 0;padding:20px 21px;scroll-margin-top:78px}.panel h2{display:flex;align-items:center;gap:9px;margin:0 0 5px;color:#19364b;font-size:16px;letter-spacing:-.015em}
.panel h2:before{width:4px;height:18px;border-radius:3px;background:linear-gradient(var(--teal),#39a6a2)}
.sub{margin:0 0 13px;color:var(--muted);font-size:11px}.chart{height:310px;border:1px solid #edf2f4;border-radius:11px;background:linear-gradient(180deg,#fbfdfe,#fff)}
.legend{display:flex;gap:18px;margin:8px 2px;color:#607486;font-size:11px}.dot{width:9px;height:9px;background:var(--teal)}.dot.pred{background:var(--orange)}
.tablewrap{overflow:auto;border:1px solid #e7eef1;border-radius:10px}table{width:100%;border-collapse:collapse;font-size:12px}
th,td{padding:10px 12px;border-bottom:1px solid #edf1f4;text-align:left;white-space:nowrap}
th{position:sticky;top:0;background:#f6f9fa;color:#667d8e;font-size:9px;font-weight:750;letter-spacing:.08em;text-transform:uppercase}
tbody tr:nth-child(even){background:#fbfcfd}tbody tr:hover{background:#eef7f6}tbody tr:last-child td{border-bottom:0}
.rank{display:inline-grid;place-items:center;min-width:25px;padding:3px 7px;border-radius:999px;background:#e7f4f2;color:#087778;font-weight:800}
.model-pick,.action-button{min-height:34px;padding:7px 11px;border:1px solid #cfe2e2;border-radius:8px;background:#f2f9f8;color:#087778;font-family:inherit;font-size:11px;font-weight:700;cursor:pointer}
.model-pick:hover,.action-button:hover{border-color:#087f83;background:#e6f4f2;color:#075d67}
.model-pick[aria-pressed="true"]{border-color:#087f83;background:#087f83;color:white}
.action-button{min-height:40px;padding:9px 14px;border:0;background:var(--teal-dark);color:#fff;font-size:12px}
.action-button:hover{background:#064d55;color:#fff}.model-pick:focus-visible,.action-button:focus-visible{outline:3px solid #f0bb62;outline-offset:2px}
.billing-controls{display:flex;flex-wrap:wrap;gap:12px;margin:10px 0 12px}.compact-field{min-width:min(220px,100%);flex:0 1 250px}
.empty{padding:30px;text-align:center;color:#718292}.foot{margin-top:19px;padding:14px 2px 26px;border-top:1px solid var(--line);color:#74899a;font-size:11px;line-height:1.6}
@media(max-width:850px){.hero{padding:26px 22px}.hero-status{font-size:10px}.filters{grid-template-columns:repeat(2,minmax(0,1fr))}.content-heading{align-items:flex-start;flex-direction:column;gap:7px}.panel{padding:18px}.chart{height:275px}}
@media(max-width:560px){html{scroll-padding-top:62px}.hero{padding:22px 16px}.hero-inner{gap:11px;align-items:flex-start}.brand-mark{width:42px;height:42px;border-radius:13px;font-size:14px}.hero h1{font-size:23px}.hero .eyebrow{font-size:8px}.hero p:not(.eyebrow){font-size:11px}.hero-status{align-self:center;gap:6px;padding:7px 9px;font-size:0}.hero-status .status-dot{width:8px;height:8px}.status-separator{display:none}.nav-inner{padding:0 10px}.section-nav a{padding:11px 12px;font-size:11px}.wrap{padding:18px 13px 28px}.notice{padding:11px 12px;font-size:11px}.filters{grid-template-columns:1fr;padding:13px;gap:10px}.filters-heading{align-items:flex-start;flex-direction:column;gap:2px}.cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.card{min-height:94px;padding:13px}.card strong{font-size:18px}.card small{font-size:9px}.panel{padding:15px 12px;border-radius:13px}.chart{height:235px}.legend{gap:12px;flex-wrap:wrap}table{font-size:10px}th,td{padding:8px 9px}.compact-field{flex-basis:100%}.action-button{width:100%}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*:before,*:after{transition:none!important}}
.invoice-paper{max-width:900px;margin:17px auto 4px;overflow:hidden;border:1px solid #d8e2e7;border-radius:13px;background:#fff;box-shadow:0 12px 32px #18394b12;color:#263c4b}
.invoice-accent{height:5px;background:linear-gradient(90deg,#0b7381,#37aaa0 65%,#f0bd62)}
.invoice-head{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:22px 25px 17px;border-bottom:1px solid #e8eef1}
.invoice-brand{display:flex;align-items:center;gap:12px}.invoice-mark{display:grid;place-items:center;width:43px;height:43px;border-radius:12px;background:#e8f4f3;color:#087f83;font-size:18px;font-weight:800}
.invoice-brand h3{margin:0;color:#17364a;font-size:18px;letter-spacing:-.025em}.invoice-brand p{margin:3px 0 0;color:#718596;font-size:10px}
.invoice-stamp{text-align:right}.invoice-stamp strong{display:block;color:#146f77;font-size:11px;letter-spacing:.07em;text-transform:uppercase}.invoice-stamp span{display:inline-block;margin-top:5px;padding:4px 8px;border:1px solid #d5e8e4;border-radius:999px;background:#f2f9f7;color:#31746e;font-size:9px;font-weight:750}
.invoice-meta{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:0 25px;border-bottom:1px solid #e8eef1}
.invoice-meta-item{padding:13px 12px 13px 0}.invoice-meta-item+.invoice-meta-item{padding-left:15px;border-left:1px solid #edf1f3}
.invoice-meta-item span,.invoice-fact span{display:block;color:#8092a0;font-size:9px;font-weight:750;letter-spacing:.07em;text-transform:uppercase}
.invoice-meta-item strong{display:block;margin-top:4px;color:#294659;font-size:12px;font-variant-numeric:tabular-nums}
.invoice-facts{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:9px;padding:16px 25px}
.invoice-fact{min-width:0;padding:11px;border:1px solid #e9eff1;border-radius:9px;background:#fafcfc}
.invoice-fact strong{display:block;margin-top:5px;color:#193e51;font-size:14px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.invoice-layout{display:grid;grid-template-columns:minmax(0,1fr) 225px;gap:19px;padding:2px 25px 20px}
.invoice-table-title{margin:5px 0 9px;color:#244457;font-size:12px;font-weight:750}
.invoice-table{border:1px solid #e6edef;border-radius:9px;overflow:hidden}.invoice-table table{font-size:11px}
.invoice-table th{position:static;background:#f3f8f8;color:#557080;font-size:9px}
.invoice-table td{padding:10px 11px;color:#3c5260;white-space:normal}.invoice-table td:last-child,.invoice-table th:last-child{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.invoice-table td:nth-child(2){color:#718596;font-size:10px}.invoice-table tr:last-child td{border-bottom:0}
.invoice-summary{align-self:start;padding:15px;border:1px solid #dbe8e8;border-radius:11px;background:linear-gradient(155deg,#f5faf9,#fff)}
.invoice-summary .summary-label{color:#718596;font-size:9px;font-weight:750;letter-spacing:.07em;text-transform:uppercase}
.invoice-summary .total{display:block;margin:5px 0 13px;color:#116d73;font-size:22px;font-variant-numeric:tabular-nums;letter-spacing:-.035em}
.invoice-summary-row{display:flex;justify-content:space-between;gap:8px;padding:8px 0;border-top:1px solid #e5eeee;color:#71818d;font-size:10px}
.invoice-summary-row strong{color:#345263;font-variant-numeric:tabular-nums;text-align:right}
.invoice-match{margin-top:11px;padding:8px 9px;border-radius:8px;background:#e9f6ef;color:#25754e;font-size:10px;font-weight:700}
.invoice-match.is-warning{background:#fff4e5;color:#986011}
.invoice-foot{display:flex;justify-content:space-between;gap:14px;padding:12px 25px;border-top:1px dashed #dbe4e8;color:#80919c;font-size:9px}
.invoice-foot strong{color:#617987}
.print-invoice{width:auto;margin:0 0 0 auto}
@media(max-width:760px){.invoice-meta{grid-template-columns:repeat(2,minmax(0,1fr))}.invoice-meta-item:nth-child(3){padding-left:0;border-left:0}.invoice-layout{grid-template-columns:1fr}.invoice-summary{max-width:none}.invoice-facts{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:560px){.invoice-head{align-items:flex-start;padding:17px 14px 14px}.invoice-mark{width:37px;height:37px}.invoice-brand h3{font-size:15px}.invoice-brand p{max-width:155px;font-size:9px}.invoice-stamp strong{font-size:9px}.invoice-meta{padding:0 14px}.invoice-meta-item{padding:10px 6px 10px 0}.invoice-meta-item+.invoice-meta-item{padding-left:9px}.invoice-facts{grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;padding:12px 14px}.invoice-fact{padding:9px}.invoice-fact strong{font-size:12px}.invoice-layout{gap:12px;padding:0 14px 15px}.invoice-table table{font-size:10px}.invoice-table td{padding:8px}.invoice-summary .total{font-size:20px}.invoice-foot{padding:10px 14px;font-size:8px}}
@media print{body{background:#fff!important}.hero,.section-nav{display:none!important}.wrap{max-width:none;margin:0;padding:0}.wrap>*:not(#invoiceSection){display:none!important}#invoiceSection{margin:0;padding:0;border:0;box-shadow:none}#invoiceSection>h2,#invoiceSection>.sub{display:none}.invoice-paper{max-width:none;margin:0;border:1px solid #cbd6da;border-radius:0;box-shadow:none}.invoice-layout{grid-template-columns:minmax(0,1fr) 220px}.invoice-facts{grid-template-columns:repeat(5,minmax(0,1fr))}.print-invoice{display:none!important}}
.compact-field input{display:block;width:100%;min-height:42px;margin-top:6px;padding:9px 11px;border:1px solid #d5e0e7;border-radius:9px;background:#fbfdfe;color:#21394a;font-family:inherit;font-size:13px;font-weight:600}
.alert-list{display:grid;gap:8px;margin:12px 0 0;padding:0;list-style:none}.alert-list li{padding:10px 12px;border:1px solid #f0d7b4;border-left:4px solid #df9345;border-radius:9px;background:#fff9f0;color:#624a25;font-size:12px}.alert-list .ok{border-color:#d6e9df;border-left-color:#3a9a70;background:#f3faf6;color:#35634e}.alert-list .muted{border-color:#dce7eb;border-left-color:#8ba0ae;background:#f7fafb;color:#657b89}
</style></head><body>
<header class="hero"><div class="hero-inner"><div class="brand-mark" aria-hidden="true">SG</div><div class="hero-copy"><p class="eyebrow">ÉNERGIE · ANALYSE & PRÉVISION</p><h1>Smart Grid <span>Projet 2</span></h1><p>Prévisions à 15 minutes · comparaison des modèles · estimation mensuelle</p></div><div class="hero-status"><i class="status-dot" aria-hidden="true"></i>Dashboard local<span class="status-separator">·</span>Horizon 15 min</div></div></header>
<nav class="section-nav" aria-label="Navigation du tableau de bord"><div class="nav-inner"><a href="#historySection">Historique</a><a href="#alertsSection">Alertes</a><a href="#forecastSection">Prévisions</a><a href="#rankingSection">Classement</a><a href="#billingSection">Facturation</a><a href="#stegTariffSection">Tarifs STEG</a><a href="#invoiceSection">Facture exemple</a></div></nav>
<main class="wrap">
<div class="content-heading"><div><p class="eyebrow">VUE D’ENSEMBLE</p><h2>Suivi de la performance énergétique</h2></div><p>Explorez les prévisions, comparez les modèles et consultez les simulations de factures.</p></div>
<aside class="notice" role="note"><span class="notice-icon" aria-hidden="true">i</span><span>Les modèles sont sélectionnés selon la validation. Le segment test sert à consulter les résultats finaux. La facture est une simulation à tarif fixe simplifié, pas un calcul STEG réglementaire.</span></aside>
<section class="filters">
<div class="filters-heading"><strong>Paramètres d’analyse</strong><span>Les indicateurs et graphiques s’actualisent selon votre sélection.</span></div>
<label>Grandeur prévue<select id="target"></select></label>
<label>Modèle<select id="model"></select></label>
<label>Période d’évaluation<select id="segment"><option value="test">Test</option><option value="validation">Validation</option></select></label>
<label>Période de facturation<select id="billSegment"><option value="test">Test</option><option value="validation">Validation</option></select></label>
</section>
<section class="panel" id="historySection"><h2>Historique énergétique · EM_VIRTUAL</h2><p class="sub">Mesures historiques préparées à pas de 15 minutes. L’agrégation et la période sont indépendantes des scores de prévision.</p><div class="billing-controls"><label class="compact-field">Du<input id="historyStart" type="date"></label><label class="compact-field">Au<input id="historyEnd" type="date"></label><label class="compact-field">Agrégation<select id="historyBucket"><option value="day">Journalière</option><option value="hour">Horaire</option><option value="15min">15 minutes</option></select></label><label class="compact-field">Grandeur<select id="historyMetric"><option value="power">Puissance moyenne (kW)</option><option value="peak">Puissance maximale (kW)</option><option value="energy">Énergie active (kWh)</option></select></label></div><div class="cards"><div class="card"><span class="label">Énergie active</span><strong id="historyEnergy">—</strong><small>Sur la période sélectionnée</small></div><div class="card"><span class="label">Puissance moyenne</span><strong id="historyAveragePower">—</strong><small>Moyenne des intervalles valides</small></div><div class="card"><span class="label">Pic mesuré</span><strong id="historyPeak">—</strong><small id="historyPeakTime">—</small></div><div class="card"><span class="label">Données manquantes</span><strong id="historyMissing">—</strong><small>Intervalles sans énergie active</small></div><div class="card"><span class="label">Facteur de charge</span><strong id="historyLoadFactor">—</strong><small>Puissance moyenne / pic de demande</small></div><div class="card"><span class="label">Rampe maximale</span><strong id="historyRamp">—</strong><small>Écart entre deux intervalles consécutifs</small></div><div class="card"><span class="label">Épisodes actifs</span><strong id="historyEpisodes">—</strong><small id="historyEpisodeNote">—</small></div></div><svg id="historyChart" class="chart" role="img" aria-label="Historique énergétique agrégé"></svg></section>
<section class="panel" id="alertsSection"><h2>Alertes configurables</h2><p class="sub">Le seuil de puissance est réglable. Le seuil de facteur de puissance est un seuil d’alerte utilisateur, pas une règle tarifaire déclarée par STEG.</p><div class="billing-controls"><label class="compact-field">Seuil puissance active (kW)<input id="powerThreshold" type="number" min="0.1" step="1" value="600"></label><label class="compact-field">Seuil cos φ<input id="powerFactorThreshold" type="number" min="0.01" max="1" step="0.01" value="0.90"></label><label class="compact-field">Lecture cos φ actuelle (facultative)<input id="currentPowerFactor" type="number" min="0" max="1.1" step="0.01" placeholder="Saisir une lecture"></label></div><ul id="alertList" class="alert-list" aria-live="polite"><li class="muted">Chargement des alertes…</li></ul></section>
<section class="cards metric-cards" aria-label="Indicateurs de prévision"><div class="card"><span class="label">Erreur MAE</span><strong id="mae">—</strong><small>Erreur absolue moyenne</small></div><div class="card"><span class="label">RMSE</span><strong id="rmse">—</strong><small>Accentue les écarts importants</small></div><div class="card"><span class="label">WAPE</span><strong id="wape">—</strong><small>Erreur relative au volume mesuré</small></div><div class="card"><span class="label">R²</span><strong id="r2">—</strong><small>Qualité d’ajustement du modèle</small></div></section>
<section class="panel" id="forecastSection"><h2>Prévisions · valeurs mesurées et prédites</h2><p class="sub" id="chartSubtitle">Chargement…</p><div class="legend"><span><i class="dot"></i>Mesuré</span><span><i class="dot pred"></i>Prévu</span></div><svg id="forecastChart" class="chart" role="img" aria-label="Courbes des valeurs mesurées et prédites"></svg></section>
<section class="panel" id="rankingSection"><h2>Classement des modèles</h2><p class="sub">Classement multicritère calculé sur la validation. Choisissez un modèle pour actualiser les prévisions.</p><div class="tablewrap"><table><thead><tr><th>Rang</th><th>Modèle</th><th>MAE</th><th>RMSE</th><th>R²</th><th>WAPE</th><th>Action</th></tr></thead><tbody id="ranking"></tbody></table></div></section>
<section class="panel" id="billingSection"><h2>Simulation des factures mensuelles</h2><p class="sub" id="billSubtitle">Modèle et période sélectionnés · montants estimés en TND</p><div class="billing-controls"><label class="compact-field">Modèle de prévision<select id="billModel"></select></label><label class="compact-field">Période de facture<select id="billMonth"></select></label></div><div class="cards"><div class="card"><span class="label">Facture de référence</span><strong id="billActual">—</strong></div><div class="card"><span class="label">Facture estimée</span><strong id="billPredicted">—</strong></div><div class="card"><span class="label">Écart estimé</span><strong id="billDifference">—</strong></div><div class="card"><span class="label">Couverture des données</span><strong id="billCoverage">—</strong></div></div><button id="downloadBill" class="action-button" type="button">Télécharger la comparaison CSV</button><div class="legend"><span><i class="dot"></i>Facture de référence</span><span><i class="dot pred"></i>Facture estimée</span></div><svg id="billChart" class="chart" role="img" aria-label="Comparaison des factures mensuelles"></svg><div class="tablewrap"><table><thead><tr><th>Mois</th><th>Référence (TND)</th><th>Estimation (TND)</th><th>Écart (TND)</th><th>Couverture</th></tr></thead><tbody id="monthlyBills"></tbody></table></div></section>
<section class="panel" id="stegTariffSection"><h2>Simulation selon les tarifs MT publiés par STEG</h2><p class="sub">Barème publié à compter du 01/10/2022 · scénario indicatif, non vérifié avec le contrat du compteur. Hors coefficient K, RTI et pénalité cos φ.</p><div class="billing-controls"><label class="compact-field">Tarif<select id="stegTariff"><option value="uniforme">Uniforme · 291 mill/kWh</option><option value="postes_horaires">Postes horaires · jour / pointe soir / nuit</option></select></label><label class="compact-field">Mois simulé<select id="stegTariffMonth"></select></label></div><div class="cards"><div class="card"><span class="label">Référence · TND</span><strong id="stegBillActual">—</strong><small>Mesures réelles, couverture affichée</small></div><div class="card"><span class="label">Estimation · TND</span><strong id="stegBillPredicted">—</strong><small>Prévision du modèle sélectionné</small></div><div class="card"><span class="label">Écart financier · TND</span><strong id="stegBillDifference">—</strong><small>Estimation moins référence</small></div><div class="card"><span class="label">Couverture</span><strong id="stegBillCoverage">—</strong><small>Mois comparables retenus</small></div></div><div class="tablewrap"><table><thead><tr><th>Poste</th><th>Référence</th><th>Estimation</th><th>Unité</th></tr></thead><tbody id="stegTariffDetails"></tbody></table></div><p class="sub" id="stegTariffSource"></p></section>
<section class="panel" id="invoiceSection"><div style="display:flex;align-items:center;gap:14px"><div><h2>Facture exemple · septembre 2026</h2><p class="sub">Aperçu reconstitué à partir des données disponibles, sans coordonnées client.</p></div><button id="printInvoice" class="action-button print-invoice" type="button">Imprimer la facture</button></div><article class="invoice-paper" aria-label="Aperçu reconstitué de la facture d’énergie"><div class="invoice-accent"></div><header class="invoice-head"><div class="invoice-brand"><div class="invoice-mark" aria-hidden="true">kWh</div><div><h3>Facture d’énergie</h3><p>Reconstitution de la facture exemple · Tarif simplifié</p></div></div><div class="invoice-stamp"><strong>Document de simulation</strong><span>Reconstitution · 09/2026</span></div></header><div class="invoice-meta"><div class="invoice-meta-item"><span>Période de facturation</span><strong>Septembre 2026</strong></div><div class="invoice-meta-item"><span>Type de document</span><strong>Facture exemple</strong></div><div class="invoice-meta-item"><span>Devise</span><strong>TND</strong></div><div class="invoice-meta-item"><span>État du calcul</span><strong id="invoiceStatus">Vérification…</strong></div></div><div class="invoice-facts"><div class="invoice-fact"><span>Consommation active</span><strong id="invoiceEnergy">—</strong></div><div class="invoice-fact"><span>Puissance souscrite</span><strong id="invoiceSubscribed">—</strong></div><div class="invoice-fact"><span>Puissance maximale</span><strong id="invoicePeak">—</strong></div><div class="invoice-fact"><span>Facteur de puissance</span><strong id="invoicePowerFactor">—</strong></div><div class="invoice-fact"><span>Coefficient K</span><strong id="invoiceCoefficient">—</strong></div></div><div class="invoice-layout"><div><p class="invoice-table-title">Détail de la facture</p><div class="invoice-table"><table><thead><tr><th>Désignation</th><th>Base de calcul</th><th>Montant (TND)</th></tr></thead><tbody id="invoiceCharges"></tbody></table></div></div><aside class="invoice-summary"><span class="summary-label">Net à payer reconstitué</span><strong class="total" id="invoiceNet">—</strong><div class="invoice-summary-row"><span>Montant imprimé</span><strong id="invoicePrinted">—</strong></div><div class="invoice-summary-row"><span>Écart de calcul</span><strong id="invoiceDiff">—</strong></div><div class="invoice-match" id="invoiceMatch">Comparaison en cours…</div></aside></div><footer class="invoice-foot"><span>Document de démonstration · Ne vaut pas facture réglementaire</span><strong>Calcul indicatif en TND</strong></footer></article></section>
<p class="foot">Source : résultats CSV des étapes 4, 5 et 6. Le serveur reste accessible uniquement sur cet ordinateur (127.0.0.1).</p>
</main><script>
const $=id=>document.getElementById(id);let opts=null;
function fmt(v,d=3){if(v===null||v===undefined||!Number.isFinite(Number(v)))return '—';return Number(v).toLocaleString('fr-FR',{maximumFractionDigits:d,minimumFractionDigits:d})}
async function get(path){const r=await fetch(path);if(!r.ok)throw new Error(await r.text());return r.json()}
async function runUiAction(action){try{await action()}catch(error){$('alertList').innerHTML=`<li>Erreur lors de l’actualisation : ${esc(error.message)}</li>`}}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function draw(svgId,series,labels){const svg=$(svgId),W=Math.max(620,svg.clientWidth||900),H=300,L=58,R=18,T=14,B=35;svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.innerHTML='';if(!series.length){svg.innerHTML='<text x="50%" y="50%" text-anchor="middle" fill="#718292">Aucune donnée pour ces filtres</text>';return}
const vals=series.flatMap(s=>s.values).filter(Number.isFinite);if(!vals.length){svg.innerHTML='<text x="50%" y="50%" text-anchor="middle" fill="#718292">Aucune donnée pour ces filtres</text>';return}let lo=Math.min(...vals),hi=Math.max(...vals);if(lo===hi){lo-=1;hi+=1}const x=i=>L+(W-L-R)*i/Math.max(1,series[0].values.length-1),y=v=>T+(H-T-B)*(hi-v)/(hi-lo);const ns='http://www.w3.org/2000/svg';
for(let k=0;k<=4;k++){const yy=T+(H-T-B)*k/4,v=hi-(hi-lo)*k/4;let line=document.createElementNS(ns,'line');line.setAttribute('x1',L);line.setAttribute('x2',W-R);line.setAttribute('y1',yy);line.setAttribute('y2',yy);line.setAttribute('stroke','#e7edf2');svg.appendChild(line);let tx=document.createElementNS(ns,'text');tx.setAttribute('x',L-8);tx.setAttribute('y',yy+4);tx.setAttribute('text-anchor','end');tx.setAttribute('font-size','10');tx.setAttribute('fill','#718292');tx.textContent=fmt(v,1);svg.appendChild(tx)}
series.forEach((s,j)=>{let p=document.createElementNS(ns,'path');let d=s.values.map((v,i)=>`${i?'L':'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke',j?'#e18b43':'#168b91');p.setAttribute('stroke-width','1.7');p.setAttribute('vector-effect','non-scaling-stroke');svg.appendChild(p)});
for(let k=0;k<=4;k++){let i=Math.round((series[0].values.length-1)*k/4),tx=document.createElementNS(ns,'text');tx.setAttribute('x',x(i));tx.setAttribute('y',H-8);tx.setAttribute('text-anchor',k===0?'start':k===4?'end':'middle');tx.setAttribute('font-size','10');tx.setAttribute('fill','#718292');tx.textContent=labels[i]||'';svg.appendChild(tx)}}
function setSelect(id,values,label){$(id).innerHTML=values.map(v=>`<option value="${esc(v.value)}">${esc(v.label)}</option>`).join('')}
async function updateHistory(){const params=new URLSearchParams({start:$('historyStart').value,end:$('historyEnd').value,bucket:$('historyBucket').value,metric:$('historyMetric').value});const d=await get(`/api/history?${params}`);$('historyEnergy').textContent=fmt(d.summary.energy_kwh)+' kWh';$('historyAveragePower').textContent=fmt(d.summary.average_power_kw)+' kW';$('historyPeak').textContent=fmt(d.summary.peak_kw)+' kW';$('historyPeakTime').textContent=d.summary.peak_timestamp?d.summary.peak_timestamp.replace('T',' '):'Aucun relevé valide';$('historyMissing').textContent=fmt(d.summary.missing_pct,2)+' %';$('historyLoadFactor').textContent=fmt(d.summary.load_factor_pct,2)+' %';$('historyRamp').textContent=fmt(d.summary.max_ramp_kw_per_15min)+' kW / 15 min';$('historyEpisodes').textContent=`${d.summary.active_episodes} épisode(s)`;$('historyEpisodeNote').textContent=`Seuil ${fmt(d.summary.active_threshold_kw,2)} kW · durée max ${fmt(d.summary.longest_active_minutes,0)} min`;$('historyChart').setAttribute('aria-label',`${$('historyMetric').selectedOptions[0].text} historique`);draw('historyChart',[{values:d.values}],d.labels);await updateAlerts()}
async function updateAlerts(){const params=new URLSearchParams({start:$('historyStart').value,end:$('historyEnd').value,power_threshold:$('powerThreshold').value,pf_threshold:$('powerFactorThreshold').value,current_pf:$('currentPowerFactor').value});const d=await get(`/api/alerts?${params}`);const items=[];for(const event of d.power_events)items.push(`<li><strong>Dépassement de puissance</strong> · ${esc(event.start.replace('T',' '))} → ${esc(event.end.replace('T',' '))} · pic ${fmt(event.peak_kw)} kW · ${event.intervals} intervalle(s)`);if(d.manual_power_factor_alert)items.push(`<li><strong>Facteur de puissance faible</strong> · lecture saisie ${fmt(d.manual_power_factor,2)} sous le seuil ${fmt(d.power_factor_threshold,2)}. Cette lecture n’est pas issue de l’historique.</li>`);if(!d.power_events.length&&!d.manual_power_factor_alert)items.push(`<li class="ok">Aucun dépassement du seuil puissance (${fmt(d.power_threshold,1)} kW) sur la période.${d.current_power_factor===null?' Aucun cos φ historique : saisir une lecture actuelle pour contrôler ce seuil.':' Lecture cos φ saisie : '+fmt(d.current_power_factor,2)+'.'}</li>`);$('alertList').innerHTML=items.join('')}
async function updateRanking(){const t=$('target').value;const data=await get(`/api/ranking?target=${encodeURIComponent(t)}`);$('ranking').innerHTML=data.rows.map(r=>`<tr><td><span class="rank">${r.rang}</span></td><td>${esc(r.modele)}</td><td>${fmt(r.MAE)}</td><td>${fmt(r.RMSE)}</td><td>${fmt(r.R2)}</td><td>${fmt(r.WAPE_pct,2)} %</td><td><button class="model-pick" type="button" data-select-model="${esc(r.modele)}" aria-pressed="false">Choisir</button></td></tr>`).join('')||'<tr><td colspan="7">Aucun résultat</td></tr>';return data.rows}
async function updateForecast(){const target=$('target').value,model=$('model').value,segment=$('segment').value;const d=await get(`/api/forecast?target=${encodeURIComponent(target)}&model=${encodeURIComponent(model)}&segment=${segment}`);$('mae').textContent=fmt(d.metrics.MAE);$('rmse').textContent=fmt(d.metrics.RMSE);$('wape').textContent=fmt(d.metrics.WAPE_pct,2)+' %';$('r2').textContent=fmt(d.metrics.R2,4);$('chartSubtitle').textContent=`${d.count.toLocaleString('fr-FR')} intervalles · ${opts.targetLabels[target]} · ${model} · ${segment}`;document.querySelectorAll('.model-pick').forEach(button=>{const selected=button.dataset.selectModel===model;button.setAttribute('aria-pressed',String(selected));button.textContent=selected?'Actif':'Choisir'});draw('forecastChart',[{values:d.actual},{values:d.predicted}],d.labels)}
async function updateBill(){const seg=$('billSegment').value,previousModel=$('billModel').value,previousMonth=$('billMonth').value;const d=await get(`/api/billing?segment=${seg}&model=${encodeURIComponent(previousModel)}`);$('billSubtitle').textContent=`${d.model} · ${d.rows.length} mois avec couverture suffisante · segment ${seg} · tarif simplifié · TND`;const selected=d.models.includes(previousModel)?previousModel:d.model;$('billModel').innerHTML=d.models.map(m=>`<option value="${esc(m)}">${esc(m)}</option>`).join('');$('billModel').value=selected;const months=d.rows.map(x=>x.month);$('billMonth').innerHTML=months.map(m=>`<option value="${esc(m)}">${esc(m)}</option>`).join('')||'<option value="">Aucune période disponible</option>';if(months.includes(previousMonth))$('billMonth').value=previousMonth;else if(months.length)$('billMonth').value=months[months.length-1];draw('billChart',[{values:d.rows.map(x=>x.actual)},{values:d.rows.map(x=>x.predicted)}],months);$('monthlyBills').innerHTML=d.rows.map(x=>`<tr><td>${esc(x.month)}</td><td>${fmt(x.actual)}</td><td>${fmt(x.predicted)}</td><td>${fmt(x.predicted-x.actual)}</td><td>${fmt(x.coverage,1)} %</td></tr>`).join('')||'<tr><td colspan="5">Aucun mois avec une couverture suffisante pour cette période.</td></tr>';window.billRows=d.rows;showBillMonth();await updateStegTariff()}
async function updateStegTariff(){const tariff=$('stegTariff').value,segment=$('billSegment').value,model=$('billModel').value,previousMonth=$('stegTariffMonth').value;const params=new URLSearchParams({segment,model,tariff});const d=await get(`/api/steg-tariff?${params}`);$('stegTariffSource').textContent=d.note;const months=d.rows.map(row=>row.month);$('stegTariffMonth').innerHTML=months.map(month=>`<option value="${esc(month)}">${esc(month)}</option>`).join('')||'<option value="">Aucun mois comparable</option>';if(months.includes(previousMonth))$('stegTariffMonth').value=previousMonth;else if(months.length)$('stegTariffMonth').value=months[months.length-1];window.stegTariffRows=d.rows;showStegTariffMonth()}
function showStegTariffMonth(){const row=(window.stegTariffRows||[]).find(item=>item.month===$('stegTariffMonth').value);$('stegBillActual').textContent=row?fmt(row.actual)+' TND':'—';$('stegBillPredicted').textContent=row?fmt(row.predicted)+' TND':'—';$('stegBillDifference').textContent=row?fmt(row.predicted-row.actual)+' TND':'—';$('stegBillCoverage').textContent=row?fmt(row.coverage,1)+' %':'—';const details=row?[['Énergie active totale',row.energy_actual,row.energy_predicted,'kWh'],['Énergie jour',row.day_actual,row.day_predicted,'kWh'],['Énergie pointe soir',row.peak_actual,row.peak_predicted,'kWh'],['Énergie nuit',row.night_actual,row.night_predicted,'kWh'],['Coût énergie',row.energy_charge_actual,row.energy_charge_predicted,'TND'],['Redevance puissance',row.power_charge_actual,row.power_charge_predicted,'TND'],['Surtaxe municipale',row.municipal_actual,row.municipal_predicted,'TND'],['TVA',row.vat_actual,row.vat_predicted,'TND']]:[];$('stegTariffDetails').innerHTML=details.map(([label,actual,predicted,unit])=>`<tr><td>${esc(label)}</td><td>${fmt(actual)}</td><td>${fmt(predicted)}</td><td>${unit}</td></tr>`).join('')||'<tr><td colspan="4">Aucun mois complet comparable pour ce modèle et ce tarif.</td></tr>'}
function showBillMonth(){const row=(window.billRows||[]).find(x=>x.month===$('billMonth').value);$('billActual').textContent=row?fmt(row.actual)+' TND':'—';$('billPredicted').textContent=row?fmt(row.predicted)+' TND':'—';$('billDifference').textContent=row?fmt(row.predicted-row.actual)+' TND':'—';$('billCoverage').textContent=row?fmt(row.coverage,1)+' %':'—'}
function downloadBillsCsv(){const rows=window.billRows||[];if(!rows.length)return;const model=$('billModel').value,segment=$('billSegment').value,selectedMonth=$('billMonth').value;const q=v=>`"${String(v).replaceAll('"','""')}"`;const lines=[['segment','modele','periode_selectionnee','mois','facture_reference_TND','facture_estimee_TND','ecart_estimation_TND','couverture_pct'].join(';'),...rows.map(r=>[q(segment),q(model),r.month===selectedMonth?'oui':'non',q(r.month),r.actual.toFixed(3),r.predicted.toFixed(3),(r.predicted-r.actual).toFixed(3),r.coverage.toFixed(2)].join(';'))];const blob=new Blob(['\uFEFF'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=`factures_${segment}_${model}_${selectedMonth||'comparaison'}.csv`;document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(a.href)}
async function updateInvoice(){const d=await get('/api/invoice'),values=Object.fromEntries(d.rows.map(row=>[row.element,row.value]));const energy=values['Consommation active'],rate=values['Prix unitaire actif'],amount=energy*rate/1000;const fields=[['invoiceSubscribed','Puissance souscrite','kW'],['invoicePeak','Puissance maximale appelée','kW'],['invoicePowerFactor','Facteur de puissance cos phi',''],['invoiceCoefficient','Coefficient K','']];$('invoiceEnergy').textContent=fmt(energy,0)+' kWh';for(const [id,key,unit] of fields){$(id).textContent=fmt(values[key],key==='Facteur de puissance cos phi'?2:3)+(unit?' '+unit:'')}const charges=[['Énergie active',`${fmt(energy,0)} kWh × ${fmt(rate,0)} millimes/kWh`,amount],['Bonification énergie','Crédit appliqué',values['Bonification']],['Prime de puissance','Puissance souscrite',values['Prime de puissance']],['TVA sur consommation','19 %',values['TVA consommation']],['TVA sur redevance','19 %',values['TVA redevance']],['Contribution RTI','Contribution fixe',values['Contribution RTI']],['Surtaxe municipale','10 millimes/kWh',values['Surtaxe municipale']]];$('invoiceCharges').innerHTML=charges.map(([label,detail,value])=>`<tr><td>${esc(label)}</td><td>${esc(detail)}</td><td>${fmt(value)}</td></tr>`).join('');$('invoiceNet').textContent=fmt(d.net)+' TND';$('invoicePrinted').textContent=fmt(d.printed)+' TND';$('invoiceDiff').textContent=fmt(d.difference)+' TND';const matches=d.difference!==null&&Math.abs(d.difference)<0.001;$('invoiceStatus').textContent=matches?'Montants concordants':'À vérifier';$('invoiceMatch').textContent=matches?'Le total reconstitué correspond au montant imprimé.':'Un écart est présent entre les deux montants.';$('invoiceMatch').classList.toggle('is-warning',!matches)}
async function targetChanged(){const rows=await updateRanking();if(rows.length){$('model').value=rows[0].modele}await updateForecast()}
async function init(){opts=await get('/api/options');const historyOptions=await get('/api/history-options');$('historyStart').value=historyOptions.start;$('historyEnd').value=historyOptions.end;setSelect('target',opts.targets.map(x=>({value:x.id,label:x.name})));setSelect('model',opts.models.map(x=>({value:x,label:x})));$('target').addEventListener('change',targetChanged);$('model').addEventListener('change',updateForecast);$('segment').addEventListener('change',updateForecast);$('billSegment').addEventListener('change',()=>runUiAction(updateBill));$('billModel').addEventListener('change',()=>runUiAction(updateBill));$('billMonth').addEventListener('change',showBillMonth);$('stegTariff').addEventListener('change',()=>runUiAction(updateStegTariff));$('stegTariffMonth').addEventListener('change',showStegTariffMonth);$('downloadBill').addEventListener('click',downloadBillsCsv);$('printInvoice').addEventListener('click',()=>window.print());['historyStart','historyEnd','historyBucket','historyMetric'].forEach(id=>$(id).addEventListener('change',()=>runUiAction(updateHistory)));['powerThreshold','powerFactorThreshold','currentPowerFactor'].forEach(id=>$(id).addEventListener('change',()=>runUiAction(updateAlerts)));$('ranking').addEventListener('click',event=>{const button=event.target.closest('button[data-select-model]');if(!button)return;$('model').value=button.dataset.selectModel;updateForecast();$('model').focus()});await targetChanged();await updateBill();await updateInvoice();await updateHistory()}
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


def load_history_cache():
    global HISTORY_CACHE
    if HISTORY_CACHE is not None:
        return HISTORY_CACHE
    rows = []
    for row in read_rows(HISTORY_PATH):
        try:
            timestamp = datetime.fromisoformat(row["timestamp"])
        except (KeyError, ValueError) as exc:
            raise ValueError(f"Horodatage historique invalide : {row.get('timestamp', '')}") from exc
        energy = number(row.get("energie_active_kwh"))
        average_power = number(row.get("puissance_moyenne_kw_intervalle"))
        if average_power is None and energy is not None:
            average_power = energy * 4
        rows.append((
            timestamp,
            energy,
            average_power,
            number(row.get("puissance_active_max_kw")),
        ))
    if not rows:
        raise ValueError(f"Aucune mesure historique dans {HISTORY_PATH}")
    HISTORY_CACHE = rows
    return HISTORY_CACHE


def history_options():
    rows = load_history_cache()
    return {"start": rows[0][0].date().isoformat(), "end": rows[-1][0].date().isoformat()}


def _history_range(start, end):
    rows = load_history_cache()
    first, last = rows[0][0].date(), rows[-1][0].date()
    try:
        start_date = date.fromisoformat(start) if start else first
        end_date = date.fromisoformat(end) if end else last
    except ValueError as exc:
        raise ValueError("La période doit utiliser le format AAAA-MM-JJ.") from exc
    if start_date > end_date:
        raise ValueError("La date de début doit précéder ou égaler la date de fin.")
    return [row for row in rows if start_date <= row[0].date() <= end_date]


def history(start="", end="", bucket="day", metric="power"):
    if bucket not in ("15min", "hour", "day"):
        raise ValueError("Agrégation non prise en charge.")
    if metric not in ("energy", "power", "peak"):
        raise ValueError("Grandeur historique non prise en charge.")
    selected = _history_range(start, end)
    if not selected:
        return {"summary": {"count": 0, "energy_kwh": 0.0, "average_power_kw": None,
                            "peak_kw": None, "peak_timestamp": None, "missing_pct": 100.0,
                            "load_factor_pct": None, "max_ramp_kw_per_15min": None,
                            "active_episodes": 0, "active_threshold_kw": 0.5,
                            "longest_active_minutes": 0},
                "labels": [], "values": []}

    total_energy = sum(row[1] for row in selected if row[1] is not None)
    valid_energy_count = sum(row[1] is not None for row in selected)
    valid_power = [row[2] for row in selected if row[2] is not None]
    valid_peaks = [(row[3], row[0]) for row in selected if row[3] is not None]
    peak_kw, peak_timestamp = max(valid_peaks, default=(None, None), key=lambda item: item[0] or -math.inf)
    average_power_kw = sum(valid_power) / len(valid_power) if valid_power else None
    active_threshold = max(0.5, max(valid_power, default=0.0) * 0.01)
    active_episode_lengths = []
    current_episode = 0
    previous_timestamp = None
    previous_power = None
    max_ramp = None
    for timestamp, _, average_power, _ in selected:
        consecutive = (
            previous_timestamp is not None
            and timestamp - previous_timestamp == timedelta(minutes=15)
        )
        if average_power is None or (previous_timestamp is not None and not consecutive):
            if current_episode:
                active_episode_lengths.append(current_episode)
                current_episode = 0
            previous_power = None
        if average_power is not None and consecutive and previous_power is not None:
            ramp = abs(average_power - previous_power)
            max_ramp = ramp if max_ramp is None else max(max_ramp, ramp)
        if average_power is not None and average_power > active_threshold:
            current_episode += 1
        elif current_episode:
            active_episode_lengths.append(current_episode)
            current_episode = 0
        previous_timestamp = timestamp
        previous_power = average_power
    if current_episode:
        active_episode_lengths.append(current_episode)

    groups = {}
    for timestamp, energy, average_power, peak in selected:
        if bucket == "15min":
            key = timestamp.replace(second=0, microsecond=0)
        elif bucket == "hour":
            key = timestamp.replace(minute=0, second=0, microsecond=0)
        else:
            key = timestamp.date()
        group = groups.setdefault(key, {
            "energy": 0.0, "energy_count": 0, "power": 0.0, "power_count": 0,
            "peak": None, "intervals": 0,
        })
        group["intervals"] += 1
        if energy is not None:
            group["energy"] += energy
            group["energy_count"] += 1
        if average_power is not None:
            group["power"] += average_power
            group["power_count"] += 1
        if peak is not None and (group["peak"] is None or peak > group["peak"]):
            group["peak"] = peak

    ordered = sorted(groups.items())
    stride = max(1, math.ceil(len(ordered) / MAX_HISTORY_POINTS))
    labels, values = [], []
    for offset in range(0, len(ordered), stride):
        chunk = ordered[offset:offset + stride]
        if metric == "energy":
            count = sum(group["energy_count"] for _, group in chunk)
            value = sum(group["energy"] for _, group in chunk) if count else None
        elif metric == "power":
            count = sum(group["power_count"] for _, group in chunk)
            value = sum(group["power"] for _, group in chunk) / count if count else None
        else:
            peaks = [group["peak"] for _, group in chunk if group["peak"] is not None]
            value = max(peaks) if peaks else None
        if value is not None:
            key = chunk[0][0]
            labels.append(key.strftime("%Y-%m-%d %H:%M") if isinstance(key, datetime) else key.isoformat())
            values.append(value)

    return {
        "summary": {
            "count": len(selected),
            "energy_kwh": total_energy,
            "average_power_kw": average_power_kw,
            "peak_kw": peak_kw,
            "peak_timestamp": peak_timestamp.isoformat() if peak_timestamp else None,
            "missing_pct": 100 * (len(selected) - valid_energy_count) / len(selected),
            "load_factor_pct": (
                100 * average_power_kw / peak_kw
                if average_power_kw is not None and peak_kw is not None and peak_kw > 0 else None
            ),
            "max_ramp_kw_per_15min": max_ramp,
            "active_episodes": len(active_episode_lengths),
            "active_threshold_kw": active_threshold,
            "longest_active_minutes": max(active_episode_lengths, default=0) * 15,
        },
        "labels": labels,
        "values": values,
    }


def alerts(start="", end="", power_threshold="600", pf_threshold="0.90", current_pf=""):
    threshold = number(power_threshold)
    pf_limit = number(pf_threshold)
    pf_value = number(current_pf) if current_pf else None
    if threshold is None or threshold <= 0:
        raise ValueError("Le seuil de puissance doit être supérieur à zéro.")
    if pf_limit is None or not 0 < pf_limit <= 1:
        raise ValueError("Le seuil cos φ doit être compris entre 0 et 1.")
    if current_pf and (pf_value is None or not 0 <= pf_value <= 1.1):
        raise ValueError("La lecture cos φ doit être comprise entre 0 et 1,1.")

    events = []
    current = []

    def finish_event():
        if current:
            events.append({
                "start": current[0][0].isoformat(),
                "end": current[-1][0].isoformat(),
                "peak_kw": max(item[1] for item in current),
                "intervals": len(current),
            })
            current.clear()

    for timestamp, _, _, peak in _history_range(start, end):
        if peak is None or peak <= threshold:
            finish_event()
            continue
        if current and timestamp - current[-1][0] != timedelta(minutes=15):
            finish_event()
        current.append((timestamp, peak))
    finish_event()

    return {
        "power_threshold": threshold,
        "power_events": events[:50],
        "power_event_count": len(events),
        "power_factor_threshold": pf_limit,
        "current_power_factor": pf_value,
        "manual_power_factor": pf_value,
        "manual_power_factor_alert": pf_value is not None and pf_value < pf_limit,
        "power_factor_history_available": False,
    }


def load_forecast_cache():
    """Read the large predictions file once, then serve dashboard filters from memory."""
    global FORECAST_CACHE
    if FORECAST_CACHE is not None:
        return FORECAST_CACHE

    groups = {}
    model_names = set()
    primary_model_names = set()
    stride = max(1, math.ceil(20000 / MAX_POINTS))
    prediction_paths = (
        BENCH / "predictions_tous_modeles.csv",
        BENCH / "predictions_familles_complementaires.csv",
    )
    for prediction_path in prediction_paths:
        if not prediction_path.exists():
            if prediction_path.name == "predictions_tous_modeles.csv":
                raise FileNotFoundError(f"Résultats de prédiction absents : {prediction_path}")
            continue
        for row in read_rows(prediction_path):
            model_name = row["modele"]
            if (prediction_path.name == "predictions_familles_complementaires.csv"
                    and model_name in primary_model_names):
                continue
            if prediction_path.name == "predictions_tous_modeles.csv":
                primary_model_names.add(model_name)
            model_names.add(model_name)
            y, p = number(row["valeur_reelle"]), number(row["valeur_predite"])
            if y is None or p is None:
                continue
            key = (row["cible"], model_name, row["segment"])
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


def tariff_billing(segment, model, tariff):
    if segment not in ("validation", "test"):
        raise ValueError("Segment de facturation non valide.")
    if tariff not in ("uniforme", "postes_horaires"):
        raise ValueError("Tarif publié non pris en charge.")
    rows = []
    for row in read_rows(BILLING / "simulation_factures_tarifs_steg.csv"):
        if (row["segment"] != segment or row["modele"] != model or row["tarif"] != tariff
                or row["couverture_tarif_suffisante"] != "oui"):
            continue
        rows.append({
            "month": row["mois"],
            "coverage": 100 * (number(row["couverture_pct"]) or 0.0),
            "actual": number(row["facture_reelle_tnd"]),
            "predicted": number(row["facture_predite_tnd"]),
            "energy_actual": number(row["energie_reelle_kwh"]),
            "energy_predicted": number(row["energie_predite_kwh"]),
            "day_actual": number(row["energie_jour_reelle_kwh"]),
            "day_predicted": number(row["energie_jour_predite_kwh"]),
            "peak_actual": number(row["energie_pointe_soir_reelle_kwh"]),
            "peak_predicted": number(row["energie_pointe_soir_predite_kwh"]),
            "night_actual": number(row["energie_nuit_reelle_kwh"]),
            "night_predicted": number(row["energie_nuit_predite_kwh"]),
            "energy_charge_actual": number(row["cout_energie_reel_tnd"]),
            "energy_charge_predicted": number(row["cout_energie_predit_tnd"]),
            "power_charge_actual": number(row["redevance_puissance_reelle_tnd"]),
            "power_charge_predicted": number(row["redevance_puissance_predite_tnd"]),
            "municipal_actual": number(row["surtaxe_municipale_reelle_tnd"]),
            "municipal_predicted": number(row["surtaxe_municipale_predite_tnd"]),
            "vat_actual": number(row["tva_reelle_tnd"]),
            "vat_predicted": number(row["tva_predite_tnd"]),
        })
    config = json.loads(TARIFF_CONFIG_PATH.read_text(encoding="utf-8"))
    note = " · ".join((
        config["source_note"],
        config["three_period_schedule"]["note"],
        config["contract_assumptions"]["note"],
        "Pénalité cos φ non calculée.",
    ))
    return {"segment": segment, "model": model, "tariff": tariff, "rows": rows, "note": note}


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
            elif url.path == "/api/history-options":
                data = history_options()
            elif url.path == "/api/history":
                data = history(q.get("start", [""])[0], q.get("end", [""])[0],
                               q.get("bucket", ["day"])[0], q.get("metric", ["power"])[0])
            elif url.path == "/api/alerts":
                data = alerts(q.get("start", [""])[0], q.get("end", [""])[0],
                              q.get("power_threshold", ["600"])[0],
                              q.get("pf_threshold", ["0.90"])[0],
                              q.get("current_pf", [""])[0])
            elif url.path == "/api/ranking":
                data = ranking(q.get("target", [""])[0])
            elif url.path == "/api/forecast":
                data = forecast(q.get("target", [""])[0], q.get("model", [""])[0], q.get("segment", ["test"])[0])
            elif url.path == "/api/billing":
                data = billing(q.get("segment", ["test"])[0], q.get("model", [""])[0])
            elif url.path == "/api/steg-tariff":
                data = tariff_billing(q.get("segment", ["test"])[0],
                                      q.get("model", [""])[0],
                                      q.get("tariff", ["uniforme"])[0])
            elif url.path == "/api/invoice":
                data = invoice()
            else:
                return self.send(404, "text/plain; charset=utf-8", "Introuvable")
            return self.send(200, "application/json; charset=utf-8", json.dumps(data, ensure_ascii=False, allow_nan=False))
        except ValueError as exc:
            return self.send(400, "text/plain; charset=utf-8", f"Paramètre invalide : {exc}")
        except (OSError, KeyError) as exc:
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
