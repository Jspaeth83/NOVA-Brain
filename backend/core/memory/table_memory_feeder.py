"""
Alimentation de la memoire depuis les tableaux et tarifs.

Chaque ligne reconnue est rangee selon son contenu reel :

    client + CA ou commission -> ligne de vente
    produit + prix            -> fiche produit, avec fournisseur,
                                 maison et source d'origine

La MAISON (domaine, gamme) est conservee a part du fournisseur :
"DOMAINE BAILLY LAPIERRE" chez GSA reste consultable.

Aucune valeur n'est inventee : une ligne sans identite ou sans
montant est ignoree.
"""

from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.business_memory import (
    BusinessMemory,
)
from backend.core.memory.sales_transaction import (
    SalesTransaction,
)


class TableMemoryFeeder:

    def __init__(self):

        self.sales_added = 0

        self.products_added = 0

        self.ignored = 0

    def feed(
        self,
        memory: BusinessMemory,
        rows: List[Dict[str, Any]],
    ) -> Dict[str, int]:

        for row in rows or []:

            if self._feed_sale(memory, row):

                self.sales_added += 1

                continue

            if self._feed_product(memory, row):

                self.products_added += 1

                continue

            self.ignored += 1

        memory.recompute_totals()

        return self.report()

    def _feed_sale(
        self,
        memory: BusinessMemory,
        row: Dict[str, Any],
    ) -> bool:

        client = row.get("client") or ""

        supplier = row.get("supplier") or ""

        revenue = row.get("revenue")

        commission = row.get("commission")

        if not client:
            return False

        if revenue is None and commission is None:
            return False

        added = memory.add_sale(
            SalesTransaction(
                client=client,
                supplier=supplier,
                revenue=round(
                    float(revenue or 0),
                    2,
                ),
                commission=round(
                    float(commission or 0),
                    2,
                ),
                commission_rate=round(
                    float(
                        row.get(
                            "commission_rate",
                            0,
                        )
                        or 0
                    ),
                    4,
                ),
                period=(
                    row.get("period") or ""
                ),
                order_date=(
                    row.get("order_date")
                    or ""
                ),
                source_document=(
                    row.get(
                        "source_document",
                        "",
                    )
                    or ""
                ),
            )
        )

        if added:

            memory.add_client(
                {"name": client}
            )

            if supplier:

                memory.add_supplier(
                    {"name": supplier}
                )

        return added

    def _feed_product(
        self,
        memory: BusinessMemory,
        row: Dict[str, Any],
    ) -> bool:

        product = row.get("product") or ""

        price = row.get("price")

        if not product or price is None:
            return False

        if float(price) <= 0:
            return False

        supplier = row.get("supplier") or ""

        memory.add_product(
            {
                "name": product,
                "supplier": supplier,
                "house": row.get("house") or "",
                "supplier_source": (
                    row.get(
                        "supplier_source",
                        "",
                    )
                    or ""
                ),
                "volume": row.get("volume") or "",
                "colour": row.get("colour") or "",
                "ean": row.get("ean") or "",
                "price": round(
                    float(price),
                    2,
                ),
                "packaging": (
                    row.get("packaging") or ""
                ),
                "quantity": row.get(
                    "quantity"
                ),
                "source_document": (
                    row.get(
                        "source_document",
                        "",
                    )
                    or ""
                ),
            }
        )

        if supplier:

            memory.add_supplier(
                {"name": supplier}
            )

        return True

    def report(self) -> Dict[str, int]:

        return {
            "sales": self.sales_added,
            "products": self.products_added,
            "ignored": self.ignored,
        }
