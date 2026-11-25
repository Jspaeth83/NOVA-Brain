from backend.core.opportunity.supplier_profile import (
    SupplierProfile,
)


class SupplierProfileRegistry:

    def __init__(self):

        self.profiles = {}

    def register(
        self,
        profile: SupplierProfile,
    ):

        self.profiles[
            profile.name.upper()
        ] = profile

    def get(
        self,
        supplier_name: str,
    ):

        return self.profiles.get(
            supplier_name.upper()
        )

    def all(
        self,
    ):

        return list(
            self.profiles.values()
        )