"""Persistent, explicit many-to-many supplier/folder associations.
No document is moved or renamed. Folder paths are relative to the workspace.
"""
import json
import os
import threading
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.core.memory.memory_cache import MemoryCache
from backend.core.storage.workspace import Workspace

router = APIRouter()
_lock = threading.RLock()

class LinkPayload(BaseModel):
    supplier: str = Field(min_length=1, max_length=300)
    path: str = Field(min_length=1, max_length=4096)


def _store() -> Path:
    return Workspace.current().root() / "supplier_folder_links.json"


def _folder(relative: str) -> Path:
    root = Workspace.current().documents().resolve()
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise HTTPException(403, "Dossier hors de l'espace documentaire")
    if not target.is_dir():
        raise HTTPException(404, "Dossier introuvable")
    return target


def _supplier(name: str) -> str:
    valid = {str(item.get("name", "")).strip() for item in (MemoryCache.memory().suppliers or [])}
    if name.strip() not in valid:
        raise HTTPException(404, "Fournisseur inconnu")
    return name.strip()


def _read() -> dict:
    path = _store()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, list)}
    except (OSError, ValueError):
        raise HTTPException(500, "Associations enregistrees illisibles")
    raise HTTPException(500, "Format des associations invalide")


def _write(data: dict) -> None:
    path = _store()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


@router.get("/suppliers/links")
def get_links():
    with _lock:
        return {"links": _read()}


@router.get("/suppliers/folders")
def get_supplier_folders():
    root = Workspace.current().documents().resolve()
    if not root.is_dir():
        return {"folders": []}
    folders = []
    for folder in root.rglob("*"):
        try:
            if not folder.is_dir() or folder.is_symlink():
                continue
            resolved = folder.resolve()
            if not resolved.is_relative_to(root):
                continue
            folders.append({
                "name": folder.name,
                "path": resolved.relative_to(root).as_posix(),
            })
        except OSError:
            continue
    folders.sort(key=lambda item: item["path"].casefold())
    return {"folders": folders}


@router.post("/suppliers/links")
def add_link(payload: LinkPayload):
    supplier = _supplier(payload.supplier)
    root = Workspace.current().documents().resolve()
    relative = _folder(payload.path).relative_to(root).as_posix()
    with _lock:
        data = _read()
        paths = data.setdefault(supplier, [])
        if relative not in paths:
            paths.append(relative)
            _write(data)
        return {"supplier": supplier, "paths": paths}


@router.delete("/suppliers/links")
def remove_link(payload: LinkPayload):
    supplier = _supplier(payload.supplier)
    with _lock:
        data = _read()
        paths = data.get(supplier, [])
        data[supplier] = [p for p in paths if p != payload.path]
        if not data[supplier]:
            data.pop(supplier, None)
        _write(data)
        return {"supplier": supplier, "paths": data.get(supplier, [])}
