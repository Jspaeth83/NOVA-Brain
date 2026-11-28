class ProductNameExtractor:

    BLACKLIST = {
        "VINS ROUGES",
        "VINS ROSES",
        "VINS ROSÉS",
        "VINS BLANCS",
        "MILLESIMES",
        "MILLÉSIMES",
        "TARIF",
        "TARIFS",
        "GOÛTS ET SAVEURS D'AUJOURD'HUI",
    }

    def extract(
        self,
        text: str,
    ):

        names = []

        for raw_line in text.splitlines():

            line = raw_line.strip()

            if not line:
                continue

            upper = line.upper()

            if upper in self.BLACKLIST:
                continue

            if "€" in line:
                continue

            if "@" in line:
                continue

            if len(line) < 4:
                continue

            if line.isupper() and len(line) > 50:
                continue

            if any(
                keyword in upper
                for keyword in [
                    "TARIF",
                    "FRANCO",
                    "BOUTEILLES",
                    "TEL",
                    "MAIL",
                    "WWW",
                    "HTTP",
                ]
            ):
                continue

            if any(
                char.isdigit()
                for char in line
            ):
                continue

            names.append(
                line
            )

        return list(
            dict.fromkeys(
                names
            )
        )