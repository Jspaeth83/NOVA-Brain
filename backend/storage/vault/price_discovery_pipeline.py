import re


class PriceDiscoveryPipeline:

    PRICE_PATTERN = re.compile(
        r"\b\d+[,.]\d{2}\b"
    )

    def discover(
        self,
        text: str,
    ):

        prices = sorted(
            set(
                self.PRICE_PATTERN.findall(
                    text
                )
            )
        )

        return {
            "prices_count":
            len(prices),
            "prices":
            prices,
        }