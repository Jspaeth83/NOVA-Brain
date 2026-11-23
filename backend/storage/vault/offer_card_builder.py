class OfferCardBuilder:

    def build(
        self,
        offer: dict,
    ):

        return {
            "product":
            offer["product"],
            "ean13":
            offer["ean13"],
            "price":
            float(
                offer["price"]
                .replace(",", ".")
            ),
            "currency":
            "EUR",
            "status":
            "active",
        }
