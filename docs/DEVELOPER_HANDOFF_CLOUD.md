# NOVA Brain - Dossier de revue technique cloud

Etat au 25 decembre 2026. Branche de travail : `audit-complet`. Document pour revue par un developpeur externe, sans exposition de secrets.

## Objectif produit
Un seul parcours dans l'application : connexion, choix de l'entreprise, import fichier/dossier, extraction et classification via le moteur Import existant, validation humaine, consultation dans les onglets Tarifs/Fournisseurs/Commandes/Centre de decision. Un document physique unique peut etre lie a plusieurs onglets. Donnees reelles uniquement ; aucune valeur commerciale inventee.

## Architecture actuelle
- Frontend : React/TypeScript/Vite, heberge sur Vercel ; version bureau Tauri distincte.
- Authentification, stockage documentaire prive, organisations et droits : Supabase (RLS).
- API cloud : FastAPI sur Render, entree `backend.api.cloud_app:app`, routes de sante et extraction PDF.
- Backend metier historique : `backend.api.main:app`, routes de type `/workspace` utilisees par certains modules frontend. Ce moteur n'est **pas** automatiquement disponible sur Render.
- IA locale historique : Ollama/Qwen ; non garantie dans le deploiement cloud.

## Fichiers a examiner en priorite
- `frontend/src/App.tsx` : navigation, indicateurs de connexion, vues metier.
- `frontend/src/services/apiClient.ts` et `workspaceService.ts` : configuration API et appels `/workspace`.
- `frontend/src/services/importsService.ts` : ancien import local.
- `frontend/src/documents/IntegratedImportView.tsx`, `CloudFolderUpload.tsx`, `documentTabs.ts`, `DocumentClassification.tsx`, `LinkedDocuments.tsx` : integration cloud et associations.
- `backend/api/cloud_app.py`, `backend/api/cloud_pdf_routes.py`, `backend/api/main.py` : differences API cloud / API metier.
- `supabase/migrations/20261225090000_nova_document_tabs.sql` : associations de documents par onglet et politiques d'acces.

## Ce qui a ete observe / confirme
- L'utilisateur a confirme la connexion Supabase, l'affichage de documents prives et leur telechargement.
- L'utilisateur a confirme la presence et le fonctionnement de la barre de defilement.
- Render a affiche `Deploy succeeded | Live` pour la passerelle cloud et `/health` a deja repondu.
- La migration SQL de liaison aux onglets a ete appliquee avec succes.
- Des extractions PDF ont fonctionne ponctuellement (exemple de 15 pages), mais l'analyse affiche aussi `Failed to fetch` sur plusieurs deploiements.

## Blocages ouverts : ne pas presenter comme fonctionnels
1. Le Centre de decision peut afficher `Hors ligne`, `Donnees commerciales indisponibles` et `Aucun document` ; les routes metier `/workspace` ne sont pas servies par la passerelle cloud actuelle.
2. Les appels PDF peuvent echouer avec `Failed to fetch` malgre un Render Live. Diagnostiquer l'URL cible, le preflight CORS, l'authentification, les droits RLS, les timeouts et les logs de requete ; ne pas supposer que toute erreur vient du PDF.
3. L'import de dossiers cloud est code mais pas valide de bout en bout avec un dossier reel.
4. La classification, sa validation et la consultation des liens depuis les onglets commerciaux ne sont pas validees de bout en bout.
5. Le moteur d'intelligence commerciale complet, notamment ses dependances locales Ollama/Qwen, n'est pas deploye comme service cloud utilisable.
6. Les tests de separation multi-entreprises, permissions et erreurs reseau sont a realiser avant toute commercialisation.

## Revue demandee au developpeur
1. Cartographier les routes utilisees par chaque vue frontend et les comparer aux routes effectivement disponibles sur Render ; proposer un contrat API unique.
2. Choisir explicitement quelles fonctions du moteur `main` peuvent etre exposees dans un service cloud multi-tenant ; ne pas exposer sans audit les routes locales.
3. Faire un test reseau reproductible de l'analyse PDF (requete, code HTTP, preflight, identite, logs) et corriger la cause prouvee.
4. Verifier que l'import de dossier conserve la structure, gere les erreurs partielles et evite les doublons.
5. Tester la chaine document -> classification -> validation -> association Supabase -> affichage dans chaque onglet.
6. Auditer RLS, controle d'acces par organisation, stockage prive, secrets et quotas.
7. Ajouter des tests automatises backend/frontend et un parcours de demonstration sur des documents non sensibles.

## Criteres d'acceptation de la demonstration
- Ouverture depuis une URL Vercel stable, sans VS Code, sans terminal et sans modification manuelle d'URL.
- Connexion et choix de l'entreprise dans l'application.
- Import d'un PDF et d'un dossier, progression et erreurs lisibles.
- Extraction et classification sans `Failed to fetch`, avec sources/page et informations incertaines clairement signalees.
- Validation d'un classement et document retrouve dans les onglets selectionnes, sans copie supplementaire.
- Centre de decision affichant des donnees reelles ou un etat vide honnete ; indicateurs Cloud / moteur metier distincts.
- Controle d'acces entre deux entreprises verifie.

## Regles de prudence
Ne pas inserer de jetons Supabase, mots de passe, cles de service ou documents commerciaux prives dans les tickets, captures ou depots publics. Ne pas supprimer les donnees existantes ni remplacer le moteur Import par un second analyseur. Aucun statut `Live` ou build Vercel ne prouve a lui seul la reussite fonctionnelle de bout en bout.
