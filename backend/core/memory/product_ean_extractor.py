import re


class ProductEanExtractor:

    def extract(
        self,
        text: str,
    ):

        eans = set()

        matches = re.findall(
            r"\b\d{13}\b",
            text,
        )

        for match in matches:

            eans.add(
                match
            )

        return sorted(
            list(eans)
        )