# Synthèse finale — Projet 2 : prévision énergétique et estimation de facturation

## Objectif et périmètre

Le projet analyse les mesures du compteur agrégé `EM_VIRTUAL`, prévoit quatre grandeurs à 15 minutes et compare plusieurs modèles. La nouvelle source contient 817 fichiers CSV, 153 797 horodatages uniques et couvre la période du 1er juin 2022 au 1er décembre 2026. Elle concerne un compteur principal, pas des séries individuelles pour chaque consommateur.

## Étapes réalisées

1. **Préparation SINERT** — lecture des nouveaux exports, conversion des index cumulatifs en consommations par intervalle et contrôle des doublons. 908 doublons ont été écartés ; 4 028 créneaux manquants ont été ajoutés à la grille régulière de 15 minutes.
2. **Traitement et analyse** — préparation sans imputation des créneaux absents et calcul des profils temporels. L'énergie active moyenne observée est de 15,863 kWh par intervalle ; la pointe active est de 332,14 kW, le 6 juin 2026.
3. **Variables** — jeu supervisé de 147 000 exemples, avec 27 variables explicatives et quatre cibles. Chaque ligne utilise les informations disponibles à `t` pour prévoir `t+15 min`.
4. **Benchmark** — découpage chronologique : entraînement jusqu'au 31 décembre 2024 (82 975 lignes), validation du 1er janvier au 30 juin 2025 (17 347) et test à partir du 1er juillet 2025 (46 678). Huit approches ont été comparées : six modèles appris et deux références temporelles.
5. **Facturation** — reconstitution de la facture exemple et simulation de factures mensuelles avec un tarif fixe simplifié.
6. **Évaluation multicritère** — choix des modèles à partir de la validation uniquement ; les résultats de test servent à l'évaluation finale.

## Résultats de prévision sur test

| Grandeur prédite | Modèle choisi sur validation | MAE test | R² test |
|---|---|---:|---:|
| Énergie active (kWh) | ExtraTrees | 1,624 kWh | 0,933 |
| Énergie réactive (kvarh) | LightGBM | 0,944 kvarh | 0,870 |
| Puissance active maximale (kW) | HistGradientBoosting | 2,036 kW | 0,987 |
| Puissance apparente maximale (kVA) | ExtraTrees | 2,423 kVA | 0,988 |

Le classement global multicritère sur validation place HistGradientBoosting en tête (score 0,370), puis RandomForest (0,381) et XGBoost (0,464). Les modèles retenus diffèrent selon la grandeur prédite.

## Résultats de facturation

La reconstitution de la facture exemple retrouve le net imprimé de **38 881,993 TND**, avec un écart de **0,000 TND** après arrondi au millime.

Dans le scénario tarifaire simplifié, la persistance a une MAE de facture de **2,017 TND sur 6 mois de validation** et **3,808 TND sur 13 mois de test**. La précision d'un total mensuel n'est pas la même mesure que l'erreur de prévision à chaque intervalle.

## Limites

- Les mesures manquantes restent des trous dans le traitement et l'analyse ; les exemples incomplets sont retirés du jeu supervisé.
- Le fuseau horaire n'est pas précisé dans les exports ; les horodatages sont conservés tels qu'ils sont fournis.
- Les résultats concernent un seul compteur agrégé et un horizon de 15 minutes.
- La facture de septembre 2026 se trouve maintenant dans la période mesurée. Elle sert à calibrer le scénario tarifaire, donc elle ne constitue pas une validation indépendante de la facture.
- Le barème fixe de 0,291 TND/kWh et les autres paramètres ne reproduisent pas toute la tarification STEG ; le montant simulé est indicatif.
- Le classement dépend des pondérations choisies. Les proxys de complexité ne sont pas strictement équivalents entre familles de modèles.

## Fichiers de référence

- Phase 1 : `PHASE1_RESULTATS/rapport_phase1.md`
- Traitement : `PHASE2_ETAPE1_TRAITEMENT/bilan_etape1.md`
- Analyse : `PHASE2_ETAPE2_ANALYSE/bilan_etape2.md`
- Variables : `PHASE2_ETAPE3_VARIABLES/bilan_etape3.md`
- Benchmark : `PHASE2_ETAPE4_RANDOM_FOREST/bilan_comparaison.md`
- Facturation : `PHASE2_ETAPE5_FACTURATION/bilan_etape5.md`
- Évaluation : `PHASE2_ETAPE6_EVALUATION/bilan_etape6.md`
- Tableau de bord : `PHASE2_ETAPE8_DASHBOARD/README.md`
