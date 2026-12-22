"""Read-only hierarchical document browsing for all NOVA modules.

Folders are never inferred to be suppliers and are never moved.
"""
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from backend.core.storage.workspace import Workspace

router = APIRouter()


def _root() -> Path:
    return Workspace.current().documents().resolve()


def _safe_path(relative: str) -> Path:
    root = _root()
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise HTTPException(status_code=403, detail="Chemin hors de l'espace documentaire")
    if not target.is_dir():
        raise HTTPException(status_code=404, detail="Dossier introuvable")
    return target


@router.get("/documents/tree")
def document_tree(path: str = Query(default="", max_length=4096)):
    """List one directory level; clients may recursively navigate subfolders."""
    root = _root()
    target = _safe_path(path)
    entries = []
    try:
        children = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.casefold()))
        for child in children:
            try:
                resolved = child.resolve()
                resolved.relative_to(root)
                if not (resolved.is_dir() or resolved.is_file()):
                    continue
                entries.append({
                    "name": child.name,
                    "path": resolved.relative_to(root).as_posix(),
                    "type": "folder" if resolved.is_dir() else "file",
                })
            except (OSError, ValueError, PermissionError):
                continue
    except (OSError, PermissionError):
        raise HTTPException(status_code=403, detail="Lecture du dossier impossible")
    return {"path": target.relative_to(root).as_posix() if target != root else "", "entries": entries}
