"""Regression tests for the production PDF ingestion extractor."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from pypdf import PdfWriter
from backend.storage.extractors.pdf_extractor import PdfExtractor


def _blank_pdf(path: Path) -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=300)
    with path.open("wb") as stream:
        writer.write(stream)


def test_blank_pdf_is_reported_unreadable_not_invented(tmp_path):
    path = tmp_path / "empty.pdf"
    _blank_pdf(path)
    record = SimpleNamespace(path=str(path), extension=".pdf")
    with patch("backend.storage.extractors.pdf_extractor.extract_page", return_value={"text": "", "method": "none"}):
        with pytest.raises(ValueError, match="sans texte lisible"):
            PdfExtractor().extract(record)


def test_missing_pdf_is_error(tmp_path):
    record = SimpleNamespace(path=str(tmp_path / "missing.pdf"), extension=".pdf")
    with pytest.raises(FileNotFoundError):
        PdfExtractor().extract(record)
