from backend.core.memory.business_entity_type import (
    BusinessEntityType,
)


class BusinessEntityDetector:

    def detect(
        self,
        text: str,
    ) -> BusinessEntityType:

        upper_text = text.upper()

        price_keywords = [
            "TARIF",
            "PRIX",
            "PVC",
            "HT",
            "TTC",
            "CONDITION TARIFAIRE",
            "CATALOGUE",
        ]

        for keyword in price_keywords:

            if keyword in upper_text:
                return (
                    BusinessEntityType.PRICE_LIST
                )

        supplier_keywords = [
            "SARL",
            "SAS",
            "EURL",
            "EARL",
            "DISTILLING",
            "DISTILLERY",
            "DOMAINE",
            "DOMAINES",
            "CHATEAU",
            "MAISON",
        ]

        for keyword in supplier_keywords:

            if keyword in upper_text:
                return (
                    BusinessEntityType.SUPPLIER
                )

        if (
            "BON DE COMMANDE"
            in upper_text
        ):
            return (
                BusinessEntityType.ORDER
            )

        if (
            "COMMANDE"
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