from backend.core.opportunity.default_supplier_profiles import (
    build_default_supplier_profiles,
)

from backend.core.opportunity.supplier_profile_registry import (
    SupplierProfileRegistry,
)


class SupplierProfileLoader:

    def load(self):

        registry = (
            SupplierProfileRegistry()
        )

        for profile in (
            build_default_supplier_profiles()
        ):

            registry.register(
                profile
            )

        return registry