from backend.core.memory.business_fact_extractor import (
    BusinessFactExtractor,
)

from backend.core.memory.business_fact_registry import (
    BusinessFactRegistry,
)


class BusinessFactPipeline:

    def __init__(
        self,
    ):
        self.extractor = (
            BusinessFactExtractor()
        )

    def process(
        self,
        documents,
    ) -> BusinessFactRegistry:

        global_registry = (
            BusinessFactRegistry()
        )

        for document in documents:

            if not getattr(
                document,
                "extraction_success",
                False,
            ):
                continue

            document_registry = (
                self.extractor.extract(
                    document
                )
            )

            for fact in (
                document_registry.all()
            ):
                global_registry.add(
                    fact
                )

        return global_registry