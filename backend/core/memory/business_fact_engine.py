from backend.core.memory.business_fact_memory_injector import (
    BusinessFactMemoryInjector,
)

from backend.core.memory.business_fact_pipeline import (
    BusinessFactPipeline,
)

from backend.core.memory.business_memory import (
    BusinessMemory,
)


class BusinessFactEngine:

    def __init__(
        self,
    ):
        self.pipeline = (
            BusinessFactPipeline()
        )

        self.injector = (
            BusinessFactMemoryInjector()
        )

    def process(
        self,
        documents,
        memory: BusinessMemory,
    ) -> BusinessMemory:

        registry = (
            self.pipeline.process(
                documents
            )
        )

        memory = (
            self.injector.inject(
                memory,
                registry,
            )
        )

        return memory