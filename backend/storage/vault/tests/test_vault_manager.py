from backend.storage.vault.vault_manager import (
    VaultManager,
)


def main():

    manager = VaultManager()

    manager.initialize()

    print()
    print("===== VAULT =====")
    print()

    print(
        manager.get_vault_path()
    )

    print(
        manager.vault_exists()
    )

    print()


if __name__ == "__main__":
    main()