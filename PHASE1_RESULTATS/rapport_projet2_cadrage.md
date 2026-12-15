# Projet 2 — Benchmark IA et estimation énergétique

## 1. Ce que demande le sujet

Le projet 2 prolonge le travail de préparation des données. Il vise à comparer des modèles qui prédisent plusieurs grandeurs électriques, à évaluer leurs erreurs, à convertir les prédictions en coût avec une grille tarifaire explicite, puis à présenter les résultats dans un tableau de bord. Le PDF propose cinq phases : étude du besoin, préparation et analyse, benchmark IA, modélisation tarifaire/estimation de facture, puis tableau de bord.

Le projet 1 du PDF est un autre sujet : il traite du regroupement non supervisé des consommateurs par K-Means et méthodes similaires. Il ne faut pas confondre ce clustering avec le benchmark prédictif du projet 2.

## 2. Données effectivement disponibles

<<<<<<< HEAD
Le dossier fourni contient les exports du concentrateur SInERT et les résultats préparés de la phase 1. La consolidation actuelle utilise 817 fichiers CSV et 21 classeurs Excel : 158 662 lignes lues, 157 730 horodatages uniques après dédoublonnage et une cadence attendue de 15 minutes. La dernière mesure valide date du 30 novembre 2026 à 23:45 ; l'horodatage de bordure au 1er décembre est vide. La série utilisée est celle du compteur principal `EM_VIRTUAL`.
=======
Le dossier fourni contient les exports du concentrateur SInERT et les résultats préparés de la phase 1. Le nouveau rapport de phase 1 indique 817 fichiers CSV, 153 797 horodatages uniques après dédoublonnage, une cadence attendue de 15 minutes et une période du 1er juin 2022 au 1er décembre 2026. La série utilisée est celle du compteur principal `EM_VIRTUAL`.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

Les quatre sorties électriques disponibles sont l'énergie active (kWh), l'énergie réactive (kvarh), la puissance active maximale (kW) et la puissance apparente maximale (kVA). La série préparée contient aussi des variables calendaires cycliques et un indicateur de week-end. Les fichiers de phase 1 sont dans `PHASE1_RESULTATS/`.

**Limite de portée à annoncer dans le rapport et à l'oral :** les données locales ne contiennent pas une série distincte pour chacun des 168 consommateurs du jeu de données London mentionné dans le PDF. Elles décrivent un compteur principal agrégé. On peut donc entraîner et comparer des modèles pour ce compteur, mais pas conclure sur la précision « sur l'ensemble des compteurs », comparer des clients, ni valider une segmentation client à partir de ce dossier seul.

<<<<<<< HEAD
La série comporte des manquants, notamment 3 249 créneaux d'énergie active dans la grille préparée après l'imputation limitée décrite en phase 1. Les manquants longs ne doivent pas être artificiellement remplis pour fabriquer une vérité terrain. Les évaluations doivent porter uniquement sur les observations réelles valides dans la période de test.

### Vérification effectuée avant le benchmark

Le fichier `serie_15min_nettoyee.csv` a été contrôlé : les quatre colonnes cibles sont présentes, il contient 157 730 horodatages uniques du 1er juin 2022 au 30 novembre 2026 à 23:45, sans doublon. Sur la grille de 15 minutes attendue (157 825 créneaux), 95 horodatages source sont absents ; certaines mesures de champs restent également manquantes.

Après reconstitution de la grille régulière et exigence de valeurs réelles pour les quatre cibles et les retards utilisés, le jeu supervisé final contient **152 447** exemples et 27 variables explicatives : **86 527** en entraînement, **17 347** en validation et **48 573** en test. Le découpage est chronologique, avec test du 1er juillet 2025 au 30 novembre 2026. Les lignes dont une entrée ou une cible requise manque sont exclues.
=======
La série comporte des manquants, notamment 3 154 intervalles d'énergie active après l'imputation limitée des trous courts décrite en phase 1. Les manquants longs ne doivent pas être artificiellement remplis pour fabriquer une vérité terrain. Les évaluations portent uniquement sur les observations réelles valides dans la période de test.

### Vérification effectuée avant le benchmark

Le fichier `serie_15min_nettoyee.csv` a été régénéré : les quatre colonnes cibles sont présentes, avec 153 797 horodatages uniques du 1er juin 2022 au 1er décembre 2026. Sur la grille de 15 minutes attendue (157 825 créneaux), 4 028 horodatages sont absents. Ces coupures restent des trous et ne sont pas traitées comme des pas consécutifs.

Après reconstitution de la grille régulière et exigence de valeurs réelles pour les quatre cibles et les retards utilisés, le jeu supervisé contient 147 000 exemples : **82 975** en entraînement, **17 347** en validation et **46 678** en test. Le script reindexe explicitement la série à 15 minutes avant de calculer les retards afin qu'un retard de 96 signifie exactement 24 heures, même en présence de coupures. Les lignes dont une entrée ou une cible requise manque sont exclues.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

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
| Statistique | Ridge (implémenté) ; SARIMAX reste à implémenter | Régression linéaire régularisée ; SARIMAX ajouterait une composante temporelle |
| Machine learning | Random Forest, gradient boosting (XGBoost/LightGBM si installés), SVR | Comparer arbres et méthode à marge ; standardiser les entrées de SVR |
| Réseau neuronal | MLP feed-forward (implémenté), non récurrent | Ajouter un représentant neuronal mesurable ; GRU/LSTM restent à implémenter |
| Convolutif/résiduel | CNN 1D ou TCN | Capturer des motifs locaux et dépendances temporelles |
| Transformer/hybride | Transformer simple ou CNN-LSTM | Modèle exploratoire, à garder seulement si la taille des données et le temps d'entraînement le justifient |

Le benchmark existant couvre les deux références, Ridge, MLP, SVR, Random Forest, ExtraTrees et les modèles de boosting disponibles dans l'environnement. Les bibliothèques et versions, paramètres, graines aléatoires, temps d'entraînement et taille des modèles sont à enregistrer pour rendre la comparaison reproductible. Les architectures SARIMAX, GRU/LSTM, CNN/TCN et Transformer restent des extensions possibles ; aucune performance ne leur est attribuée.

## 5. Découpage sans fuite temporelle

<<<<<<< HEAD
Ne pas mélanger aléatoirement les lignes. Le découpage retenu est chronologique : entraînement jusqu'au 31 décembre 2024, validation du 1er janvier au 30 juin 2025, test après le 30 juin 2025 et jusqu'au 30 novembre 2026. Le test étendu contient 48 573 exemples ; ses dates restent séparées de l'entraînement et de la validation.
=======
Ne pas mélanger aléatoirement les lignes. Le benchmark recalculé utilise un découpage chronologique : entraînement jusqu'au 31 décembre 2024, validation du 1er janvier au 30 juin 2025 et test à partir du 1er juillet 2025 jusqu'à la fin des données disponibles (1er décembre 2026). Le test reste réservé à l'évaluation finale.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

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

**État de la modélisation :** un scénario distinct utilise la grille STEG publique publiée à compter du 01/10/2022, avec tarifs uniformes et à trois postes, horaires saisonniers et taxes documentés dans `tarifs_steg_publies.json`. Ce scénario n'est pas le contrat du compteur et ne doit pas être présenté comme une facture officielle ; la formule du coefficient K et la pénalité contractuelle de facteur de puissance restent exclues faute de paramètres vérifiés. La reconstitution de la facture exemple (38 881,993 TND) demeure séparée et dépend des hypothèses indiquées dans son rapport.

## 8. Conclusions descriptives déjà disponibles (phase 1)

Ces valeurs sont des statistiques de la série préparée, **pas des résultats de prédiction** : énergie active totale valide de 2 389 688,45 kWh ; puissance moyenne estimée à partir de l'énergie d'intervalle de 63,453 kW ; maximum de demande active observé de 332,14 kW le 6 juin 2026 à 10 h 45 ; puissance apparente maximale observée de 352,48 kVA. La moyenne de puissance est de 67,570 kW en jours ouvrés contre 53,172 kW le week-end. La moyenne saisonnière est la plus élevée en été (87,775 kW), selon le découpage saisonnier décrit en phase 1.

Ces observations suggèrent des variations hebdomadaires et saisonnières susceptibles d'aider la prédiction. Elles ne prouvent pas qu'un algorithme particulier est meilleur : cette conclusion exige l'entraînement et le test chronologique proposés ci-dessus.

## 9. État du tableau de bord

1. **Analyse historique — implémentée** : période filtrable, séries et agrégations, pics, facteur de charge, rampes, épisodes et données manquantes.
2. **Arène IA — implémentée** : choix de cible/modèle, prévisions, métriques disponibles, classement et temps d'entraînement.
3. **Module financier — partiellement implémenté** : reconstitution de la facture exemple et comparaison des simulations sous tarifs publiés ; les paramètres du contrat du compteur ne sont pas fournis ni configurables comme tarif validé.
4. **Alertes — partiellement implémentées** : seuil de puissance configurable ; le contrôle cos φ est manuel, car aucune série historique de facteur de puissance n'est disponible.

Les résultats historiques disponibles couvrent le compteur `EM_VIRTUAL` à une cadence de 15 minutes. Le tableau de bord distingue la période affichée et le scénario tarifaire ; il ne certifie pas le tarif souscrit ni la validité contractuelle de la facture.

## 10. Plan de réalisation et livrables

1. **Vérification des données — réalisée** : quatre cibles, unités, horodatages et complétude contrôlés dans les résultats de phase 1.
2. **Variables et découpage temporel — réalisé** : variables retardées et ensembles entraînement/validation/test consignés dans les configurations du benchmark.
3. **Benchmark — réalisé pour les familles disponibles** : références, modèles ML, Ridge et MLP entraînés ; SARIMAX, GRU/LSTM, CNN/TCN et Transformer restent hors du benchmark.
4. **Évaluation — réalisée** : métriques par cible et classement multicritère basés sur la validation, puis résultats de test présentés séparément.
5. **Facturation — partiellement réalisée** : reconstitution exemple et scénarios basés sur les tarifs STEG publiés ; confirmer contrat, puissance souscrite, coefficient K et facteur de puissance pour une estimation réelle.
6. **Tableau de bord — réalisé avec limites** : historique, prévisions, classement, facturation et alertes ; le facteur de puissance est contrôlé manuellement faute de série dédiée.

Les scripts, résultats CSV, configurations et rapports des phases 4 à 6 sont présents dans leurs dossiers respectifs. Le projet couvre les étapes principales du Projet 2, mais ne constitue pas un benchmark exhaustif de toutes les architectures suggérées par le PDF ni une estimation contractuelle STEG.

## Références locales

- Consignes : PDF `Uses case SG_project_oct2026 (1).pdf`, section « Projet 2 : Évaluation approfondie, Benchmark multi-critères et Modélisation IA pour la prédiction énergétique et l'estimation de la facturation ».
- Données transformées : `PHASE1_RESULTATS/serie_15min_nettoyee.csv`.
- Statistiques et hypothèses de préparation : `PHASE1_RESULTATS/rapport_phase1.md`.
