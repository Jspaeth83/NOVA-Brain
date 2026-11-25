from backend.core.opportunity.supplier_channel_resolver import (
    SupplierChannelResolver,
)


class ChannelRecommender:

    def __init__(self):

        self.resolver = (
            SupplierChannelResolver()
        )

    def recommend(
        self,
        supplier_name: str,
        product_name: str,
    ) -> str:

        channels = (
            self.resolver.resolve(
                supplier_name
            )
        )

        if len(channels) == 1:
            return channels[0]

        name = product_name.upper()

        if (
            "XO" in name
            or "RHUM" in name
            or "WHISKY" in name
        ):

            if "CHR" in channels:
                return "CHR"

        if (
            "GIN" in name
            or "VODKA" in name
            or "LIQUEUR" in name
        ):

            if "CAVISTES" in channels:
                return "CAVISTES"

        return channels[0]