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

        registry = BusinessFactRegistry()

        content = (
            document.content or ""
        )

        source_document = (
            document.record.path
        )

        extension = (
            document.record.extension
            or ""
        ).lower()

        upper_text = content.upper()

        #
        # IMPORTANT
        #
        # Les fichiers Excel métier
        # sont désormais traités par :
        #
        # ExcelMemoryBuilder
        #
        # On évite donc toute
        # reconstruction de :
        #
        # clients
        # fournisseurs
        # CA
        # commissions
        #
        # qui provoque les doublons.
        #

        if extension in (
            ".xlsx",
            ".xlsm",
            ".xls",
        ):

            if (
                "CLIENT"
                in upper_text
                and "FOURNISSEUR"
                in upper_text
                and "CA BRUT"
                in upper_text
            ):

                registry.add(
                    BusinessFact(
                        fact_type=BusinessFactType.ORDER.value,
                        value="sales_table",
                        source_document=source_document,
                    )
                )

            return registry

        #
        # PDF / DOCX / TXT
        #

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

        self._extract_clients(
            registry,
            upper_text,
            source_document,
        )

        self._extract_suppliers(
            registry,
            upper_text,
            source_document,
        )

        self._extract_sales_table_facts(
            registry,
            upper_text,
            source_document,
        )

        return registry

    def _extract_sales_table_facts(
        self,
        registry,
        text,
        source_document,
    ):

        if (
            "CLIENT" in text
            and "FOURNISSEUR" in text
            and "CA BRUT" in text
        ):

            registry.add(
                BusinessFact(
                    fact_type=BusinessFactType.ORDER.value,
                    value="sales_table",
                    source_document=source_document,
                )
            )

    def _extract_clients(
        self,
        registry,
        text,
        source_document,
    ):

        patterns = [
            r"LECLERC\s+[A-Z\s\-]+",
            r"INTERMARCHE\s+[A-Z\s\-]+",
            r"INTERMARCHÉ\s+[A-Z\s\-]+",
            r"HYPER\s+U\s+[A-Z\s\-]+",
            r"SUPER\s+U\s+[A-Z\s\-]+",
            r"CARREFOUR\s+[A-Z\s\-]+",
            r"HOTEL\s+DE\s+LA\s+POSTE",
            r"HÔTEL\s+DE\s+LA\s+POSTE",
        ]

        clients = set()

        for pattern in patterns:

            matches = re.findall(
                pattern,
                text,
            )

            for match in matches:

                clients.add(
                    match.strip()
                )

        for client in clients:

            registry.add(
                BusinessFact(
                    fact_type=BusinessFactType.CLIENT.value,
                    value=client,
                    source_document=source_document,
                )
            )

    def _extract_suppliers(
        self,
        registry,
        text,
        source_document,
    ):

        known_suppliers = [
            "GSA",
            "NOVA BY HORCHER",
            "DRINK'EAT",
            "LA GRANGE DES COPAINS",
            "ST DISTRIBUTION",
            "FRANÇOIS DUCROT",
            "FRANCOIS DUCROT",
            "TCH",
            "TAKUMI SPIRIT",
            "GRANGER",
            "DOMAINE MARCOUX",
            "ETHIC DRINKS",
            "DOMAINE HAUT VENTENAC",
            "SIR CHILL GIN",
            "DRINKSAFE",
            "OUCHE NANON",
            "BDC",
        ]

        for supplier in known_suppliers:

            if supplier in text:

                registry.add(
                    BusinessFact(
                        fact_type=BusinessFactType.SUPPLIER.value,
                        value=supplier,
                        source_document=source_document,
                    )
                )

    def _extract_revenue_facts(
        self,
        registry,
        content,
        source_document,
    ):

        patterns = [
            r"CA BRUT CUMULÉ\s+([0-9\s,\.]+)",
            r"CA BRUT CUMULE\s+([0-9\s,\.]+)",
            r"TOTAL\s+CA\s+\(€\)\s+([0-9\s,\.]+)",
            r"CHIFFRE\s+D.?AFFAIRES\s*[:=]?\s*([0-9\s,\.]+)",
        ]

        best_value = 0.0

        for pattern in patterns:

            matches = re.findall(
                pattern,
                content,
                re.IGNORECASE,
            )

            for match in matches:

                value = self._to_float(
                    match
                )

                if value > best_value:

                    best_value = value

        if best_value > 0:

            registry.add(
                BusinessFact(
                    fact_type=BusinessFactType.REVENUE.value,
                    value=best_value,
                    source_document=source_document,
                )
            )

    def _extract_commission_facts(
        self,
        registry,
        content,
        source_document,
    ):

        patterns = [
            r"COMMISSIONS CUMULÉES\s+([0-9\s,\.]+)",
            r"COMMISSIONS CUMULEES\s+([0-9\s,\.]+)",
        ]

        best_value = 0.0

        for pattern in patterns:

            matches = re.findall(
                pattern,
                content,
                re.IGNORECASE,
            )

            for match in matches:

                value = self._to_float(
                    match
                )

                if value > best_value:

                    best_value = value

        if best_value > 0:

            registry.add(
                BusinessFact(
                    fact_type=BusinessFactType.COMMISSION.value,
                    value=best_value,
                    source_document=source_document,
                )
            )

    def _extract_objective_facts(
        self,
        registry,
        content,
        source_document,
    ):

        patterns = [
            r"OBJECTIF\s*[:=]?\s*([0-9\s,\.]+)",
            r"OBJECTIF\s+CA\s*[:=]?\s*([0-9\s,\.]+)",
            r"OBJECTIF\s+ANNUEL\s*[:=]?\s*([0-9\s,\.]+)",
        ]

        for pattern in patterns:

            matches = re.findall(
                pattern,
                content,
                re.IGNORECASE,
            )

            for match in matches:

                value = self._to_float(
                    match
                )

                if value <= 0:
                    continue

                registry.add(
                    BusinessFact(
                        fact_type=BusinessFactType.OBJECTIVE.value,
                        value=value,
                        source_document=source_document,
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