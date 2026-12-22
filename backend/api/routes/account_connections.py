"""Declare real account connector readiness without inventing connected sessions.

OAuth providers require registered client IDs, user consent and provider permissions.
IMAP requires a credential vault and provider-specific authentication.
"""
import os
from fastapi import APIRouter

router = APIRouter()

PROVIDERS = {
    "outlook": {"kind": "oauth", "env": "NOVA_MICROSOFT_CLIENT_ID", "scope": "Mail.Read"},
    "gmail": {"kind": "oauth", "env": "NOVA_GOOGLE_CLIENT_ID", "scope": "gmail.readonly"},
    "linkedin": {"kind": "oauth", "env": "NOVA_LINKEDIN_CLIENT_ID", "scope": "provider-approved"},
    "facebook": {"kind": "oauth", "env": "NOVA_META_APP_ID", "scope": "provider-approved"},
    "instagram": {"kind": "oauth", "env": "NOVA_META_APP_ID", "scope": "provider-approved"},
    "imap": {"kind": "credentials", "env": None, "scope": "read-only"},
}


@router.get("/accounts/connectors")
def connector_capabilities():
    """Report configuration, not authentication: no account is connected by this endpoint."""
    providers = []
    for name, spec in PROVIDERS.items():
        configured = bool(spec["env"] and os.getenv(spec["env"]))
        providers.append({
            "provider": name,
            "authentication": spec["kind"],
            "application_configured": configured,
            "connected": False,
            "synchronization_available": False,
            "required_permission": spec["scope"],
            "status": "Application configuree, autorisation utilisateur requise" if configured else "Connexion non configuree",
        })
    return {"providers": providers, "live_sync_enabled": False}
