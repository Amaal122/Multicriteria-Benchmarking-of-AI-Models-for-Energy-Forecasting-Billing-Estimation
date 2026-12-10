# Projet 2 — Benchmark IA et estimation énergétique

## 1. Ce que demande le sujet

Le projet 2 prolonge le travail de préparation des données. Il vise à comparer des modèles qui prédisent plusieurs grandeurs électriques, à évaluer leurs erreurs, à convertir les prédictions en coût avec une grille tarifaire explicite, puis à présenter les résultats dans un tableau de bord. Le PDF propose cinq phases : étude du besoin, préparation et analyse, benchmark IA, modélisation tarifaire/estimation de facture, puis tableau de bord.

Le projet 1 du PDF est un autre sujet : il traite du regroupement non supervisé des consommateurs par K-Means et méthodes similaires. Il ne faut pas confondre ce clustering avec le benchmark prédictif du projet 2.

## 2. Données effectivement disponibles

Le dossier fourni contient les exports du concentrateur SInERT et les résultats préparés de la phase 1. Le rapport de phase 1 indique 670 fichiers CSV, 122 981 horodatages uniques après dédoublonnage, une cadence attendue de 15 minutes et une période du 1er juin 2022 au 1er février 2026. La série utilisée est celle du compteur principal `EM_VIRTUAL`.

Les quatre sorties électriques disponibles sont l'énergie active (kWh), l'énergie réactive (kvarh), la puissance active maximale (kW) et la puissance apparente maximale (kVA). La série préparée contient aussi des variables calendaires cycliques et un indicateur de week-end. Les fichiers de phase 1 sont dans `PHASE1_RESULTATS/`.

**Limite de portée à annoncer dans le rapport et à l'oral :** les données locales ne contiennent pas une série distincte pour chacun des 168 consommateurs du jeu de données London mentionné dans le PDF. Elles décrivent un compteur principal agrégé. On peut donc entraîner et comparer des modèles pour ce compteur, mais pas conclure sur la précision « sur l'ensemble des compteurs », comparer des clients, ni valider une segmentation client à partir de ce dossier seul.

La série comporte des manquants, notamment 2 827 intervalles pour l'énergie active après l'imputation limitée décrite en phase 1. Les manquants longs ne doivent pas être artificiellement remplis pour fabriquer une vérité terrain. Les évaluations doivent porter uniquement sur les observations réelles valides dans la période de test.

### Vérification effectuée avant le benchmark

Le fichier `serie_15min_nettoyee.csv` a été contrôlé : les quatre colonnes cibles sont présentes, il contient 122 981 horodatages uniques, du 1er juin 2022 au 1er février 2026, sans doublon. Sur la grille de 15 minutes attendue entre ces bornes (128 737 créneaux), 5 756 horodatages sont absents. Quatre coupures longues ressortent : 29–30 avril 2023, 1–17 novembre 2023, 19 novembre–1er décembre 2023 et 1er août–1er septembre 2025. Elles doivent rester des trous, pas être traitées comme des pas consécutifs.

Après reconstitution de la grille régulière et exigence de valeurs réelles pour les quatre cibles et les retards utilisés, le nombre de lignes directement exploitables pour le premier modèle est estimé à **82 964** en entraînement, **17 346** en validation et **16 920** en test. Le script reindexe explicitement la série à 15 minutes avant de calculer les retards afin qu'un retard de 96 signifie exactement 24 heures, même en présence de coupures. Les lignes dont une entrée ou une cible requise manque sont exclues.

## 3. Problème de prédiction retenu

### Cible et horizon

Pour obtenir un premier benchmark reproductible, on fixe l'horizon principal à **15 minutes** : à l'instant *t*, prédire les quatre grandeurs de l'intervalle *t + 15 min*. C'est cohérent avec la cadence source et évite de prétendre prédire plusieurs jours sans définir une stratégie multi-pas. Une extension utile est un horizon de 96 pas (24 heures), à évaluer séparément avec une stratégie directe ou récursive clairement indiquée.

Les quatre cibles sont entraînées conjointement lorsque la bibliothèque le permet, ou avec un estimateur distinct par cible. Chaque métrique est rapportée séparément par grandeur ; une moyenne brute entre kWh, kvarh, kW et kVA n'a pas d'interprétation physique.

### Variables explicatives

- Calendrier : heure et jour de semaine sous forme sin/cos, jour de l'année sous forme sin/cos, week-end.
- Historique de charge : valeurs observées à *t*, *t−1*, *t−4*, *t−96* et *t−672* (lorsqu'elles existent), ainsi que moyennes mobiles calculées uniquement avec le passé.
- Variables externes : météo, vacances universitaires et calendrier de tarifs seulement si elles sont réellement obtenues et documentées. Elles ne sont pas présentes dans les CSV de phase 1 ; elles ne doivent pas être inventées.

Tout calcul de fenêtre ou de normalisation doit être causal : aucune valeur future ne peut entrer dans les variables explicatives.

## 4. Benchmark proposé

| Famille demandée dans le PDF | Modèle retenu | Rôle dans la comparaison |
|---|---|---|
| Référence | Persistance (valeur précédente) | Vérifier qu'un modèle complexe fait mieux qu'une référence simple |
| Référence saisonnière | Persistance à 96 pas | Comparer avec la même heure de la veille |
| Statistique | SARIMAX, si disponible | Modèle temporel avec variables calendaires exogènes |
| Machine learning | Random Forest, gradient boosting (XGBoost/LightGBM si installés), SVR | Comparer arbres et méthode à marge ; standardiser les entrées de SVR |
| Deep learning récurrent | GRU ou LSTM | Apprendre des séquences temporelles ; régression à quatre sorties |
| Convolutif/résiduel | CNN 1D ou TCN | Capturer des motifs locaux et dépendances temporelles |
| Transformer/hybride | Transformer simple ou CNN-LSTM | Modèle exploratoire, à garder seulement si la taille des données et le temps d'entraînement le justifient |

Il n'est pas nécessaire d'entraîner chaque variante dès le premier passage. Le benchmark doit commencer par les deux références et quelques modèles représentatifs. Les bibliothèques et versions, paramètres, graines aléatoires, temps d'entraînement et taille des modèles sont à enregistrer pour rendre la comparaison reproductible.

## 5. Découpage sans fuite temporelle

Ne pas mélanger aléatoirement les lignes. Utiliser un découpage chronologique, par exemple : entraînement jusqu'au 31 décembre 2024, validation du 1er janvier au 30 juin 2025, test du 1er juillet 2025 au 31 janvier 2026. Ajuster ces dates si les contrôles de complétude montrent qu'une période est insuffisante, puis consigner le découpage final avant de comparer les modèles.

Les hyperparamètres se choisissent sur validation. Le test final est utilisé une seule fois pour le classement final. Toute fenêtre contenant une cible absente ou une entrée requise manquante est exclue, plutôt que complétée à partir du futur. Une analyse complémentaire peut mesurer la robustesse sur plusieurs origines temporelles (validation glissante).

## 6. Indicateurs d'évaluation

- **MAE** : erreur absolue moyenne, dans l'unité de la cible.
- **RMSE** : pénalise davantage les grosses erreurs.
- **R²** : part de variance expliquée ; peut être négatif si le modèle est moins bon qu'une prédiction constante.
- **MAPE** : à ne rapporter que sur les cibles non nulles et avec le seuil d'exclusion annoncé. Les périodes proches de zéro rendent le MAPE instable.
- **WAPE** : somme des erreurs absolues divisée par la somme des valeurs absolues observées ; utile en complément, mais non défini si le dénominateur est nul.
- **Erreur de pointe** : différence entre la pointe observée et prédite sur la période, accompagnée de l'horodatage et de l'erreur relative si la pointe observée n'est pas nulle.
- **Ressources** : durée d'entraînement, durée d'inférence et nombre de paramètres lorsque disponible.

Les résultats doivent préciser le nombre d'intervalles évalués. Le MAPE des périodes nulles ne doit pas être interprété comme une erreur finie ou remplacé silencieusement par zéro.

## 7. Facturation : ce qui est calculable et ce qui manque

Le PDF demande d'appliquer une grille STEG moyenne tension avec tranches de pointe, pleines et creuses, redevance de puissance souscrite et pénalité liée au facteur de puissance. Le dossier de données ne fournit pas la grille contractuelle, les horaires tarifaires applicables, la puissance souscrite, les taxes/redevances, ni tous les paramètres du contrat. Il serait donc trompeur de publier un montant en dinars présenté comme une facture réelle.

Le module financier doit recevoir ces paramètres comme entrées configurables et afficher leur provenance/date de validité. Il peut comparer une facture calculée sur les observations et une facture calculée sur les prédictions, en décomposant énergie par tranche, puissance et pénalités. Tant que la grille réelle et le contrat ne sont pas fournis, afficher un **scénario paramétrique** (hypothèses visibles) et ne pas le qualifier de tarif STEG réel.

Formules de comparaison à inclure une fois les tarifs confirmés :

`écart absolu (TND) = facture prédite − facture de référence`

`écart relatif (%) = 100 × (facture prédite − facture de référence) / facture de référence`

L'écart relatif est non défini si la facture de référence est nulle.

## 8. Conclusions descriptives déjà disponibles (phase 1)

Ces valeurs sont des statistiques de la série préparée, **pas des résultats de prédiction** : énergie active totale valide annoncée de 1 816 746 kWh ; puissance moyenne estimée de 60,481 kW ; maximum de demande active observé de 290,25 kW le 1er septembre 2025 à 14 h 30 ; puissance apparente maximale observée de 301,17 kVA. La moyenne de puissance est de 64,458 kW en jours ouvrés contre 50,484 kW le week-end. La moyenne saisonnière est la plus élevée en été (86,923 kW), selon le découpage saisonnier décrit en phase 1.

Ces observations suggèrent des variations hebdomadaires et saisonnières susceptibles d'aider la prédiction. Elles ne prouvent pas qu'un algorithme particulier est meilleur : cette conclusion exige l'entraînement et le test chronologique proposés ci-dessus.

## 9. Tableau de bord à réaliser

1. **Analyse historique** : sélecteur de période, courbe de puissance/énergie, agrégation horaire et journalière, pics/creux, données manquantes.
2. **Arène IA** : choix de cible et d'horizon, courbes réel/prédit sur le test, tableau MAE/RMSE/R²/WAPE/MAPE valide, erreur de pointe, temps d'entraînement.
3. **Module financier** : paramètres tarifaires modifiables et visibles, décomposition par tranche, comparaison réel/prédit avec avertissement si les tarifs sont des hypothèses.
4. **Alertes** : dépassement d'un seuil de puissance configuré et baisse éventuelle du facteur de puissance, avec seuils explicitement paramétrés.

Le tableau de bord doit indiquer en permanence : compteur étudié (`EM_VIRTUAL`), période, cadence, part de données manquantes, horizon, date du découpage et statut « tarif réel fourni » ou « scénario paramétrique ».

## 10. Plan de réalisation et livrables

1. Vérifier les quatre cibles, les unités, les intervalles manquants et les horodatages à partir de `serie_15min_nettoyee.csv`.
2. Construire les variables retardées et enregistrer le découpage temporel.
3. Entraîner les deux références, puis les modèles statistiques/ML ; ajouter le deep learning seulement après obtention d'une base mesurable.
4. Produire les métriques par cible et les courbes du test, sans mélanger statistiques historiques et scores prédictifs.
5. Ajouter la grille tarifaire documentée et comparer coûts réels/prédits ; sinon conserver le mode paramétrique.
6. Construire le tableau de bord et préparer une discussion sur les limites du compteur agrégé et les choix de modèles.

Livrables préparés : ce cadrage et le script initial `benchmark_projet2.py`, qui implémente les deux références et quatre modèles de machine learning et écrit `benchmark_scores.csv` à l'exécution. Le benchmark reste à lancer dans un environnement Python avec pandas, numpy et scikit-learn. Les familles deep learning, la grille tarifaire contractuelle et le tableau de bord restent des étapes suivantes. Ce document ne prétend pas que les modèles ont déjà été entraînés.

## Références locales

- Consignes : PDF `Uses case SG_project_oct2026 (1).pdf`, section « Projet 2 : Évaluation approfondie, Benchmark multi-critères et Modélisation IA pour la prédiction énergétique et l'estimation de la facturation ».
- Données transformées : `PHASE1_RESULTATS/serie_15min_nettoyee.csv`.
- Statistiques et hypothèses de préparation : `PHASE1_RESULTATS/rapport_phase1.md`.
