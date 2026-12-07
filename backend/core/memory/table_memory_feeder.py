"""
Alimentation de la memoire a partir des tableaux lus.

GARDE-FOU SUR LES MONTANTS : une ligne dont le montant depasse
largement la distribution des autres est un TOTAL DE SYNTHESE,
pas une transaction. Elle est ecartee et consignee.

C'est ce defaut qui a produit un chiffre d'affaires de plusieurs
milliards : un pied de facture lu comme une ligne de vente.

La comparaison se fait sur la MEDIANE des montants deja vus :
contrairement a la moyenne, elle n'est pas tiree vers le haut par
la valeur aberrante elle-meme. Le seuil est volontairement large
(mille fois la mediane) : il n'ecarte que l'impossible, jamais le
simple gros contrat.
"""

import statistics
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

    OUTLIER_FACTOR = 1000.0

    MIN_SAMPLES = 8

    def __init__(self):

        self.sales_added = 0

        self.products_added = 0

        self.rejected: List[Dict[str, Any]] = []

        self._amounts: List[float] = []

    def reset(self) -> None:

        self.sales_added = 0

        self.products_added = 0

        self.rejected = []

        self._amounts = []

    def _number(
        self,
        value: Any,
    ) -> float:

        if isinstance(value, bool):

            return 0.0

        if isinstance(value, (int, float)):

            return float(value)

        if value is None:

            return 0.0

        text = str(value).strip()

        if not text:

            return 0.0

        cleaned = text.replace(" ", "")

        cleaned = cleaned.replace("\u00a0", "")

        cleaned = cleaned.replace("\u20ac", "")

        cleaned = cleaned.replace("%", "")

        if cleaned.count(",") == 1 and "." not in cleaned:

            cleaned = cleaned.replace(",", ".")

        else:

            cleaned = cleaned.replace(",", "")

        try:

            return float(cleaned)

        except ValueError:

            return 0.0

    def _is_outlier(self, amount: float) -> bool:

        """
        Vrai quand le montant est hors de toute echelle
        plausible par rapport aux montants deja observes.
        """

        if amount <= 0:

            return False

        if len(self._amounts) < self.MIN_SAMPLES:

            return False

        median = statistics.median(
            self._amounts[-200:]
        )

        if median <= 0:

            return False

        return (
            amount > median * self.OUTLIER_FACTOR
        )

    def feed(
        self,
        memory: BusinessMemory,
        rows: List[Dict[str, Any]],
    ) -> None:

        for row in rows or []:

            revenue = self._number(
                row.get("revenue")
            )

            commission = self._number(
                row.get("commission")
            )

            if revenue == 0 and commission == 0:

                continue

            if self._is_outlier(revenue):

                self.rejected.append(
                    {
                        "client": row.get(
                            "client", ""
                        ),
                        "supplier": row.get(
                            "supplier", ""
                        ),
                        "revenue": revenue,
                        "reason": (
                            "Montant hors echelle : "
                            "lu comme un total de "
                            "synthese, pas une "
                            "transaction."
                        ),
                        "source": row.get(
                            "source_document", ""
                        ),
                    }
                )

                continue

            transaction = SalesTransaction(
                client=str(
                    row.get("client") or ""
                ),
                supplier=str(
                    row.get("supplier") or ""
                ),
                revenue=revenue,
                commission=commission,
                commission_rate=self._number(
                    row.get("commission_rate")
                ),
                commission_manual=self._number(
                    row.get("commission_manual")
                ),
                commission_paid=self._number(
                    row.get("commission_paid")
                ),
                period=str(
                    row.get("period") or ""
                ),
                order_date=str(
                    row.get("order_date") or ""
                ),
                source_document=str(
                    row.get("source_document") or ""
                ),
            )

            if memory.add_sale(transaction):

                self.sales_added += 1

                if revenue > 0:

                    self._amounts.append(revenue)

            product = row.get("product") or ""

            if product:

                memory.add_product(
                    {
                        "supplier": transaction.supplier,
                        "name": str(product),
                        "ean": str(
                            row.get("ean") or ""
                        ),
                        "price": self._number(
                            row.get("price")
                        ),
                        "packaging": str(
                            row.get("packaging") or ""
                        ),
                        "source_document": (
                            transaction.source_document
                        ),
                    }
                )

                self.products_added += 1

    def report(self) -> Dict[str, int]:

        return {
            "sales": self.sales_added,
            "products": self.products_added,
            "ignored": len(self.rejected),
        }
