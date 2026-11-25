from backend.intelligence.supplier_web_intelligence import (
    SupplierWebIntelligence,
)


def main():

    engine = (
        SupplierWebIntelligence()
    )

    print()
    print(
        "===== SUPPLIER WEB ====="
    )
    print()

    for signal in (
        engine.build_signals()
    ):

        print(
            signal["supplier"]
        )

        print()


if __name__ == "__main__":
    main()