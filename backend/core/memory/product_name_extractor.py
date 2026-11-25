import re


class ProductNameExtractor:

    def extract(
        self,
        text: str,
    ):

        names = []

        lines = text.splitlines()

        for line in lines:

            line = line.strip()

            if len(line) < 5:
                continue

            if len(line) > 80:
                continue

            if re.search(
                r"\d+[.,]\d{2}",
                line,
            ):
                continue

            names.append(
                line
            )

        return names[:50]