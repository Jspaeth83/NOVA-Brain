import re


class DocumentEntityExtractor:

    def extract(
        self,
        document,
    ):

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

        upper_text = content.upper()

        #
        # Fournisseur dossier
        #

        if (
            hasattr(document.record, "supplier")
            and document.record.supplier
        ):
            entities["suppliers"].append(
                document.record.supplier
            )

        #
        # Facture
        #

        if "FACTURE" in upper_text:
            entities["invoices"].append(
                document.record.document
            )

        #
        # Commande
        #

        if (
            "BON DE COMMANDE" in upper_text
            or "DATE DE COMMANDE" in upper_text
            or "COMMANDE" in upper_text
        ):
            entities["orders"].append(
                document.record.document
            )

        #
        # Contrat
        #

        if "CONTRAT" in upper_text:
            entities["contracts"].append(
                document.record.document
            )

        #
        # Extraction clients
        #

        clients = self._extract_clients(
            upper_text
        )

        entities["clients"].extend(
            clients
        )

        #
        # Extraction fournisseurs
        #

        suppliers = self._extract_suppliers(
            upper_text
        )

        entities["suppliers"].extend(
            suppliers
        )

        #
        # Détection tableau commercial
        #

        if (
            "CLIENT" in upper_text
            and "FOURNISSEUR" in upper_text
            and "CA BRUT" in upper_text
        ):
            entities["orders"].append(
                "SALES_TABLE"
            )

        #
        # Déduplication
        #

        for key in entities:

            entities[key] = sorted(
                list(
                    set(
                        entities[key]
                    )
                )
            )

        return entities

    def _extract_clients(
        self,
        text: str,
    ):

        clients = set()

        patterns = [
            r"LECLERC\s+[A-Z0-9\s\-]+",
            r"INTERMARCHE\s+[A-Z0-9\s\-]+",
            r"INTERMARCHÉ\s+[A-Z0-9\s\-]+",
            r"SUPER\s+U\s+[A-Z0-9\s\-]+",
            r"HYPER\s+U\s+[A-Z0-9\s\-]+",
            r"CARREFOUR\s+[A-Z0-9\s\-]+",
            r"HOTEL\s+DE\s+LA\s+POSTE",
            r"HÔTEL\s+DE\s+LA\s+POSTE",
            r"ROI\s+DES\s+VINS\s+[A-Z0-9\s\-]+",
            r"LES\s+COURSIVES",
            r"HOPLA\s+BOISSONS",
            r"ABEDIS",
        ]

        for pattern in patterns:

            matches = re.findall(
                pattern,
                text,
            )

            for match in matches:

                value = (
                    match.strip()
                )

                if len(value) < 3:
                    continue

                clients.add(value)

        return sorted(
            list(clients)
        )

    def _extract_suppliers(
        self,
        text: str,
    ):

        suppliers = set()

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

                suppliers.add(
                    supplier
                )

        return sorted(
            list(suppliers)
        )