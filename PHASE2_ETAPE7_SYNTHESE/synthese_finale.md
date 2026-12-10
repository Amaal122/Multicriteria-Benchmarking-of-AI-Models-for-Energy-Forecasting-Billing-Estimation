# Synthèse finale — Projet 2 : prévision de la consommation et estimation de facturation

## 1. Objectif et périmètre

Le projet exploite les mesures du compteur agrégé `EM_VIRTUAL` pour analyser la consommation électrique, prévoir quatre grandeurs à un horizon de 15 minutes et estimer l'effet des prévisions sur une facture mensuelle simplifiée. Les traitements et expérimentations sont réalisés en Python.

Le périmètre est celui d'un seul compteur et d'une série disponible du 1er juin 2022 au 1er février 2026. La facture STEG de septembre 2026 sert uniquement d'exemple pour reconstituer une facture et calibrer des paramètres tarifaires ; elle n'appartient pas à la période mesurée.

## 2. Étapes réalisées

1. **Préparation des données** — tri chronologique, vérification des dates, suppression des doublons éventuels et création d'une grille régulière de 15 minutes, sans imputation des mesures absentes. Résultat : 122 981 horodatages source valides, 5 756 créneaux absents ajoutés à la grille.
2. **Analyse exploratoire** — statistiques descriptives et profils par heure, jour de semaine et saison. L'énergie active moyenne est de 15,120 kWh par intervalle valide ; la pointe active observée est de 290,25 kW.
3. **Variables de prédiction** — construction de 27 variables explicatives fondées sur les mesures courantes et retardées, ainsi que le calendrier. Le jeu final contient 117 246 exemples complets et quatre cibles.
4. **Benchmark Python** — séparation chronologique : entraînement jusqu'au 31 décembre 2024 (82 975 lignes), validation du 1er janvier au 30 juin 2025 (17 347), test après le 30 juin 2025 (16 924). Comparaison de deux références temporelles, Random Forest, Extra Trees, HistGradientBoosting, XGBoost, LightGBM et SVR.
5. **Facturation** — reconstitution de la facture exemple, puis simulation mensuelle à partir des prévisions d'énergie active avec un tarif fixe simplifié.
6. **Évaluation multicritère** — choix des modèles par cible avec les résultats de validation ; le test est utilisé ensuite comme estimation finale et non pour choisir les modèles.

## 3. Résultats principaux

### Prévision à 15 minutes

| Grandeur prédite | Modèle retenu sur validation | MAE sur test | R² sur test |
|---|---|---:|---:|
| Énergie active (kWh) | ExtraTrees | 1,327 kWh | 0,953 |
| Énergie réactive (kvarh) | LightGBM | 0,615 kvarh | 0,906 |
| Puissance active maximale (kW) | HistGradientBoosting | 1,689 kW | 0,994 |
| Puissance apparente maximale (kVA) | ExtraTrees | 2,146 kVA | 0,992 |

Le classement global multicritère, selon les pondérations décrites à l'étape 6, place HistGradientBoosting en première position (score 0,370), suivi de RandomForest (0,381) puis XGBoost (0,464). Ce classement synthétique n'annule pas le choix spécifique par cible : le meilleur modèle varie selon la grandeur à prédire.

### Estimation de facturation

La reconstitution de la facture de septembre 2026 retrouve le net à payer imprimé : **38 881,993 TND**, avec un écart de 0,000 TND au millime après arrondi.

Dans le scénario simplifié de facturation, la persistance est la meilleure sur validation : MAE de **2,017 TND** sur six mois complets. Son MAE est de **2,918 TND** sur les cinq mois complets comparables du test. Cela diffère du classement des prévisions par intervalle : un modèle peut mieux prédire chaque intervalle sans mieux conserver le total mensuel agrégé.

## 4. Conclusion

Le projet fournit une chaîne reproductible en Python allant des données de mesure à la comparaison des prévisions et à une estimation indicative de facturation. Les modèles d'arbres et de boosting obtiennent de bons scores sur les grandeurs de puissance et d'énergie, tandis que la méthode de persistance est particulièrement efficace pour préserver les totaux mensuels dans la période évaluée.

Pour un usage de prévision à 15 minutes, utiliser les modèles retenus individuellement par cible. Pour une estimation de facture mensuelle dans le scénario actuel, utiliser la persistance comme référence de comparaison, en conservant les hypothèses tarifaires explicitement visibles.

## 5. Limites et précautions

- Les données contiennent des absences ; aucune valeur manquante n'a été imputée. Les exemples incomplets sont écartés lors de la création du jeu supervisé.
- Le fuseau horaire de la série n'est pas documenté ; les variables calendaires suivent les horodatages tels qu'ils sont fournis.
- Le benchmark porte sur un seul compteur, un horizon de 15 minutes et les périodes temporelles indiquées. Les scores peuvent évoluer sur d'autres périodes ou compteurs.
- Le tarif de 0,291 TND/kWh et les paramètres de simulation ne constituent pas le barème STEG complet. La facture jointe ne donne pas assez de détails sur les tranches horaires, les saisons tarifaires et certaines pénalités.
- Les montants mensuels sont extrapolés lorsque la couverture des mesures est suffisante ; cette estimation suppose que les périodes manquantes ressemblent aux périodes observées.
- Les scores de complexité du classement sont des proxys qui ne sont pas strictement équivalents entre familles de modèles. Le score global dépend également des poids choisis.

## 6. Fichiers de référence

- Préparation : `PHASE2_ETAPE1_TRAITEMENT/bilan_etape1.md`
- Analyse : `PHASE2_ETAPE2_ANALYSE/bilan_etape2.md` et ses visualisations HTML
- Variables : `PHASE2_ETAPE3_VARIABLES/bilan_etape3.md` et `dictionnaire_variables.csv`
- Benchmark : `PHASE2_ETAPE4_RANDOM_FOREST/bilan_comparaison.md`, métriques et prédictions CSV
- Facturation : `PHASE2_ETAPE5_FACTURATION/bilan_etape5.md` et résultats CSV
- Évaluation multicritère : `PHASE2_ETAPE6_EVALUATION/bilan_etape6.md` et classements CSV

La synthèse reprend les résultats déjà calculés ; elle ne réentraîne pas les modèles.
