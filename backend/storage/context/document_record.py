from dataclasses import asdict
from dataclasses import dataclass


@dataclass
class DocumentRecord:

    path: str

    supplier: str | None = None

    domain: str | None = None

    category: str | None = None

    subcategory: str | None = None

    document: str | None = None

    extension: str | None = None

    size: int = 0

    modified_at: float = 0.0

    def to_dict(self):

        return asdict(self)