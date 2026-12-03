"""
Une ligne de vente issue d'un document metier.

Relation fondamentale de NOVA Brain :

    Client -> Fournisseur -> CA -> Commission

Toutes les analyses commerciales s'appuient sur ces lignes et
jamais sur des donnees inventees.

Deux informations de reglement sont conservees telles quelles :

    commission_manual  : commission corrigee a la main, si le
                         document en porte une
    commission_paid    : valeur de reglement telle qu'ecrite dans
                         le document. Sa forme varie d'une source a
                         l'autre (drapeau ou montant) : le moteur ne
                         l'interprete pas, il la restitue.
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
    commission_manual: float = 0.0
    commission_paid: float = 0.0
    commission_paid_flag: bool = False
    period: str = ""
    order_date: str = ""
    source_document: str = ""
    raw: Dict[str, Any] = field(
        default_factory=dict
    )

    def is_paid(self) -> bool:

        return (
            self.commission_paid > 0
            or self.commission_paid_flag
        )

    def to_dict(
        self,
    ) -> Dict[str, Any]:

        return {
            "client": self.client,
            "supplier": self.supplier,
            "revenue": self.revenue,
            "commission": (
                self.commission
            ),
            "commission_rate": (
                self.commission_rate
            ),
            "commission_manual": (
                self.commission_manual
            ),
            "commission_paid": (
                self.commission_paid
            ),
            "period": self.period,
            "order_date": self.order_date,
            "source_document": (
                self.source_document
            ),
        }
