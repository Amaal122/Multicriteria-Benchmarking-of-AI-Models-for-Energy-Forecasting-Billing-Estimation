# Étape 2 — Analyse exploratoire des données

Analyse du compteur agrégé `EM_VIRTUAL` à partir des données traitées à l’étape 1. Les horodatages gardent l’heure inscrite dans la source ; le fuseau horaire n’est pas fourni. Les valeurs absentes ne sont pas imputées.

## Résumé

- Créneaux sur la grille : **157 825**
<<<<<<< HEAD
- Énergie active valide : **154 576** intervalles ; moyenne **15,735 kWh/15 min**, médiane **13,200**, P95 **33,700**.
- Puissance moyenne (champ de la source) : **62,941 kW**.
- Pointe active observée : **332,14 kW**, le **2026-06-06T10:45:00**.
- Jours avec 96 valeurs d’énergie : **1 577 / 1 645**.
- Puissance moyenne semaine : **66,98 kW** ; week-end : **52,83 kW**.
- Profil horaire moyen : maximum à **11 h (78,69 kW)**, minimum à **04 h (51,14 kW)**.
=======
- Énergie active valide : **150 643** intervalles ; moyenne **15,863 kWh/15 min**, médiane **13,400**, P95 **33,900**.
- Puissance moyenne (champ de la source) : **63,453 kW**.
- Pointe active observée : **332,14 kW**, le **2026-06-06T10:45:00**.
- Jours avec 96 valeurs d’énergie : **1 536 / 1 645**.
- Puissance moyenne semaine : **67,57 kW** ; week-end : **53,17 kW**.
- Profil horaire moyen : maximum à **11 h (79,36 kW)**, minimum à **04 h (51,57 kW)**.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb
- Saison la plus élevée : **Ete (87,77 kW)** ; plus basse : **Hiver (39,91 kW)**.

## Valeurs manquantes

| Grandeur | Manquantes |
|---|---:|
<<<<<<< HEAD
| Énergie active (kWh) | 3 249 |
| Énergie réactive (kvarh) | 3 249 |
| Puissance active maximale (kW) | 3 181 |
| Puissance apparente maximale (kVA) | 3 181 |
=======
| Énergie active (kWh) | 7 182 |
| Énergie réactive (kvarh) | 7 182 |
| Puissance active maximale (kW) | 7 117 |
| Puissance apparente maximale (kVA) | 7 117 |
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb

Les comparaisons de périodes doivent être lues avec leur nombre de mesures valides ; les mois incomplets ne sont pas directement comparables aux mois complets.

## Fichiers de résultats

- `statistiques_globales.csv`, `profil_horaire.csv`, `profil_jour_semaine.csv`, `profil_saison.csv`.
- `consommation_mensuelle.csv`, `consommation_annuelle.csv`, `indicateurs_journaliers.csv`.
- `visualisations_analyse.html` et `visualisations_complementaires.html` : graphiques exploratoires.

Ces constats décrivent uniquement le compteur agrégé. Ils ne prouvent pas une cause et ne constituent pas des résultats de prédiction.
