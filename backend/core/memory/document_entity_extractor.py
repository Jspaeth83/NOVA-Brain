import re


class DocumentEntityExtractor:

    def extract(self, document):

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

        text = content.upper()

        if document.record.supplier:
            entities["suppliers"].append(
                document.record.supplier
            )

        if "FACTURE" in text:
            entities["invoices"].append(
                document.record.document
            )

        if "COMMANDE" in text:
            entities["orders"].append(
                document.record.document
            )

        if "CONTRAT" in text:
            entities["contracts"].append(
                document.record.document
            )

        self._extract_clients(
            content,
            entities,
        )

        self._extract_suppliers(
            content,
            entities,
        )

        self._extract_orders(
            content,
            entities,
        )

        return entities

    def _extract_clients(
        self,
        text,
        entities,
    ):

        patterns = [
            r"LECLERC\s+[A-Z\s\-]+",
            r"INTERMARCHE\s+[A-Z\s\-]+",
            r"INTERMARCHÉ\s+[A-Z\s\-]+",
            r"HYPER\s+U\s+[A-Z\s\-]+",
            r"SUPER\s+U\s+[A-Z\s\-]+",
            r"CARREFOUR\s+[A-Z\s\-]+",
            r"ROI\s+DES\s+VINS\s+[A-Z\s\-]+",
            r"HOTEL\s+DE\s+LA\s+POSTE",
            r"HÔTEL\s+DE\s+LA\s+POSTE",
        ]

        upper_text = text.upper()

        clients = set()

        for pattern in patterns:

            matches = re.findall(
                pattern,
                upper_text,
            )

            for match in matches:

                clients.add(
                    match.strip()
                )

        entities["clients"].extend(
            sorted(clients)
        )

    def _extract_suppliers(
        self,
        text,
        entities,
    ):

        suppliers = set()

        known_suppliers = [
            "GSA",
            "NOVA BY HORCHER",
            "DRINK'EAT",
            "LA GRANGE DES COPAINS",
            "ST DISTRIBUTION",
            "FRANÇOIS DUCROT",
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

        upper_text = text.upper()

        for supplier in known_suppliers:

            if supplier in upper_text:
                suppliers.add(
                    supplier
                )

        entities["suppliers"].extend(
            sorted(suppliers)
        )

    def _extract_orders(
        self,
        text,
        entities,
    ):

        if (
            "CA BRUT (€)"
            in text
            and "FOURNISSEUR"
            in text
            and "CLIENT"
            in text
        ):

            entities["orders"].append(
                "structured_sales_table"
            )