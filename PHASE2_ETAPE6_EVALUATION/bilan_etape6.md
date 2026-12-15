# Étape 6 — Évaluation multicritère des modèles

## Méthode

Le classement et les choix sont construits uniquement avec les résultats de validation. Le test n’est consulté qu’après les choix, pour présenter l’estimation finale. Les métriques de grandeurs différentes sont d’abord classées à l’intérieur de chaque cible ; leurs unités ne sont donc jamais additionnées directement.

Le score combine des rangs normalisés (0 = meilleur modèle observé sur le critère) avec les poids suivants : MAE 18 %, RMSE 14 %, WAPE 14 %, R² 14 %, MAPE 5 %, erreur relative de pointe 15 %, MAE de facture 10 %, temps d’entraînement 5 %, proxy du nombre de paramètres appris 5 %. Le critère financier utilise le scénario STEG publié « postes horaires » (non contractuel), choisi uniquement sur validation. Pour les pics, le score utilise l’écart absolu entre les maxima prédits et réels pour les demandes active et apparente. Pour MAPE, les cibles nulles sont exclues comme au benchmark.

## Classement global sur validation

| Rang | Modèle | Score global (plus bas = meilleur) | MAE facture validation (TND) | Temps moyen apprentissage (s) | Paramètres proxy |
|---:|---|---:|---:|---:|---:|
<<<<<<< HEAD
| 1 | Ridge | 0,284 | 48,899 | 0,05 | 28 |
| 2 | HistGradientBoosting | 0,368 | 79,110 | 4,04 | 6 100 |
| 3 | LightGBM | 0,412 | 98,738 | 0,47 | 7 320 |
| 4 | RandomForest | 0,457 | 88,453 | 10,37 | 972 718 |
| 5 | Persistance | 0,483 | 3,166 | 0,00 | 0 |
| 6 | ExtraTrees | 0,538 | 107,532 | 3,11 | 1 548 795 |
| 7 | XGBoost | 0,565 | 100,393 | 0,79 | 13 848 |
| 8 | MLP | 0,611 | 426,419 | 2,45 | 3 905 |
| 9 | Persistance_24h | 0,613 | 203,472 | 0,00 | 0 |
| 10 | SVR_RBF_2000 | 0,670 | 133,757 | 0,44 | 49 391 |
=======
| 1 | HistGradientBoosting | 0,370 | 73,389 | 1,61 | 6 100 |
| 2 | RandomForest | 0,381 | 99,499 | 20,67 | 976 978 |
| 3 | XGBoost | 0,464 | 97,198 | 2,67 | 13 702 |
| 4 | Persistance | 0,475 | 2,017 | 0,00 | 0 |
| 5 | LightGBM | 0,509 | 112,027 | 1,72 | 7 320 |
| 6 | ExtraTrees | 0,555 | 123,426 | 7,83 | 1 556 058 |
| 7 | SVR_RBF_2000 | 0,619 | 72,856 | 0,96 | 49 657 |
| 8 | Persistance_24h | 0,628 | 206,153 | 0,00 | 0 |
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

### Modèle choisi par cible

| Cible | Choix multicritère sur validation | Score MAE (validation) | Score test (information finale) |
|---|---|---:|---:|
<<<<<<< HEAD
| Énergie active (kWh) | ExtraTrees | MAE 0,708 | MAE 1,670 ; R² 0,929 |
| Énergie réactive (kvarh) | HistGradientBoosting | MAE 0,307 | MAE 0,966 ; R² 0,866 |
| Puissance active maximale (kW) | Ridge | MAE 1,183 | MAE 1,801 ; R² 0,988 |
| Puissance apparente maximale (kVA) | Ridge | MAE 1,376 | MAE 2,099 ; R² 0,986 |
=======
| Énergie active (kWh) | ExtraTrees | MAE 0,720 | MAE 1,624 ; R² 0,933 |
| Énergie réactive (kvarh) | LightGBM | MAE 0,311 | MAE 0,944 ; R² 0,870 |
| Puissance active maximale (kW) | HistGradientBoosting | MAE 1,313 | MAE 2,036 ; R² 0,987 |
| Puissance apparente maximale (kVA) | ExtraTrees | MAE 1,824 | MAE 2,423 ; R² 0,988 |
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

## Tableau détaillé par cible (validation)

### Énergie active (kWh)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | ExtraTrees | 0,048 | 0,708 | 1,398 | 0,958 | 5,489% | 1,886% |
| 2 | LightGBM | 0,198 | 0,731 | 1,398 | 0,958 | 5,670% | 3,035% |
| 3 | RandomForest | 0,255 | 0,718 | 1,408 | 0,957 | 5,572% | 3,778% |
| 4 | HistGradientBoosting | 0,279 | 0,731 | 1,408 | 0,958 | 5,669% | 2,475% |
| 5 | XGBoost | 0,332 | 0,732 | 1,406 | 0,958 | 5,678% | 0,463% |
| 6 | Ridge | 0,556 | 0,762 | 1,419 | 0,957 | 5,913% | 3,920% |
| 7 | SVR_RBF_2000 | 0,667 | 0,781 | 1,487 | 0,953 | 6,058% | 14,181% |
| 8 | MLP | 0,786 | 0,965 | 1,657 | 0,941 | 7,485% | 0,133% |
| 9 | Persistance | 0,880 | 1,022 | 2,129 | 0,903 | 7,927% | 0,000% |
| 10 | Persistance_24h | 1,000 | 2,033 | 3,497 | 0,738 | 15,764% | 0,000% |

### Énergie réactive (kvarh)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | HistGradientBoosting | 0,000 | 0,307 | 0,774 | 0,904 | 25,766% | 6,528% |
| 2 | LightGBM | 0,168 | 0,320 | 0,790 | 0,900 | 26,877% | 5,973% |
| 3 | XGBoost | 0,191 | 0,323 | 0,789 | 0,900 | 27,180% | 5,673% |
| 4 | Ridge | 0,371 | 0,369 | 0,815 | 0,893 | 31,052% | 6,129% |
| 5 | RandomForest | 0,455 | 0,342 | 0,835 | 0,888 | 28,748% | 5,826% |
| 6 | MLP | 0,545 | 0,382 | 0,831 | 0,889 | 32,105% | 6,592% |
| 7 | ExtraTrees | 0,621 | 0,373 | 0,868 | 0,879 | 31,360% | 4,794% |
| 8 | SVR_RBF_2000 | 0,761 | 0,398 | 0,875 | 0,877 | 33,434% | 15,594% |
| 9 | Persistance | 0,889 | 0,509 | 1,321 | 0,719 | 42,782% | 0,000% |
| 10 | Persistance_24h | 1,000 | 0,549 | 1,486 | 0,644 | 46,165% | 0,000% |

### Puissance active maximale (kW)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Ridge | 0,042 | 1,183 | 2,318 | 0,993 | 2,293% | 0,509% |
| 2 | LightGBM | 0,215 | 1,349 | 2,661 | 0,991 | 2,617% | 1,454% |
| 3 | HistGradientBoosting | 0,347 | 1,352 | 2,688 | 0,990 | 2,622% | 3,478% |
| 4 | XGBoost | 0,417 | 1,396 | 2,779 | 0,990 | 2,707% | 1,805% |
| 5 | RandomForest | 0,472 | 1,432 | 2,873 | 0,989 | 2,777% | 0,946% |
| 6 | ExtraTrees | 0,507 | 1,434 | 2,926 | 0,989 | 2,781% | 0,563% |
| 7 | MLP | 0,676 | 2,174 | 3,428 | 0,984 | 4,217% | 0,849% |
| 8 | Persistance | 0,733 | 4,047 | 8,569 | 0,902 | 7,849% | 0,000% |
| 9 | SVR_RBF_2000 | 0,768 | 1,961 | 4,495 | 0,973 | 3,802% | 28,693% |
| 10 | Persistance_24h | 0,823 | 8,148 | 14,030 | 0,736 | 15,802% | 0,000% |

### Puissance apparente maximale (kVA)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Ridge | 0,146 | 1,376 | 2,584 | 0,991 | 2,448% | 0,730% |
| 2 | XGBoost | 0,336 | 1,917 | 3,216 | 0,985 | 3,413% | 0,299% |
| 3 | ExtraTrees | 0,339 | 1,815 | 3,337 | 0,984 | 3,230% | 0,444% |
| 4 | RandomForest | 0,374 | 1,816 | 3,409 | 0,984 | 3,232% | 0,268% |
| 5 | HistGradientBoosting | 0,411 | 1,998 | 3,135 | 0,986 | 3,556% | 2,573% |
| 6 | LightGBM | 0,436 | 2,125 | 3,273 | 0,985 | 3,782% | 0,212% |
| 7 | MLP | 0,642 | 3,446 | 4,396 | 0,973 | 6,134% | 0,020% |
| 8 | Persistance | 0,726 | 4,344 | 9,470 | 0,873 | 7,733% | 0,000% |
| 9 | SVR_RBF_2000 | 0,768 | 2,693 | 4,975 | 0,965 | 4,794% | 29,009% |
| 10 | Persistance_24h | 0,823 | 8,231 | 14,430 | 0,705 | 14,650% | 0,000% |

## Conclusion et choix pratique

Le classement global retient **Ridge** avec les poids annoncés. Les meilleurs modèles ne sont pas identiques pour toutes les grandeurs ; le choix par cible est listé ci-dessus. La prévision active à 15 minutes et l’erreur de facture mensuelle mesurent des objectifs différents, ce qui explique qu’un modèle de persistance puisse mieux préserver un total mensuel.

<<<<<<< HEAD
Sur le segment test, le modèle global choisi a une MAE de facture de **76,963 TND** sur **15** mois complets comparables, avec le scénario de postes horaires publié STEG. Ce tarif est une hypothèse non contractuelle; les frais PF, K et RTI sont exclus.
=======
Sur le segment test, le modèle global choisi a une MAE de facture de **211,017 TND** sur **13** mois complets comparables. Ce résultat reste dans le scénario tarifaire simplifié de l’étape 5.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

## Complexité et limites

Le temps moyen et le nombre de paramètres sont repris du benchmark réentraîné. Le nombre de paramètres est un proxy structurel : nombre total de nœuds pour les modèles à arbres et nombre de scalaires stockés (vecteurs de support, coefficients et standardisation) pour SVR. Il ne s’agit pas de paramètres strictement équivalents entre familles. La taille en octets du modèle est également fournie dans classement_global.csv. Configurations : 50 arbres RF/ExtraTrees, 100 itérations HistGradientBoosting, 120 arbres XGBoost/LightGBM, et échantillon d’apprentissage de 2 000 exemples pour SVR.

Le classement dépend des pondérations de décision choisies ici ; les scores globaux sont un outil de comparaison, pas une mesure universelle. Il concerne un seul compteur agrégé, un horizon de 15 minutes et le scénario STEG postes horaires publié. Les résultats de pics sont calculés sur les amplitudes maximales de la période, non sur l’alignement exact des horodatages de pointe.

## Fichiers produits

- `classement_global.csv` : score multicritère global et critères par modèle.
- `classement_par_cible.csv` : rangs et métriques locales pour chaque grandeur.
- `evaluation_multicritere.py` : code Python reproductible.
