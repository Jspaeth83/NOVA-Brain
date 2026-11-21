# NOVA Brain - Architecture Officielle

Version : 1.0
Date : 2026-11-19

---

# Vision

NOVA Brain est un chef des ventes terrain assisté par IA.

NOVA Brain n'est pas :

- un CRM
- un ERP
- un outil de KPI
- un simple dashboard

NOVA Brain transforme une montagne d'informations en actions commerciales.

Question fondamentale :

"Quelles sont les 3 actions les plus rentables à réaliser aujourd'hui ?"

---

# Principes Fondateurs

## Local First

Les données de l'utilisateur appartiennent à l'utilisateur.

Les données doivent rester locales autant que possible.

Priorités :

1. Documents locaux
2. Emails
3. Logiciel de facturation
4. Sites fournisseurs
5. Sources métier
6. Réseaux sociaux

---

## Privacy First

Toutes les données sensibles doivent pouvoir être stockées localement.

Architecture cible :

- AES-256
- Vault local
- IA locale Ollama
- LLM local Qwen

---

## Zero Manual Entry

Principe majeur :

L'utilisateur ne remplit pas les données.

L'utilisateur montre les données.

Exemple :

Ajouter fournisseur
↓
Choisir dossier
↓
NOVA Brain apprend

---

# Architecture Générale

NOVA Brain
│
├── Frontend
├── Backend
├── Vault
├── Knowledge Engine
├── Intelligence Hub
├── Territory Engine
└── Recommendation Engine

---

# Frontend

Technologies :

- React
- Tailwind
- Tauri

Style :

- Sidebar sombre premium
- Workspace clair
- Inspiration Linear
- Inspiration Stripe
- Inspiration Vercel

---

# Backend

Technologies :

- Python
- FastAPI

Modules :

- API
- Analytics
- Intelligence
- Recommendation Engine

---

# IA

Technologies :

- Ollama
- Qwen

Utilisation :

- Synthèse
- Classification
- Recommandations
- Recherche sémantique

---

# Knowledge Engine

Objectif :

Créer la mémoire commerciale de l'entreprise.

Sources :

- PDF
- Excel
- Word
- Emails
- Catalogues
- Contrats
- Tarifs

Indexation :

- ChromaDB

---

# Vault

Données locales utilisateur.

Contenu :

Vault
│
├── Suppliers
├── Customers
├── Pricing
├── Catalogues
├── Contracts
├── IntelligenceCache
└── Territory

---

# Supplier Intelligence

Sources :

## Local Supplier Intelligence

- Tarifs
- PDF
- Catalogues
- Promotions
- Emails

## Supplier Web Intelligence

- Sites fournisseurs
- Catalogues publics
- Blogs
- Actualités

---

# Market Watch Intelligence

Sources :

- DistillNews
- Rayon Boissons
- LSA
- V&S News

Objectif :

Détecter automatiquement :

- tendances
- innovations
- lancements
- évolutions marché

---

# Social Intelligence

Sources :

- LinkedIn
- Instagram
- Facebook

Importance :

LinkedIn est considéré comme une source stratégique.

---

# Follow Manager

Permet de suivre :

- fournisseurs
- acheteurs
- category managers
- distributeurs
- médias spécialisés

---

# Territory Engine

Fusion :

- clients
- visites
- cartographie
- historique
- potentiel

Production :

- tournées
- priorités
- zones à développer

---

# Recommendation Engine

Fusion :

- données clients
- données fournisseurs
- veille marché
- météo
- saisonnalité
- concurrence
- territoire
- réseaux sociaux

Production :

Actions commerciales prioritaires.

---

# Objectif Final

NOVA Brain doit être capable de répondre :

Que dois-je vendre ?

À qui ?

Pourquoi ?

Cette semaine ?

Et avec quel impact probable ?