# Comparaison des modèles — résultats Python

Les modèles sont sélectionnés d’après la **MAE de validation**, séparément pour chaque grandeur. Le jeu de test reste indépendant et n’est utilisé qu’après cette sélection pour présenter une estimation finale.

## Modèles comparés

Persistance, persistance saisonnière (même heure la veille), Random Forest, Extra Trees, HistGradientBoosting, XGBoost, LightGBM et SVR RBF. Les modèles entraînés utilisent un sous-échantillon chronologique de 40 000 exemples ; SVR utilise 2 000 exemples en raison de son coût mémoire quadratique. Les deux références utilisent toutes les lignes.

## Classement sur validation

### Énergie active (kWh)

| Modèle | MAE | RMSE | R² | WAPE |
|---|---:|---:|---:|---:|
| ExtraTrees **← retenu** | 0,720 | 1,425 | 0,956 | 5,586% |
| RandomForest | 0,729 | 1,430 | 0,956 | 5,651% |
| XGBoost | 0,737 | 1,423 | 0,957 | 5,717% |
| LightGBM | 0,740 | 1,420 | 0,957 | 5,741% |
| HistGradientBoosting | 0,747 | 1,443 | 0,955 | 5,791% |
| SVR_RBF_2000 | 0,755 | 1,497 | 0,952 | 5,854% |
| Persistance | 1,022 | 2,129 | 0,903 | 7,927% |
| Persistance_24h | 2,033 | 3,497 | 0,738 | 15,764% |

### Énergie réactive (kvarh)

| Modèle | MAE | RMSE | R² | WAPE |
|---|---:|---:|---:|---:|
| HistGradientBoosting **← retenu** | 0,311 | 0,783 | 0,901 | 26,159% |
| LightGBM | 0,311 | 0,775 | 0,903 | 26,178% |
| XGBoost | 0,317 | 0,782 | 0,902 | 26,686% |
| RandomForest | 0,340 | 0,829 | 0,889 | 28,555% |
| SVR_RBF_2000 | 0,341 | 0,819 | 0,892 | 28,698% |
| ExtraTrees | 0,376 | 0,868 | 0,879 | 31,608% |
| Persistance | 0,509 | 1,321 | 0,719 | 42,782% |
| Persistance_24h | 0,549 | 1,486 | 0,644 | 46,165% |

### Puissance active maximale (kW)

| Modèle | MAE | RMSE | R² | WAPE |
|---|---:|---:|---:|---:|
| HistGradientBoosting **← retenu** | 1,313 | 2,588 | 0,991 | 2,546% |
| LightGBM | 1,371 | 2,664 | 0,990 | 2,658% |
| XGBoost | 1,408 | 2,782 | 0,990 | 2,731% |
| RandomForest | 1,415 | 2,859 | 0,989 | 2,743% |
| ExtraTrees | 1,416 | 2,903 | 0,989 | 2,746% |
| SVR_RBF_2000 | 1,934 | 4,527 | 0,973 | 3,750% |
| Persistance | 4,047 | 8,569 | 0,902 | 7,849% |
| Persistance_24h | 8,148 | 14,030 | 0,736 | 15,802% |

### Puissance apparente maximale (kVA)

| Modèle | MAE | RMSE | R² | WAPE |
|---|---:|---:|---:|---:|
| RandomForest **← retenu** | 1,793 | 3,360 | 0,984 | 3,191% |
| ExtraTrees | 1,824 | 3,323 | 0,984 | 3,247% |
| XGBoost | 1,933 | 3,211 | 0,985 | 3,441% |
| HistGradientBoosting | 1,973 | 3,095 | 0,986 | 3,512% |
| LightGBM | 2,120 | 3,270 | 0,985 | 3,774% |
| SVR_RBF_2000 | 2,538 | 4,990 | 0,965 | 4,517% |
| Persistance | 4,344 | 9,470 | 0,873 | 7,733% |
| Persistance_24h | 8,231 | 14,430 | 0,705 | 14,650% |

## Évaluation test des modèles retenus

| Cible | Modèle retenu sur validation | MAE test | RMSE test | R² test | WAPE test |
|---|---|---:|---:|---:|---:|
| Énergie active (kWh) | ExtraTrees | 1,327 | 2,223 | 0,953 | 7,443% |
| Énergie réactive (kvarh) | HistGradientBoosting | 0,629 | 1,196 | 0,902 | 26,187% |
| Puissance active maximale (kW) | HistGradientBoosting | 1,689 | 3,257 | 0,994 | 2,369% |
| Puissance apparente maximale (kVA) | RandomForest | 2,088 | 3,579 | 0,992 | 2,752% |

## Interprétation

Le meilleur algorithme dépend de la grandeur : aucun modèle ne gagne sur toutes les cibles. La persistance saisonnière à 24 h est moins précise ici que la persistance immédiate et les modèles appris. Le SVR est compétitif pour certaines cibles, mais n’est pas le meilleur selon la MAE de validation. Les modèles d’arbres donnent globalement les plus faibles erreurs pour les puissances.

La MAE est le critère de sélection annoncé ; RMSE, WAPE et R² complètent la lecture. MAPE est dans le fichier détaillé, mais peut devenir instable lorsque les valeurs réelles sont proches de zéro. Les cibles ont des unités différentes : leurs erreurs brutes ne se comparent pas entre elles.

**Limites :** le résultat concerne un seul compteur agrégé, un horizon de 15 minutes et un benchmark de modèles supervisés. Il ne prouve pas une précision sur plusieurs consommateurs ou sur des horizons plus longs. Vérifier la sous-estimation des pointes avant d’utiliser ces prévisions pour des alertes.
