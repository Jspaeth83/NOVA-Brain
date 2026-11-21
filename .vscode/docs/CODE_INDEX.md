# NOVA Brain - Code Index

Version : 1.0

---

# Objectif

Ce document sert de registre officiel du code.

Il permet de :

- retrouver rapidement un fichier
- éviter les doublons
- éviter les patchs
- connaître le rôle d'un module
- connaître les versions stables

---

# Backend

## Brain

backend/core/brain/nova_brain.py

Rôle :

Cerveau principal de NOVA Brain.

Responsabilités :

- orchestration
- analyse
- recommandations
- fusion des intelligences

Statut :

Actif

---

## Recommendation Engine

backend/intelligence/recommendation_engine.py

Rôle :

Transformer les signaux en actions commerciales.

Sources :

- clients
- fournisseurs
- marché
- météo
- saisonnalité
- concurrence

Statut :

Actif

---

## Market Intelligence

backend/intelligence/market_intelligence.py

Rôle :

Signaux marché.

Statut :

Actif

---

## Seasonality Intelligence

backend/intelligence/seasonality_intelligence.py

Rôle :

Signaux saisonniers.

Statut :

Actif

---

## Weather Intelligence

backend/intelligence/weather_intelligence.py

Rôle :

Analyse météo.

Statut :

Actif

---

## Competitive Intelligence

backend/intelligence/competitive_intelligence.py

Rôle :

Analyse concurrentielle.

Statut :

Actif

---

## Supplier Web Intelligence

backend/intelligence/supplier_web_intelligence.py

Rôle :

Point d'entrée de la veille fournisseur.

Statut :

Fondation

---

# Analytics

backend/core/analytics

Modules :

- customer_analytics.py
- client_segmentation.py
- customer_timeline.py
- nova_score.py

Statut :

Actif

---

# Frontend

## Dashboard

frontend/src/App.tsx

Rôle :

Dashboard principal.

Contient :

- KPI
- recommandations
- marché
- météo
- saisonnalité
- concurrence
- clients

Statut :

Actif

---

## Types

frontend/src/types/brain.ts

Rôle :

Typage principal du dashboard.

Statut :

Actif

---

## Services

frontend/src/services/novaApi.ts

Rôle :

Connexion API.

Statut :

Actif

---

# Documentation

docs/

Rôle :

Source de vérité du projet.

Ne jamais supprimer.

---

# Futurs Modules

## Local Supplier Intelligence

backend/intelligence/local_supplier_intelligence.py

Statut :

À développer

---

## Social Intelligence

backend/intelligence/social_intelligence.py

Statut :

À développer

---

## Market Watch Intelligence

backend/intelligence/market_watch_intelligence.py

Statut :

À développer

---

## Follow Manager

backend/intelligence/follow_manager.py

Statut :

À développer

---

## Knowledge Engine

backend/knowledge

Statut :

À développer

---

# Règle

Avant toute modification importante :

Mettre à jour ce document.

Ce document est la référence technique du projet.