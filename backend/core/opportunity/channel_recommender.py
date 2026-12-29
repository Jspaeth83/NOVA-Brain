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

        return ""