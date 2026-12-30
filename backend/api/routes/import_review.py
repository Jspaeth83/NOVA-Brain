"""Preview documents and atomically stage selected files before publishing."""
from pathlib import Path
import shutil
import tempfile
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.core.memory.document_routing_preview import preview_documents, ROUTES
from backend.core.memory.document_kind_classifier import DocumentKindClassifier
from backend.core.memory.import_decisions import validate_decisions, save_decisions
from backend.core.memory.memory_cache import MemoryCache
from backend.core.storage.workspace import Workspace
from backend.core.storage.file_intake import FileIntake
from backend.storage.context.document_record import DocumentRecord
from backend.storage.extractors.extractor_manager import ExtractorManager

router = APIRouter()
MAX_FILES = 2000
MAX_PREVIEW_BYTES = 15 * 1024 * 1024

class FolderSelection(BaseModel):
    folder_path: str = Field(min_length=1)

class ConfirmSelection(FolderSelection):
    selected: list[str] = Field(default_factory=list, max_length=MAX_FILES)
    decisions: dict[str, str] = Field(default_factory=dict)


def _source(folder_path: str) -> Path:
    try:
        path = Path(folder_path).expanduser().resolve(strict=True)
    except (OSError, RuntimeError):
        raise HTTPException(400, "Dossier introuvable")
    if not path.is_dir():
        raise HTTPException(400, "Un dossier est requis")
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
        result[path.relative_to(root).as_posix()] = path
        if len(result) > MAX_FILES:
            raise HTTPException(413, "Trop de documents dans le dossier")
    return result


def _inspect(name, path, root, manager, classifier):
    baseline = preview_documents([{"name": name}], roots=[root])[0]
    baseline["extraction_status"] = "not_supported"
    baseline["requires_review"] = True
    try:
        if path.stat().st_size > MAX_PREVIEW_BYTES:
            baseline["extraction_status"] = "too_large_for_preview"
            return baseline
        record = DocumentRecord(path=str(path), extension=path.suffix.lower(), size=path.stat().st_size)
        if manager.get_extractor(record) is None:
            return baseline
        text = manager.extract(record)
        if not isinstance(text, str) or not text.strip():
            baseline["extraction_status"] = "empty_content"
            return baseline
        kind = classifier.classify(path, content=text[:20000], roots=[root])
        baseline.update(kind=kind["kind"], classification_basis=kind["source"], suggested_tab=ROUTES.get(kind["kind"], "a_classer"), extraction_status="read")
    except Exception:
        baseline["extraction_status"] = "extraction_failed"
    return baseline

@router.post("/import/review")
def review_folder(payload: FolderSelection):
    root = _source(payload.folder_path)
    manager = ExtractorManager()
    classifier = DocumentKindClassifier()
    preview = [_inspect(name, path, root, manager, classifier) for name, path in _candidates(root).items()]
    return {"folder": str(root), "documents": preview, "count": len(preview), "message": "Vérifiez et corrigez chaque catégorie avant import."}

@router.post("/import/confirm-selection")
def confirm_selection(payload: ConfirmSelection):
    root = _source(payload.folder_path)
    available = _candidates(root)
    if not payload.selected or len(set(payload.selected)) != len(payload.selected) or any(name not in available for name in payload.selected):
        raise HTTPException(400, "Sélection invalide")
    try:
        validate_decisions(payload.selected, payload.decisions)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if any(name not in payload.decisions for name in payload.selected):
        raise HTTPException(400, "Chaque catégorie doit être confirmée")
    workspace = Workspace.current()
    destination = workspace.suppliers() / root.name
    # Fail closed rather than overwrite existing documents or a previous import.
    if destination.exists() and any(destination.rglob('*')):
        raise HTTPException(409, "Dossier déjà importé : examiner les doublons avant de recommencer")
    imported = []
    with tempfile.TemporaryDirectory(prefix='nova-import-', dir=workspace.root()) as temporary:
        staging = Path(temporary) / root.name
        for name in payload.selected:
            target = staging / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(available[name], target)
            imported.append({"name": target.name, "relative": name, "size": target.stat().st_size})
        if destination.exists():
            destination.rmdir()
        try:
            os.replace(staging, destination)
            save_decisions(workspace, [{"path": str(destination / name), "kind": payload.decisions[name]} for name in payload.selected])
        except Exception as exc:
            if destination.exists():
                shutil.rmtree(destination)
            raise HTTPException(500, "Import annulé : classement non enregistré") from exc
    MemoryCache.invalidate()
    return {"success": True, "supplier": root.name, "folder": str(destination), "documents_count": len(imported), "skipped_count": 0, "documents": imported, "routing_saved": True}
