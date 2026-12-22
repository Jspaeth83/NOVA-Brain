"""Microsoft Graph connector for a registered public OAuth application.

No passwords or app secrets are accepted. This module is deliberately opt-in:
NOVA_MICROSOFT_CLIENT_ID must be provided by the app publisher.
"""
import os
from typing import Any

SCOPES = ["Mail.Read", "User.Read"]
AUTHORITY = "https://<scrubbed-url-domain>/consumers"


def _client():
    client_id = os.environ.get("NOVA_MICROSOFT_CLIENT_ID", "").strip()
    if not client_id:
        raise RuntimeError("Application Microsoft OAuth non configuree")
    try:
        import msal
    except ImportError as exc:
        raise RuntimeError("Dependance msal absente") from exc
    return msal.PublicClientApplication(client_id, authority=AUTHORITY)


def begin_device_authorization() -> dict[str, Any]:
    """Create a device code challenge. Do not persist its code in logs."""
    flow = _client().initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        raise RuntimeError("Microsoft a refuse la demande d'autorisation")
    return flow


def complete_device_authorization(flow: dict[str, Any]) -> dict[str, Any]:
    """Blocking call; invoke from a worker, never from the HTTP event loop."""
    result = _client().acquire_token_by_device_flow(flow)
    if "access_token" not in result:
        raise RuntimeError(result.get("error_description", "Autorisation refusee"))
    return result


def list_inbox_messages(access_token: str, limit: int = 50) -> list[dict[str, Any]]:
    """Fetch real mailbox messages, never synthetic data."""
    import json
    from urllib.parse import urlencode
    from urllib.request import Request, urlopen
    query = urlencode({"$top": min(max(limit, 1), 100), "$select": "id,subject,from,receivedDateTime,bodyPreview,webLink"})
    request = Request(
        "https://<scrubbed-url-domain>/v1.0/me/mailFolders/inbox/messages?" + query,
        headers={"Authorization": "Bearer " + access_token, "Accept": "application/json"},
    )
    with urlopen(request, timeout=20) as response:
        payload = json.load(response)
    return [
        {"id": item.get("id", ""), "from": ((item.get("from") or {}).get("emailAddress") or {}).get("address", ""),
         "subject": item.get("subject", ""), "date": item.get("receivedDateTime", ""),
         "body": item.get("bodyPreview", ""), "source": "Microsoft Graph", "url": item.get("webLink", "")}
        for item in payload.get("value", [])
    ]
