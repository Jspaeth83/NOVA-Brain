import re


class OfferDiscoveryPipeline:

    EAN_PATTERN = re.compile(
        r"(?:\d\s*){13}"
    )

    PRICE_PATTERN = re.compile(
        r"\d+[,.]\d{2}"
    )

    def discover(
        self,
        text: str,
    ):

        offers = []

        for line in text.splitlines():

            line = line.strip()

            if not line:

                continue

            ean_match = (
                self.EAN_PATTERN.search(
                    line
                )
            )

            price_match = (
                self.PRICE_PATTERN.search(
                    line
                )
            )

            if (
                not ean_match
                or not price_match
            ):

                continue

            ean = "".join(
                ean_match.group().split()
            )

            price = (
                price_match.group()
            )

            product = (
                line
                .replace(
                    ean_match.group(),
                    "",
                )
                .replace(
                    price_match.group(),
                    "",
                )
                .replace(
                    "€",
                    "",
                )
                .strip()
            )

            offers.append(
                {
                    "product":
                    product,
                    "ean13":
                    ean,
                    "price":
                    price,
                }
            )

        return offers