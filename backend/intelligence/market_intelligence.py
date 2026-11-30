class MarketIntelligence:

    def get_market_signals(
        self,
    ):

        return [
            {
                "type": "market",
                "strength": "medium",
                "message": (
                    "Analyse marché disponible."
                ),
            }
        ]

    def get_opportunities(
        self,
    ):

        return [
            {
                "title": (
                    "Opportunité marché détectée"
                ),
                "score": 70,
                "value": 0,
            }
        ]

    def analyze(
        self,
        memory,
    ) -> dict:

        opportunities = (
            memory.opportunities
        )

        suppliers = (
            memory.suppliers
        )

        products = (
            memory.products
        )

        risks = []

        signals = []

        if len(products) < 10:

            risks.append(
                {
                    "type": (
                        "portfolio_depth"
                    ),
                    "severity": "medium",
                    "message": (
                        "Catalogue produit limité"
                    ),
                }
            )

        if len(suppliers) < 3:

            risks.append(
                {
                    "type": (
                        "supplier_dependency"
                    ),
                    "severity": "high",
                    "message": (
                        "Forte dépendance fournisseurs"
                    ),
                }
            )

        if len(opportunities) > 0:

            signals.append(
                {
                    "type": (
                        "commercial_activity"
                    ),
                    "strength": "high",
                    "message": (
                        "Opportunités commerciales détectées"
                    ),
                }
            )

        return {
            "signals": signals,
            "risks": risks,
            "market_score": (
                len(signals) * 10
            )
            - (
                len(risks) * 5
            ),
        }