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

La facture de septembre 2026 sert à calibrer la formule et son mois se trouve dans la période de données du nouveau jeu. Elle ne constitue toutefois pas une validation indépendante : les paramètres tarifaires ont été relevés sur cette même facture, et le scénario reste simplifié.

### Erreur des factures mensuelles simulées

Le modèle est choisi sur les mois complets de validation, puis mesuré sur les mois complets du test. Le meilleur sur validation est **Persistance**.

| Modèle | Mois complets | MAE (TND) | RMSE (TND) | WAPE |
|---|---:|---:|---:|---:|
| Persistance | 6 | 2,017 | 2,744 | 0,01 % |
| SVR_RBF_2000 | 6 | 72,856 | 108,226 | 0,44 % |
| HistGradientBoosting | 6 | 73,389 | 117,142 | 0,44 % |
| XGBoost | 6 | 97,198 | 163,285 | 0,59 % |
| RandomForest | 6 | 99,499 | 191,697 | 0,60 % |
| LightGBM | 6 | 112,027 | 174,434 | 0,67 % |
| ExtraTrees | 6 | 123,426 | 219,114 | 0,74 % |
| Persistance_24h | 6 | 206,153 | 242,442 | 1,24 % |

Résultats test après ce choix, pour information :

| Modèle | Mois complets | MAE (TND) | RMSE (TND) | WAPE |
|---|---:|---:|---:|---:|
| Persistance | 13 | 3,808 | 5,932 | 0,02 % |
| RandomForest | 13 | 208,324 | 290,409 | 0,99 % |
| HistGradientBoosting | 13 | 211,017 | 312,026 | 1,00 % |
| LightGBM | 13 | 217,983 | 315,785 | 1,03 % |
| XGBoost | 13 | 222,271 | 308,986 | 1,05 % |
| ExtraTrees | 13 | 227,228 | 337,247 | 1,08 % |
| Persistance_24h | 13 | 263,020 | 341,765 | 1,25 % |
| SVR_RBF_2000 | 13 | 344,642 | 516,352 | 1,63 % |

La persistance peut mieux préserver la somme mensuelle même si un modèle d’arbres a une MAE plus basse sur chaque intervalle de 15 minutes. L’agrégation de facturation évalue donc une autre qualité du modèle que l’erreur ponctuelle.

## Résultats produits

- `reconstitution_facture_exemple.csv` : lignes et montants reconstruits de la facture.
- `parametres_scenario.json` : hypothèses modifiables et limites du scénario.
- `simulation_factures_mensuelles.csv` : factures réelles et prédites par mois, segment et modèle.
- `erreur_facture_par_modele.csv` : MAE, RMSE, biais et WAPE des montants sur les mois dont la couverture est suffisante.
- `modeliser_facture.py` : code Python reproductible.

## Limites à respecter

La pièce jointe ne détaille pas le calendrier des tranches jour/soir/pointe/nuit, les kWh facturés dans chacune, la grille saisonnière, ni la formule de pénalité du facteur de puissance. Le scénario ne peut donc pas être présenté comme le modèle tarifaire STEG complet ou comme un calcul réglementaire de facture. Le coefficient K est relevé mais non utilisé faute de formule d’application visible. Les charges fixes et taux déduits d’une seule facture sont des hypothèses de simulation, à confirmer avant tout usage opérationnel.
