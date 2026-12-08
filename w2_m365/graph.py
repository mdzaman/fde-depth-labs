"""Week 2 · Microsoft 365: pull approved SharePoint documents into RAG and post approvals to Teams.

Most Bangladeshi corporates run Microsoft 365. Register an Entra ID app with the least Graph permissions
(Sites.Selected for one site, not Sites.Read.All), use client credentials, and keep the secret in a vault.
"""
from __future__ import annotations

import httpx

GRAPH = "https://graph.microsoft.com/v1.0"


def token(tenant: str, client_id: str, secret: str, client: httpx.Client | None = None) -> str:
    c = client or httpx.Client(timeout=20)
    r = c.post(f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
               data={"client_id": client_id, "client_secret": secret, "grant_type": "client_credentials",
                     "scope": "https://graph.microsoft.com/.default"})
    r.raise_for_status()
    return r.json()["access_token"]


def list_documents(site_id: str, tok: str, folder: str = "root", client: httpx.Client | None = None) -> list[dict]:
    c = client or httpx.Client(timeout=20)
    r = c.get(f"{GRAPH}/sites/{site_id}/drive/{folder}/children", headers={"Authorization": f"Bearer {tok}"})
    r.raise_for_status()
    return [{"name": i["name"], "id": i["id"], "modified": i.get("lastModifiedDateTime"), "url": i.get("webUrl")}
            for i in r.json().get("value", []) if "file" in i]


def download(site_id: str, item_id: str, tok: str, client: httpx.Client | None = None) -> bytes:
    c = client or httpx.Client(timeout=60, follow_redirects=True)
    r = c.get(f"{GRAPH}/sites/{site_id}/drive/items/{item_id}/content", headers={"Authorization": f"Bearer {tok}"})
    r.raise_for_status()
    return r.content


def teams_card(webhook_url: str, title: str, text: str, approve_url: str, client: httpx.Client | None = None) -> int:
    """Post an Adaptive Card to a Teams channel through a Workflows (Power Automate) webhook."""
    card = {"type": "message", "attachments": [{"contentType": "application/vnd.microsoft.card.adaptive", "content": {
        "type": "AdaptiveCard", "version": "1.4", "body": [{"type": "TextBlock", "text": title, "weight": "Bolder", "size": "Medium"},
                                                          {"type": "TextBlock", "text": text, "wrap": True}],
        "actions": [{"type": "Action.OpenUrl", "title": "Review and approve", "url": approve_url}]}}]}
    c = client or httpx.Client(timeout=20)
    return c.post(webhook_url, json=card).status_code
