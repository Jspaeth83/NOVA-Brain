"""Import email exports from the browser into the existing NOVA mailbox.

Only explicitly selected .eml, .mbox and .txt files are accepted.
No OAuth, passwords or network mailbox access are required.
"""
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from backend.core.storage.workspace import Workspace

router = APIRouter()
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
ALLOWED = {".eml", ".mbox", ".txt"}


@router.post("/accounts/messages/upload")
async def upload_mail_export(file: UploadFile = File(...)):
    name = Path(file.filename or "").name
    suffix = Path(name).suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(415, "Formats acceptes : .eml, .mbox, .txt")
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if not data:
        raise HTTPException(422, "Fichier vide")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Fichier trop volumineux (20 Mo maximum)")
    folder = Workspace.current().mailbox()
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / f"{uuid4().hex}{suffix}"
    try:
        with destination.open("xb") as stream:
            stream.write(data)
    except OSError as exc:
        raise HTTPException(500, "Enregistrement impossible") from exc
    return {"success": True, "filename": name, "message": "Export importe. Actualisez le briefing pour analyser les messages."}
