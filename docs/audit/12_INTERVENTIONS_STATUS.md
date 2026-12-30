# NOVA Brain - état vérifiable des 12 interventions

Périmètre : branche `audit-complet`, version Windows B2B locale. Ce document est un constat technique, pas une certification. Ne jamais déclarer une intervention « validée » sans journal d'exécution ou test de bout en bout.

| # | Intervention | Constat | Statut |
|---|---|---|---|
| 1 | Backend Python | Routes FastAPI et garde d'origine présents. Revue exhaustive et tests API non démontrés. | Partiel |
| 2 | Données codées en dur | `scripts/audit_commercial_literals.py` existe, mais ses résultats et leur revue manuelle ne sont pas documentés. Le fichier `vault/veille.json` contient des sources et mots-clés de veille prédéfinis, qui ne sont pas des clients ou ventes mais doivent rester configurables. | Non validé |
| 3 | Calculs CA, commissions, budget | Le classificateur distingue factures et ventes. Aucune validation chiffrée de bout en bout sur données autorisées n'est enregistrée. | Non validé |
| 4 | Classification | Priorité au choix utilisateur avec empreinte SHA-256 dans `DocumentKindClassifier`. Extraction et classement sur PDF scannés non démontrés. | Partiel |
| 5 | Moteurs et onglets | Le registre de catégories est lu par le classificateur central. La cohérence des autres consommateurs et vues n'est pas démontrée. | Partiel |
| 6 | Doublons | Aucune preuve d'idempotence des imports ni de non-double comptage sur tous les moteurs. | Non validé |
| 7 | Sécurité import | Prévisualisation et sélection explicite pour dossier Tauri, contrôle d'origine HTTP. L'API locale n'a pas encore de véritable authentification par session. | Partiel |
| 8 | Tests automatisés | Workflows GitHub Actions et tests présents. Résultats d'exécution non collectés dans ce rapport. | Non validé |
| 9 | Compilation React | Workflow de build présent, aucun résultat de build confirmé ici. | Non validé |
| 10 | Réinitialisation | Inventaire en lecture seule présent. `/workspace/clear` ne couvre pas tous les emplacements et ne doit pas servir de reset complet. | Bloqué |
| 11 | Dépendances et licences | Inventaire exhaustif des versions et droits de redistribution non fourni. | Non validé |
| 12 | Documentation | Notes RGPD, IA, CRA, sécurité et licence préparatoires. Revue juridique et preuves manquantes. | Partiel |

## Anomalies et risques concrets à traiter

1. `backend/api/routes/workspace.py` : `/workspace/clear` supprime seulement des fichiers de types connus dans `documents/imports` et `documents/suppliers`, sans inventaire de tous les fichiers dérivés. Ne pas l'utiliser comme remise à zéro générale.
2. `backend/api/routes/import_review.py` : l'import confirmé copie des fichiers puis enregistre les décisions ; si l'enregistrement échoue, les fichiers peuvent déjà être copiés. Prévoir une transaction ou une restauration.
3. `backend/core/memory/document_kind_classifier.py` : une confirmation utilisateur de type `ventes` reste une classification, non une preuve comptable. Vérifier les lignes sources avant toute addition au CA.
4. `frontend/src/views/ImportView.tsx` : le parcours navigateur et le parcours Tauri ne disposent pas encore de la même profondeur de prévisualisation et de correction.
5. `backend/api/main.py` : l'origine HTTP ne remplace pas l'authentification d'un processus local.
6. Les tests actuels sont majoritairement unitaires ; ils ne prouvent ni le bon fonctionnement Windows ni la cohérence des onglets.

## Critères de clôture

- Journaux verts de tests Python, lint et build React, liés à un SHA précis.
- Test d'installation Tauri Windows sur PC vierge, sans outils de développement.
- Jeu de documents réels autorisés avec classement attendu, extraction attendue et contrôle manuel des montants.
- Zéro doublon comptable lors d'un second import du même document.
- Toutes les catégories utilisateur appliquées aux vues concernées.
- Réinitialisation précédée d'une sauvegarde vérifiée, puis contrôle d'un espace commercial vide sans toucher aux paramètres.
- Revue des licences et validation juridique avant commercialisation.

Aucune donnée commerciale locale n'a été effacée par cet audit.
