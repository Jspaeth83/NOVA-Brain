"""Evidence-only PDF extraction for authorized document bytes.

The caller must authorize the document before passing bytes. Reuse the same
PriceListReader as the Import pipeline; never persist extracted facts here.
"""
from __future__ import annotations

from io import BytesIO
from typing import Any
from pypdf import PdfReader
from backend.core.memory.price_list_reader import PriceListReader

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
    candidates: list[dict[str, Any]] = []
    price_reader = PriceListReader()
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        visible = text[:MAX_CHARS_PER_PAGE]
        pages.append({
            "document_id": document_id,
            "page": index,
            "text": visible,
            "truncated": len(text) > MAX_CHARS_PER_PAGE,
            "status": "text_extracted" if text else "no_extractable_text",
        })
        # A candidate is not a validated catalogue entry. Retain page evidence.
        if len(text) <= MAX_CHARS_PER_PAGE:
            for row in price_reader.read(visible, source=document_id):
                candidates.append({
                    "page": index,
                    "product": row.get("product"),
                    "price": row.get("price"),
                    "volume": row.get("volume"),
                    "colour": row.get("colour"),
                    "house": row.get("house"),
                    "supplier": row.get("supplier"),
                    "status": "a_verifier",
                })
    return {
        "document_id": document_id,
        "page_count": len(pages),
        "pages": pages,
        "requires_ocr": any(p["status"] == "no_extractable_text" for p in pages),
        "extracted_products": candidates,
        "extracted_prices": [],
        "review_required": True,
        "note": "Propositions du lecteur de tarifs existant (Import), avec provenance par page. Validation humaine obligatoire, aucune ecriture commerciale.",
    }
