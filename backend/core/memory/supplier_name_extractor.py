import re


class SupplierNameExtractor:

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

            matches = [
                r"^SARL\s+(.+)$",
                r"^SAS\s+(.+)$",
                r"^EURL\s+(.+)$",
                r"^EARL\s+(.+)$",
            ]

            for pattern in matches:

                result = re.match(
                    pattern,
                    upper_line,
                )

                if result:

                    supplier = (
                        result.group(1)
                        .strip()
                    )

                    suppliers.add(
                        supplier
                    )

        return sorted(
            list(suppliers)
        )