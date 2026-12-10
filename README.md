# Smart Grid — Projet 2

Projet de prévision de la consommation électrique à 15 minutes, comparaison multicritère de modèles et simulation indicative de factures mensuelles.

## Parcours du projet

1. `PHASE2_ETAPE1_TRAITEMENT` — régularisation et préparation des données.
2. `PHASE2_ETAPE2_ANALYSE` — analyse exploratoire et visualisations.
3. `PHASE2_ETAPE3_VARIABLES` — variables explicatives et jeu supervisé.
4. `PHASE2_ETAPE4_RANDOM_FOREST` — benchmark Python de plusieurs modèles.
5. `PHASE2_ETAPE5_FACTURATION` — reconstitution de la facture exemple et simulations mensuelles.
6. `PHASE2_ETAPE6_EVALUATION` — classement multicritère sur validation et scores finaux sur test.
7. `PHASE2_ETAPE7_SYNTHESE` — synthèse finale.
8. `PHASE2_ETAPE8_DASHBOARD` — tableau de bord Python local.

Les bilans et scripts détaillés se trouvent dans le dossier de chaque étape. Tous les CSV du projet sont publiés avec Git LFS. Les classeurs Excel, les bibliothèques locales `vendor/` et les fichiers Python compilés restent exclus.

## Recalculer les résultats depuis les exports bruts

Placer les exports SINERT dans `SINERT_DATA_CONCENTRATOR/` (ou, comme dans le nouveau jeu, dans `SINERT_DATA_CONCENTRATOR (1)/SINERT_DATA_CONCENTRATOR/`), puis exécuter depuis la racine :

```powershell
node phase1_sinert.js
python PHASE2_ETAPE1_TRAITEMENT\traiter_donnees.py
python PHASE2_ETAPE2_ANALYSE\analyse_exploratoire.py
python PHASE2_ETAPE3_VARIABLES\construire_variables.py
python PHASE2_ETAPE4_RANDOM_FOREST\benchmark_modeles.py
python PHASE2_ETAPE4_RANDOM_FOREST\generer_rapport_comparaison.py
python PHASE2_ETAPE5_FACTURATION\modeliser_facture.py
python PHASE2_ETAPE6_EVALUATION\evaluer_multicritere.py
```

La synthèse de l'étape 7 est rédigée à partir des nouveaux bilans ; le tableau de bord de l'étape 8 lit les sorties recalculées.

## Démarrer le tableau de bord

Avec Python 3.11, depuis la racine du projet :

```powershell
python PHASE2_ETAPE8_DASHBOARD\dashboard.py
```

Le navigateur s'ouvre sur `http://127.0.0.1:8765`. Le tableau de bord lit les résultats d'étapes présents localement et utilise la bibliothèque standard Python.

## Reproduire le benchmark

Installer Git LFS et les dépendances listées dans `PHASE2_ETAPE4_RANDOM_FOREST/requirements.txt`, puis lancer `benchmark_modeles.py`. Les CSV suivis par Git LFS sont récupérés au clonage si Git LFS est activé. Les classeurs Excel, `vendor/` et les fichiers Python compilés sont exclus.

## Interprétation

Le tarif de facturation est un scénario fixe simplifié, calibré à partir d'une facture exemple. Il ne représente pas le barème STEG complet et ne constitue pas un calcul réglementaire de facture. Le benchmark concerne un compteur agrégé et un horizon de 15 minutes ; consulter les bilans d'étape pour les limites et les détails de validation.
