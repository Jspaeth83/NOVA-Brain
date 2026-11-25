from backend.core.opportunity.supplier_profile_loader import (
    SupplierProfileLoader,
)


class SupplierChannelResolver:

    def __init__(self):

        self.registry = (
            SupplierProfileLoader()
            .load()
        )

    def resolve(
        self,
        supplier_name: str,
    ):

        profile = (
            self.registry.get(
                supplier_name
            )
        )

        if profile:

            return profile.channels

        return [
            "GMS",
            "CHR",
            "CAVISTES",
        ]