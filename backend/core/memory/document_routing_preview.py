"""Non-mutating import preview. User retains control over which files are imported.

This is a decision aid, not proof of extraction accuracy. Unknown or conflicting
classifications are flagged for manual review and never silently routed as sales.
"""
from pathlib import Path
from typing import Iterable
from backend.core.memory.document_kind_classifier import DocumentKindClassifier

ROUTES = {
    "ventes": "budget_et_ventes",
    "tarif": "tarifs_et_produits",
    "devis": "offres_et_devis",
    "commande": "commandes",
    "livraison": "commandes_et_livraisons",
    "proforma": "factures_et_suivi",
    "facture": "factures_et_suivi",
    "inconnu": "a_classer",
}


def preview_documents(documents: Iterable[dict], roots: list[Path] | None = None) -> list[dict]:
    classifier = DocumentKindClassifier()
    result = []
    for item in documents:
        name = str(item.get("name") or "")
        if not name:
            continue
        content = str(item.get("content") or "")
        classification = classifier.classify(Path(name), content=content, roots=roots)
        kind = classification["kind"]
        source = classification["source"]
        # Filename/folder heuristics are not a verified reading of the document.
        review = kind == "inconnu" or source in ("fichier", "dossier", "colonnes", "contenu")
        result.append({
            "name": name,
            "kind": kind,
            "suggested_tab": ROUTES.get(kind, "a_classer"),
            "classification_basis": source,
            "requires_review": review,
            "selected": False,
            "imported": False,
        })
    return result
