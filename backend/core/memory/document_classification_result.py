from dataclasses import dataclass


@dataclass
class DocumentClassificationResult:

    document_type: str

    confidence: float

    source_document: str

    extracted_text_length: int