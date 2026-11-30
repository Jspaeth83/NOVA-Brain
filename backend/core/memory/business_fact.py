from dataclasses import dataclass
from typing import Any


@dataclass
class BusinessFact:

    fact_type: str

    value: Any

    confidence: float = 1.0

    source_document: str = ""

    metadata: dict | None = None