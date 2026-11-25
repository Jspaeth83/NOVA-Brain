from dataclasses import dataclass
from datetime import datetime


@dataclass
class SupplierProfileHistory:

    supplier_name: str

    field_name: str

    old_value: str

    new_value: str

    changed_at: str = (
        datetime.now().isoformat()
    )