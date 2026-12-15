const fs = require('fs');
const path = require('path');

// Accept an alternate local source folder without editing the processing logic.
const defaultRoot = path.join(__dirname, 'SINERT_DATA_CONCENTRATOR');
const alternateRoot = path.join(__dirname, 'SINERT_DATA_CONCENTRATOR (1)', 'SINERT_DATA_CONCENTRATOR');
const root = path.resolve(process.argv[2] || process.env.SINERT_DATA_DIR || (fs.existsSync(defaultRoot) ? defaultRoot : alternateRoot));
const out = path.join(__dirname, 'PHASE1_RESULTATS');
fs.mkdirSync(out, { recursive: true });

function listCsv(dir) {
  let all = [];
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, ent.name);
    if (ent.isDirectory()) all = all.concat(listCsv(p));
    else if (/\.csv$/i.test(ent.name)) all.push(p);
  }
  return all;
}
const extraRoot = process.env.SINERT_EXTRA_SOURCE;
const files = listCsv(root).concat(extraRoot ? listCsv(path.resolve(extraRoot)) : []).sort();
if (!files.length) throw new Error(`Aucun CSV trouvé dans ${root}`);
const rows = new Map();
let malformed = 0, parsed = 0;
for (const file of files) {
  const text = fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '');
  const lines = text.split(/\r?\n/);
  if (!lines[0]) continue;
  const headers = lines[0].split(';').map(s => s.trim());
  const ix = {
    date: headers.findIndex(x => x === 'Date'), time: headers.findIndex(x => x === 'Time'),
    energy: headers.findIndex(x => x === 'EM_VIRTUAL kWh (kWh) [ABS]'),
    reactive: headers.findIndex(x => x === 'EM_VIRTUAL kvarh (kvarh) [ABS]'),
    kw: headers.findIndex(x => x === 'EM_VIRTUAL kW dmd (kW) [MAX]'),
    kva: headers.findIndex(x => x === 'EM_VIRTUAL kVA dmd (kVA) [MAX]'),
  };
  if (Object.values(ix).some(v => v < 0)) throw new Error(`Colonnes requises absentes: ${file}`);
  for (let n = 1; n < lines.length; n++) {
    if (!lines[n].trim()) continue;
    const a = lines[n].split(';');
    const d = a[ix.date]?.trim(), t = a[ix.time]?.trim();
    const m = /^(\d{2})-(\d{2})-(\d{4})$/.exec(d || '');
    const tm = /^(\d{2}):(\d{2})(?::\d{2})?$/.exec(t || '');
    if (!m || !tm) { malformed++; continue; }
    const stamp = new Date(Date.UTC(+m[3], +m[2]-1, +m[1], +tm[1], +tm[2]));
    if (!Number.isFinite(stamp.getTime())) { malformed++; continue; }
    const key = stamp.toISOString();
    const num = i => { const v = a[i]?.trim().replace(',', '.'); const x = Number(v); return !v || v === '---' || !Number.isFinite(x) ? null : x; };
    const rec = { ts: stamp, energy: num(ix.energy), reactive: num(ix.reactive), kw: num(ix.kw), kva: num(ix.kva) };
    const old = rows.get(key);
    if (!old || (old.energy == null && rec.energy != null)) rows.set(key, rec);
    parsed++;
  }
}
let data = [...rows.values()].sort((a,b)=>a.ts-b.ts);
const duplicateCount = parsed - malformed - data.length;

// Convert cumulative meter registers to interval use; a negative delta is a register reset/invalid reading.
for (let i=0;i<data.length;i++) {
  const cur=data[i], prev=data[i-1];
  cur.energy_kwh = i && prev.energy!=null && cur.energy!=null ? cur.energy-prev.energy : null;
  cur.reactive_kvarh = i && prev.reactive!=null && cur.reactive!=null ? cur.reactive-prev.reactive : null;
  if (cur.energy_kwh != null && (cur.energy_kwh < 0 || (i && cur.ts-prev.ts !== 900000))) cur.energy_kwh=null;
  if (cur.reactive_kvarh != null && (cur.reactive_kvarh < 0 || (i && cur.ts-prev.ts !== 900000))) cur.reactive_kvarh=null;
  if (cur.kw != null && cur.kw < 0) cur.kw=null;
  if (cur.kva != null && cur.kva < 0) cur.kva=null;
}
const rawMissing = Object.fromEntries(['energy_kwh','reactive_kvarh','kw','kva'].map(k=>[k,data.filter(r=>r[k]==null).length]));
// Fill only short gaps (up to 4 consecutive 15-minute points); longer outages remain missing.
let imputed=0;
for (const k of ['energy_kwh','reactive_kvarh','kw','kva']) {
  let i=0;
  while(i<data.length){ if(data[i][k]!=null){i++;continue;} let j=i; while(j<data.length&&data[j][k]==null)j++;
    const len=j-i;
    if(len<=4&&i>0&&j<data.length&&(data[i].ts-data[i-1].ts===900000)&&(data[j].ts-data[j-1].ts===900000)) {
      const left=data[i-1][k],right=data[j][k];
      if(left!=null&&right!=null) for(let q=0;q<len;q++){data[i+q][k]=left+(right-left)*(q+1)/(len+1);imputed++;}
    }
    i=j;
  }
}
const missAfter=Object.fromEntries(['energy_kwh','reactive_kvarh','kw','kva'].map(k=>[k,data.filter(r=>r[k]==null).length]));
function features(r) {
  const d=r.ts, hour=d.getUTCHours()+d.getUTCMinutes()/60, dow=(d.getUTCDay()+6)%7, doy=Math.floor((Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-Date.UTC(d.getUTCFullYear(),0,1))/86400000);
  return [r.energy_kwh,r.reactive_kvarh,r.kw,r.kva,Math.sin(2*Math.PI*hour/24),Math.cos(2*Math.PI*hour/24),Math.sin(2*Math.PI*dow/7),Math.cos(2*Math.PI*dow/7),Math.sin(2*Math.PI*doy/(new Date(Date.UTC(d.getUTCFullYear()+1,0,1))-Date.UTC(d.getUTCFullYear(),0,1))*86400000),Math.cos(2*Math.PI*doy/((Date.UTC(d.getUTCFullYear()+1,0,1)-Date.UTC(d.getUTCFullYear(),0,1))/86400000)),dow>=5?1:0];
}
// Correct year-cycle fields explicitly (the expression above is kept simple and deterministic).
function f11(r){const d=r.ts,h=d.getUTCHours()+d.getUTCMinutes()/60,dow=(d.getUTCDay()+6)%7,y=d.getUTCFullYear(),day=Math.floor((Date.UTC(y,d.getUTCMonth(),d.getUTCDate())-Date.UTC(y,0,1))/86400000),days=(Date.UTC(y+1,0,1)-Date.UTC(y,0,1))/86400000;return [r.energy_kwh,r.reactive_kvarh,r.kw,r.kva,Math.sin(2*Math.PI*h/24),Math.cos(2*Math.PI*h/24),Math.sin(2*Math.PI*dow/7),Math.cos(2*Math.PI*dow/7),Math.sin(2*Math.PI*day/days),Math.cos(2*Math.PI*day/days),dow>=5?1:0];}
const featureNames=['energie_active_kwh','energie_reactive_kvarh','puissance_active_max_kw','puissance_apparente_max_kva','heure_sin','heure_cos','jour_semaine_sin','jour_semaine_cos','jour_annee_sin','jour_annee_cos','weekend'];
function csvLine(a){return a.map(v=>v==null?'':String(v)).join(';');}
function localStamp(d){return d.toISOString().slice(0,19);}
const cleanHeader=['timestamp','energie_active_kwh','energie_reactive_kvarh','puissance_active_max_kw','puissance_apparente_max_kva','puissance_moyenne_kw_intervalle',...featureNames.slice(4)];
const clean=[cleanHeader.join(';')];
for(const r of data) clean.push(csvLine([localStamp(r.ts),r.energy_kwh,r.reactive_kvarh,r.kw,r.kva,r.energy_kwh==null?null:r.energy_kwh*4,...f11(r).slice(4)]));
fs.writeFileSync(path.join(out,'serie_15min_nettoyee.csv'),clean.join('\n'),'utf8');

const daily=new Map();
for(const r of data){const day=r.ts.toISOString().slice(0,10);if(!daily.has(day))daily.set(day,{day,energy:0,reactive:0,n:0,peak:null});const x=daily.get(day);if(r.energy_kwh!=null){x.energy+=r.energy_kwh;x.n++;}if(r.reactive_kvarh!=null)x.reactive+=r.reactive_kvarh;if(r.kw!=null)x.peak=x.peak==null?r.kw:Math.max(x.peak,r.kw);}
const days=[...daily.values()].sort((a,b)=>a.day.localeCompare(b.day));
function groupBy(fn){const m=new Map();for(const x of days){const k=fn(x);if(!m.has(k))m.set(k,{periode:k,jours:0,energie_kwh:0,puissance_max_kw:null});const g=m.get(k);g.jours++;g.energie_kwh+=x.energy;if(x.peak!=null)g.puissance_max_kw=g.puissance_max_kw==null?x.peak:Math.max(g.puissance_max_kw,x.peak);}return [...m.values()].sort((a,b)=>String(a.periode).localeCompare(String(b.periode)));}
for(const [name,fn] of [['journalier',x=>x.day],['hebdomadaire',x=>{const d=new Date(x.day+'T00:00:00Z'),dow=(d.getUTCDay()+6)%7;d.setUTCDate(d.getUTCDate()-dow);return d.toISOString().slice(0,10)}],['mensuel',x=>x.day.slice(0,7)],['annuel',x=>x.day.slice(0,4)]]){
 const vals=groupBy(fn);fs.writeFileSync(path.join(out,`consommation_${name}.csv`),'periode;jours;energie_kwh;puissance_max_kw\n'+vals.map(v=>csvLine([v.periode,v.jours,v.energie_kwh,v.puissance_max_kw])).join('\n'),'utf8');
}
fs.writeFileSync(path.join(out,'serie_journaliere.csv'),'date;energie_active_kwh;energie_reactive_kvarh;puissance_pointe_kw;nombre_intervalles_valides\n'+days.map(x=>csvLine([x.day,x.energy,x.reactive,x.peak,x.n])).join('\n'),'utf8');

<<<<<<< HEAD
const validEnergy=data.filter(r=>r.energy_kwh!=null), min=validEnergy.reduce((a,b)=>b.energy_kwh<a.energy_kwh?b:a,validEnergy[0]), max=data.filter(r=>r.kw!=null).reduce((a,b)=>b.kw>a.kw?b:a,data.find(r=>r.kw!=null)), maxKva=data.reduce((value,r)=>r.kva==null?value:Math.max(value,r.kva),0);
const means=Array.from({length:7},()=>({sum:0,n:0}));for(const r of data){if(r.energy_kwh!=null){const dow=(r.ts.getUTCDay()+6)%7;means[dow].sum+=r.energy_kwh*4;means[dow].n++;}}
const weekday=(means[0].sum+means[1].sum+means[2].sum+means[3].sum+means[4].sum)/(means[0].n+means[1].n+means[2].n+means[3].n+means[4].n||1), weekend=(means[5].sum+means[6].sum)/(means[5].n+means[6].n||1);
const byHour=Array.from({length:24},()=>({sum:0,n:0}));for(const r of data)if(r.energy_kwh!=null){const h=r.ts.getUTCHours();byHour[h].sum+=r.energy_kwh*4;byHour[h].n++;}
const meansPower=validEnergy.map(r=>r.energy_kwh*4), avg=meansPower.reduce((a,b)=>a+b,0)/(meansPower.length||1), variance=meansPower.reduce((a,b)=>a+(b-avg)**2,0)/(meansPower.length||1), sd=Math.sqrt(variance), maxPower=meansPower.reduce((max,value)=>Math.max(max,value),0), threshold=Math.max(0.5,0.01*maxPower);
=======
const validEnergy=data.filter(r=>r.energy_kwh!=null), min=validEnergy.reduce((a,b)=>b.energy_kwh<a.energy_kwh?b:a,validEnergy[0]), max=data.filter(r=>r.kw!=null).reduce((a,b)=>b.kw>a.kw?b:a,data.find(r=>r.kw!=null));
const maxKva=data.reduce((best,r)=>r.kva!=null&&r.kva>best?r.kva:best,0);
const means=Array.from({length:7},()=>({sum:0,n:0}));for(const r of data){if(r.energy_kwh!=null){const dow=(r.ts.getUTCDay()+6)%7;means[dow].sum+=r.energy_kwh*4;means[dow].n++;}}
const weekday=(means[0].sum+means[1].sum+means[2].sum+means[3].sum+means[4].sum)/(means[0].n+means[1].n+means[2].n+means[3].n+means[4].n||1), weekend=(means[5].sum+means[6].sum)/(means[5].n+means[6].n||1);
const byHour=Array.from({length:24},()=>({sum:0,n:0}));for(const r of data)if(r.energy_kwh!=null){const h=r.ts.getUTCHours();byHour[h].sum+=r.energy_kwh*4;byHour[h].n++;}
const meansPower=validEnergy.map(r=>r.energy_kwh*4), avg=meansPower.reduce((a,b)=>a+b,0)/(meansPower.length||1), variance=meansPower.reduce((a,b)=>a+(b-avg)**2,0)/(meansPower.length||1), sd=Math.sqrt(variance), maxMeanPower=meansPower.reduce((best,value)=>Math.max(best,value),0), threshold=Math.max(0.5,0.01*maxMeanPower);
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb
let active=[],start=null,last=null;for(const r of data){const p=r.energy_kwh==null?null:r.energy_kwh*4;if(p!=null&&p>threshold){if(!start)start=r.ts;last=r.ts;}else if(start){active.push([start,last]);start=null;}}if(start)active.push([start,last]);
const monthly=groupBy(x=>x.day.slice(0,7));
const seasons={Hiver:[11,0,1],Printemps:[2,3,4],Ete:[5,6,7],Automne:[8,9,10]}, seasonRows=[];
for(const [s,months] of Object.entries(seasons)){const selected=data.filter(r=>months.includes(r.ts.getUTCMonth())&&r.energy_kwh!=null);seasonRows.push([s,selected.length?selected.reduce((a,r)=>a+r.energy_kwh*4,0)/selected.length:null,selected.length]);}
const report=[
'# Phase 1 — préparation et analyse des données SINERT','',
`## Source et qualité`,`- Fichiers CSV lus : ${files.length}; lignes horodatées lues : ${parsed-malformed}; lignes mal formées ignorées : ${malformed}; horodatages uniques : ${data.length}; doublons écartés : ${duplicateCount}.`,
`- Période observée : ${data[0]?localStamp(data[0].ts):'—'} à ${data.length?localStamp(data.at(-1).ts):'—'}. Pas attendu : 15 min. Fuseau horaire non précisé dans les exports; les heures sont conservées telles qu'enregistrées.`,
'- Compteur étudié : EM_VIRTUAL (compteur principal). Les index cumulatifs kWh et kvarh sont convertis en différences entre relevés successifs; les remises à zéro et les intervalles hors pas attendu sont laissés manquants.',
`- Valeurs manquantes avant imputation : ${JSON.stringify(rawMissing)}. Imputations par interpolation temporelle sur des trous de 1 à 4 intervalles seulement : ${imputed}. Manquants après : ${JSON.stringify(missAfter)}. Les anomalies ne sont pas supprimées sans preuve; les valeurs de puissance négatives et les consommations négatives sont invalidées.`,
'- Les périodes de vacances universitaires ne sont pas fournies; elles ne sont donc pas étiquetées. La comparaison par saisons utilise les saisons météorologiques usuelles (hémisphère Nord).', '',
'## Résultats comportementaux',
`- Énergie active totale sur les intervalles valides : ${validEnergy.reduce((a,r)=>a+r.energy_kwh,0).toFixed(2)} kWh. Agrégats journalier, hebdomadaire, mensuel et annuel dans les fichiers CSV dédiés.`,
`- Creux : ${min?.energy_kwh.toFixed(3)} kWh par intervalle (${(min?.energy_kwh*4).toFixed(3)} kW moyen), le ${min?localStamp(min.ts):'—'}.`,
`- Pointe de demande : ${max?.kw.toFixed(3)} kW le ${max?localStamp(max.ts):'—'}; puissance apparente maximale observée : ${maxKva.toFixed(3)} kVA.`,
`- Puissance moyenne (énergie d'intervalle × 4) : ${avg.toFixed(3)} kW; écart-type : ${sd.toFixed(3)} kW; variance : ${variance.toFixed(3)} kW². Moyenne par jour ouvré : ${weekday.toFixed(3)} kW; week-end : ${weekend.toFixed(3)} kW.`,
`- Seuil d'activation utilisé : puissance moyenne > ${threshold.toFixed(3)} kW (max de 0,5 kW et 1 % de la puissance moyenne maximale). Épisodes observés : ${active.length}.`,
`- Moyenne par saison (kW) : ${seasonRows.map(x=>`${x[0]} ${x[1]==null?'—':x[1].toFixed(3)} (n=${x[2]})`).join('; ')}.`,
'', '## Structure apprentissage',
'- `fenetres_7jours_pas15min.csv` est en format long : `window_id`, `timestamp` et 11 variables. Chaque fenêtre complète comporte 672 lignes (7 × 96) et les fenêtres sont non chevauchantes, alignées au lundi 00:00. Les semaines avec valeurs manquantes ou pas temporel incomplet sont omises.',
'- Les variables calendrier sont sin/cos heure, jour de semaine et jour de l’année, plus un indicateur week-end.','',
'## Visualisation','- `tableau_de_bord.html` contient des graphiques SVG des consommations mensuelles et moyennes horaires.'
].join('\n');
fs.writeFileSync(path.join(out,'rapport_phase1.md'),report,'utf8');

// Build complete, non-overlapping calendar weeks only.
const byTs=new Map(data.map(r=>[r.ts.getTime(),r]));const windows=[];let wid=0;
const firstDay=new Date(data[0].ts);firstDay.setUTCHours(0,0,0,0);firstDay.setUTCDate(firstDay.getUTCDate()+((8-firstDay.getUTCDay())%7));
for(let t=firstDay.getTime();t+672*900000<=data.at(-1).ts.getTime()+900000;t+=672*900000){const seq=[];let ok=true;for(let q=0;q<672;q++){const r=byTs.get(t+q*900000);if(!r||['energy_kwh','reactive_kvarh','kw','kva'].some(k=>r[k]==null)){ok=false;break;}seq.push(r);}if(ok){wid++;for(const r of seq)windows.push([wid,localStamp(r.ts),...f11(r)]);}}
fs.writeFileSync(path.join(out,'fenetres_7jours_pas15min.csv'),'window_id;timestamp;'+featureNames.join(';')+'\n'+windows.map(csvLine).join('\n'),'utf8');

function svgBars(title,labels,values,color){const W=900,H=360,L=65,R=20,T=40,B=75,maxv=Math.max(...values.filter(Number.isFinite),1),bw=(W-L-R)/values.length;let s=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><rect width="100%" height="100%" fill="white"/><text x="${L}" y="25" font-family="Arial" font-size="18" font-weight="bold">${title}</text><line x1="${L}" y1="${H-B}" x2="${W-R}" y2="${H-B}" stroke="#555"/>`;
 values.forEach((v,i)=>{const h=(v/maxv)*(H-T-B);const x=L+i*bw+2,y=H-B-h;s+=`<rect x="${x}" y="${y}" width="${Math.max(1,bw-4)}" height="${h}" fill="${color}"/><text x="${x+(bw-4)/2}" y="${H-B+15}" text-anchor="middle" font-family="Arial" font-size="9" transform="rotate(45 ${x+(bw-4)/2} ${H-B+15})">${labels[i]}</text>`;});return s+'</svg>';}
const monthValues=monthly.map(x=>x.energie_kwh),monthLabels=monthly.map(x=>x.periode);const hourMeans=byHour.map(x=>x.n?x.sum/x.n:0);
const html=`<!doctype html><html lang="fr"><meta charset="utf-8"><title>Phase 1 SINERT</title><style>body{font:16px Arial;max-width:1000px;margin:30px auto;color:#222}svg{max-width:100%;height:auto;margin:10px 0 30px} .card{padding:12px;border:1px solid #ddd;border-radius:8px;margin:12px 0}</style><h1>Phase 1 — données SINERT</h1><p>${files.length} fichiers sources, ${data.length} horodatages uniques, pas de 15 minutes.</p><div class="card">${svgBars('Énergie active mensuelle (kWh)',monthLabels,monthValues,'#247ba0')}</div><div class="card">${svgBars('Puissance moyenne selon l’heure (kW)',Array.from({length:24},(_,i)=>String(i).padStart(2,'0')+':00'),hourMeans,'#70c1b3')}</div><p>Voir <a href="rapport_phase1.md">le rapport détaillé</a> et les CSV produits.</p></html>`;
fs.writeFileSync(path.join(out,'tableau_de_bord.html'),html,'utf8');
console.log(JSON.stringify({files:files.length,parsed:parsed-malformed,unique:data.length,duplicates:duplicateCount,malformed,imputed,missingAfter:missAfter,windows:wid,output:out},null,2));
