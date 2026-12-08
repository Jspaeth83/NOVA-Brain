from collections import Counter

from backend.storage.vault.document_classifier import (
    DocumentClassifier,
)


class SupplierProfileBuilder:

    def __init__(self):

        self.classifier = (
            DocumentClassifier()
        )

    def build_profile(
        self,
        intake_result: dict,
    ):

        categories = []

        for document in (
            intake_result["documents"]
        ):

            category = (
                self.classifier.classify(
                    document["name"]
                )
            )

            categories.append(
                category
            )

        counter = Counter(
            categories
        )

        return {
            "supplier": intake_result[
                "supplier"
            ],
            "documents_count":
            intake_result[
                "documents_count"
            ],
            "catalogues":
            counter[
                "CATALOGUE"
            ],
            "pricing_files":
            counter[
                "PRICING"
            ],
            "contracts":
            counter[
                "CONTRACT"
            ],
            "promotions":
            counter[
                "PROMOTION"
            ],
            "presentations":
            counter[
                "PRESENTATION"
            ],
            "emails":
            counter["EMAIL"],
            "unknown":
            counter["UNKNOWN"],
        }