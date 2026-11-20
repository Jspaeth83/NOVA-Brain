from backend.intelligence.seasonality_intelligence import (
    SeasonalityIntelligence,
)


def main():

    engine = (
        SeasonalityIntelligence()
    )

    print()
    print(
        "===== SEASONALITY ====="
    )
    print()

    for signal in (
        engine.get_seasonal_signals()
    ):

        print(
            signal["title"]
        )

        print(
            f"Période : "
            f"{signal['period']}"
        )

        print(
            f"Importance : "
            f"{signal['importance']}"
        )

        print()


if __name__ == "__main__":
    main()