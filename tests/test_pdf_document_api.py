"""Tests for the shared PDF reader. Run with pytest from repository root."""
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from pypdf import PdfWriter
import pytest

from backend.api.routes import documents
from backend.core.memory.pdf_page_engine import extract_page


def _make_pdf(path: Path) -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=300)
    with path.open("wb") as stream:
        writer.write(stream)


def test_pdf_blank_page_reports_ocr_needed(tmp_path):
    path = tmp_path / "blank.pdf"
    _make_pdf(path)
    result = extract_page(path, 1, ocr=False)
    assert result["page"] == 1
    assert result["pages"] == 1
    assert result["needs_ocr"] is True
    assert result["method"] == "none"
    assert result["tables"] == []


def test_pdf_invalid_page(tmp_path):
    path = tmp_path / "blank.pdf"
    _make_pdf(path)
    with pytest.raises(IndexError):
        extract_page(path, 2, ocr=False)


def test_pdf_workspace_path_guard(tmp_path):
    root = tmp_path / "documents"
    root.mkdir()
    inside = root / "inside.pdf"
    outside = tmp_path / "outside.pdf"
    _make_pdf(inside)
    _make_pdf(outside)
    with patch.object(documents, "_root", return_value=root.resolve()):
        assert documents._resolve_pdf("inside.pdf") == inside.resolve()
        with pytest.raises(HTTPException) as error:
            documents._resolve_pdf(str(outside))
        assert error.value.status_code == 403
        with pytest.raises(HTTPException):
            documents._resolve_pdf("../outside.pdf")
