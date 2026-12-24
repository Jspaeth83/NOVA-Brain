"""Minimal cloud gateway; never expose local business routes without tenant isolation.

Environment: NOVA_OIDC_ISSUER, NOVA_OIDC_AUDIENCE, NOVA_OIDC_JWKS_URL,
NOVA_CLOUD_ALLOWED_ORIGINS. No shared browser API keys.
"""
import os
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.cloud_auth import Principal, authenticated_user

app = FastAPI(title="NOVA Brain Cloud Gateway", version="0.2.0")
origins = [origin.strip() for origin in os.getenv("NOVA_CLOUD_ALLOWED_ORIGINS", "").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.get("/health")
def health():
    return {"status": "online", "service": "nova-cloud-gateway", "business_data_ready": False}

@app.get("/ready")
def ready(principal: Principal = Depends(authenticated_user)):
    return {
        "authenticated": True,
        "business_data_ready": False,
        "note": "Tenant-isolated storage and business routes are not provisioned",
    }
