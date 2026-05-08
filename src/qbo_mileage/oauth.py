from __future__ import annotations

from .http import form_post


def google_access_token(client_id: str, client_secret: str, refresh_token: str) -> str:
    payload = form_post(
        "https://oauth2.googleapis.com/token",
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        },
    )
    return str(payload["access_token"])


def microsoft_access_token(
    client_id: str,
    refresh_token: str,
    *,
    tenant_id: str = "consumers",
    client_secret: str | None = None,
    scope: str = "offline_access Calendars.Read Mail.Send",
) -> str:
    payload = form_post(
        f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token",
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
            "scope": scope,
        },
    )
    return str(payload["access_token"])
