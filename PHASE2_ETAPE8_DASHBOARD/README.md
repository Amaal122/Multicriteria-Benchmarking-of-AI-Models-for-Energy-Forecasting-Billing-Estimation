# Étape 8 — Tableau de bord interactif

Le tableau de bord affiche les courbes mesuré/prévu, les métriques de prévision, le classement multicritère pour une cible, la simulation de factures mensuelles avec sélection du modèle et de la période, l'export CSV de la comparaison affichée, et le détail reconstitué de la facture STEG exemple de septembre 2026.

## Lancer sur Windows

Depuis le dossier racine `SMART GRID`, exécuter dans PowerShell :

```powershell
python PHASE2_ETAPE8_DASHBOARD\dashboard.py
```

Le navigateur s'ouvre sur `http://127.0.0.1:8765`. Laisser la fenêtre PowerShell ouverte pendant la consultation. Pour arrêter le tableau de bord, appuyer sur `Ctrl+C` dans cette fenêtre.

## Dépendances et données

Le programme utilise uniquement la bibliothèque standard de Python ; aucune installation supplémentaire n'est requise. Il lit directement les CSV des étapes 4, 5 et 6, publiés avec Git LFS. Il ne réentraîne pas les modèles et ne modifie pas les fichiers de résultats. Activer Git LFS au clonage pour récupérer les CSV et remplir le tableau de bord.

Le serveur écoute uniquement sur `127.0.0.1`, donc le tableau de bord reste accessible depuis cet ordinateur. La facture compare le scénario mensuel au modèle de persistance. Le tarif utilisé est simplifié et ne constitue pas un calcul réglementaire complet de facture STEG.
