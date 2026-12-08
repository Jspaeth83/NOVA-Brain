import re


class PriceLineDiscoveryPipeline:

    PRICE_PATTERN = re.compile(
        r"\d+[,.]\d{2}"
    )

    def discover(
        self,
        text: str,
    ):

        results = []

        for line in text.splitlines():

            if self.PRICE_PATTERN.search(
                line
            ):

                results.append(
                    line.strip()
                )

        return results