# Étape 1 — Traitement et préparation des données

## Traitements

- Source : `PHASE1_RESULTATS/serie_15min_nettoyee.csv`.
- Vérification des dates, tri chronologique et élimination des doublons.
- Régularisation à un pas de 15 minutes ; mesures absentes laissées vides.
- Aucune imputation. `ligne_source_presente` vaut 1 pour une ligne source et 0 pour un créneau ajouté.

## Résultat

- Horodatages source valides : **122 981**
- Doublons écartés : **0** ; horodatages invalides : **0**
- Période : **2022-06-01 00:00** à **2026-02-01 00:00**
- Créneaux réguliers attendus : **128 737** ; créneaux absents ajoutés : **5 756**

| Grandeur | Présentes | Manquantes |
|---|---:|---:|
| Énergie active (kWh) | 120 154 | 8 583 |
| Énergie réactive (kvarh) | 120 154 | 8 583 |
| Puissance active maximale (kW) | 120 188 | 8 549 |
| Puissance apparente maximale (kVA) | 120 188 | 8 549 |

Fichier obtenu : `donnees_preparees_15min.csv`.
