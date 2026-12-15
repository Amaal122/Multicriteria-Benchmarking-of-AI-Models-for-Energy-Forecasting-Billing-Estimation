# Synthèse finale — Projet 2 : prévision de la consommation et estimation de facturation

## 1. Objectif et périmètre

Le projet exploite les mesures du compteur agrégé `EM_VIRTUAL` pour analyser la consommation électrique, prévoir quatre grandeurs à un horizon de 15 minutes et estimer l'effet des prévisions sur une facture mensuelle simplifiée. Les traitements et expérimentations sont réalisés en Python.

Le périmètre est celui d'un seul compteur et d'une série mesurée du 1er juin 2022 au 30 novembre 2026 à 23:45. Un horodatage vide au 1er décembre 2026 ne constitue pas une mesure exploitable. La période de test s'étend de juillet 2025 à novembre 2026. La facture STEG de septembre 2026 sert à reconstituer un exemple ; elle n'est pas la facture de référence utilisée pour évaluer les prévisions.

## 2. Étapes réalisées

1. **Préparation des données** — consolidation de 817 CSV et 21 classeurs Excel, dédoublonnage et grille régulière de 15 minutes. Résultat : 157 730 horodatages uniques, 95 créneaux source absents ajoutés à la grille et 232 interpolations de trous courts en phase 1 ; aucune autre imputation en phase 2.
2. **Analyse exploratoire** — statistiques descriptives et profils par heure, jour de semaine et saison. L'énergie active valide totalise 2 389 688,45 kWh ; la pointe active observée est de 332,14 kW.
3. **Variables de prédiction** — construction de 27 variables explicatives fondées sur les mesures courantes et retardées, ainsi que le calendrier. Le jeu final contient 152 447 exemples et quatre cibles.
4. **Benchmark Python** — séparation chronologique : entraînement jusqu'au 31 décembre 2024 (86 527 lignes), validation du 1er janvier au 30 juin 2025 (17 347), test du 1er juillet 2025 au 30 novembre 2026 (48 573). Dix modèles sont comparés : références Persistance et Persistance_24h, Ridge, MLP, RandomForest, ExtraTrees, HistGradientBoosting, SVR_RBF_2000, XGBoost et LightGBM.
5. **Facturation** — reconstitution de la facture exemple, puis simulation mensuelle à partir des prévisions d'énergie active avec un tarif fixe simplifié.
6. **Évaluation multicritère** — choix des modèles par cible avec les résultats de validation ; le test est utilisé ensuite comme estimation finale et non pour choisir les modèles.

## 3. Résultats principaux

### Prévision à 15 minutes

| Grandeur prédite | Modèle retenu sur validation | MAE sur test | R² sur test |
|---|---|---:|---:|
| Énergie active (kWh) | ExtraTrees | 1,670 kWh | 0,929 |
| Énergie réactive (kvarh) | HistGradientBoosting | 0,966 kvarh | 0,866 |
| Puissance active maximale (kW) | Ridge | 1,801 kW | 0,988 |
| Puissance apparente maximale (kVA) | Ridge | 2,099 kVA | 0,986 |

Le classement global multicritère sur validation place Ridge en première position (score 0,284), suivi de HistGradientBoosting (0,368), LightGBM (0,412), RandomForest (0,457) et Persistance (0,483). Ce classement n'annule pas le choix spécifique par cible : le meilleur modèle varie selon la grandeur à prédire.

### Estimation de facturation

La reconstitution de la facture de septembre 2026 retrouve le net à payer imprimé : **38 881,993 TND**, avec un écart de 0,000 TND au millime après arrondi.

Dans le scénario simplifié de facturation, la persistance est la meilleure sur validation : MAE de **2,017 TND** sur six mois complets. Son MAE est de **4,023 TND** sur quinze mois complets comparables du test. Les mois de septembre et octobre 2026 ont une couverture inférieure à 95 % et sont exclus de la comparaison des factures complètes. Cela diffère du classement des prévisions par intervalle : un modèle peut mieux prédire chaque intervalle sans mieux conserver le total mensuel agrégé.

## 4. Conclusion

Le projet fournit une chaîne reproductible allant des données de mesure CSV/XLSX à la comparaison des prévisions et à une estimation indicative de facturation. Les modèles retenus varient selon la grandeur ; la méthode de persistance préserve particulièrement bien les totaux mensuels dans la période évaluée.

Pour un usage de prévision à 15 minutes, utiliser les modèles retenus individuellement par cible. Pour une estimation de facture mensuelle dans le scénario actuel, utiliser la persistance comme référence de comparaison, en conservant les hypothèses tarifaires explicitement visibles.

## 5. Limites et précautions

- Les données contiennent des absences ; seules 232 valeurs de trous courts sont interpolées en phase 1. Les exemples incomplets restants sont écartés lors de la création du jeu supervisé.
- Le fuseau horaire de la série n'est pas documenté ; les variables calendaires suivent les horodatages tels qu'ils sont fournis.
- Le benchmark porte sur un seul compteur, un horizon de 15 minutes et les périodes temporelles indiquées. Les scores peuvent évoluer sur d'autres périodes ou compteurs.
- Le tarif simplifié de 0,291 TND/kWh et les scénarios STEG publiés ne constituent pas le contrat du compteur. La facture exemple ne donne pas assez de détails sur les tranches horaires, les saisons tarifaires et certaines pénalités.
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
