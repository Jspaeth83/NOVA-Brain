from backend.core.opportunity.opportunity_enricher import (
    OpportunityEnricher,
)

from backend.core.opportunity.supplier_channel_resolver import (
    SupplierChannelResolver,
)


class CommercialActionBuilder:

    def __init__(self):

        self.enricher = (
            OpportunityEnricher()
        )

        self.channel_resolver = (
            SupplierChannelResolver()
        )

    def build(
        self,
        opportunities,
    ):

        actions = []

        for opportunity in opportunities:

            enriched = (
                self.enricher.enrich(
                    opportunity
                )
            )

            supplier = enriched.get(
                "supplier",
                "",
            )

            available_channels = (
                self.channel_resolver.resolve(
                    supplier
                )
            )

            actions.append(
                {
                    "supplier": supplier,
                    "product": enriched.get(
                        "product",
                        "",
                    ),
                    "target_channel": enriched.get(
                        "target_channel",
                        "",
                    ),
                    "available_channels": (
                        available_channels
                    ),
                    "sales_argument": enriched.get(
                        "sales_argument",
                        "",
                    ),
                    "potential_revenue": enriched.get(
                        "revenue",
                        0,
                    ),
                    "potential_commission": enriched.get(
                        "commission",
                        0,
                    ),
                }
            )

        return actions