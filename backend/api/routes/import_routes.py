from fastapi import APIRouter
from pydantic import BaseModel

from backend.storage.vault.supplier_intake_manager import (
    SupplierIntakeManager,
)

router = APIRouter()

intake_manager = (
    SupplierIntakeManager()
)


class ImportFolderRequest(BaseModel):

    folder_path: str


@router.post("/import/scan")
def scan_supplier_folder(
    payload: ImportFolderRequest,
):

    result = (
        intake_manager.scan_supplier_folder(
            payload.folder_path
        )
    )

    return {
        "success": True,
        "supplier": result["supplier"],
        "folder": result["folder"],
        "documents_count": result["documents_count"],
        "documents": result["documents"],
    }