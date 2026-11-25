from backend.core.opportunity.supplier_profile import (
    SupplierProfile,
)

from backend.core.opportunity.supplier_profile_merger import (
    SupplierProfileMerger,
)


class SupplierProfileManager:

    def __init__(self):

        self.merger = (
            SupplierProfileMerger()
        )

    def consolidate(
        self,
        user_profile: SupplierProfile | None,
        document_profile: SupplierProfile | None,
    ) -> SupplierProfile | None:

        if (
            user_profile
            and document_profile
        ):
            return self.merger.merge(
                user_profile,
                document_profile,
            )

        if user_profile:
            return user_profile

        if document_profile:
            return document_profile

        return None