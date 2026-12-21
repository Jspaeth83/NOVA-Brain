# NOVA Brain : moteur PDF partagé

## Architecture

- `backend/storage/extractors/pdf_extractor.py` : extraction à l'import, avec référence au document et à la page.
- `backend/core/memory/pdf_page_engine.py` : lecture d'une page, tableaux natifs et OCR si nécessaire.
- `backend/api/routes/documents.py` : API de consultation limitée au dossier documentaire NOVA.
- `frontend/src/shell/PdfReader.tsx` et `DocumentBrowser.tsx` : lecteur commun accessible depuis chaque module.

## OCR des documents scannés

Le backend utilise `pypdf` pour le texte natif, `pdfplumber` pour les tableaux natifs et `pypdfium2` pour rendre une page scannée. L'OCR dépend de **Tesseract OCR**, exécutable système qui doit être accessible dans le `PATH`, avec les langues `fra` et `eng` installées. Sans cet exécutable, le lecteur indique `unavailable` et l'import d'un PDF entièrement illisible signale un échec plutôt que d'inventer du contenu.

L'extraction OCR peut être imparfaite. Les montants, références et commissions doivent être vérifiés sur le document original avant d'être intégrés comme données fiables. La reconstruction automatique des tableaux scannés n'est pas encore validée.

## Contrôles

À la racine du dépôt :

```powershell
python -m pip install -r backend/requirements.txt pytest
python -m pytest -q tests/test_pdf_document_api.py tests/test_pdf_ingestion.py tests/test_tariffs_api.py
npm --prefix frontend run build
npm --prefix frontend run lint
```

Dans GitHub, la workflow `NOVA quality checks` exécute ces contrôles sur `audit-complet`. Vérifier que les deux jobs passent avant de fusionner.

## Limites connues

- Maximum 80 Mio par PDF, 300 pages par document, 500 PDF affichés dans le navigateur documentaire.
- La prévisualisation dépend du support PDF du moteur WebView utilisé par Tauri ; une ouverture externe est proposée en repli.
- Les tableaux natifs sont extraits page par page ; leur validation métier et leur rapprochement aux produits restent à compléter.
- Le lecteur ne modifie pas les documents sources.
