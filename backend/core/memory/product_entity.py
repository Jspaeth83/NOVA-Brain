from dataclasses import dataclass


@dataclass
class ProductEntity:

    supplier: str

    name: str

    ean: str = ""

    category: str = ""

    packaging: str = ""

    price: float = 0.0