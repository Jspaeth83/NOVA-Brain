from dataclasses import dataclass


@dataclass
class ProductEntity:

    supplier: str = ""

    name: str = ""

    price: float = 0.0

    ean: str = ""

    packaging: str = ""

    confidence: float = 0.0

    source_document: str = ""