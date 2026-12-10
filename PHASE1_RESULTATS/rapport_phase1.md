# Phase 1 — préparation et analyse des données SINERT

## Source et qualité
- Fichiers CSV lus : 670; lignes horodatées lues : 126718; lignes mal formées ignorées : 0; horodatages uniques : 122981; doublons écartés : 3737.
- Période observée : 2022-06-01T00:00:00 à 2026-02-01T00:00:00. Pas attendu : 15 min. Fuseau horaire non précisé dans les exports; les heures sont conservées telles qu'enregistrées.
- Compteur étudié : EM_VIRTUAL (compteur principal). Les index cumulatifs kWh et kvarh sont convertis en différences entre relevés successifs; les remises à zéro et les intervalles hors pas attendu sont laissés manquants.
- Valeurs manquantes avant imputation : {"energy_kwh":2871,"reactive_kvarh":2871,"kw":2836,"kva":2836}. Imputations par interpolation temporelle sur des trous de 1 à 4 intervalles seulement : 174. Manquants après : {"energy_kwh":2827,"reactive_kvarh":2827,"kw":2793,"kva":2793}. Les anomalies ne sont pas supprimées sans preuve; les valeurs de puissance négatives et les consommations négatives sont invalidées.
- Les périodes de vacances universitaires ne sont pas fournies; elles ne sont donc pas étiquetées. La comparaison par saisons utilise les saisons météorologiques usuelles (hémisphère Nord).

## Résultats comportementaux
- Énergie active totale sur les intervalles valides : 1816746.00 kWh. Agrégats journalier, hebdomadaire, mensuel et annuel dans les fichiers CSV dédiés.
- Creux : 1.500 kWh par intervalle (6.000 kW moyen), le 2023-03-25T07:15:00.
- Pointe de demande : 290.250 kW le 2025-09-01T14:30:00; puissance apparente maximale observée : 301.170 kVA.
- Puissance moyenne (énergie d'intervalle × 4) : 60.481 kW; écart-type : 36.543 kW; variance : 1335.404 kW². Moyenne par jour ouvré : 64.458 kW; week-end : 50.484 kW.
- Seuil d'activation utilisé : puissance moyenne > 2.928 kW (max de 0,5 kW et 1 % de la puissance moyenne maximale). Épisodes observés : 15.
- Moyenne par saison (kW) : Hiver 38.363 (n=31937); Printemps 37.637 (n=26401); Ete 86.923 (n=29598); Automne 76.832 (n=32218).

## Structure apprentissage
- `fenetres_7jours_pas15min.csv` est en format long : `window_id`, `timestamp` et 11 variables. Chaque fenêtre complète comporte 672 lignes (7 × 96) et les fenêtres sont non chevauchantes, alignées au lundi 00:00. Les semaines avec valeurs manquantes ou pas temporel incomplet sont omises.
- Les variables calendrier sont sin/cos heure, jour de semaine et jour de l’année, plus un indicateur week-end.

## Visualisation
- `tableau_de_bord.html` contient des graphiques SVG des consommations mensuelles et moyennes horaires.