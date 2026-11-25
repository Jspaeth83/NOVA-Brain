import re

from backend.core.memory.product_entity import (
    ProductEntity,
)


class ProductEntityExtractor:

    def extract(
        self,
        text: str,
    ):

        products = []

        lines = text.splitlines()

        for line in lines:

            line = line.strip()

            if len(line) < 5:
                continue

            if len(line) > 120:
                continue

            ean_match = re.search(
                r"\b\d{13}\b",
                line,
            )

            ean = (
                ean_match.group(0)
                if ean_match
                else ""
            )

            product = ProductEntity(
                supplier="",
                name=line,
                ean=ean,
            )

            products.append(
                product
            )

        return products