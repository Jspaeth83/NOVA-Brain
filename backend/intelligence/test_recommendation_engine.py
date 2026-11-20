from backend.intelligence.recommendation_engine import (
    RecommendationEngine,
)


def main():

    engine = (
        RecommendationEngine()
    )

    recommendations = (
        engine.generate(
            [
                {
                    "client":
                    "SUPER U",
                    "days_since":
                    88,
                    "revenue":
                    4000,
                }
            ],
            [
                {
                    "client":
                    "INTERMARCHE",
                    "revenue":
                    6000,
                }
            ],
            [
                {
                    "title":
                    "Croissance premium gin"
                }
            ],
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
            recommendation["reason"]
        )

        print(
            recommendation["impact"]
        )

        print()


if __name__ == "__main__":
    main()