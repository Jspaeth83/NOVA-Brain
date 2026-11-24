from fastapi import APIRouter

router = APIRouter()


@router.get("/offers")
def get_offers():

    return [
        {
            "supplier": "GSA",
            "product": "La Ficelle",
            "ean13": "3257731715001",
            "price": 5.5,
            "currency": "EUR",
            "status": "active",
        },
        {
            "supplier": "GSA",
            "product": "La Ficelle MAGNUM",
            "ean13": "3257731715018",
            "price": 11.4,
            "currency": "EUR",
            "status": "active",
        },
        {
            "supplier": "GSA",
            "product": "Blanc Premier",
            "ean13": "3257731637709",
            "price": 5.9,
            "currency": "EUR",
            "status": "active",
        },
    ]