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
    period: str = ""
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
            "period": self.period,
            "source_document": self.source_document,
        }
