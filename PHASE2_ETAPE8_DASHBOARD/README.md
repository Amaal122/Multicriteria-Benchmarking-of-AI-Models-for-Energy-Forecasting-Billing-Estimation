# Étape 8 — Tableau de bord interactif

Le tableau de bord affiche l'historique du compteur EM_VIRTUAL (agrégation horaire, journalière ou 15 minutes), les indicateurs et alertes de dépassement de puissance, les courbes mesuré/prévu, les métriques de prévision, le classement multicritère, les simulations de factures simplifiée et selon les tarifs MT STEG publiés, l'export CSV et la reconstitution de la facture exemple.

## Lancer sur Windows

Depuis le dossier racine `SMART GRID`, exécuter dans PowerShell :

```powershell
python PHASE2_ETAPE8_DASHBOARD\dashboard.py
```

Le navigateur s'ouvre sur `http://127.0.0.1:8765`. Laisser la fenêtre PowerShell ouverte pendant la consultation. Pour arrêter le tableau de bord, appuyer sur `Ctrl+C` dans cette fenêtre.

## Dépendances et données

Le programme utilise uniquement la bibliothèque standard de Python ; aucune installation supplémentaire n'est requise. Il lit la série préparée de l'étape 1 ainsi que les résultats CSV des étapes 4, 5 et 6. La simulation STEG s'appuie sur `tarifs_steg_publies.json` et `simulation_factures_tarifs_steg.csv`, produits par `modeliser_facture.py`. Il ne réentraîne pas les modèles. Activer Git LFS au clonage pour récupérer les CSV et remplir le tableau de bord.

Le serveur écoute uniquement sur `127.0.0.1`, donc le tableau de bord reste accessible depuis cet ordinateur. Le scénario tarifaire STEG reprend la grille affichée par la STEG à compter du 01/10/2022; il n'est pas validé avec le contrat du compteur et exclut le coefficient K, le RTI et la pénalité cos φ. Vérifier les unités de puissance et le barème en vigueur avant usage opérationnel. L'historique ne contient pas de mesure cos φ par intervalle : l'alerte cos φ ne s'applique qu'à une lecture manuelle, et n'est pas présentée comme une alerte historique.
