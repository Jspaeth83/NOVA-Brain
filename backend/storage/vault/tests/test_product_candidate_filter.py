from backend.storage.vault.product_candidate_filter import (
    ProductCandidateFilter,
)


def main():

    filter_engine = (
        ProductCandidateFilter()
    )

    candidates = [
        "CAVE DE SAINT POURCAIN",
        "SARL GOUTS ET SAVEURS D'AUJOURD'HUI",
        "Saint-Pourçain Blanc",
        "Saint-Pourçain Rosé",
        "Saint-Pourçain Rouge",
        "Tarif ht",
    ]

    results = (
        filter_engine.filter(
            candidates
        )
    )

    print()
    print(
        "===== PRODUCT FILTER ====="
    )
    print()

    for result in results:

        print(result)

    print()


if __name__ == "__main__":
    main()