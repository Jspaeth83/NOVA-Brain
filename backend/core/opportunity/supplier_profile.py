from dataclasses import dataclass
from dataclasses import field

from backend.core.opportunity.supplier_profile_source import (
    SupplierProfileSource,
)


@dataclass
class SupplierProfile:

    name: str

    channels: list[str] = field(
        default_factory=list
    )

    territories: list[str] = field(
        default_factory=list
    )

    customer_types: list[str] = field(
        default_factory=list
    )

    commission_rate: float = 0.0

    source: SupplierProfileSource = (
        SupplierProfileSource.DOCUMENT
    )

    confidence: float = 0.0