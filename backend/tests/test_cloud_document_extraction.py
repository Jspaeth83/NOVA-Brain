"""Regression tests: cloud PDF evidence must remain read-only and source-backed."""
from io import BytesIO

import pytest
from pypdf import PdfWriter

from backend.intelligence.cloud_document_extraction import extract_pdf_evidence


def test_rejects_non_pdf():
    with pytest.raises(ValueError):
        extract_pdf_evidence(b"not a pdf", "doc-1")


def test_empty_pdf_has_no_invented_products():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = BytesIO()
    writer.write(buffer)
    result = extract_pdf_evidence(buffer.getvalue(), "doc-1")
    assert result["page_count"] == 1
    assert result["extracted_products"] == []
    assert result["review_required"] is True
    assert result["requires_ocr"] is True


def test_import_price_reader_is_reused(monkeypatch):
    from backend.intelligence import cloud_document_extraction as module

    class FakePage:
        def extract_text(self):
            return "Produit blanc 75cl 7,50"

    class FakeReader:
        is_encrypted = False
        pages = [FakePage()]

        def __init__(self, *_args, **_kwargs):
            pass

    monkeypatch.setattr(module, "PdfReader", FakeReader)
    result = module.extract_pdf_evidence(b"%PDF-mock", "doc-2")
    assert result["extracted_products"][0]["product"] == "Produit blanc 75cl"
    assert result["extracted_products"][0]["price"] == 7.5
    assert result["extracted_products"][0]["page"] == 1
    assert result["extracted_products"][0]["status"] == "a_verifier"
