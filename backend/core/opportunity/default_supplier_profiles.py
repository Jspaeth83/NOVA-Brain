from backend.core.opportunity.supplier_profile import (
    SupplierProfile,
)


def build_default_supplier_profiles():

    profiles = []

    profiles.append(
        SupplierProfile(
            name="SIR CHILL",
            channels=[
                "CAVISTES",
                "CHR",
            ],
            commission_rate=15.0,
            confidence=1.0,
        )
    )

    profiles.append(
        SupplierProfile(
            name="OUCHE NANON",
            channels=[
                "CAVISTES",
                "CHR",
            ],
            commission_rate=15.0,
            confidence=1.0,
        )
    )

    profiles.append(
        SupplierProfile(
            name="DRINKSAFE",
            channels=[
                "GMS",
                "CHR",
                "CAVISTES",
            ],
            commission_rate=15.0,
            confidence=1.0,
        )
    )

    profiles.append(
        SupplierProfile(
            name="GSA",
            channels=[
                "GMS",
            ],
            confidence=1.0,
        )
    )

    return profiles