# NOVA Brain - Data Model

Version : 1.0

---

# Philosophie

NOVA Brain est un moteur de connaissance commerciale.

Les données sont organisées autour :

- des clients
- des fournisseurs
- des produits
- des documents
- des signaux
- des recommandations

---

# Customer

Représente un client.

## Champs

customer

- id
- name
- channel
- territory
- city
- postal_code
- last_order_date
- revenue
- margin
- score

## Canaux

- GMS
- Caviste
- CHR
- Épicerie
- Grossiste

---

# Supplier

Représente un fournisseur.

supplier

- id
- name
- category
- website
- status

---

# Product

Produit détecté automatiquement.

product

- id
- supplier_id
- brand
- category
- name
- volume
- reference
- status

---

# Document

Document analysé.

document

- id
- supplier_id
- filename
- file_type
- hash
- created_at
- modified_at
- source

## Sources

- LOCAL
- WEB
- EMAIL

---

# Signal

Information détectée.

signal

- id
- source
- supplier
- category
- title
- description
- confidence
- date

## Catégories

- MARKET
- WEATHER
- SEASONALITY
- COMPETITION
- SUPPLIER
- SOCIAL
- CUSTOMER

---

# Recommendation

Action proposée par NOVA Brain.

recommendation

- id
- priority
- title
- reason
- confidence
- impact
- date

---

# Supplier Signal

Signal lié à un fournisseur.

supplier_signal

- supplier
- title
- source
- confidence

Exemples :

- nouveau produit
- nouvelle gamme
- promotion
- salon

---

# Opportunity

Opportunité détectée.

opportunity

- id
- customer
- supplier
- product
- confidence
- impact

---

# Visit

Historique de visite.

visit

- id
- customer
- date
- duration
- result

---

# Territory

Zone commerciale.

territory

- id
- name
- region
- customers
- revenue

---

# Follow Source

Source suivie.

follow_source

- id
- name
- type

## Types

- MEDIA
- LINKEDIN
- SUPPLIER
- COMPETITOR
- CUSTOMER

---

# Intelligence Feed

Élément de veille.

feed_item

- id
- source
- title
- content
- confidence
- detected_at

---

# Vault Structure

Vault
│
├── Suppliers
├── Customers
├── Products
├── Documents
├── Signals
├── Recommendations
├── Territory
└── Intelligence

---

# Future ChromaDB Collections

customers

suppliers

documents

signals

feeds

recommendations

---

# Objectif Final

Fusionner :

- clients
- fournisseurs
- produits
- signaux
- veille
- territoire

pour produire :

recommandations commerciales.