import re


class ProductNameExtractor:

    BLACKLIST = {
        "TARIFS",
        "TARIF",
        "PRIX",
        "PRIX UNITAIRE HT",
        "VOLUME",
        "TARIFS PROFESSIONNELS",
    }

    def extract(
        self,
        text: str,
    ):

        names = []

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        for line in lines:

            upper = line.upper()

            if upper in self.BLACKLIST:
                continue

            if "€" in line:
                continue

            if "HT" in upper:
                continue

            if re.fullmatch(
                r"[\d\s,\.]+",
                line,
            ):
                continue

            if len(line) < 3:
                continue

            if any(
                keyword in upper
                for keyword in [
                    "TARIF",
                    "PRIX",
                    "VOLUME",
                    "TEL",
                    "MAIL",
                    "WWW",
                    "HTTP",
                    "JANVIER",
                    "2026",
                ]
            ):
                continue

            if len(line) > 80:
                continue

            names.append(
                line.title()
            )

        names = list(
            dict.fromkeys(names)
        )

        return names