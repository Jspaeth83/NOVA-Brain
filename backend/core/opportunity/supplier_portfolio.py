from dataclasses import dataclass
from dataclasses import field


@dataclass
class SupplierPortfolio:

    supplier_name: str

    products: list[str] = field(
        default_factory=list
    )

    total_products: int = 0

    total_potential_revenue: float = 0.0

    total_potential_commission: float = 0.0