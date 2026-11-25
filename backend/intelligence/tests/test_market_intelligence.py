from backend.intelligence.market_intelligence import (
    MarketIntelligence,
)


def main():

    market = (
        MarketIntelligence()
    )

    print()
    print(
        "===== MARKET INTELLIGENCE ====="
    )
    print()

    for signal in (
        market.get_market_signals()
    ):

        print(
            signal["title"]
        )

        print(
            f"Impact : "
            f"{signal['impact']}"
        )

        print()

    print(
        "===== OPPORTUNITÉS ====="
    )
    print()

    for opportunity in (
        market.get_opportunities()
    ):

        print(
            opportunity["title"]
        )

        print(
            f"Raison : "
            f"{opportunity['reason']}"
        )

        print()


if __name__ == "__main__":
    main()