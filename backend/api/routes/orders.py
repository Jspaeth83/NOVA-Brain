"""
Routes /orders : commandes et factures pro forma.

    GET    /orders                la liste
    POST   /orders                creer une commande
    GET    /orders/{number}       le detail
    POST   /orders/{number}       modifier
    DELETE /orders/{number}       supprimer
    POST   /orders/{number}/proforma   produire la pro forma
    POST   /orders/{number}/export     ecrire le classeur
    POST   /orders/template            produire un modele vierge
    GET    /orders/company             coordonnees de l'emetteur
    POST   /orders/company             enregistrer ces coordonnees

Les documents sont ecrits dans le dossier Commandes du dossier
Documents de la session, visible et transmissible, ou dans le
dossier transmis par l'interface quand l'utilisateur en choisit un
autre.
"""

from typing import Any
from typing import Dict
from typing import List

from fastapi import APIRouter
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

from backend.core.orders.order_document import (
    OrderDocument,
)
from backend.core.orders.order_registry import (
    OrderRegistry,
)
from backend.core.memory.memory_cache import MemoryCache

router = APIRouter()


class OrderLine(BaseModel):

    reference: str = ""

    name: str = ""

    ean: str = ""

    quantity: float = 1.0

    unit: str = "U"

    price: float = 0.0

    discount: float = 0.0


class OrderPayload(BaseModel):

    supplier: str = ""

    client: str = ""

    note: str = ""

    lines: List[OrderLine] = []


class ExportPayload(BaseModel):

    folder: str = ""

    filename: str = ""


class TemplatePayload(BaseModel):

    kind: str = "commande"

    folder: str = ""


class CompanyPayload(BaseModel):

    name: str = ""

    address: str = ""

    postal: str = ""

    city: str = ""

    email: str = ""

    phone: str = ""

    siret: str = ""

    vat: str = ""
    vat_rate: float | None = Field(default=None, ge=0, le=100)


def _lines(payload: OrderPayload) -> List[Dict[str, Any]]:

    return [
        {
            "reference": line.reference,
            "name": line.name,
            "ean": line.ean,
            "quantity": line.quantity,
            "unit": line.unit,
            "price": line.price,
            "discount": line.discount,
        }
        for line in payload.lines
    ]


@router.get("/orders")
def get_orders():

    registry = OrderRegistry()

    orders = registry.list()

    return {
        "orders": orders,
        "count": len(orders),
        "folder": str(
            OrderDocument().default_folder()
        ),
        "company": registry.company(),
    }


@router.get("/orders/documents")
def get_order_documents():
    MemoryCache.memory()
    builder = MemoryCache.last_builder()
    documents = [
        document
        for document in getattr(builder, "classified_documents", [])
        if document.get("kind") == "commande"
    ]
    return {"documents": documents, "count": len(documents)}


@router.post("/orders")
def post_order(payload: OrderPayload):

    registry = OrderRegistry()

    try:
        order = registry.create(
            payload.supplier,
            payload.client,
            _lines(payload),
            payload.note,
        )
    except ValueError as error:
        raise HTTPException(422, str(error)) from error

    return {
        "success": True,
        "order": order,
        "message": (
            f"Commande {order['number']} creee."
        ),
    }


@router.get("/orders/company")
def get_company():

    return OrderRegistry().company()


@router.post("/orders/company")
def post_company(payload: CompanyPayload):

    registry = OrderRegistry()
    saved = registry.set_company(payload.model_dump())
    if not saved:
        raise HTTPException(
            422,
            registry.last_error or "Enregistrement impossible.",
        )

    return {
        "success": saved,
        "company": registry.company(),
        "message": (
            "Coordonnees enregistrees."
            if saved
            else "Enregistrement impossible."
        ),
    }


@router.post("/orders/template")
def post_template(payload: TemplatePayload):

    return OrderDocument().build_template(
        payload.kind,
        payload.folder,
    )


@router.get("/orders/{number}")
def get_order(number: str):

    order = OrderRegistry().get(number)

    if order is None:

        return {
            "success": False,
            "message": "Commande introuvable.",
        }

    return {
        "success": True,
        "order": order,
    }


@router.post("/orders/{number}")
def post_update(
    number: str,
    payload: OrderPayload,
):

    changes: Dict[str, Any] = {
        "supplier": payload.supplier,
        "client": payload.client,
        "note": payload.note,
        "lines": _lines(payload),
    }

    try:
        order = OrderRegistry().update(
            number, changes
        )
    except ValueError as error:
        raise HTTPException(422, str(error)) from error

    if order is None:

        return {
            "success": False,
            "message": "Commande introuvable.",
        }

    return {
        "success": True,
        "order": order,
        "message": (
            f"Commande {number} mise a jour."
        ),
    }


@router.delete("/orders/{number}")
def delete_order(number: str):

    removed = OrderRegistry().remove(number)

    return {
        "success": removed,
        "message": (
            f"Commande {number} supprimee."
            if removed
            else "Commande introuvable."
        ),
    }


@router.post("/orders/{number}/proforma")
def post_proforma(number: str):

    order = OrderRegistry().make_proforma(
        number
    )

    if order is None:

        return {
            "success": False,
            "message": "Commande introuvable.",
        }

    return {
        "success": True,
        "order": order,
        "message": (
            "Facture pro forma "
            f"{order.get('proforma_number', '')} "
            "produite."
        ),
    }


@router.post("/orders/{number}/export")
def post_export(
    number: str,
    payload: ExportPayload,
):

    order = OrderRegistry().get(number)

    if order is None:

        return {
            "success": False,
            "message": "Commande introuvable.",
        }

    return OrderDocument().build(
        order,
        payload.folder,
        payload.filename,
    )
