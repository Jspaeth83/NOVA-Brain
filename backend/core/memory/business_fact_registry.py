from collections import defaultdict

from backend.core.memory.business_fact import (
    BusinessFact,
)


class BusinessFactRegistry:

    def __init__(
        self,
    ):
        self.facts: list[
            BusinessFact
        ] = []

    def add(
        self,
        fact: BusinessFact,
    ) -> None:

        self.facts.append(
            fact
        )

    def all(
        self,
    ) -> list[BusinessFact]:

        return self.facts

    def count(
        self,
    ) -> int:

        return len(
            self.facts
        )

    def by_type(
        self,
        fact_type: str,
    ) -> list[BusinessFact]:

        return [
            fact
            for fact in self.facts
            if fact.fact_type
            == fact_type
        ]

    def revenue_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "revenue"
        )

    def commission_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "commission"
        )

    def objective_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "objective"
        )

    def invoice_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "invoice"
        )

    def order_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "order"
        )

    def visit_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "visit"
        )

    def supplier_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "supplier"
        )

    def client_facts(
        self,
    ) -> list[BusinessFact]:

        return self.by_type(
            "client"
        )

    def totals(
        self,
    ) -> dict:

        totals = defaultdict(
            float
        )

        for fact in self.facts:

            if not isinstance(
                fact.value,
                (
                    int,
                    float,
                ),
            ):
                continue

            totals[
                fact.fact_type
            ] += float(
                fact.value
            )

        return dict(
            totals
        )