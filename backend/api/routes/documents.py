"""Shared read-only PDF API for NOVA modules, restricted to the workspace."""
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from backend.core.storage.workspace import Workspace

router = APIRouter(prefix="/documents", tags=["documents"])
MAX_PDF_BYTES = 80 * 1024 * 1024
MAX_PAGES = 300


def _root() -> Path:
    return Path(Workspace.current().documents()).resolve()


def _resolve_pdf(path: str) -> Path:
    if not path or "\x00" in path:
        raise HTTPException(400, "Chemin de document invalide")
    root = _root()
    candidate = Path(path).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    candidate = candidate.resolve()
    if not candidate.is_relative_to(root):
        raise HTTPException(403, "Document hors de l'espace NOVA")
    if not candidate.is_file() or candidate.suffix.lower() != ".pdf":
        raise HTTPException(404, "PDF introuvable")
    if candidate.stat().st_size > MAX_PDF_BYTES:
        raise HTTPException(413, "PDF trop volumineux")
    return candidate


@router.get("/pdf/list")
def list_pdfs():
    root = _root()
    if not root.is_dir():
        return {"documents": []}
    documents = []
    for path in root.rglob("*"):
        if len(documents) >= 500:
            break
        if not path.is_file() or path.suffix.lower() != ".pdf":
            continue
        resolved = path.resolve()
        if not resolved.is_relative_to(root):
            continue
        documents.append({"name": path.name, "path": str(resolved.relative_to(root)), "bytes": path.stat().st_size})
    documents.sort(key=lambda item: item["name"].casefold())
    return {"documents": documents}


@router.get("/pdf/view")
def view_pdf(path: str = Query(...)):
    target = _resolve_pdf(path)
    return FileResponse(target, media_type="application/pdf", filename=target.name,
                        content_disposition_type="inline", headers={"X-Content-Type-Options": "nosniff"})


@router.get("/pdf/text")
def read_pdf_text(path: str = Query(...), page: int = Query(1, ge=1)):
    target = _resolve_pdf(path)
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(target), strict=False)
        if reader.is_encrypted:
            raise HTTPException(422, "PDF protégé par mot de passe")
        count = len(reader.pages)
        if count > MAX_PAGES:
            raise HTTPException(413, "PDF dépassant la limite de pages")
        if page > count:
            raise HTTPException(404, "Page inexistante")
        text = reader.pages[page - 1].extract_text() or ""
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "Lecture PDF impossible") from None
    return {"document": target.name, "page": page, "pages": count,
            "text": text[:100000], "has_text": bool(text.strip()),
            "needs_ocr": not bool(text.strip()), "source_path": str(target)}
