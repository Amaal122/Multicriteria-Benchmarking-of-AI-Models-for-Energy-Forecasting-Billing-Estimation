# Étape 1 — Traitement et préparation des données

## Traitements

- Source : `PHASE1_RESULTATS/serie_15min_nettoyee.csv`.
- Vérification des dates, tri chronologique et élimination des doublons.
- Régularisation à un pas de 15 minutes ; mesures absentes laissées vides.
- Aucune imputation. `ligne_source_presente` vaut 1 pour une ligne source et 0 pour un créneau ajouté.

## Résultat

<<<<<<< HEAD
- Horodatages source valides : **157 730**
- Doublons écartés : **0** ; horodatages invalides : **0**
- Période : **2022-06-01 00:00** à **2026-12-01 00:00**
- Créneaux réguliers attendus : **157 825** ; créneaux absents ajoutés : **95**

| Grandeur | Présentes | Manquantes |
|---|---:|---:|
| Énergie active (kWh) | 154 576 | 3 249 |
| Énergie réactive (kvarh) | 154 576 | 3 249 |
| Puissance active maximale (kW) | 154 644 | 3 181 |
| Puissance apparente maximale (kVA) | 154 644 | 3 181 |
=======
- Horodatages source valides : **153 797**
- Doublons écartés : **0** ; horodatages invalides : **0**
- Période : **2022-06-01 00:00** à **2026-12-01 00:00**
- Créneaux réguliers attendus : **157 825** ; créneaux absents ajoutés : **4 028**

| Grandeur | Présentes | Manquantes |
|---|---:|---:|
| Énergie active (kWh) | 150 643 | 7 182 |
| Énergie réactive (kvarh) | 150 643 | 7 182 |
| Puissance active maximale (kW) | 150 708 | 7 117 |
| Puissance apparente maximale (kVA) | 150 708 | 7 117 |
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

Fichier obtenu : `donnees_preparees_15min.csv`.
