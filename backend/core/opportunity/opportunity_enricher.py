from backend.core.opportunity.channel_recommender import (
    ChannelRecommender,
)

from backend.core.opportunity.sales_argument_generator import (
    SalesArgumentGenerator,
)


class OpportunityEnricher:

    def __init__(self):

        self.channel_recommender = (
            ChannelRecommender()
        )

        self.argument_generator = (
            SalesArgumentGenerator()
        )

    def enrich(
        self,
        opportunity: dict,
    ):

        supplier = opportunity.get(
            "supplier",
            "",
        )

        product = opportunity.get(
            "product",
            "",
        )

        channel = (
            self.channel_recommender.recommend(
                supplier,
                product,
            )
        )

        argument = (
            self.argument_generator.generate(
                product,
                channel,
            )
        )

        enriched = dict(
            opportunity
        )

        enriched[
            "target_channel"
        ] = channel

        enriched[
            "sales_argument"
        ] = argument

        return enriched