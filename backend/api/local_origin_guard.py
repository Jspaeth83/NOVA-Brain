"""Browser cross-origin protection for the local desktop API.

Defense in depth only: local processes can forge HTTP headers. This is not
user authentication or authorization. A separate app-scoped credential is
still required before commercial release.
"""
from urllib.parse import urlsplit
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

_ALLOWED_HOSTS = {"127.0.0.1", "localhost", "tauri.localhost"}
_ALLOWED_SCHEMES = {"http", "https", "tauri"}


def trusted_origin(value: str) -> bool:
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme in _ALLOWED_SCHEMES
            and parsed.hostname in _ALLOWED_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.path in ("", "/")
            and not parsed.query
            and not parsed.fragment
        )
    except ValueError:
        return False


class LocalOriginGuard(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        origin = request.headers.get("origin")
        if origin is not None and not trusted_origin(origin):
            return JSONResponse({"detail": "Cross-origin access denied"}, status_code=403)
        # Browsers mark cross-site fetches even if Origin is absent on GET.
        fetch_site = request.headers.get("sec-fetch-site", "").lower()
        if fetch_site == "cross-site":
            return JSONResponse({"detail": "Cross-site access denied"}, status_code=403)
        return await call_next(request)
