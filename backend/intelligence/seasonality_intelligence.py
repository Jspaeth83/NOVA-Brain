import os
import sys

sys.path.insert(
    0,
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.dirname(
                    os.path.abspath(__file__)
                )
            )
        )
    ),
)

import calendar
from datetime import date
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.sales_transaction import (
    SalesTransaction,
)

MONTHS_FR = {
    1: "Janvier",
    2: "Fevrier",
    3: "Mars",
    4: "Avril",
    5: "Mai",
    6: "Juin",
    7: "Juillet",
    8: "Aout",
    9: "Septembre",
    10: "Octobre",
    11: "Novembre",
    12: "Decembre",
}


class SeasonalityIntelligence:
    """
    Saisonnalite calculee sur les ventes reelles.

    Aucun signal n'est produit sans au moins 12 mois distincts
de donnees : en dessous, la comparaison
    annee sur annee serait un artefact.
    """

    def __init__(self):

        self._sales: List[
            SalesTransaction
        ] = []

    def load(
        self,
        sales,
    ) -> None:

        self._sales = [
            sale
            for sale in (sales or [])
            if sale.period
        ]

    def _monthly_totals(
        self,
    ) -> Dict[str, float]:

        totals: Dict[str, float] = {}

        for sale in self._sales:

            totals[sale.period] = (
                totals.get(
                    sale.period,
                    0.0,
                )
                + sale.revenue
            )

        return totals

    def get_seasonal_signals(
        self,
        context=None,
    ) -> List[Dict[str, Any]]:

        monthly = self._monthly_totals()

        if len(monthly) < 12:

            return []

        by_month: Dict[int, List[float]] = {}

        for period, revenue in (
            monthly.items()
        ):

            try:

                month = int(
                    period.split("-")[1]
                )

            except (
                IndexError,
                ValueError,
            ):
                continue

            by_month.setdefault(
                month,
                [],
            ).append(revenue)

        if len(by_month) < 12:
            return []

        averages = {
            month: sum(values) / len(values)
            for month, values in (
                by_month.items()
            )
        }

        overall = sum(averages.values()) / len(
            averages
        )

        if overall <= 0:
            return []

        signals = []

        for month in sorted(averages):

            value = averages[month]

            index = value / overall * 100

            if index >= 120:
                level = "pic"

            elif index <= 80:
                level = "creux"

            else:
                continue

            signals.append(
                {
                    "title": (
                        f"{MONTHS_FR[month]} : "
                        f"{level} de saisonnalite"
                    ),
                    "impact": (
                        f"{index:.0f} % de la "
                        "moyenne mensuelle"
                    ),
                    "importance": level,
                    "period": month,
                    "average_revenue": round(
                        value,
                        2,
                    ),
                }
            )

        return signals

    def analyze(
        self,
    ) -> Dict[str, Any]:

        monthly = self._monthly_totals()

        return {
            "months": len(monthly),
            "monthly_revenue": {
                key: round(value, 2)
                for key, value in sorted(
                    monthly.items()
                )
            },
            "signals": (
                self.get_seasonal_signals()
            ),
        }
