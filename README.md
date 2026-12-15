# Benchmark multicritère de modèles IA pour la prévision énergétique

Projet de prévision de la consommation électrique d'un compteur SINERT, de comparaison de modèles à un horizon de 15 minutes et d'estimation indicative de factures. Le dépôt contient les données préparées, les scripts Python, les résultats CSV, les rapports d'étape et un tableau de bord local.

> **Périmètre important :** les résultats de prévision portent sur le compteur agrégé `EM_VIRTUAL`, pas sur des bâtiments ou clients individuels. Les montants sont des simulations fondées sur des hypothèses explicites ; ils ne constituent pas une facture STEG réglementaire.

## Démarrage rapide

### Ouvrir le tableau de bord

<<<<<<< HEAD
Prérequis : Python 3.11 ou plus récent recommandé. Le dashboard utilise uniquement la bibliothèque standard de Python et ne réentraîne pas les modèles.
=======
## Recalculer les résultats depuis les exports bruts

Placer les exports SINERT dans `SINERT_DATA_CONCENTRATOR/` (ou, comme dans le nouveau jeu, dans `SINERT_DATA_CONCENTRATOR (1)/SINERT_DATA_CONCENTRATOR/`), puis exécuter depuis la racine :

```powershell
node phase1_sinert.js
python PHASE2_ETAPE1_TRAITEMENT\traiter_donnees.py
python PHASE2_ETAPE2_ANALYSE\analyse_exploratoire.py
python PHASE2_ETAPE3_VARIABLES\construire_variables.py
python PHASE2_ETAPE4_RANDOM_FOREST\benchmark_modeles.py
python PHASE2_ETAPE4_RANDOM_FOREST\generer_rapport_comparaison.py
python PHASE2_ETAPE5_FACTURATION\modeliser_facture.py
python PHASE2_ETAPE6_EVALUATION\evaluer_multicritere.py
```

La synthèse de l'étape 7 est rédigée à partir des nouveaux bilans ; le tableau de bord de l'étape 8 lit les sorties recalculées.

## Démarrer le tableau de bord
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

Depuis la racine du dépôt, dans PowerShell :

```powershell
python PHASE2_ETAPE8_DASHBOARD\dashboard.py
```

Le navigateur s'ouvre sur [http://127.0.0.1:8765](http://127.0.0.1:8765). Garder la fenêtre PowerShell ouverte ; arrêter le serveur avec `Ctrl+C`.

Le serveur lit les résultats pré-calculés des phases 4 à 6. Au démarrage, il charge en mémoire le CSV des prédictions (environ 238 Mo dans l'état actuel), ce qui peut prendre un moment ; les changements de filtre n'entraînent pas les modèles.

### Récupérer les fichiers de données versionnés

Tous les fichiers CSV sont configurés avec Git LFS. Après un clonage :

```powershell
git lfs install
git lfs pull
```

Si Git LFS n'est pas activé, certains CSV peuvent être des pointeurs LFS au lieu des données elles-mêmes.

## Objectif et données

La chaîne exploite les exports SINERT du compteur principal `EM_VIRTUAL`. Les mesures sont traitées à une cadence de 15 minutes ; les horodatages des exports ne précisent pas de fuseau horaire. Les variables calendaires et le scénario tarifaire reprennent donc les heures enregistrées, sans correction de fuseau.

### Périmètre mesuré

- Période exploitable : du **1er juin 2022** au **30 novembre 2026 à 23:45**. Un horodatage de bordure au 1er décembre 2026 est présent, mais ses mesures sont vides.
- Sources consolidées : **817 CSV et 21 classeurs Excel** ; **158 662** lignes lues, **157 730** horodatages uniques et **932** doublons éliminés.
- La grille régulière contient **157 825** créneaux de 15 minutes ; **95** créneaux source absents ont été ajoutés.
- Énergie active valide : **2 389 688,45 kWh**.
- Valeurs manquantes dans la grille préparée : **3 249** pour chacune des énergies active et réactive ; **3 181** pour chacune des puissances active et apparente.
- Quatre grandeurs cibles :
  - énergie active (`kWh`) ;
  - énergie réactive (`kvarh`) ;
  - puissance active maximale (`kW`) ;
  - puissance apparente maximale (`kVA`).

La consolidation convertit les index cumulatifs kWh/kvarh en consommations par intervalle. Les remises à zéro, valeurs négatives et trous longs sont traités comme données manquantes ; **232** valeurs de trous courts ont été interpolées en phase 1. L'étape 1 du pipeline Projet 2 régularise ensuite la grille sans imputer les créneaux manquants.

### Variables de prédiction

Chaque exemple utilise les informations connues à l'instant `t` pour prévoir les quatre cibles à `t + 15 min`. Les **27 variables explicatives** comprennent, pour chacune des quatre grandeurs, la valeur courante et les retards de 15 minutes, une heure, un jour et une semaine, ainsi que sept caractéristiques calendaires cycliques/week-end. Les lignes ayant un historique incomplet ou une cible manquante sont exclues ; aucune donnée future n'est utilisée.

Le jeu supervisé complet comprend **152 447 exemples**. Le dictionnaire des variables et les règles de construction sont dans [l'étape 3](./PHASE2_ETAPE3_VARIABLES/).

## Parcours du projet et reproductibilité

Les scripts de traitement du Projet 2 se lancent depuis la racine, dans l'ordre ci-dessous. Les CSV d'entrée doivent être présents ; le dashboard n'a besoin que des sorties déjà calculées.

| Étape | Rôle | Script / livrables principaux |
|---|---|---|
| Phase 1 | Consolider les exports SINERT CSV/XLSX et préparer la série principale | `python phase1_sinert.py` ; sorties sous `PHASE1_RESULTATS\` |
| 1 — Traitement | Vérifier les dates et créer la grille 15 min, sans nouvelle imputation | `python PHASE2_ETAPE1_TRAITEMENT\traiter_donnees.py` → `donnees_preparees_15min.csv` |
| 2 — Analyse | Produire statistiques, profils et visualisations descriptives | `python PHASE2_ETAPE2_ANALYSE\analyse_exploratoire.py` |
| 3 — Variables | Construire X, les quatre cibles et le dictionnaire | `python PHASE2_ETAPE3_VARIABLES\construire_variables.py` → `jeu_supervise_15min.csv` |
| 4 — Benchmark | Entraîner et comparer les références et modèles disponibles | `python PHASE2_ETAPE4_RANDOM_FOREST\benchmark_modeles.py` |
| 5 — Facturation | Reconstituer la facture exemple et simuler les factures mensuelles | `python PHASE2_ETAPE5_FACTURATION\modeliser_facture.py` |
| 6 — Évaluation | Calculer le classement multicritère à partir de la validation | `python PHASE2_ETAPE6_EVALUATION\evaluer_multicritere.py` |
| 7 — Synthèse | Présenter les conclusions et limites | [Dossier de synthèse](./PHASE2_ETAPE7_SYNTHESE/) |
| 8 — Dashboard | Servir les résultats et les visualisations locales | `python PHASE2_ETAPE8_DASHBOARD\dashboard.py` |

### Données d'entrée de la phase 1

`phase1_sinert.py` parcourt récursivement `SINERT_DATA_CONCENTRATOR\`, convertit temporairement les classeurs Excel avec pandas/openpyxl, puis appelle `phase1_sinert.js` pour fusionner CSV et Excel et écrire les résultats dans `PHASE1_RESULTATS\`. Les fichiers temporaires sont supprimés à la fin ; les exports originaux ne sont pas modifiés. Le script JavaScript utilise Node.js. Pour relancer cette phase, placer les exports sources dans `SINERT_DATA_CONCENTRATOR\`.

Le notebook [`notebook5805f11886.ipynb`](./notebook5805f11886.ipynb) contient aussi une exploration issue d'un environnement Kaggle et référence un chemin `/kaggle/input/...` ; ce n'est pas le chemin requis par les scripts locaux ci-dessus.

### Benchmark et environnements

Python 3.11 ou plus récent est recommandé. La dernière exécution du benchmark a enregistré Python 3.14.3 ; les versions exactes de l'environnement utilisé sont consignées dans `configuration_benchmark.json`. Installer les dépendances depuis la racine :

```powershell
python -m pip install -r PHASE2_ETAPE4_RANDOM_FOREST\requirements.txt
```

Le benchmark principal comprend dix modèles : deux références temporelles (persistance et persistance à 24 heures), Ridge, MLP, Random Forest, ExtraTrees, HistGradientBoosting, SVR RBF, XGBoost et LightGBM. XGBoost et LightGBM sont ignorés si leurs bibliothèques optionnelles ne sont pas installées. Les versions, paramètres, échantillonnages et temps d'entraînement sont enregistrés dans `configuration_benchmark.json`.

Pour actualiser séparément les résultats complémentaires Ridge/MLP sans remplacer les CSV principaux :

```powershell
python PHASE2_ETAPE4_RANDOM_FOREST\benchmark_modeles.py --completer-familles
```

Ridge est une régression linéaire régularisée. MLP est un réseau feed-forward entraîné sur un échantillon limité ; ce n'est pas un modèle récurrent. SARIMAX, GRU/LSTM, CNN/TCN et Transformers n'ont pas été évalués.

Le découpage est chronologique ; les dates de coupure sont inchangées malgré l'ajout de données récentes :

| Segment | Période / nombre d'exemples |
|---|---|
| Entraînement | Jusqu'au 31 décembre 2024 inclus ; **86 527** exemples |
| Validation | Du 1er janvier au 30 juin 2025 inclus ; **17 347** exemples |
| Test | Du 1er juillet 2025 au 30 novembre 2026 ; **48 573** exemples |

Les modèles se choisissent sur validation. Le test sert au compte rendu final, et non au réglage ou au classement des modèles.

## Résultats disponibles

Les résultats complets, leurs critères et leurs limites sont détaillés dans [le rapport d'évaluation multicritère](./PHASE2_ETAPE6_EVALUATION/bilan_etape6.md). Le score global utilise des rangs normalisés (plus bas = meilleur), plutôt que d'additionner directement des métriques d'unités différentes.

Critères et poids du score : MAE **18 %**, RMSE **14 %**, WAPE **14 %**, R² **14 %**, MAPE **5 %**, erreur de pointe **15 %**, MAE de facture **10 %**, temps d'entraînement **5 %** et proxy de complexité **5 %**. Les métriques prédictives sont comparées à l'intérieur de chaque cible ; le MAPE exclut les cibles nulles. Le proxy de complexité n'est pas strictement comparable entre familles de modèles.

### Classement multicritère global sur validation

| Rang | Modèle | Score global |
|---:|---|---:|
| 1 | Ridge | 0,284 |
| 2 | HistGradientBoosting | 0,368 |
| 3 | LightGBM | 0,412 |
| 4 | RandomForest | 0,457 |
| 5 | Persistance | 0,483 |
| 6 | ExtraTrees | 0,538 |
| 7 | XGBoost | 0,565 |
| 8 | MLP | 0,611 |
| 9 | Persistance_24h | 0,613 |
| 10 | SVR_RBF_2000 | 0,670 |

Le meilleur modèle dépend de la cible. Sur validation, le modèle retenu est ExtraTrees pour l'énergie active, HistGradientBoosting pour l'énergie réactive, et Ridge pour les deux grandeurs de puissance. Sur le test étendu, les MAE/R² correspondants sont respectivement **1,670 kWh / 0,929**, **0,966 kvarh / 0,866**, **1,801 kW / 0,988** et **2,099 kVA / 0,986**. Ces scores décrivent uniquement les périodes, données et horizons testés ici.

## Facturation et hypothèses tarifaires

Trois résultats doivent rester distincts :

1. **Reconstitution de la facture exemple** — les postes disponibles de la facture moyenne tension de septembre 2026 sont recalculés. Le montant obtenu est **38 881,993 TND**, égal au montant imprimé dans l'exemple après arrondi au millime. Cette concordance ne valide pas les paramètres comme contrat permanent.
2. **Simulation simplifiée** — tarif fixe de **291 millimes/kWh** appliqué à l'énergie active réelle et prédite. La persistance obtient une MAE mensuelle de **2,017 TND** sur six mois complets de validation et **4,023 TND** sur quinze mois complets de test. Le test comprend juillet 2025 à novembre 2026 ; septembre et octobre 2026 sont exclus de la comparaison des factures complètes car leur couverture est sous 95 %. L'agrégation mensuelle évalue une propriété différente de l'erreur par intervalle.
3. **Scénarios tarifaires STEG publiés** — calcul séparé à partir du barème moyenne tension publié à compter du 1er octobre 2022, source : [STEG — Tarifs moyenne tension](https://www.steg.com.tn/fr/page/tarifs-moyenne-tension).

| Scénario publié | Énergie | Redevance de puissance |
|---|---|---|
| Uniforme | 291 millimes/kWh | 5 000 millimes/kVA/mois |
| Postes horaires appliqués | Jour 290, pointe soir 377, nuit 222 millimes/kWh | 11 000 millimes/kW/mois |

Le scénario postes horaires suit les plages saisonnières documentées dans `tarifs_steg_publies.json` : en hiver, jour 06:30–17:30 et pointe soir 17:30–21:30 ; en été, jour 06:30–19:00 et pointe soir 19:00–23:00 ; la nuit couvre le reste. Le fichier documente aussi la TVA de 19 %, la surtaxe municipale et les hypothèses.

**Ce scénario public n'est pas une facture contractuelle.** Le barème doit être vérifié pour la période et le contrat du compteur. La valeur de puissance `600` vient de l'exemple de facture et son unité contractuelle reste à confirmer. La bonification/coefficient K, la contribution RTI et la pénalité ou bonification cos φ ne sont pas calculées faute de formule contractuelle vérifiée. Aucune série historique cos φ n'est disponible ; le contrôle cos φ du dashboard se limite à une lecture manuelle.

## Tableau de bord

Le dashboard local permet de consulter :

- l'historique `EM_VIRTUAL` par période, avec agrégation à 15 minutes, horaire ou journalière ;
- énergie, puissance moyenne et maximale, données manquantes, facteur de charge, rampes et épisodes actifs ;
- des seuils configurables pour les alertes de puissance, et une lecture manuelle facultative du facteur de puissance ;
- les courbes réel/prédit, les métriques de prévision et le classement multicritère ;
- les simulations mensuelles simplifiée et tarifaire STEG, les détails de coûts et un export CSV ;
- la reconstitution de la facture exemple et une option d'impression.

Les seuils d'alerte sont des paramètres utilisateur, pas des règles tarifaires. Le dashboard écoute uniquement sur `127.0.0.1` et n'expose pas de service réseau externe.

## Tests

Depuis la racine du dépôt :

```powershell
python -m unittest discover -s PHASE2_ETAPE8_DASHBOARD -p "test_*.py"
python -m unittest discover -s PHASE2_ETAPE5_FACTURATION -p "test_*.py"
python -m unittest discover -s PHASE2_ETAPE4_RANDOM_FOREST -p "test_*.py"
```

Les tests ciblent les agrégations et alertes du dashboard, le calcul des tarifs et le benchmark complémentaire. Les versions des dépendances Python sont épinglées dans `PHASE2_ETAPE4_RANDOM_FOREST\requirements.txt`.

## Structure du dépôt

| Dossier / fichier | Contenu |
|---|---|
| `SINERT_DATA_CONCENTRATOR\` | Emplacement attendu des exports CSV bruts pour la consolidation de phase 1 |
| `PHASE1_RESULTATS\` | Série nettoyée, agrégats, fenêtres historiques et rapports descriptifs/cadrage |
| `PHASE2_ETAPE1_TRAITEMENT\` | Régularisation de la série en grille de 15 minutes |
| `PHASE2_ETAPE2_ANALYSE\` | Profils, statistiques, observations et visualisations exploratoires |
| `PHASE2_ETAPE3_VARIABLES\` | Jeu supervisé, aperçu et dictionnaire de variables |
| `PHASE2_ETAPE4_RANDOM_FOREST\` | Scripts, configuration, prédictions et métriques des modèles |
| `PHASE2_ETAPE5_FACTURATION\` | Hypothèses, calcul de facture, tarifs publiés et simulations |
| `PHASE2_ETAPE6_EVALUATION\` | Classements global/par cible et rapport d'évaluation |
| `PHASE2_ETAPE7_SYNTHESE\` | Synthèse du projet |
| `PHASE2_ETAPE8_DASHBOARD\` | Application locale, documentation et tests du dashboard |
| `phase1_sinert.py` / `phase1_sinert.js` | Import CSV/XLSX et consolidation SINERT vers `PHASE1_RESULTATS\` |
| `notebook5805f11886.ipynb` | Notebook d'exploration associé au jeu SINERT |

## Limites et interprétation

- Les mesures couvrent un compteur agrégé, pas des compteurs individuels.
- Le fuseau horaire des exports n'est pas spécifié.
- Les données manquantes réduisent le nombre d'exemples utilisables ; les mois dont la couverture est insuffisante ne sont pas comparés comme des mois complets.
- Les performances sont spécifiques au découpage chronologique et à l'horizon de 15 minutes ; elles ne garantissent pas les performances sur d'autres périodes ou sites.
- Le classement global dépend des pondérations choisies ; son proxy de complexité n'est pas parfaitement comparable entre toutes les familles de modèles.
- Le benchmark ne couvre pas toutes les familles envisagées : SARIMAX, GRU/LSTM, CNN/TCN et Transformer restent à expérimenter.
- Les scénarios financiers utilisent des hypothèses publiques ou tirées de l'exemple fourni. Confirmer le contrat et le barème en vigueur avant tout usage opérationnel.

Pour les chiffres détaillés de chaque phase, consulter les fichiers `bilan_*.md` des dossiers concernés ; le rapport de l'étape 6 est la référence pour le classement multicritère courant.
