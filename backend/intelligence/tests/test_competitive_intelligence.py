from backend.intelligence.competitive_intelligence import (
    CompetitiveIntelligence,
)


def main():

    engine = (
        CompetitiveIntelligence()
    )

    print()
    print(
        "===== COMPETITIVE INTELLIGENCE ====="
    )
    print()

    for signal in (
        engine.get_competitive_signals()
    ):

        print(
            signal["title"]
        )

        print(
            f"Impact : "
            f"{signal['impact']}"
        )

        print(
            f"Importance : "
            f"{signal['importance']}"
        )

        print()


if __name__ == "__main__":
    main()