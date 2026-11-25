from enum import Enum


class BusinessEntityType(
    str,
    Enum,
):

    SUPPLIER = "SUPPLIER"

    PRICE_LIST = "PRICE_LIST"

    ORDER = "ORDER"

    COMMISSION = "COMMISSION"

    CONTRACT = "CONTRACT"

    OFFER = "OFFER"

    PRODUCT = "PRODUCT"

    CUSTOMER = "CUSTOMER"

    TERRITORY = "TERRITORY"

    EMAIL = "EMAIL"

    UNKNOWN = "UNKNOWN"