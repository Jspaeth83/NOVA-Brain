# Import and commercial-data cleanup: remaining acceptance criteria

The current implementation is **not yet certified**. The user-selected document categories are stored in `import_decisions.json`, but the central `UniversalDocumentReader` and other pipelines do not yet consistently consume that registry. This is a release blocker: an explicit user correction must override heuristic classification throughout all relevant pipelines, without allowing invoices to inflate revenue.

## Automated and manual work
1. Integrate validated routing overrides into `UniversalDocumentReader` and the upstream `UniversalMemoryBuilderV3` classification and product/business fact pipelines. Add regression tests for invoice-as-sales and tariff-as-sales errors.
2. Validate import destinations and source links in Budget, Suppliers, Tariffs, Orders, Clients, Territory and Decision Center. Verify the same document is not counted twice.
3. Test on authorized real documents: PDF text/scanned, DOCX, Excel, CSV, contracts, price lists, invoices, orders and malformed files. Record extraction accuracy and errors. OCR for scanned PDF is not established by the current preview.
4. Run `python scripts/audit_commercial_literals.py` and manually inspect every candidate. The scan is heuristic, not a proof that all hardcoded commercial records are absent.
5. Run `python scripts/preview_commercial_reset.py` from repository root to inventory local documents. Do not delete anything until all derived stores and backups are identified.
6. Test frontend build, backend tests, Tauri installer and application on Windows; keep logs and commit SHA.

## User constraints
- Original documents outside NOVA stay untouched.
- Preserve installation, Ollama/Qwen and application settings.
- Import only explicitly selected files; users must be able to correct routing.
- Empty input must mean empty commercial dashboards and no invented business data.
