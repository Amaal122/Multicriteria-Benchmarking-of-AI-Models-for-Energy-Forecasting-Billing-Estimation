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

Le script charge les données supervisées de l'étape 3 et écrit les métriques, prédictions et paramètres dans `PHASE2_ETAPE4_RANDOM_FOREST`. Il compare deux références temporelles et six modèles appris : Random Forest, Extra Trees, HistGradientBoosting, XGBoost, LightGBM et SVR RBF. Les CSV du projet sont suivis avec Git LFS ; activer Git LFS au clonage pour les récupérer.
