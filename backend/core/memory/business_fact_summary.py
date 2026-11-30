from backend.core.memory.business_fact_type import (
    BusinessFactType,
)


class BusinessFactSummary:

    def build(
        self,
        registry,
    ) -> dict:

        summary = {}

        for fact_type in BusinessFactType:

            summary[
                fact_type.value
            ] = len(
                registry.by_type(
                    fact_type.value
                )
            )

        return summary