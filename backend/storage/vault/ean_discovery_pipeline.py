import re


class EanDiscoveryPipeline:

    EAN_PATTERN = re.compile(
        r"(?:\d\s*){13}"
    )

    def discover(
        self,
        text: str,
    ):

        matches = (
            self.EAN_PATTERN.findall(
                text
            )
        )

        eans = set()

        for match in matches:

            cleaned = "".join(
                match.split()
            )

            if len(cleaned) == 13:

                eans.add(
                    cleaned
                )

        return {
            "eans_count":
            len(eans),
            "eans":
            sorted(eans),
        }