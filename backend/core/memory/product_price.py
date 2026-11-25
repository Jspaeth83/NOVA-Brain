from dataclasses import dataclass


@dataclass
class ProductPrice:

    product_name: str

    supplier: str

    price: float

    currency: str = "EUR"

    source_document: str = ""