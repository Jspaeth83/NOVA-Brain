from backend.storage.vault.domain_candidate_classifier import (
    DomainCandidateClassifier,
)
from backend.storage.vault.product_candidate_extractor import (
    ProductCandidateExtractor,
)


class DomainDiscoveryPipeline:

    def __init__(self):

        self.extractor = (
            ProductCandidateExtractor()
        )

        self.classifier = (
            DomainCandidateClassifier()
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

        domains = []

        for candidate in candidates:

            if (
                self.classifier.classify(
                    candidate
                )
                == "DOMAIN"
            ):

                domains.append(
                    candidate
                )

        domains = sorted(
            set(domains)
        )

        return {
            "domains_count":
            len(domains),
            "domains":
            domains,
        }