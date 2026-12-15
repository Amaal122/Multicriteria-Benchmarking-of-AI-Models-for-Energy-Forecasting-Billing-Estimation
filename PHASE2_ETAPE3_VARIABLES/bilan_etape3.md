# Étape 3 — Construction des variables de prédiction

Chaque ligne utilise les mesures connues à l’instant t pour prédire les quatre grandeurs mesurées à t+15 minutes. X contient **27 variables explicatives** ; y contient **4 cibles**.

## Entrées

Pour chaque grandeur physique : mesure actuelle, retard de 15 minutes, retard d’une heure, mesure au même quart d’heure la veille, et mesure au même quart d’heure la semaine précédente. Sept variables calendaires décrivent l’heure, le jour de semaine, le jour de l’année (encodages sinus/cosinus) et le week-end au moment de la cible.

Les retards sont pris sur la grille régulière de 15 minutes ; les grands trous restent des trous. Une ligne dont un historique ou une cible manque est exclue. Aucune imputation n’est faite.

## Résultat

<<<<<<< HEAD
- Exemples supervisés complets : **152 447**.
- Exemples écartés pour historique incomplet : **5 343**.
- Exemples écartés pour au moins une cible manquante : **34**.
=======
- Exemples supervisés complets : **147 000**.
- Exemples écartés pour historique incomplet : **10 789**.
- Exemples écartés pour au moins une cible manquante : **35**.
>>>>>>> 96c3e9d74e240b341721f174c26e53988a0c67cb
- Doublons ignorés : **0**.

## Fichiers produits

- `jeu_supervise_15min.csv` : jeu complet prêt pour le découpage chronologique.
- `apercu_jeu_supervise.csv` : les quinze premières lignes.
- `dictionnaire_variables.csv` : rôle, unité et définition des variables.
- `construire_variables.py` : code Python reproductible.

Cette étape ne découpe pas les segments et n’entraîne aucun modèle. Le fuseau des horodatages n’étant pas documenté, les variables de calendrier suivent l’heure consignée dans la source.
