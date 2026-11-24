from dataclasses import dataclass


@dataclass
class BusinessContext:

    supplier: str | None = None

    domain: str | None = None

    category: str | None = None

    subcategory: str | None = None

    document: str | None = None

    extension: str | None = None