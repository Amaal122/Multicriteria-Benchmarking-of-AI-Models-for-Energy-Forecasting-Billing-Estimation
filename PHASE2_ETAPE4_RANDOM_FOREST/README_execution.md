# Exécuter le benchmark Python

Python 3.11 est recommandé. Depuis la racine du dépôt, installer les dépendances du benchmark dans l'environnement Python actif :

```powershell
python -m pip install -r PHASE2_ETAPE4_RANDOM_FOREST\requirements.txt
```

Puis lancer le benchmark :

```powershell
python PHASE2_ETAPE4_RANDOM_FOREST\benchmark_modeles.py
```

Si `python` ne désigne pas Python 3.11 sous Windows, utiliser `py -3.11` à la place de `python`.

Le script charge les données supervisées de l'étape 3 et écrit les métriques, prédictions et paramètres dans `PHASE2_ETAPE4_RANDOM_FOREST`. Il compare deux références temporelles, Ridge (statistique), un MLP neuronal, Random Forest, Extra Trees, HistGradientBoosting, SVR RBF et XGBoost/LightGBM si installés. Les dépendances optionnelles absentes sont signalées dans la configuration du benchmark.

Pour ajouter Ridge et le MLP aux résultats déjà générés sans réentraîner ni écraser les autres modèles :

```powershell
python PHASE2_ETAPE4_RANDOM_FOREST\benchmark_modeles.py --completer-familles
```

Cette commande produit des CSV complémentaires utilisés par les étapes 5, 6 et 8. Le MLP est un réseau feed-forward sur les variables retardées, pas un GRU/LSTM; les réseaux récurrents, CNN/TCN et Transformers restent des expérimentations futures. Les CSV du projet sont suivis avec Git LFS ; activer Git LFS au clonage pour les récupérer.
