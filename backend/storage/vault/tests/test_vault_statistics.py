from backend.storage.vault.vault_statistics import (
    VaultStatistics,
)


def main():

    statistics = (
        VaultStatistics()
    )

    results = (
        statistics.build()
    )

    print()
    print(
        "===== VAULT STATISTICS ====="
    )
    print()

    for key, value in (
        results.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()