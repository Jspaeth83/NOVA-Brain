"""Persist explicit document routing decisions separately from application settings.

This metadata is not itself a sales ledger. Downstream consumers must opt in to
honour it; never infer revenue merely from a selected category.
"""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from backend.core.memory.document_routing_preview import ROUTES

ALLOWED_KINDS = frozenset(ROUTES)


def validate_decisions(selected: list[str], decisions: dict[str, str]) -> None:
    if not isinstance(decisions, dict) or any(
        key not in selected or kind not in ALLOWED_KINDS
        for key, kind in decisions.items()
    ):
        raise ValueError("Catégories de documents invalides")


def save_decisions(workspace, entries: list[dict]) -> Path:
    """Atomically update routing metadata for successfully imported files."""
    root = workspace.root().resolve()
    destination = root / "import_decisions.json"
    previous = {}
    if destination.exists():
        try:
            data = json.loads(destination.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                previous = data
        except (OSError, ValueError):
            raise ValueError("Registre de classement illisible : import non finalisé")
    for entry in entries:
        path = Path(entry["path"]).resolve()
        if root not in path.parents or not path.is_file():
            raise ValueError("Document hors de l'espace NOVA")
        kind = entry["kind"]
        if kind not in ALLOWED_KINDS:
            raise ValueError("Catégorie inconnue")
        previous[path.relative_to(root).as_posix()] = {
            "kind": kind,
            "origin": "user_confirmed",
        }
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, prefix=".routing-", suffix=".tmp", delete=False) as stream:
        temp = Path(stream.name)
        json.dump(previous, stream, ensure_ascii=False, indent=2)
    try:
        os.replace(temp, destination)
    finally:
        temp.unlink(missing_ok=True)
    return destination
