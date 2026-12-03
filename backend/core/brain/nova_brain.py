from backend.core.analytics.customer_analytics import (
    CustomerAnalytics,
)

from backend.core.analytics.client_segmentation import (
    ClientSegmentation,
)

from backend.core.analytics.customer_timeline import (
    CustomerTimeline,
)

from backend.core.analytics.nova_score import (
    NovaScore,
)

from backend.core.brain.action_planner import (
    ActionPlanner,
)

from backend.core.home.home_engine import (
    HomeEngine,
)

from backend.intelligence.market_intelligence import (
    MarketIntelligence,
)

from backend.intelligence.seasonality_intelligence import (
    SeasonalityIntelligence,
)

from backend.intelligence.weather_intelligence import (
    WeatherIntelligence,
)

from backend.intelligence.competitive_intelligence import (
    CompetitiveIntelligence,
)

from backend.intelligence.recommendation_engine import (
    RecommendationEngine,
)


class NovaBrain:

    def __init__(self):

        self.analytics = CustomerAnalytics()

        self.segmentation = ClientSegmentation()

        self.timeline = CustomerTimeline()

        self.scorer = NovaScore()

        self.planner = ActionPlanner()

        self.home = HomeEngine()

        self.market = MarketIntelligence()

        self.seasonality = (
            SeasonalityIntelligence()
        )

        self.weather = (
            WeatherIntelligence()
        )

        self.competitive = (
            CompetitiveIntelligence()
        )

        self.recommendation_engine = (
            RecommendationEngine()
        )

    def analyze(
        self,
        memory,
    ):

        opportunities = []

        for sale in getattr(
            memory,
            "sales",
            [],
        ):

            opportunities.append(
                {
                    "client": sale.client,
                    "supplier": (
                        sale.supplier
                    ),
                    "revenue": (
                        sale.revenue
                    ),
                }
            )

        customers = (
            self.analytics.analyze(
                opportunities
            )
        )

        customers = (
            self.segmentation.classify(
                customers
            )
        )

        timeline = (
            self.timeline.analyze(
                opportunities
            )
        )

        scored_customers = []

        for customer in customers:

            client = customer["client"]

            days_since = (
                timeline.get(
                    client,
                    {},
                ).get(
                    "days_since_order",
                    999,
                )
            )

            score = (
                self.scorer.calculate(
                    customer,
                    days_since,
                )
            )

            scored_customers.append(
                {
                    **customer,
                    "score": score,
                    "days_since": days_since,
                }
            )

        scored_customers.sort(
            key=lambda x: x["score"],
            reverse=True,
        )

        actions = (
            self.planner.build_actions(
                scored_customers
            )
        )

        priorite_1 = (
            actions[0]
            if actions
            else None
        )

        clients_risque = [
            c
            for c in scored_customers
            if c["days_since"] > 75
        ][:10]

        clients_potentiel = [
            c
            for c in scored_customers
            if c["segment"] == "Potentiel"
        ][:10]

        market_signals = (
            self.market.get_market_signals()
        )

        market_opportunities = (
            self.market.get_opportunities()
        )

        seasonality_signals = (
            self.seasonality
            .get_seasonal_signals()
        )

        weather_signals = (
            self.weather.get_weather_signals()
        )

        competitive_signals = (
            self.competitive
            .get_competitive_signals()
        )

        recommendations = (
            self.recommendation_engine.generate(
                clients_risque,
                clients_potentiel,
                market_signals,
                seasonality_signals,
                weather_signals,
                competitive_signals,
            )
        )

        analysis = {
            "priorite_1": priorite_1,
            "actions_semaine": actions,
            "clients_risque": clients_risque,
            "clients_potentiel": (
                clients_potentiel
            ),
            "market_signals": market_signals,
            "market_opportunities": (
                market_opportunities
            ),
            "seasonality_signals": (
                seasonality_signals
            ),
            "weather_signals": (
                weather_signals
            ),
            "competitive_signals": (
                competitive_signals
            ),
            "recommendations": (
                recommendations
            ),
            "resume_executif": {
                "clients": len(
                    memory.clients
                ),
                "suppliers": len(
                    memory.suppliers
                ),
                "opportunities": len(
                    getattr(
                        memory,
                        "sales",
                        [],
                    )
                ),
                "revenue": getattr(
                    memory,
                    "total_revenue",
                    0,
                ),
                "commission": getattr(
                    memory,
                    "total_commission",
                    0,
                ),
            },
        }

        analysis["home"] = (
            self.home.build(
                memory,
                analysis,
            )
        )

        return analysis
