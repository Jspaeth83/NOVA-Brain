import re

from backend.core.memory.business_fact import (
    BusinessFact,
)

from backend.core.memory.business_fact_registry import (
    BusinessFactRegistry,
)

from backend.core.memory.business_fact_type import (
    BusinessFactType,
)


class BusinessFactExtractor:

    def extract(
        self,
        document,
    ) -> BusinessFactRegistry:

        registry = (
            BusinessFactRegistry()
        )

        content = (
            document.content or ""
        )

        source_document = (
            document.record.path
        )

        self._extract_revenue_facts(
            registry,
            content,
            source_document,
        )

        self._extract_commission_facts(
            registry,
            content,
            source_document,
        )

        self._extract_objective_facts(
            registry,
            content,
            source_document,
        )

        return registry

    def _extract_revenue_facts(
        self,
        registry,
        content,
        source_document,
    ):

        patterns = [
            r"CA\s*[:=]?\s*([0-9\s,\.]+)",
            r"chiffre\s+d.?affaires\s*[:=]?\s*([0-9\s,\.]+)",
            r"revenue\s*[:=]?\s*([0-9\s,\.]+)",
        ]

        for pattern in patterns:

            matches = re.findall(
                pattern,
                content,
                re.IGNORECASE,
            )

            for match in matches:

                value = (
                    self._to_float(
                        match
                    )
                )

                if value <= 0:
                    continue

                registry.add(
                    BusinessFact(
                        fact_type=(
                            BusinessFactType.REVENUE.value
                        ),
                        value=value,
                        source_document=(
                            source_document
                        ),
                    )
                )

    def _extract_commission_facts(
        self,
        registry,
        content,
        source_document,
    ):

        patterns = [
            r"commission\s*[:=]?\s*([0-9\s,\.]+)",
            r"commissions\s*[:=]?\s*([0-9\s,\.]+)",
        ]

        for pattern in patterns:

            matches = re.findall(
                pattern,
                content,
                re.IGNORECASE,
            )

            for match in matches:

                value = (
                    self._to_float(
                        match
                    )
                )

                if value <= 0:
                    continue

                registry.add(
                    BusinessFact(
                        fact_type=(
                            BusinessFactType.COMMISSION.value
                        ),
                        value=value,
                        source_document=(
                            source_document
                        ),
                    )
                )

    def _extract_objective_facts(
        self,
        registry,
        content,
        source_document,
    ):

        patterns = [
            r"objectif\s*[:=]?\s*([0-9\s,\.]+)",
            r"objectif\s+ca\s*[:=]?\s*([0-9\s,\.]+)",
            r"objectif\s+annuel\s*[:=]?\s*([0-9\s,\.]+)",
        ]

        for pattern in patterns:

            matches = re.findall(
                pattern,
                content,
                re.IGNORECASE,
            )

            for match in matches:

                value = (
                    self._to_float(
                        match
                    )
                )

                if value <= 0:
                    continue

                registry.add(
                    BusinessFact(
                        fact_type=(
                            BusinessFactType.OBJECTIVE.value
                        ),
                        value=value,
                        source_document=(
                            source_document
                        ),
                    )
                )

    def _to_float(
        self,
        value,
    ) -> float:

        try:

            value = (
                str(value)
                .replace("€", "")
                .replace(" ", "")
                .replace(",", ".")
            )

            return float(
                value
            )

        except Exception:

            return 0.0