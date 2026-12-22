"""Account connection profiles, with no passwords or tokens stored in JSON.
Actual OAuth/IMAP/social integrations must be configured separately.
"""
import json
import os
import threading
from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.core.storage.workspace import Workspace

router = APIRouter()
_lock = threading.RLock()
SUPPORTED = {"outlook", "gmail", "imap", "linkedin", "facebook", "instagram"}

class Profile(BaseModel):
    provider: str
    identifier: str = Field(min_length=1, max_length=320)
    remember: bool = False


def _path() -> Path:
    return Workspace.current().root() / "connected_profiles.json"


def _read():
    path = _path()
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
    except (OSError, ValueError):
        raise HTTPException(500, "Profils illisibles")
    raise HTTPException(500, "Format des profils invalide")


def _write(data):
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


@router.get("/accounts/profiles")
def list_profiles():
    with _lock:
        return {"profiles": _read()}


@router.post("/accounts/profiles")
def add_profile(payload: Profile):
    if payload.provider not in SUPPORTED:
        raise HTTPException(422, "Service non pris en charge")
    with _lock:
        data = _read()
        if any(item["provider"] == payload.provider and item["identifier"] == payload.identifier.strip() for item in data):
            raise HTTPException(409, "Compte deja enregistre")
        profile = {"id": str(uuid4()), "provider": payload.provider, "identifier": payload.identifier.strip(), "remember": payload.remember, "connected": False, "status": "Connexion non configuree"}
        data.append(profile)
        _write(data)
        return profile


@router.delete("/accounts/profiles/{profile_id}")
def delete_profile(profile_id: str):
    with _lock:
        data = _read()
        updated = [item for item in data if item.get("id") != profile_id]
        if len(updated) == len(data):
            raise HTTPException(404, "Compte introuvable")
        _write(updated)
        return {"success": True}
