"""Page-level PDF extraction with explicit provenance and OCR status.

No commercial totals are inferred from extracted text. OCR requires
Tesseract installed on the host and pypdfium2 (already a backend dependency).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any


def extract_page(path: Path, page: int, *, ocr: bool = True) -> dict[str, Any]:
    from pypdf import PdfReader
    reader = PdfReader(str(path), strict=False)
    if reader.is_encrypted:
        raise ValueError("PDF protégé par mot de passe")
    count = len(reader.pages)
    if not 1 <= page <= count:
        raise IndexError("Page inexistante")
    text = (reader.pages[page - 1].extract_text() or "").strip()
    method = "text" if text else "none"
    ocr_status = "not_needed" if text else "unavailable"
    if not text and ocr:
        executable = shutil.which("tesseract")
        if executable:
            try:
                import subprocess
                import tempfile
                import pypdfium2 as pdfium
                document = pdfium.PdfDocument(str(path))
                image = document[page - 1].render(scale=2).to_pil()
                with tempfile.TemporaryDirectory(prefix="nova_pdf_") as temp:
                    source = Path(temp) / "page.png"
                    image.save(source)
                    process = subprocess.run(
                        [executable, str(source), "stdout", "-l", "fra+eng"],
                        capture_output=True, text=True, timeout=40, check=False,
                    )
                    if process.returncode == 0:
                        text = process.stdout.strip()
                        method = "ocr" if text else "none"
                        ocr_status = "success" if text else "empty"
                    else:
                        ocr_status = "failed"
            except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired):
                ocr_status = "failed"
    tables: list[list[list[str]]] = []
    if method == "text":
        try:
            import pdfplumber
            with pdfplumber.open(str(path)) as pdf:
                for table in pdf.pages[page - 1].extract_tables() or []:
                    if table:
                        tables.append([[str(cell or "") for cell in row] for row in table[:250]])
        except Exception:
            pass
    return {
        "document": path.name, "page": page, "pages": count,
        "text": text[:100000], "has_text": bool(text),
        "needs_ocr": not bool(text), "method": method,
        "ocr_status": ocr_status, "tables": tables[:20],
        "source_path": str(path),
    }
