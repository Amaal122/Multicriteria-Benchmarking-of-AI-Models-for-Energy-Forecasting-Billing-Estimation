# Étape 5 — Modélisation tarifaire et estimation de facturation

## Facture exemple : données lues

La pièce jointe est une facture STEG moyenne tension de septembre 2026. Les valeurs retenues pour la reconstitution sont 101 065 kWh facturés, un prix unitaire de 291 millimes/kWh, une bonification de 588,198 TND, une prime de puissance de 3 000 TND, une TVA à 19 %, une contribution RTI de 3,500 TND et une surtaxe municipale de 10 millimes/kWh. La puissance souscrite indiquée est 600 kW, la puissance maximale appelée 358 kW, le facteur de puissance 0,94 et le coefficient K 0,0200.

## Contrôle de cohérence de la reconstitution

| Ligne | Montant recalculé (TND) |
|---|---:|
| Énergie brute (101 065 × 0,291) | 29 409,915 |
| Bonification | -588,198 |
| Énergie après bonification | 28 821,717 |
| Prime de puissance | 3 000,000 |
| TVA consommation | 5 476,126 |
| TVA redevance | 570,000 |
| Contribution RTI | 3,500 |
| Surtaxe municipale | 1 010,650 |
| Net à payer recalculé | **38 881,993** |
| Net à payer imprimé | **38 881,993** |
| Écart après arrondi au millime | **0,000 TND** |

Les lignes reconstituées reproduisent le montant imprimé à l’arrondi près. Le montant des factures antérieures impayées mentionné sur la pièce n’est pas inclus dans le net de cette facture.

## Simulation avec les prévisions du projet

Le même barème **simplifié et fixe** (0,291 TND/kWh) est appliqué aux consommations actives réelles et prédites sur validation et test. Les prévisions proviennent des résultats étape 4. Les kWh mensuels sont estimés à partir des intervalles évalués ; les mois où la couverture est inférieure à 95% sont marqués insuffisants et exclus du classement d’erreur financière. La mise à l’échelle vers le mois complet suppose que les mesures manquantes ont une consommation moyenne comparable aux mesures disponibles. Les modèles se choisissent sur validation ; le test reste l’évaluation finale.

<<<<<<< HEAD
La facture de septembre 2026 sert à calibrer la formule mais **n’est pas une facture de référence utilisée pour l’évaluation**. Les intervalles de compteur du test couvrent septembre 2026, mais ne représentent pas cette pièce de facturation ; la comparaison reste une simulation simplifiée.
=======
La facture de septembre 2026 sert à calibrer la formule et son mois se trouve dans la période de données du nouveau jeu. Elle ne constitue toutefois pas une validation indépendante : les paramètres tarifaires ont été relevés sur cette même facture, et le scénario reste simplifié.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

### Erreur des factures mensuelles simulées

Le modèle est choisi sur les mois complets de validation, puis mesuré sur les mois complets du test. Le meilleur sur validation est **Persistance**.

| Modèle | Mois complets | MAE (TND) | RMSE (TND) | WAPE |
|---|---:|---:|---:|---:|
| Persistance | 6 | 2,017 | 2,744 | 0,01 % |
| Ridge | 6 | 52,657 | 59,580 | 0,32 % |
| HistGradientBoosting | 6 | 74,329 | 131,003 | 0,45 % |
| RandomForest | 6 | 83,578 | 179,731 | 0,50 % |
| LightGBM | 6 | 93,260 | 155,876 | 0,56 % |
| XGBoost | 6 | 95,421 | 161,456 | 0,57 % |
| ExtraTrees | 6 | 104,398 | 204,447 | 0,63 % |
| SVR_RBF_2000 | 6 | 133,771 | 165,695 | 0,81 % |
| Persistance_24h | 6 | 206,153 | 242,442 | 1,24 % |
| MLP | 6 | 438,981 | 684,065 | 2,64 % |

Résultats test après ce choix, pour information :

| Modèle | Mois complets | MAE (TND) | RMSE (TND) | WAPE |
|---|---:|---:|---:|---:|
<<<<<<< HEAD
| Persistance | 15 | 4,023 | 6,168 | 0,02 % |
| Ridge | 15 | 73,387 | 84,063 | 0,34 % |
| RandomForest | 15 | 169,795 | 239,805 | 0,79 % |
| HistGradientBoosting | 15 | 187,008 | 259,310 | 0,87 % |
| XGBoost | 15 | 193,279 | 279,973 | 0,90 % |
| ExtraTrees | 15 | 194,223 | 312,226 | 0,91 % |
| LightGBM | 15 | 204,764 | 295,176 | 0,95 % |
| SVR_RBF_2000 | 15 | 216,594 | 359,277 | 1,01 % |
| Persistance_24h | 15 | 254,716 | 327,748 | 1,19 % |
| MLP | 15 | 455,358 | 561,161 | 2,12 % |
=======
| Persistance | 13 | 3,808 | 5,932 | 0,02 % |
| RandomForest | 13 | 208,324 | 290,409 | 0,99 % |
| HistGradientBoosting | 13 | 211,017 | 312,026 | 1,00 % |
| LightGBM | 13 | 217,983 | 315,785 | 1,03 % |
| XGBoost | 13 | 222,271 | 308,986 | 1,05 % |
| ExtraTrees | 13 | 227,228 | 337,247 | 1,08 % |
| Persistance_24h | 13 | 263,020 | 341,765 | 1,25 % |
| SVR_RBF_2000 | 13 | 344,642 | 516,352 | 1,63 % |
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

La persistance peut mieux préserver la somme mensuelle même si un modèle d’arbres a une MAE plus basse sur chaque intervalle de 15 minutes. L’agrégation de facturation évalue donc une autre qualité du modèle que l’erreur ponctuelle.

## Scénarios distincts au tarif moyenne tension publié par STEG

En complément de la reconstitution de la facture et du scénario simplifié ci-dessus, une simulation séparée utilise la page officielle STEG, qui indique des prix hors taxes à compter du 1er octobre 2022. Les modes proposés sont le tarif uniforme (291 millimes/kWh et 5 000 millimes/kVA/mois) et le tarif à postes horaires (jour 290, pointe soir 377 et nuit 222 millimes/kWh, redevance 11 000 millimes/kW/mois). La surtaxe municipale publiée est 5 millimes/kWh et la TVA est 19 % pour les usages non-irrigation.

Les horaires suivent l'image « Voir le régime horaire » de la même page : octobre–mars, jour 06:30–17:30 et pointe soir 17:30–21:30; avril–septembre, jour 06:30–19:00 et pointe soir 19:00–23:00; la nuit couvre le reste. La colonne « pointe matin été » à 417 millimes/kWh est documentée dans la configuration, mais non appliquée au scénario trois postes. Les horodatages des exports n'indiquent pas de fuseau; leur interprétation comme heure locale est une hypothèse.

La simulation publiée utilise 600 comme puissance souscrite par défaut, reprise de la facture exemple, mais l'unité kW/kVA doit être confirmée sur le contrat. La mise à l'échelle mensuelle est faite séparément par poste pour éviter de reporter les heures manquantes vers d'autres tranches. Les résultats restent une comparaison de barèmes publiés, pas une facture réglementaire : coefficient K/bonification, RTI, pénalité ou bonus cos φ et frais propres au contrat sont exclus. La formule PF n'est pas calculée faute de source contractuelle vérifiée.

## Résultats produits

- `reconstitution_facture_exemple.csv` : lignes et montants reconstruits de la facture.
- `parametres_scenario.json` : hypothèses de reconstitution de la facture et source du scénario STEG publié.
- `tarifs_steg_publies.json` : tarifs publiés, horaires utilisés, hypothèses et exclusions modifiables.
- `simulation_factures_mensuelles.csv` : factures réelles et prédites par mois, segment et modèle.
- `erreur_facture_par_modele.csv` : MAE, RMSE, biais et WAPE des montants sur les mois dont la couverture est suffisante.
- `simulation_factures_tarifs_steg.csv` : comparaison mensuelle réelle/prédite en tarifs uniforme et postes horaires publiés, avec kWh ventilés par tranche.
- `erreur_facture_tarifs_steg.csv` : métriques financières séparées par modèle et scénario tarifaire.
- `modeliser_facture.py` : code Python reproductible.

## Limites à respecter

La grille STEG utilisée est celle publiée à compter du 01/10/2022; vérifier le tarif en vigueur, le type de contrat et l'unité de puissance souscrite auprès du fournisseur. La source publique ne résout pas la formule contractuelle du coefficient K ni la pénalité de facteur de puissance; ces lignes ne sont donc pas extrapolées. Les résultats ne doivent pas être présentés comme une facture officielle.
