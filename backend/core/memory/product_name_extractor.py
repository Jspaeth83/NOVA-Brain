class ProductNameExtractor:

    def extract(
        self,
        text: str,
    ):

        names = []

        lines = text.splitlines()

        ignored_prefixes = [
            "SARL",
            "SAS",
            "EURL",
            "EARL",
            "EAN",
            "PVC",
            "PRIX",
        ]

        for line in lines:

            line = line.strip()

            if not line:
                continue

            upper_line = line.upper()

            if any(
                upper_line.startswith(prefix)
                for prefix in ignored_prefixes
            ):
                continue

            if len(line) < 5:
                continue

            if (
                "CL" in upper_line
                or "ML" in upper_line
                or "L" in upper_line
            ):

                names.append(
                    line
                )

        return names