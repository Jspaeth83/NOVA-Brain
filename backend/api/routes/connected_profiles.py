"""Persist account identifiers only. Credentials and OAuth tokens never belong in JSON."""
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
    except (OSError, ValueError) as exc:
        raise HTTPException(500, "Profils illisibles") from exc
    if not isinstance(data, list):
        raise HTTPException(500, "Format des profils invalide")
    # Never expose stale or unverified connection flags as actual sessions.
    return [{**item, "connected": False, "status": "Connexion non configuree"} for item in data if isinstance(item, dict)]


def _write(data):
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    try:
        with temp.open("w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
        if os.name != "nt":
            os.chmod(temp, 0o600)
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
    identifier = payload.identifier.strip()
    if not identifier:
        raise HTTPException(422, "Identifiant obligatoire")
    with _lock:
        data = _read()
        if any(item.get("provider") == payload.provider and item.get("identifier", "").casefold() == identifier.casefold() for item in data):
            raise HTTPException(409, "Compte deja enregistre")
        profile = {"id": str(uuid4()), "provider": payload.provider, "identifier": identifier, "remember": payload.remember, "connected": False, "status": "Connexion non configuree"}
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
