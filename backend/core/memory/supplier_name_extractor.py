import re


class SupplierNameExtractor:

    def extract(
        self,
        text: str,
    ):

        upper_text = text.upper()

        patterns = [
            r"SARL\s+([A-Z0-9\s\-]{3,})",
            r"SAS\s+([A-Z0-9\s\-]{3,})",
            r"EURL\s+([A-Z0-9\s\-]{3,})",
            r"EARL\s+([A-Z0-9\s\-]{3,})",
        ]

        suppliers = set()

        for pattern in patterns:

            matches = re.findall(
                pattern,
                upper_text,
            )

            for match in matches:

                suppliers.add(
                    match.strip()
                )

        return sorted(
            list(suppliers)
        )