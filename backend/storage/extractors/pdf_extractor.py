"""PDF extraction for ingestion with page provenance and explicit failures."""
from pathlib import Path
from pypdf import PdfReader
from backend.core.memory.pdf_page_engine import extract_page, MAX_PAGES
from backend.storage.context.document_record import DocumentRecord
from backend.storage.extractors.base_extractor import BaseExtractor


class PdfExtractor(BaseExtractor):
    def supports(self, record: DocumentRecord) -> bool:
        return record.extension.lower() == ".pdf"

    def extract(self, record: DocumentRecord) -> str:
        file_path = Path(record.path)
        if not file_path.is_file():
            raise FileNotFoundError(str(file_path))
        if file_path.stat().st_size > 80 * 1024 * 1024:
            raise ValueError("PDF trop volumineux")
        reader = PdfReader(str(file_path), strict=False)
        if reader.is_encrypted:
            raise ValueError("PDF protégé par mot de passe")
        count = len(reader.pages)
        if count > MAX_PAGES:
            raise ValueError("PDF dépassant la limite de pages")
        parts: list[str] = []
        for number, page in enumerate(reader.pages, 1):
            text = (page.extract_text() or "").strip()
            method = "text"
            if not text:
                result = extract_page(file_path, number)
                text = result["text"]
                method = result["method"]
            if text:
                parts.append(f"[Document: {file_path.name} | page: {number} | méthode: {method}]\n{text}")
        if not parts:
            raise ValueError("PDF sans texte lisible : OCR indisponible ou extraction échouée")
        return "\n\n".join(parts)
