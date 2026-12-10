# Étape 4 — Premier benchmark : Random Forest

## Modèles comparés

- **Persistance** : prédiction à t+15 min égale à la mesure à t.
- **Random Forest CART baggé**, implémenté en Python standard sans dépendance externe. Une forêt est entraînée par cible pour conserver les unités. Paramètres fixes : 12 arbres, bootstrap de 10 000 observations par arbre, profondeur maximale 8, feuille minimale 30, 5 variables candidates et 5 seuils candidats par variable ; graine aléatoire fixe.

## Découpage chronologique

- Entraînement jusqu’au 31 décembre 2024 inclus : **82 975** exemples.
- Validation du 1er janvier au 30 juin 2025 : **17 347** exemples.
- Test du 1er juillet 2025 jusqu’au dernier horizon disponible (1er février 2026 à 00:00) : **16 924** exemples.
- Horizon : **15 minutes**. Aucun mélange aléatoire des dates.

## Résultats

Scores par cible et segment dans `metriques_benchmark.csv` ; prédictions du test dans `predictions_test.csv`. MAE, RMSE et WAPE plus faibles, et R² plus élevé, indiquent de meilleurs scores. Comparer chaque modèle à Persistance cible par cible. Ne pas ajuster les paramètres d’après le test.

Le modèle peut lisser les valeurs extrêmes ; examiner les colonnes de pointe avant toute alerte opérationnelle. MAPE est calculée sur les valeurs non nulles et peut rester instable près de zéro.

Ce benchmark concerne un seul compteur agrégé. Il s’agit d’une implémentation pédagogique CART baggée, sans optimisation numérique et non strictement identique à scikit-learn.
