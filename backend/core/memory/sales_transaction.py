"""
Une ligne de vente issue d'un document metier.

Relation fondamentale de NOVA Brain :

    Client -> Fournisseur -> CA -> Commission

Toutes les analyses commerciales s'appuient sur ces lignes et
jamais sur des donnees inventees.
"""

from dataclasses import dataclass
from dataclasses import field
from typing import Any
from typing import Dict


@dataclass
class SalesTransaction:

    client: str = ""
    supplier: str = ""
    revenue: float = 0.0
    commission: float = 0.0
    commission_rate: float = 0.0
    period: str = ""
    order_date: str = ""
    source_document: str = ""
    raw: Dict[str, Any] = field(
        default_factory=dict
    )

    def to_dict(
        self,
    ) -> Dict[str, Any]:

        return {
            "client": self.client,
            "supplier": self.supplier,
            "revenue": self.revenue,
            "commission": self.commission,
            "commission_rate": (
                self.commission_rate
            ),
            "period": self.period,
            "order_date": self.order_date,
            "source_document": (
                self.source_document
            ),
        }
