"""OIDC authentication foundation for NOVA cloud.

Requires a trusted issuer, audience and JWKS URL configured by the operator.
Never trust tenant IDs or roles supplied in request bodies or headers.
Requires PyJWT[crypto] installed in the cloud environment.
"""
import os
from dataclasses import dataclass
from typing import Any
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)

@dataclass(frozen=True)
class Principal:
    user_id: str
    tenant_id: str
    roles: tuple[str, ...]


def authenticated_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Principal:
    issuer = os.getenv("NOVA_OIDC_ISSUER", "").rstrip("/")
    audience = os.getenv("NOVA_OIDC_AUDIENCE", "")
    jwks_url = os.getenv("NOVA_OIDC_JWKS_URL", "")
    if not issuer or not audience or not jwks_url:
        raise HTTPException(503, "Identity provider not configured")
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
    try:
        import jwt
        from jwt import PyJWKClient
        key = PyJWKClient(jwks_url).get_signing_key_from_jwt(credentials.credentials).key
        claims: dict[str, Any] = jwt.decode(
            credentials.credentials, key, algorithms=["RS256"],
            audience=audience, issuer=issuer,
            options={"require": ["exp", "iat", "iss", "aud", "sub"]},
            leeway=30,
        )
    except Exception as exc:
        raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"}) from exc
    user_id = claims.get("sub")
    # Tenant and roles must be asserted by the trusted issuer, not the client.
    tenant_id = claims.get("nova_tenant_id")
    roles = claims.get("nova_roles", [])
    if not isinstance(user_id, str) or not user_id or not isinstance(tenant_id, str) or not tenant_id:
        raise HTTPException(403, "Tenant membership missing")
    if not isinstance(roles, list) or any(role not in ("owner", "admin", "member", "viewer") for role in roles):
        raise HTTPException(403, "Invalid role claims")
    return Principal(user_id=user_id, tenant_id=tenant_id, roles=tuple(roles))


def require_roles(*allowed: str):
    def guard(principal: Principal = Depends(authenticated_user)) -> Principal:
        if not set(principal.roles).intersection(allowed):
            raise HTTPException(403, "Insufficient permissions")
        return principal
    return guard
