from pathlib import Path

from backend.core.memory.document_kind_classifier import (
    DocumentKindClassifier,
)


class DocumentEntityExtractor:

    def extract(
        self,
        document,
    ):

        entities = {
            "clients": [],
            "suppliers": [],
            "products": [],
            "contracts": [],
            "orders": [],
            "invoices": [],
            "territories": [],
        }

        content = document.content or ""

        classification = DocumentKindClassifier().classify(
            Path(document.record.path),
            content,
        )

        #
        # Fournisseur dossier
        #

        if (
            hasattr(document.record, "supplier")
            and document.record.supplier
        ):
            entities["suppliers"].append(
                document.record.supplier
            )

        #
        # Facture
        #

        if classification["kind"] == DocumentKindClassifier.FACTURE:
            entities["invoices"].append(
                document.record.document
            )

        #
        # Commande
        #

        if classification["kind"] == DocumentKindClassifier.COMMANDE:
            entities["orders"].append(
                document.record.document
            )

        #
        # Contrat
        #

        if "CONTRAT" in content.upper():
            entities["contracts"].append(
                document.record.document
            )

        #
        # Détection tableau commercial
        #

        if (
            classification["commercial"]
            and "CLIENT" in content.upper()
            and "FOURNISSEUR" in content.upper()
            and "CA BRUT" in content.upper()
        ):
            entities["orders"].append(
                "SALES_TABLE"
            )

        #
        # Déduplication
        #

        for key in entities:

            entities[key] = sorted(
                list(
                    set(
                        entities[key]
                    )
                )
            )

        return entities
