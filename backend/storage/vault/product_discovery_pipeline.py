from backend.storage.vault.product_candidate_classifier import (
    ProductCandidateClassifier,
)
from backend.storage.vault.product_candidate_extractor import (
    ProductCandidateExtractor,
)
from backend.storage.vault.product_candidate_filter import (
    ProductCandidateFilter,
)


class ProductDiscoveryPipeline:

    def __init__(self):

        self.extractor = (
            ProductCandidateExtractor()
        )

        self.filter = (
            ProductCandidateFilter()
        )

        self.classifier = (
            ProductCandidateClassifier()
        )

    def discover(
        self,
        text: str,
    ):

        candidates = (
            self.extractor.extract(
                text
            )
        )

        candidates = (
            self.filter.filter(
                candidates
            )
        )

        results = []

        for candidate in candidates:

            category = (
                self.classifier.classify(
                    candidate
                )
            )

            results.append(
                {
                    "name": candidate,
                    "type": category,
                }
            )

        return results