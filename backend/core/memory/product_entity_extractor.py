import re

from backend.core.memory.product_entity import (
    ProductEntity,
)

from backend.core.memory.product_ean_extractor import (
    ProductEanExtractor,
)

from backend.core.memory.product_packaging_extractor import (
    ProductPackagingExtractor,
)

from backend.core.memory.supplier_name_extractor import (
    SupplierNameExtractor,
)


class ProductEntityExtractor:

    PRODUCT_PATTERNS = [
        r"CUVÉE\s+[A-ZÀ-ÿ\s\-]+",
        r"BLANC\s+DE\s+BLANCS",
        r"ROS[ÉE]",
        r"EXTRA\s+DRY",
        r"PRESTIGE",
        r"MILL[ÉE]SIME(?:\s+\d{4})?",
        r"VINTAGE",
        r"BRUT",
    ]

    PRICE_PATTERN = r"(\d+[,.]\d{2})"

    def __init__(self):

        self.ean_extractor = (
            ProductEanExtractor()
        )

        self.packaging_extractor = (
            ProductPackagingExtractor()
        )

        self.supplier_extractor = (
            SupplierNameExtractor()
        )

    def extract(
        self,
        text: str,
        source_document: str = "",
    ):

        products = []

        suppliers = (
            self.supplier_extractor.extract(
                text
            )
        )

        supplier_name = ""

        if suppliers:
            supplier_name = suppliers[0]

        if not supplier_name:
            supplier_name = (
                self._supplier_from_document(
                    source_document
                )
            )

        upper_text = text.upper()

        product_names = []

        for pattern in self.PRODUCT_PATTERNS:

            matches = re.findall(
                pattern,
                upper_text,
            )

            for match in matches:

                name = (
                    match.strip()
                    .replace("  ", " ")
                    .title()
                )

                if (
                    name
                    and name
                    not in product_names
                ):
                    product_names.append(
                        name
                    )

        prices = []

        for match in re.findall(
            self.PRICE_PATTERN,
            text,
        ):

            try:

                prices.append(
                    float(
                        match.replace(
                            ",",
                            ".",
                        )
                    )
                )

            except Exception:
                pass

        packagings = (
            self.packaging_extractor.extract(
                text
            )
        )

        product_count = min(
            len(product_names),
            len(prices),
        )

        for index in range(
            product_count
        ):

            product = ProductEntity()

            product.supplier = (
                supplier_name
            )

            product.name = (
                product_names[index]
            )

            product.price = (
                prices[index]
            )

            if index < len(packagings):

                product.packaging = (
                    packagings[index]
                )

            product.source_document = (
                source_document
            )

            product.confidence = (
                1.0
            )

            products.append(
                product
            )

        return products

    def _supplier_from_document(
        self,
        source_document: str,
    ) -> str:

        filename = (
            source_document
            .replace(".pdf", "")
            .replace(".xlsx", "")
            .replace(".docx", "")
        )

        filename = re.sub(
            r"^TARIFS?\s+\d{4}\s+PRO\s+HT\s+\-\s*",
            "",
            filename,
            flags=re.IGNORECASE,
        )

        filename = re.sub(
            r"^BROCHURE\s+",
            "",
            filename,
            flags=re.IGNORECASE,
        )

        filename = filename.strip()

        return filename