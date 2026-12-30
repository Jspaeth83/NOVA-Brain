# NOVA Brain - quality gate before resetting imported data

Status: pending full integration tests. This document does not claim the import engine is accurate for all files.

## User-controlled flow
1. User explicitly selects files or a folder. Never scan arbitrary PC folders without consent.
2. Preview the selected documents, type, proposed destination tab, and classification basis.
3. Unknown, ambiguous or conflicting documents go to **À classer**. Never infer turnover from an invoice, quotation or order.
4. User can unselect a file, correct the type/destination, and confirm the import. No automatic import from preview.
5. Preserve document provenance, allow inspection in relevant tabs, and allow correction/reclassification without losing the original.
6. Show read/extraction errors and avoid silently fabricating clients, products, suppliers, revenue or commissions.

## Required validation before reset
- Real PDF (text and scanned), Excel, CSV, Word, invoices, orders, quotations, tariffs, contracts, catalogues and mixed folders.
- Test duplicates, changed versions, password-protected/corrupt documents, large files and malicious paths.
- Verify classification and field extraction against manually reviewed documents, including source references.
- Verify cross-tab routing and user overrides persist.
- Confirm zero imported documents produces zero commercial records in every tab and Qwen.
- Confirm all derived caches are invalidated on reset, while app settings and installation remain intact.

## Reset caution
The existing `/workspace/clear` only removes supported files in two named subfolders. It does not guarantee a clean commercial state for imports in other folders or derived stores. Do not run it as a complete reset. Build a separate inventory, backup, explicit confirmation and verified cleanup before deleting user data.
