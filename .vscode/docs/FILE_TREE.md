# NOVA Brain - File Tree Officiel

Version : 1.0

---

# Structure Générale

```text
NOVA-BRAIN
│
├── backend
├── frontend
├── docs
├── vault
├── scripts
├── tests
└── exports
```

---

# Backend

```text
backend
│
├── ai
│   ├── embeddings
│   ├── llm
│   ├── prompts
│   └── agents
│
├── api
│   ├── routes
│   ├── schemas
│   └── middleware
│
├── core
│   ├── analytics
│   ├── brain
│   ├── recommendation
│   └── territory
│
├── intelligence
│   ├── market_intelligence.py
│   ├── weather_intelligence.py
│   ├── seasonality_intelligence.py
│   ├── competitive_intelligence.py
│   ├── supplier_web_intelligence.py
│   ├── local_supplier_intelligence.py
│   ├── social_intelligence.py
│   ├── market_watch_intelligence.py
│   └── follow_manager.py
│
├── knowledge
│   ├── chroma
│   ├── ingestion
│   ├── search
│   └── memory
│
├── storage
│   ├── sqlite
│   ├── vault
│   └── cache
│
└── services
```

---

# Frontend

```text
frontend
│
├── src
│   │
│   ├── pages
│   ├── layouts
│   ├── components
│   ├── services
│   ├── hooks
│   ├── types
│   ├── utils
│   │
│   ├── App.tsx
│   └── main.tsx
│
├── public
└── assets
```

---

# Documentation

```text
docs
│
├── ARCHITECTURE.md
├── PROJECT_MEMORY.md
├── PRODUCT_VISION.md
├── DATA_MODEL.md
├── FILE_TREE.md
├── ROADMAP.md
├── CODE_INDEX.md
├── DECISIONS.md
├── CHANGELOG.md
│
└── source_of_truth
    │
    ├── backend
    ├── frontend
    ├── snapshots
    └── releases
```

---

# Vault

Coffre-fort local utilisateur.

```text
vault
│
├── Suppliers
│
├── Customers
│
├── Pricing
│
├── Contracts
│
├── Catalogues
│
├── IntelligenceCache
│
├── Territory
│
└── FollowSources
```

---

# Supplier Folder Example

```text
Suppliers
│
└── GSA
    │
    ├── Catalogues
    ├── Pricing
    ├── Promotions
    ├── News
    ├── Emails
    └── Attachments
```

---

# Follow Sources

```text
FollowSources
│
├── DistillNews
├── RayonBoissons
├── LinkedIn
├── Instagram
├── Suppliers
└── Competitors
```

---

# Exports

```text
exports
│
├── reports
├── opportunities
├── recommendations
└── territory
```

---

# Tests

```text
tests
│
├── intelligence
├── recommendation
├── territory
├── ai
└── integrations
```

---

# Règle d'Architecture

Tout nouveau module doit appartenir à une catégorie existante.

Aucun fichier métier ne doit être placé directement à la racine du projet.

---

# Vision Long Terme

Cette structure doit pouvoir supporter :

- plusieurs milliers de clients
- plusieurs milliers de fournisseurs
- plusieurs millions d'éléments indexés
- plusieurs années d'historique

sans refonte majeure.