import re


class PdfInformationExtractor:

    PRODUCT_PATTERN = re.compile(
        r"Saint-Pourçain\s+[A-Za-zÀ-ÿ]+",
        re.IGNORECASE,
    )

    EMAIL_PATTERN = re.compile(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    )

    YEAR_PATTERN = re.compile(
        r"\b(20\d{2})\b"
    )

    def extract(
        self,
        text: str,
    ):

        products = sorted(
            list(
                set(
                    self.PRODUCT_PATTERN.findall(
                        text
                    )
                )
            )
        )

        emails = sorted(
            list(
                set(
                    self.EMAIL_PATTERN.findall(
                        text
                    )
                )
            )
        )

        years = sorted(
            list(
                set(
                    self.YEAR_PATTERN.findall(
                        text
                    )
                )
            )
        )

        supplier_name = None

        if (
            "GOUTS ET SAVEURS"
            in text.upper()
        ):

            supplier_name = (
                "Gouts et Saveurs d'Aujourd'hui"
            )

        return {
            "supplier_name":
            supplier_name,
            "emails":
            emails,
            "years":
            years,
            "detected_products":
            products,
        }