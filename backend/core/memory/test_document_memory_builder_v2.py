from backend.core.memory.document_memory_builder_v2 import (
    DocumentMemoryBuilderV2,
)


def main():

    builder = DocumentMemoryBuilderV2(
        "vault"
    )

    memory = builder.build()

    print()
    print("===== UNIVERSAL MEMORY =====")
    print()

    print(
        f"Suppliers : {len(memory.suppliers)}"
    )

    print(
        f"Contracts : {len(memory.contracts)}"
    )

    print(
        f"Orders : {len(memory.orders)}"
    )

    print(
        f"Invoices : {len(memory.invoices)}"
    )

    print(
        f"Territories : {len(memory.territories)}"
    )

    print()


if __name__ == "__main__":
    main()