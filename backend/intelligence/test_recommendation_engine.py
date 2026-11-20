from backend.intelligence.recommendation_engine import (
    RecommendationEngine
)


def main():

    engine = (
        RecommendationEngine()
    )

    recommendations = (
        engine.generate(
            [],
            [],
            [],
            [],
        )
    )

    print()
    print(
        "===== RECOMMENDATIONS ====="
    )
    print()

    for recommendation in (
        recommendations
    ):

        print(
            recommendation["title"]
        )

        print(
            f"Confiance : "
            f"{recommendation['confidence']}%"
        )

        print(
            f"Impact : "
            f"{recommendation['impact']}€"
        )

        print()


if __name__ == "__main__":
    main()