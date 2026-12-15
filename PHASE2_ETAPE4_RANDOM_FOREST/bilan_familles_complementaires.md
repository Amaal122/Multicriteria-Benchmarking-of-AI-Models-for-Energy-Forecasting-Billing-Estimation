# Familles statistique et neuronale — benchmark complémentaire

Les modèles sont entraînés séparément des résultats existants pour préserver les CSV du benchmark principal. Les deux utilisent les caractéristiques retardées existantes et prédisent chaque cible à 15 minutes.

- Entraînement jusqu’au 2024-12-31T23:45:00 : 86 527 observations.
- Validation jusqu’au 2025-06-30T23:45:00 : 17 347 observations.
- Test après le 2025-06-30T23:45:00 : 48 573 observations.
- Ridge : famille statistique / régression linéaire régularisée.
- MLP : réseau neuronal feed-forward, non récurrent; échantillon limité à 10 000 observations et arrêt anticipé.
- Le MLP est un représentant neuronal mesurable; aucune conclusion n’est tirée sur les architectures GRU/LSTM, CNN/TCN ou Transformer.

Fichiers : `metriques_familles_complementaires.csv`, `predictions_familles_complementaires.csv` et `configuration_familles_complementaires.json`.
