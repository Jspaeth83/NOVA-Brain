class ProductCandidateExtractor:

    def extract(
        self,
        text: str,
    ):

        candidates = set()

        lines = text.splitlines()

        for line in lines:

            line = line.strip()

            if len(line) < 5:

                continue

            if len(line) > 80:

                continue

            if any(
                character.isdigit()
                for character in line
            ):

                continue

            words = line.split()

            if len(words) < 2:

                continue

            candidates.add(
                line
            )

        return sorted(
            candidates
        )