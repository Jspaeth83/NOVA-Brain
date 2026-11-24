from backend.storage.vault.price_statistics_pipeline import (
    PriceStatisticsPipeline,
)


def main():

    pipeline = (
        PriceStatisticsPipeline()
    )

    result = (
        pipeline.build(
            [
                "4,40",
                "4,60",
                "4,80",
                "5,25",
                "5,35",
                "5,50",
                "5,90",
                "11,40",
            ]
        )
    )

    print()
    print(
        "===== PRICE STATISTICS ====="
    )
    print()

    for key, value in (
        result.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()