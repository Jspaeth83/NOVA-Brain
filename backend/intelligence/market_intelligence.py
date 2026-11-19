class MarketIntelligence:
    """
    Intelligence marché NOVA Brain.

    Cette V1 servira de point
    d'entrée pour toutes les
    données externes.
    """

    def get_market_signals(self):

        return [
            {
                "type": "seasonality",
                "title": "Préparation foires aux vins",
                "impact": "high",
                "source": "market",
            },
            {
                "type": "spirits",
                "title": "Croissance premium gin",
                "impact": "medium",
                "source": "market",
            },
            {
                "type": "gms",
                "title": "Animation GMS à préparer",
                "impact": "high",
                "source": "market",
            },
        ]

    def get_opportunities(self):

        return [
            {
                "priority": "high",
                "title": "Développer les gammes gin",
                "reason": "Consommation premium",
            },
            {
                "priority": "high",
                "title": "Préparer les foires aux vins",
                "reason": "Saisonnalité",
            },
        ]