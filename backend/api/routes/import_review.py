"""Desktop folder review before import. No file is copied during preview."""
from pathlib import Path
import shutil
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.core.memory.document_routing_preview import preview_documents
from backend.core.memory.memory_cache import MemoryCache
from backend.core.storage.workspace import Workspace
from backend.core.storage.file_intake import FileIntake

router = APIRouter()
MAX_FILES = 2000

class FolderSelection(BaseModel):
    folder_path: str = Field(min_length=1)

class ConfirmSelection(FolderSelection):
    selected: list[str] = Field(default_factory=list, max_length=MAX_FILES)


def _source(folder_path: str) -> Path:
    path = Path(folder_path).expanduser().resolve(strict=True)
    if not path.is_dir():
        raise HTTPException(400, "Un dossier est requis")
    # Avoid copying the application's own storage into itself.
    data_root = Workspace.current().root().resolve()
    if path == data_root or data_root in path.parents:
        raise HTTPException(400, "Le dossier de données NOVA ne peut pas être importé")
    return path


def _candidates(root: Path) -> dict[str, Path]:
    result = {}
    for path in root.rglob("*"):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in FileIntake.DOCUMENT_EXTENSIONS:
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            continue
        key = path.relative_to(root).as_posix()
        result[key] = path
        if len(result) > MAX_FILES:
            raise HTTPException(413, "Trop de documents dans le dossier")
    return result

@router.post("/import/review")
def review_folder(payload: FolderSelection):
    root = _source(payload.folder_path)
    items = _candidates(root)
    preview = preview_documents([{"name": name} for name in items])
    return {"folder": str(root), "documents": preview, "count": len(preview), "message": "Suggestions fondées sur les noms et dossiers, à confirmer par l'utilisateur."}

@router.post("/import/confirm-selection")
def confirm_selection(payload: ConfirmSelection):
    root = _source(payload.folder_path)
    available = _candidates(root)
    if not payload.selected:
        raise HTTPException(400, "Aucun document sélectionné")
    if len(set(payload.selected)) != len(payload.selected) or any(name not in available for name in payload.selected):
        raise HTTPException(400, "Sélection invalide ou modifiée")
    target_root = Workspace.current().suppliers() / root.name
    imported = []
    for name in payload.selected:
        source = available[name]
        target = target_root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        imported.append({"name": target.name, "relative": name, "size": target.stat().st_size})
    MemoryCache.invalidate()
    return {"success": True, "supplier": root.name, "folder": str(target_root), "documents_count": len(imported), "skipped_count": 0, "documents": imported}
