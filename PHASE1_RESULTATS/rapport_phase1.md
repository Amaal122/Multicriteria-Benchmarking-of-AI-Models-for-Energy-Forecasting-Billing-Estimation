# Phase 1 — préparation et analyse des données SINERT

## Source et qualité
<<<<<<< HEAD
- Fichiers CSV lus : 838; lignes horodatées lues : 158662; lignes mal formées ignorées : 0; horodatages uniques : 157730; doublons écartés : 932.
- Période observée : 2022-06-01T00:00:00 à 2026-12-01T00:00:00. Pas attendu : 15 min. Fuseau horaire non précisé dans les exports; les heures sont conservées telles qu'enregistrées.
- Compteur étudié : EM_VIRTUAL (compteur principal). Les index cumulatifs kWh et kvarh sont convertis en différences entre relevés successifs; les remises à zéro et les intervalles hors pas attendu sont laissés manquants.
- Valeurs manquantes avant imputation : {"energy_kwh":3209,"reactive_kvarh":3209,"kw":3147,"kva":3147}. Imputations par interpolation temporelle sur des trous de 1 à 4 intervalles seulement : 232. Manquants après : {"energy_kwh":3154,"reactive_kvarh":3154,"kw":3086,"kva":3086}. Les anomalies ne sont pas supprimées sans preuve; les valeurs de puissance négatives et les consommations négatives sont invalidées.
- Les périodes de vacances universitaires ne sont pas fournies; elles ne sont donc pas étiquetées. La comparaison par saisons utilise les saisons météorologiques usuelles (hémisphère Nord).

## Résultats comportementaux
- Énergie active totale sur les intervalles valides : 2432274.45 kWh. Agrégats journalier, hebdomadaire, mensuel et annuel dans les fichiers CSV dédiés.
- Creux : 1.500 kWh par intervalle (6.000 kW moyen), le 2023-03-25T07:15:00.
- Pointe de demande : 332.140 kW le 2026-06-06T10:45:00; puissance apparente maximale observée : 352.480 kVA.
- Puissance moyenne (énergie d'intervalle × 4) : 62.941 kW; écart-type : 38.267 kW; variance : 1464.386 kW². Moyenne par jour ouvré : 66.980 kW; week-end : 52.831 kW.
- Seuil d'activation utilisé : puissance moyenne > 3.524 kW (max de 0,5 kW et 1 % de la puissance moyenne maximale). Épisodes observés : 36.
- Moyenne par saison (kW) : Hiver 39.913 (n=34612); Printemps 41.553 (n=35198); Ete 87.775 (n=41313); Automne 74.996 (n=43453).
=======
- Fichiers CSV lus : 817; lignes horodatées lues : 154705; lignes mal formées ignorées : 0; horodatages uniques : 153797; doublons écartés : 908.
- Période observée : 2022-06-01T00:00:00 à 2026-12-01T00:00:00. Pas attendu : 15 min. Fuseau horaire non précisé dans les exports; les heures sont conservées telles qu'enregistrées.
- Compteur étudié : EM_VIRTUAL (compteur principal). Les index cumulatifs kWh et kvarh sont convertis en différences entre relevés successifs; les remises à zéro et les intervalles hors pas attendu sont laissés manquants.
- Valeurs manquantes avant imputation : {"energy_kwh":3215,"reactive_kvarh":3215,"kw":3150,"kva":3150}. Imputations par interpolation temporelle sur des trous de 1 à 4 intervalles seulement : 244. Manquants après : {"energy_kwh":3154,"reactive_kvarh":3154,"kw":3089,"kva":3089}. Les anomalies ne sont pas supprimées sans preuve; les valeurs de puissance négatives et les consommations négatives sont invalidées.
- Les périodes de vacances universitaires ne sont pas fournies; elles ne sont donc pas étiquetées. La comparaison par saisons utilise les saisons météorologiques usuelles (hémisphère Nord).

## Résultats comportementaux
- Énergie active totale sur les intervalles valides : 2389688.45 kWh. Agrégats journalier, hebdomadaire, mensuel et annuel dans les fichiers CSV dédiés.
- Creux : 1.500 kWh par intervalle (6.000 kW moyen), le 2023-03-25T07:15:00.
- Pointe de demande : 332.140 kW le 2026-06-06T10:45:00; puissance apparente maximale observée : 352.480 kVA.
- Puissance moyenne (énergie d'intervalle × 4) : 63.453 kW; écart-type : 38.509 kW; variance : 1482.968 kW². Moyenne par jour ouvré : 67.570 kW; week-end : 53.172 kW.
- Seuil d'activation utilisé : puissance moyenne > 3.524 kW (max de 0,5 kW et 1 % de la puissance moyenne maximale). Épisodes observés : 36.
- Moyenne par saison (kW) : Hiver 39.913 (n=34612); Printemps 41.050 (n=33951); Ete 87.775 (n=41313); Automne 77.448 (n=40767).
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

## Structure apprentissage
- `fenetres_7jours_pas15min.csv` est en format long : `window_id`, `timestamp` et 11 variables. Chaque fenêtre complète comporte 672 lignes (7 × 96) et les fenêtres sont non chevauchantes, alignées au lundi 00:00. Les semaines avec valeurs manquantes ou pas temporel incomplet sont omises.
- Les variables calendrier sont sin/cos heure, jour de semaine et jour de l’année, plus un indicateur week-end.

## Visualisation
- `tableau_de_bord.html` contient des graphiques SVG des consommations mensuelles et moyennes horaires.