import re


class SupplierNameExtractor:

    KNOWN_PATTERNS = [
        r"CHAMPAGNE\s+[A-Z][A-Z\s\-]+",
        r"DOMAINE\s+[A-Z][A-Z\s\-]+",
        r"CHATEAU\s+[A-Z][A-Z\s\-]+",
        r"CHÂTEAU\s+[A-Z][A-Z\s\-]+",
        r"MAISON\s+[A-Z][A-Z\s\-]+",
    ]

    def extract(
        self,
        text: str,
    ):
        suppliers = set()

        lines = text.splitlines()

        for line in lines:

            line = line.strip()

            if not line:
                continue

            upper_line = line.upper()

            if "CHAMPAGNE BERNARD LONCLAS" in upper_line:
                suppliers.add(
                    "Champagne Bernard Lonclas"
                )

            for pattern in self.KNOWN_PATTERNS:

                matches = re.findall(
                    pattern,
                    upper_line,
                )

                for match in matches:

                    supplier = (
                        match.strip()
                        .title()
                    )

                    suppliers.add(
                        supplier
                    )

        return sorted(
            list(suppliers)
        )