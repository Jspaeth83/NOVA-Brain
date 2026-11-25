from backend.core.memory.business_entity_type import (
    BusinessEntityType,
)


class BusinessEntityDetector:

    def detect(
        self,
        text: str,
    ) -> BusinessEntityType:

        upper_text = text.upper()

        supplier_keywords = [
            "SARL",
            "SAS",
            "EURL",
            "EARL",
            "DISTILLERY",
            "DISTILLING",
            "DOMAINES",
            "DOMAINE",
            "CHATEAU",
            "MAISON",
        ]

        for keyword in supplier_keywords:

            if keyword in upper_text:
                return (
                    BusinessEntityType.SUPPLIER
                )

        if (
            "TARIF" in upper_text
            or "PRIX" in upper_text
            or "PVC" in upper_text
            or "HT" in upper_text
            or "TTC" in upper_text
        ):
            return (
                BusinessEntityType.PRICE_LIST
            )

        if (
            "BON DE COMMANDE"
            in upper_text
            or "COMMANDE"
            in upper_text
        ):
            return (
                BusinessEntityType.ORDER
            )

        if (
            "COMMISSION"
            in upper_text
        ):
            return (
                BusinessEntityType.COMMISSION
            )

        if (
            "CONTRAT"
            in upper_text
        ):
            return (
                BusinessEntityType.CONTRACT
            )

        if (
            "OFFRE"
            in upper_text
            or "PROMOTION"
            in upper_text
        ):
            return (
                BusinessEntityType.OFFER
            )

        return (
            BusinessEntityType.UNKNOWN
        )