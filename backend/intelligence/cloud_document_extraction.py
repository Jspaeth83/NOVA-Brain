"""Evidence-only PDF extraction for authorized document bytes.

This module does not fetch storage objects or grant access. The caller must
verify the user's tenant membership and document ownership before passing bytes.
No inferred products, prices, commissions or suppliers are persisted.
"""
from __future__ import annotations

from io import BytesIO
from typing import Any
from pypdf import PdfReader

MAX_BYTES = 25 * 1024 * 1024
MAX_PAGES = 250
MAX_CHARS_PER_PAGE = 30000


def extract_pdf_evidence(data: bytes, document_id: str) -> dict[str, Any]:
    if not isinstance(data, bytes) or not data.startswith(b"%PDF-"):
        raise ValueError("Le fichier n'est pas un PDF valide")
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Taille du PDF non autorisee")
    if not document_id:
        raise ValueError("Identifiant du document obligatoire")
    reader = PdfReader(BytesIO(data), strict=True)
    if reader.is_encrypted:
        raise ValueError("PDF chiffre : decryption necessaire")
    if len(reader.pages) > MAX_PAGES:
        raise ValueError("Nombre de pages trop important")
    pages: list[dict[str, Any]] = []
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        pages.append({
            "document_id": document_id,
            "page": index,
            "text": text[:MAX_CHARS_PER_PAGE],
            "truncated": len(text) > MAX_CHARS_PER_PAGE,
            "status": "text_extracted" if text else "no_extractable_text",
        })
    return {
        "document_id": document_id,
        "page_count": len(pages),
        "pages": pages,
        "requires_ocr": any(p["status"] == "no_extractable_text" for p in pages),
        "extracted_products": [],
        "extracted_prices": [],
        "review_required": True,
        "note": "Texte brut avec provenance par page. Aucune donnee commerciale deduite ni publiee automatiquement.",
    }
