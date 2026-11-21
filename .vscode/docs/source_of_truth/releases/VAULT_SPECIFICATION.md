# NOVA Brain - Vault Specification

Version : 1.0

Statut :

À développer

---

# Objectif

Le Vault est le coffre-fort local de NOVA Brain.

Toutes les données métier utilisateur sont stockées ici.

Le produit est vendable sans le Vault.

Chaque utilisateur possède son propre Vault.

---

# Principes

## Local First

Les données restent sur le poste utilisateur.

---

## Privacy First

Les données appartiennent à l'utilisateur.

---

## Zero Manual Entry

Le Vault doit être capable d'apprendre automatiquement à partir :

- PDF
- Excel
- Word
- Emails
- Répertoires fournisseurs

---

# Structure

vault
│
├── Suppliers
├── Customers
├── Pricing
├── Contracts
├── Catalogues
├── IntelligenceCache
├── Territory
└── FollowSources

---

# Suppliers

Contient :

- catalogues
- tarifs
- offres
- promotions
- emails
- documents

Exemple :

Suppliers
│
└── GSA
    ├── Catalogues
    ├── Pricing
    ├── Emails
    └── Promotions

---

# Customers

Contient :

- exports ERP
- exports facturation
- fichiers clients

---

# Pricing

Contient :

- tarifs fournisseurs
- historiques

---

# Contracts

Contient :

- mandats
- accords
- contrats

---

# Catalogues

Contient :

- PDF
- DOCX
- XLSX

---

# Intelligence Cache

Contient :

- données analysées
- embeddings
- résumés IA

---

# Chiffrement

Objectif cible :

AES-256

---

# Import

Workflow cible :

Ajouter fournisseur
↓
Choisir dossier
↓
Analyse automatique

---

# Déduplication

Chaque document possède :

- hash
- date modification
- date indexation

---

# Sources futures

- Outlook
- LinkedIn
- DistillNews
- Rayon Boissons
- Réseaux sociaux

---

# Dépendances

Le Vault doit être terminé avant :

- Local Supplier Intelligence
- Knowledge Engine
- Social Intelligence
- Market Watch Intelligence