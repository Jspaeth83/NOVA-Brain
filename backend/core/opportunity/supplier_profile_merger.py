from backend.core.opportunity.supplier_profile import (
    SupplierProfile,
)

from backend.core.opportunity.supplier_profile_source import (
    SupplierProfileSource,
)


class SupplierProfileMerger:

    def merge(
        self,
        user_profile: SupplierProfile,
        document_profile: SupplierProfile,
    ) -> SupplierProfile:

        channels = sorted(
            list(
                set(
                    user_profile.channels
                    + document_profile.channels
                )
            )
        )

        territories = sorted(
            list(
                set(
                    user_profile.territories
                    + document_profile.territories
                )
            )
        )

        customer_types = sorted(
            list(
                set(
                    user_profile.customer_types
                    + document_profile.customer_types
                )
            )
        )

        return SupplierProfile(
            name=user_profile.name,
            channels=channels,
            territories=territories,
            customer_types=customer_types,
            commission_rate=(
                user_profile.commission_rate
                if user_profile.commission_rate > 0
                else document_profile.commission_rate
            ),
            source=SupplierProfileSource.HYBRID,
            confidence=1.0,
        )