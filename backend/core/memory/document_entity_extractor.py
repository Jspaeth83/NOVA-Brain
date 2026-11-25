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

        text = document.content.upper()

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

        if document.record.supplier:
            entities["suppliers"].append(
                document.record.supplier
            )

        return entities