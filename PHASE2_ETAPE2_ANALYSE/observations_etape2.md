# Résultats à retenir — étape 2

- La puissance moyenne calculée est de **60,481 kW** sur les mesures disponibles.
- La puissance moyenne est d'environ **64,46 kW en semaine** et **50,48 kW le week-end** pour le compteur agrégé.
- Dans le profil horaire moyen, le niveau le plus haut est autour de **11 h (76,23 kW)** et le plus bas autour de **4 h (48,67 kW)**.
- La pointe de puissance active réellement observée est de **290,25 kW le 1er septembre 2025 à 14 h 30**.
- Sur les 1 342 dates de la série, **1 239 jours** ont les 96 valeurs d'énergie active attendues.

## Comment lire ces résultats

Ils décrivent uniquement le compteur agrégé `EM_VIRTUAL`. Le contraste semaine/week-end et le profil par heure sont des associations observées ; ils ne permettent pas d'en déduire la cause. La pointe est une mesure historique, pas une prévision.

Les mois avec peu de mesures valides ne sont pas comparables aux mois complets. Par exemple, août 2025 n'a qu'une seule mesure d'énergie active valide dans la série ; son total mensuel ne représente donc pas un mois complet. Vérifier `consommation_mensuelle.csv` et la colonne `mesures_energie_active_valides` avant d'interpréter un total.

Les valeurs par heure, jour, saison et mois sont calculées à partir des mesures disponibles, sans imputation. Le fuseau horaire n'étant pas précisé dans les exports, les heures sont celles enregistrées dans les fichiers.
