"""Read-only PDF extraction using the caller's Supabase JWT and RLS.

No service-role key is used. Metadata and storage reads use the user's token.
"""
from __future__ import annotations

import os
from uuid import UUID
from urllib.parse import quote

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.intelligence.cloud_document_extraction import extract_pdf_evidence, MAX_BYTES
from backend.intelligence.document_routing import route_document

router = APIRouter(prefix="/api/cloud", tags=["cloud-documents"])
bearer = HTTPBearer(auto_error=False)


def _url() -> str:
    url = os.getenv("NOVA_SUPABASE_URL", "").rstrip("/")
    key = os.getenv("NOVA_SUPABASE_PUBLISHABLE_KEY", "")
    if not url.startswith("https://") or not key or key.startswith("sb_secret_"):
        raise HTTPException(503, "Supabase public configuration missing")
    return url


@router.get("/documents/{document_id}/pdf-evidence")
async def pdf_evidence(document_id: UUID, credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Authentication required")
    url = _url()
    headers = {
        "apikey": os.environ["NOVA_SUPABASE_PUBLISHABLE_KEY"],
        "Authorization": f"Bearer {credentials.credentials}",
    }
    async with httpx.AsyncClient(timeout=30, follow_redirects=False) as client:
        try:
            response = await client.get(
                f"{url}/rest/v1/nova_documents",
                params={"id": f"eq.{document_id}", "select": "id,organization_id,object_path,original_name,mime_type,byte_size", "limit": "1"},
                headers=headers,
            )
            if response.status_code != 200:
                raise HTTPException(403, "Document metadata unavailable")
            rows = response.json()
            if not isinstance(rows, list) or len(rows) != 1:
                raise HTTPException(404, "Document not found")
            doc = rows[0]
            if doc.get("mime_type") != "application/pdf":
                raise HTTPException(415, "Only PDF is supported")
            if not isinstance(doc.get("byte_size"), int) or doc["byte_size"] > MAX_BYTES:
                raise HTTPException(413, "Document too large")
            path = doc.get("object_path")
            org = str(doc.get("organization_id", ""))
            if not isinstance(path, str) or not path.startswith(org + "/") or ".." in path.split("/"):
                raise HTTPException(403, "Invalid document path")
            obj = await client.get(
                f"{url}/storage/v1/object/authenticated/nova-documents/{quote(path, safe='/')}",
                headers=headers,
            )
            if obj.status_code != 200:
                raise HTTPException(403, "Document content unavailable")
            if len(obj.content) > MAX_BYTES:
                raise HTTPException(413, "Document too large")
            result = extract_pdf_evidence(obj.content, str(document_id))
            text = "\n".join(page["text"] for page in result["pages"])
            result["routing"] = route_document(doc.get("original_name") or "document.pdf", text)
            return result
        except httpx.RequestError as exc:
            raise HTTPException(502, "Document service unavailable") from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
