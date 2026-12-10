# Résultats à retenir — étape 2

- La puissance moyenne calculée est de **63,453 kW** sur les mesures disponibles.
- La puissance moyenne est d'environ **67,57 kW en semaine** et **53,17 kW le week-end** pour le compteur agrégé.
- Dans le profil horaire moyen, le niveau le plus haut est autour de **11 h (79,36 kW)** et le plus bas autour de **4 h (51,57 kW)**.
- La pointe de puissance active réellement observée est de **332,14 kW le 6 juin 2026 à 10 h 45**.
- Sur les **1 645 jours** de la série, **1 536 jours** ont les 96 valeurs d'énergie active attendues.

## Comment lire ces résultats

Ils décrivent uniquement le compteur agrégé `EM_VIRTUAL`. Le contraste semaine/week-end et le profil par heure sont des associations observées ; ils ne permettent pas d'en déduire la cause. La pointe est une mesure historique, pas une prévision.

Les mois avec peu de mesures valides ne sont pas comparables aux mois complets. Vérifier `consommation_mensuelle.csv` et la colonne `mesures_energie_active_valides` avant d'interpréter un total.

Les valeurs par heure, jour, saison et mois sont calculées à partir des mesures disponibles, sans imputation. Le fuseau horaire n'étant pas précisé dans les exports, les heures sont celles enregistrées dans les fichiers.
