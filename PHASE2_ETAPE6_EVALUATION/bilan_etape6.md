# Étape 6 — Évaluation multicritère des modèles

## Méthode

Le classement et les choix sont construits uniquement avec les résultats de validation. Le test n’est consulté qu’après les choix, pour présenter l’estimation finale. Les métriques de grandeurs différentes sont d’abord classées à l’intérieur de chaque cible ; leurs unités ne sont donc jamais additionnées directement.

Le score combine des rangs normalisés (0 = meilleur modèle observé sur le critère) avec les poids suivants : MAE 18 %, RMSE 14 %, WAPE 14 %, R² 14 %, MAPE 5 %, erreur relative de pointe 15 %, erreur financière mensuelle 10 %, temps d’entraînement 5 %, proxy du nombre de paramètres appris 5 %. Pour les pics, le score utilise l’écart absolu entre les maxima prédits et réels pour les demandes active et apparente. Pour MAPE, les cibles nulles sont exclues comme au benchmark.

## Classement global sur validation

| Rang | Modèle | Score global (plus bas = meilleur) | MAE facture validation (TND) | Temps moyen apprentissage (s) | Paramètres proxy |
|---:|---|---:|---:|---:|---:|
| 1 | HistGradientBoosting | 0,370 | 73,389 | 2,84 | 6 100 |
| 2 | RandomForest | 0,381 | 99,499 | 32,92 | 976 978 |
| 3 | XGBoost | 0,464 | 97,198 | 3,60 | 13 702 |
| 4 | Persistance | 0,475 | 2,017 | 0,00 | 0 |
| 5 | LightGBM | 0,509 | 112,027 | 2,87 | 7 320 |
| 6 | ExtraTrees | 0,555 | 123,426 | 11,36 | 1 556 058 |
| 7 | SVR_RBF_2000 | 0,619 | 72,856 | 1,15 | 49 657 |
| 8 | Persistance_24h | 0,628 | 206,153 | 0,00 | 0 |

### Modèle choisi par cible

| Cible | Choix multicritère sur validation | Score MAE (validation) | Score test (information finale) |
|---|---|---:|---:|
| Énergie active (kWh) | ExtraTrees | MAE 0,720 | MAE 1,327 ; R² 0,953 |
| Énergie réactive (kvarh) | LightGBM | MAE 0,311 | MAE 0,615 ; R² 0,906 |
| Puissance active maximale (kW) | HistGradientBoosting | MAE 1,313 | MAE 1,689 ; R² 0,994 |
| Puissance apparente maximale (kVA) | ExtraTrees | MAE 1,824 | MAE 2,146 ; R² 0,992 |

## Tableau détaillé par cible (validation)

### Énergie active (kWh)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | ExtraTrees | 0,123 | 0,720 | 1,425 | 0,956 | 5,586% | 0,196% |
| 2 | XGBoost | 0,224 | 0,737 | 1,423 | 0,957 | 5,717% | 2,565% |
| 3 | LightGBM | 0,244 | 0,740 | 1,420 | 0,957 | 5,741% | 2,961% |
| 4 | RandomForest | 0,266 | 0,729 | 1,430 | 0,956 | 5,651% | 0,398% |
| 5 | HistGradientBoosting | 0,571 | 0,747 | 1,443 | 0,955 | 5,791% | 2,963% |
| 6 | SVR_RBF_2000 | 0,714 | 0,755 | 1,497 | 0,952 | 5,854% | 20,379% |
| 7 | Persistance | 0,857 | 1,022 | 2,129 | 0,903 | 7,927% | 0,000% |
| 8 | Persistance_24h | 1,000 | 2,033 | 3,497 | 0,738 | 15,764% | 0,000% |

### Énergie réactive (kvarh)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | LightGBM | 0,081 | 0,311 | 0,775 | 0,903 | 26,178% | 4,109% |
| 2 | HistGradientBoosting | 0,145 | 0,311 | 0,783 | 0,901 | 26,159% | 2,510% |
| 3 | XGBoost | 0,235 | 0,317 | 0,782 | 0,902 | 26,686% | 4,625% |
| 4 | SVR_RBF_2000 | 0,466 | 0,341 | 0,819 | 0,892 | 28,698% | 25,127% |
| 5 | RandomForest | 0,501 | 0,340 | 0,829 | 0,889 | 28,555% | 3,742% |
| 6 | ExtraTrees | 0,714 | 0,376 | 0,868 | 0,879 | 31,608% | 3,346% |
| 7 | Persistance | 0,857 | 0,509 | 1,321 | 0,719 | 42,782% | 0,000% |
| 8 | Persistance_24h | 1,000 | 0,549 | 1,486 | 0,644 | 46,165% | 0,000% |

### Puissance active maximale (kW)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | HistGradientBoosting | 0,161 | 1,313 | 2,588 | 0,991 | 2,546% | 7,346% |
| 2 | LightGBM | 0,250 | 1,371 | 2,664 | 0,990 | 2,658% | 3,785% |
| 3 | XGBoost | 0,348 | 1,408 | 2,782 | 0,990 | 2,731% | 3,617% |
| 4 | RandomForest | 0,411 | 1,415 | 2,859 | 0,989 | 2,743% | 0,411% |
| 5 | ExtraTrees | 0,527 | 1,416 | 2,903 | 0,989 | 2,746% | 0,583% |
| 6 | Persistance | 0,710 | 4,047 | 8,569 | 0,902 | 7,849% | 0,000% |
| 7 | SVR_RBF_2000 | 0,768 | 1,934 | 4,527 | 0,973 | 3,750% | 26,623% |
| 8 | Persistance_24h | 0,826 | 8,148 | 14,030 | 0,736 | 15,802% | 0,000% |

### Puissance apparente maximale (kVA)

| Rang | Modèle | Score local | MAE | RMSE | R² | WAPE | Erreur pic abs. |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | ExtraTrees | 0,270 | 1,824 | 3,323 | 0,984 | 3,247% | 0,200% |
| 2 | RandomForest | 0,280 | 1,793 | 3,360 | 0,984 | 3,191% | 0,310% |
| 3 | XGBoost | 0,316 | 1,933 | 3,211 | 0,985 | 3,441% | 3,258% |
| 4 | HistGradientBoosting | 0,359 | 1,973 | 3,095 | 0,986 | 3,512% | 7,191% |
| 5 | LightGBM | 0,471 | 2,120 | 3,270 | 0,985 | 3,774% | 1,900% |
| 6 | Persistance | 0,710 | 4,344 | 9,470 | 0,873 | 7,733% | 0,000% |
| 7 | SVR_RBF_2000 | 0,768 | 2,538 | 4,990 | 0,965 | 4,517% | 27,504% |
| 8 | Persistance_24h | 0,826 | 8,231 | 14,430 | 0,705 | 14,650% | 0,000% |

## Conclusion et choix pratique

Le classement global retient **HistGradientBoosting** avec les poids annoncés. Les meilleurs modèles ne sont pas identiques pour toutes les grandeurs ; le choix par cible est listé ci-dessus. La prévision active à 15 minutes et l’erreur de facture mensuelle mesurent des objectifs différents, ce qui explique qu’un modèle de persistance puisse mieux préserver un total mensuel.

Sur le segment test, le modèle global choisi a une MAE de facture de **140,408 TND** sur **5** mois complets comparables. Ce résultat reste dans le scénario tarifaire simplifié de l’étape 5.

## Complexité et limites

Le temps moyen et le nombre de paramètres sont repris du benchmark réentraîné. Le nombre de paramètres est un proxy structurel : nombre total de nœuds pour les modèles à arbres et nombre de scalaires stockés (vecteurs de support, coefficients et standardisation) pour SVR. Il ne s’agit pas de paramètres strictement équivalents entre familles. La taille en octets du modèle est également fournie dans classement_global.csv. Configurations : 50 arbres RF/ExtraTrees, 100 itérations HistGradientBoosting, 120 arbres XGBoost/LightGBM, et échantillon d’apprentissage de 2 000 exemples pour SVR.

Le classement dépend des pondérations de décision choisies ici ; les scores globaux sont un outil de comparaison, pas une mesure universelle. Il concerne un seul compteur agrégé, un horizon de 15 minutes et le tarif paramétrique d’une facture. Les résultats de pics sont calculés sur les amplitudes maximales de la période, non sur l’alignement exact des horodatages de pointe.

## Fichiers produits

- `classement_global.csv` : score multicritère global et critères par modèle.
- `classement_par_cible.csv` : rangs et métriques locales pour chaque grandeur.
- `evaluation_multicritere.py` : code Python reproductible.
