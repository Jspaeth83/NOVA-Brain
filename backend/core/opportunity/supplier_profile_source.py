from enum import Enum


class SupplierProfileSource(
    str,
    Enum,
):

    USER = "USER"

    DOCUMENT = "DOCUMENT"

    HYBRID = "HYBRID"