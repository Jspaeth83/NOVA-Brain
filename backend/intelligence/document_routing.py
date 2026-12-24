"""Single classification and virtual-tab routing for imported documents.

This does not move files, create sales or change tariffs. Tabs are views of
one private document; ambiguous classification remains pending review.
"""
from pathlib import Path
from typing import Any

from backend.core.memory.document_kind_classifier import DocumentKindClassifier

TAB_MAP = {
    DocumentKindClassifier.TARIF: ("tarifs", "fournisseurs"),
    DocumentKindClassifier.COMMANDE: ("commandes", "fournisseurs"),
    DocumentKindClassifier.LIVRAISON: ("commandes", "fournisseurs"),
    DocumentKindClassifier.FACTURE: ("commandes", "fournisseurs"),
    DocumentKindClassifier.PROFORMA: ("commandes", "fournisseurs"),
    DocumentKindClassifier.VENTES: ("centre-de-decision",),
}


def route_document(filename: str, text: str = "") -> dict[str, Any]:
    """Propose destinations with explicit evidence; never silently classify unknowns."""
    if not filename or Path(filename).name != filename:
        raise ValueError("Invalid document filename")
    decision = DocumentKindClassifier().classify(Path(filename), text)
    kind = decision["kind"]
    tabs = TAB_MAP.get(kind, ())
    return {
        "kind": kind,
        "source": decision["source"],
        "suggested_tabs": list(tabs),
        "review_required": True,
        "status": "a_verifier" if tabs else "non_classe",
        "writes_business_data": False,
    }
