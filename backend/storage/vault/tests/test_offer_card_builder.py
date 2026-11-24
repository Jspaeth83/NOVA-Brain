from backend.storage.vault.offer_card_builder import (
    OfferCardBuilder,
)


def main():

    builder = (
        OfferCardBuilder()
    )

    offer = {
        "product":
        "La Ficelle",
        "ean13":
        "3257731715001",
        "price":
        "5,50",
    }

    result = (
        builder.build(
            offer
        )
    )

    print()
    print(
        "===== OFFER CARD ====="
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