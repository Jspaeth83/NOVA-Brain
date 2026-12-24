"""Safe minimal cloud entrypoint. Existing local API is intentionally not exposed.

Set NOVA_CLOUD_API_KEY and NOVA_CLOUD_ALLOWED_ORIGINS in hosting secrets.
This is a bootstrap for cloud connectivity, NOT multi-tenant production auth.
"""
import os
import secrets
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NOVA Brain Cloud Gateway", version="0.1.0")
origins = [value.strip() for value in os.getenv("NOVA_CLOUD_ALLOWED_ORIGINS", "").split(",") if value.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False, allow_methods=["GET"], allow_headers=["X-NOVA-API-Key", "Content-Type"])

@app.get("/health")
def health():
    return {"status": "online", "service": "nova-cloud-gateway", "business_data_ready": False}

@app.get("/ready")
def ready(x_nova_api_key: str | None = Header(default=None)):
    expected = os.getenv("NOVA_CLOUD_API_KEY", "")
    if not expected or not x_nova_api_key or not secrets.compare_digest(x_nova_api_key, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"authenticated": True, "business_data_ready": False, "note": "Cloud storage and tenant authorization not yet provisioned"}
