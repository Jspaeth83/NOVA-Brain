from backend.core.opportunity.supplier_profile_source import (
    SupplierProfileSource,
)


class SupplierProfileConfidence:

    def calculate(
        self,
        source: SupplierProfileSource,
    ) -> float:

        if (
            source
            == SupplierProfileSource.USER
        ):
            return 1.0

        if (
            source
            == SupplierProfileSource.HYBRID
        ):
            return 0.9

        if (
            source
            == SupplierProfileSource.DOCUMENT
        ):
            return 0.7

        return 0.5