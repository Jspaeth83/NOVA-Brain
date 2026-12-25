"""Minimal cloud gateway; tenant checks remain mandatory on document routes."""
import os
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.cloud_auth import Principal, authenticated_user
from backend.api.cloud_pdf_routes import router as cloud_pdf_router

app = FastAPI(title="NOVA Brain Cloud Gateway", version="0.3.0")
origins = [origin.strip() for origin in os.getenv("NOVA_CLOUD_ALLOWED_ORIGINS", "").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"<scrubbed-url-domain>",
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(cloud_pdf_router)

@app.get("/health")
def health():
    return {"status": "online", "service": "nova-cloud-gateway", "business_data_ready": False}

@app.get("/ready")
def ready(principal: Principal = Depends(authenticated_user)):
    return {
        "authenticated": True,
        "business_data_ready": False,
        "note": "Tenant-isolated business routes are not provisioned",
    }
