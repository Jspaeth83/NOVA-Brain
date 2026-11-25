import re


class SemanticEntityExtractor:

    def extract(
        self,
        text: str,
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

        upper_text = text.upper()

        if "FACTURE" in upper_text:
            entities["invoices"].append(
                "INVOICE_DETECTED"
            )

        if "COMMANDE" in upper_text:
            entities["orders"].append(
                "ORDER_DETECTED"
            )

        if "CONTRAT" in upper_text:
            entities["contracts"].append(
                "CONTRACT_DETECTED"
            )

        potential_products = re.findall(
            r"\b[A-ZÀ-Ÿ]{3,}(?:\s+[A-ZÀ-Ÿ]{3,})+\b",
            upper_text,
        )

        entities["products"].extend(
            list(set(potential_products))
        )

        return entities