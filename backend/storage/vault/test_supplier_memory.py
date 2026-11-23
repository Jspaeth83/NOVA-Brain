from backend.storage.vault.pdf_information_extractor import (
    PdfInformationExtractor,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.supplier_memory import (
    SupplierMemory,
)


def main():

    pdf_extractor = (
        PdfTextExtractor()
    )

    info_extractor = (
        PdfInformationExtractor()
    )

    memory = (
        SupplierMemory()
    )

    text = (
        pdf_extractor.extract_text(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
        )
    )

    information = (
        info_extractor.extract(
            text
        )
    )

    memory.save_supplier(
        "GSA",
        information,
    )

    supplier = (
        memory.get_supplier(
            "GSA"
        )
    )

    print()
    print(
        "===== SUPPLIER MEMORY ====="
    )
    print()

    for (
        key,
        value,
    ) in supplier.items():

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()