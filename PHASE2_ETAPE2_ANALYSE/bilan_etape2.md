# Étape 2 — Analyse exploratoire des données

Analyse du compteur agrégé `EM_VIRTUAL` à partir des données traitées à l’étape 1. Les horodatages gardent l’heure inscrite dans la source ; le fuseau horaire n’est pas fourni. Les valeurs absentes ne sont pas imputées.

## Résumé

- Créneaux sur la grille : **157 825**
- Énergie active valide : **150 643** intervalles ; moyenne **15,863 kWh/15 min**, médiane **13,400**, P95 **33,900**.
- Puissance moyenne (champ de la source) : **63,453 kW**.
- Pointe active observée : **332,14 kW**, le **2026-06-06T10:45:00**.
- Jours avec 96 valeurs d’énergie : **1 536 / 1 645**.
- Puissance moyenne semaine : **67,57 kW** ; week-end : **53,17 kW**.
- Profil horaire moyen : maximum à **11 h (79,36 kW)**, minimum à **04 h (51,57 kW)**.
- Saison la plus élevée : **Ete (87,77 kW)** ; plus basse : **Hiver (39,91 kW)**.

## Valeurs manquantes

| Grandeur | Manquantes |
|---|---:|
| Énergie active (kWh) | 7 182 |
| Énergie réactive (kvarh) | 7 182 |
| Puissance active maximale (kW) | 7 117 |
| Puissance apparente maximale (kVA) | 7 117 |

Les comparaisons de périodes doivent être lues avec leur nombre de mesures valides ; les mois incomplets ne sont pas directement comparables aux mois complets.

## Fichiers de résultats

- `statistiques_globales.csv`, `profil_horaire.csv`, `profil_jour_semaine.csv`, `profil_saison.csv`.
- `consommation_mensuelle.csv`, `consommation_annuelle.csv`, `indicateurs_journaliers.csv`.
- `visualisations_analyse.html` et `visualisations_complementaires.html` : graphiques exploratoires.

Ces constats décrivent uniquement le compteur agrégé. Ils ne prouvent pas une cause et ne constituent pas des résultats de prédiction.
