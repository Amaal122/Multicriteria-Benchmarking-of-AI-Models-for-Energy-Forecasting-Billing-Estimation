# Benchmark multi-modèles — Projet 2

Comparaison Python avec scikit-learn : deux références temporelles, Random Forest, Extra Trees, HistGradientBoosting, XGBoost, LightGBM et SVR RBF. Chaque modèle appris est ajusté séparément pour les quatre cibles.

## Découpage chronologique

- Entraînement jusqu’au 31 décembre 2024 : **82 975** lignes.
- Validation du 1er janvier au 30 juin 2025 : **17 347** lignes.
- Test après le 30 juin 2025 : **46 678** lignes.
- Horizon : 15 minutes. Le test est gardé à part pour l’évaluation finale.

## Modèles

- Persistance : dernière mesure observée à t.
- Persistance saisonnière : valeur du même quart d’heure la veille.
- Random Forest et Extra Trees : ensembles de 50 arbres, entraînés sur le même échantillon chronologique de 40 000 lignes.
- HistGradientBoosting : 100 itérations sur le même échantillon.
- XGBoost et LightGBM : 120 arbres chacun, sur le même échantillon chronologique.
- SVR RBF : machine à vecteurs de support avec standardisation, entraînée sur un échantillon chronologique de 2 000 lignes.

## Fichiers de résultat

- `metriques_tous_modeles.csv` : métriques par cible et segment.
- `comparaison_test.csv` : scores du test au format condensé.
- `predictions_tous_modeles.csv` : valeurs réelles et prédites pour les deux références et tous les modèles.
- `configuration_benchmark.json` : versions, paramètres et temps d’entraînement.

Utiliser d’abord MAE, RMSE, WAPE et R² sur validation pour choisir un candidat ; consulter le test seulement pour le rapport final. Les cibles ont des unités différentes, donc comparer les modèles à l’intérieur de chaque cible. Vérifier les erreurs de pointe séparément. MAPE peut être instable près de zéro.

Limite : les données décrivent un seul compteur agrégé (`EM_VIRTUAL`), pas chaque client individuellement. Le benchmark porte sur un horizon de 15 minutes.
