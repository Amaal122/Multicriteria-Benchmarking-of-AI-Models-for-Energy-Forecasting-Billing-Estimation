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

La facture de septembre 2026 sert à calibrer la formule mais **n’est pas une observation du test** : la série du projet s’arrête en février 2026. La comparaison test n’est donc pas une validation sur cette facture.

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
| Persistance | 5 | 2,918 | 4,155 | 0,01 % |
| HistGradientBoosting | 5 | 140,408 | 184,098 | 0,70 % |
| LightGBM | 5 | 143,869 | 196,360 | 0,72 % |
| XGBoost | 5 | 146,846 | 198,215 | 0,74 % |
| ExtraTrees | 5 | 151,553 | 228,658 | 0,76 % |
| RandomForest | 5 | 160,881 | 219,035 | 0,81 % |
| Persistance_24h | 5 | 306,560 | 403,325 | 1,54 % |
| SVR_RBF_2000 | 5 | 361,252 | 502,959 | 1,81 % |

La persistance peut mieux préserver la somme mensuelle même si un modèle d’arbres a une MAE plus basse sur chaque intervalle de 15 minutes. L’agrégation de facturation évalue donc une autre qualité du modèle que l’erreur ponctuelle.

## Résultats produits

- `reconstitution_facture_exemple.csv` : lignes et montants reconstruits de la facture.
- `parametres_scenario.json` : hypothèses modifiables et limites du scénario.
- `simulation_factures_mensuelles.csv` : factures réelles et prédites par mois, segment et modèle.
- `erreur_facture_par_modele.csv` : MAE, RMSE, biais et WAPE des montants sur les mois dont la couverture est suffisante.
- `modeliser_facture.py` : code Python reproductible.

## Limites à respecter

La pièce jointe ne détaille pas le calendrier des tranches jour/soir/pointe/nuit, les kWh facturés dans chacune, la grille saisonnière, ni la formule de pénalité du facteur de puissance. Le scénario ne peut donc pas être présenté comme le modèle tarifaire STEG complet ou comme un calcul réglementaire de facture. Le coefficient K est relevé mais non utilisé faute de formule d’application visible. Les charges fixes et taux déduits d’une seule facture sont des hypothèses de simulation, à confirmer avant tout usage opérationnel.
