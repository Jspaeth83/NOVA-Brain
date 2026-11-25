import re


class ProductPackagingExtractor:

    def extract(
        self,
        text: str,
    ):

        results = set()

        patterns = [
            r"\b\d+\s?CL\b",
            r"\b\d+\s?ML\b",
            r"\b\d+\s?L\b",
            r"\bX\s?\d+\b",
            r"\bCARTON DE \d+\b",
        ]

        upper_text = text.upper()

        for pattern in patterns:

            matches = re.findall(
                pattern,
                upper_text,
            )

            results.update(
                matches
            )

        return sorted(
            list(results)
        )