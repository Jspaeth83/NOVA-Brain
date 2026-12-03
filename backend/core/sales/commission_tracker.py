"""
Suivi des commissions reglees.

Certains fournisseurs paient leurs commissions au fil de l'eau.
La colonne de reglement des documents porte cette information,
mais sa forme varie (drapeau 1, montant, ou rien).

Ce module ne l'interprete jamais : il expose, par fournisseur,

    - le total des commissions
    - le total des commissions marquees comme reglees
    - la part reglee

Ainsi l'utilisateur voit ce qui reste du, sans que le moteur
n'invente de statut.
"""

from collections import defaultdict
from typing import Any
from typing import Dict
from typing import List


class CommissionTracker:

    def analyze(
        self,
        sales,
    ) -> Dict[str, Any]:

        total = defaultdict(float)

        paid = defaultdict(float)

        flagged = defaultdict(int)

        lines = defaultdict(int)

        manual = defaultdict(float)

        for sale in sales or []:

            supplier = (
                sale.supplier or "non declare"
            )

            lines[supplier] += 1

            total[supplier] += sale.commission

            manual[supplier] += getattr(
                sale,
                "commission_manual",
                0.0,
            )

            amount = getattr(
                sale,
                "commission_paid",
                0.0,
            )

            if amount and amount > 1:

                paid[supplier] += amount

            elif getattr(
                sale,
                "commission_paid_flag",
                False,
            ):

                flagged[supplier] += 1

        rows: List[Dict[str, Any]] = []

        for supplier, amount in sorted(
            total.items(),
            key=lambda item: item[1],
            reverse=True,
        ):

            amount = round(amount, 2)

            settled = round(
                paid.get(supplier, 0.0),
                2,
            )

            rows.append(
                {
                    "supplier": supplier,
                    "lines": lines[supplier],
                    "commission": amount,
                    "commission_manual": (
                        round(
                            manual.get(
                                supplier,
                                0.0,
                            ),
                            2,
                        )
                    ),
                    "commission_paid": settled,
                    "commission_paid_lines": (
                        flagged.get(
                            supplier,
                            0,
                        )
                    ),
                    "share": (
                        round(
                            settled / amount * 100,
                            2,
                        )
                        if amount > 0
                        else 0.0
                    ),
                }
            )

        grand_total = round(
            sum(total.values()),
            2,
        )

        grand_paid = round(
            sum(paid.values()),
            2,
        )

        return {
            "by_supplier": rows,
            "total_commission": (
                grand_total
            ),
            "total_paid": grand_paid,
            "total_pending": round(
                grand_total - grand_paid,
                2,
            ),
            "note": (
                "La colonne de reglement varie "
                "selon les documents "
                "(drapeau ou montant). "
                "Les montants sont "
                "additionnes, les drapeaux "
                "sont comptes separement."
            ),
        }
