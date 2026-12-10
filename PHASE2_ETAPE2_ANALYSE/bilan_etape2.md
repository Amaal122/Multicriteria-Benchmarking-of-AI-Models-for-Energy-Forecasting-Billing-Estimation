# Étape 2 — Analyse exploratoire des données

Analyse du compteur agrégé `EM_VIRTUAL` à partir des données traitées à l’étape 1. Les horodatages gardent l’heure inscrite dans la source ; le fuseau horaire n’est pas fourni. Les valeurs absentes ne sont pas imputées.

## Résumé

- Créneaux sur la grille : **128 737**
- Énergie active valide : **120 154** intervalles ; moyenne **15,120 kWh/15 min**, médiane **12,600**, P95 **32,700**.
- Puissance moyenne (champ de la source) : **60,481 kW**.
- Pointe active observée : **290,25 kW**, le **2025-09-01T14:30:00**.
- Jours avec 96 valeurs d’énergie : **1 239 / 1 342**.
- Puissance moyenne semaine : **64,46 kW** ; week-end : **50,48 kW**.
- Profil horaire moyen : maximum à **11 h (76,23 kW)**, minimum à **04 h (48,67 kW)**.
- Saison la plus élevée : **Ete (86,92 kW)** ; plus basse : **Printemps (37,64 kW)**.

## Valeurs manquantes

| Grandeur | Manquantes |
|---|---:|
| Énergie active (kWh) | 8 583 |
| Énergie réactive (kvarh) | 8 583 |
| Puissance active maximale (kW) | 8 549 |
| Puissance apparente maximale (kVA) | 8 549 |

Les comparaisons de périodes doivent être lues avec leur nombre de mesures valides. À titre d’exemple, août 2025 ne contient qu’une mesure d’énergie ; son total n’est pas un mois représentatif.

## Fichiers de résultats

- `statistiques_globales.csv`, `profil_horaire.csv`, `profil_jour_semaine.csv`, `profil_saison.csv`.
- `consommation_mensuelle.csv`, `consommation_annuelle.csv`, `indicateurs_journaliers.csv`.
- `visualisations_analyse.html` et `visualisations_complementaires.html` : graphiques exploratoires.

Ces constats décrivent uniquement le compteur agrégé. Ils ne prouvent pas une cause et ne constituent pas des résultats de prédiction.
