from enum import Enum


class BusinessFactType(
    str,
    Enum,
):

    REVENUE = "revenue"

    COMMISSION = "commission"

    OBJECTIVE = "objective"

    ORDER = "order"

    INVOICE = "invoice"

    CONTRACT = "contract"

    VISIT = "visit"

    CLIENT = "client"

    SUPPLIER = "supplier"

    PRODUCT = "product"

    TERRITORY = "territory"

    CUSTOMER_SUPPLIER_RELATION = (
        "customer_supplier_relation"
    )

    PRODUCT_SUPPLIER_RELATION = (
        "product_supplier_relation"
    )

    SEASONALITY = "seasonality"

    MARKET_SIGNAL = "market_signal"

    OPPORTUNITY = "opportunity"

    RISK = "risk"
