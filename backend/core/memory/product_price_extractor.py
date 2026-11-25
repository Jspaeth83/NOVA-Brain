import re

from backend.core.memory.product_price import (
    ProductPrice,
)


class ProductPriceExtractor:

    def extract(
        self,
        text: str,
        source_document: str = "",
    ):

        prices = []

        matches = re.findall(
            r"(\d+[.,]\d{2})",
            text,
        )

        for match in matches:

            try:

                price = float(
                    match.replace(
                        ",",
                        ".",
                    )
                )

                prices.append(
                    ProductPrice(
                        product_name="",
                        supplier="",
                        price=price,
                        source_document=source_document,
                    )
                )

            except Exception:
                continue

        return prices