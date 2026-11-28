from backend.core.memory.business_memory import (
    BusinessMemory,
)


class SupplierRegistry:

    def __init__(
        self,
        memory: BusinessMemory,
    ):

        self.memory = memory

    def all(self):

        suppliers = []

        seen = set()

        for supplier in self.memory.suppliers:

            name = supplier.get(
                "name",
                "",
            ).strip()

            if not name:
                continue

            key = name.upper()

            if key in seen:
                continue

            seen.add(key)

            suppliers.append(
                {
                    "name": name,
                }
            )

        return sorted(
            suppliers,
            key=lambda x: x["name"],
        )