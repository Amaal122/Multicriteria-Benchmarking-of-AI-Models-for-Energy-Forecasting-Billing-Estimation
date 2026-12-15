# Benchmark multi-modèles — Projet 2

Comparaison Python avec scikit-learn : deux références temporelles, une régression Ridge (famille statistique), des modèles à arbres, SVR RBF et un réseau neuronal feed-forward MLP. XGBoost et LightGBM sont ajoutés lorsqu’ils sont installés. Chaque modèle appris est ajusté séparément pour les quatre cibles.

## Découpage chronologique

- Entraînement jusqu’au 31 décembre 2024 : **86 527** lignes.
- Validation du 1er janvier au 30 juin 2025 : **17 347** lignes.
<<<<<<< HEAD
- Test après le 30 juin 2025 : **48 573** lignes.
=======
- Test après le 30 juin 2025 : **46 678** lignes.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb
- Horizon : 15 minutes. Le test est gardé à part pour l’évaluation finale.

## Modèles

- Persistance : dernière mesure observée à t.
- Persistance saisonnière : valeur du même quart d’heure la veille.
- Random Forest et Extra Trees : ensembles de 50 arbres, entraînés sur le même échantillon chronologique de 40 000 lignes.
- HistGradientBoosting : 100 itérations sur le même échantillon.
- SVR RBF : machine à vecteurs de support avec standardisation, entraînée sur un échantillon chronologique de 2 000 lignes.
- Ridge : régression linéaire régularisée sur caractéristiques retardées, avec standardisation.
- MLP : réseau neuronal feed-forward de tailles 64 et 32, arrêt anticipé, échantillon de 10 000 lignes maximum.
- XGBoost/LightGBM : exécutés seulement si disponibles ; une dépendance manquante est indiquée dans la configuration.

## Fichiers de résultat

- `metriques_tous_modeles.csv` : métriques par cible et segment.
- `comparaison_test.csv` : scores du test au format condensé.
- `predictions_tous_modeles.csv` : valeurs réelles et prédites pour les deux références et tous les modèles.
- `configuration_benchmark.json` : versions, paramètres et temps d’entraînement.

Utiliser d’abord MAE, RMSE, WAPE et R² sur validation pour choisir un candidat ; consulter le test seulement pour le rapport final. Les cibles ont des unités différentes, donc comparer les modèles à l’intérieur de chaque cible. Vérifier les erreurs de pointe séparément. MAPE peut être instable près de zéro.

Limite : les données décrivent un seul compteur agrégé (`EM_VIRTUAL`), pas chaque client individuellement. Le benchmark porte sur un horizon de 15 minutes.
