from dataclasses import dataclass
from dataclasses import field


@dataclass
class BusinessEntity:

    entity_type: str

    name: str

    confidence: float = 0.0

    source_documents: list[str] = field(
        default_factory=list
    )

    metadata: dict = field(
        default_factory=dict
    )