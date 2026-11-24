from backend.storage.vault.offer_export_builder import (
    OfferExportBuilder,
)


def main():

    builder = (
        OfferExportBuilder()
    )

    offers = [
        {
            "product":
            "La Ficelle",
            "ean13":
            "3257731715001",
            "price":
            5.5,
            "currency":
            "EUR",
            "status":
            "active",
        },
        {
            "product":
            "La Ficelle MAGNUM",
            "ean13":
            "3257731715018",
            "price":
            11.4,
            "currency":
            "EUR",
            "status":
            "active",
        },
    ]

    result = (
        builder.build(
            offers
        )
    )

    print()
    print(
        "===== OFFER EXPORT ====="
    )
    print()

    print(result)

    print()


if __name__ == "__main__":
    main()