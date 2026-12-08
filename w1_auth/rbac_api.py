"""Week 1 · SSO and role-based approval.

Production: validate OIDC tokens from your identity provider (Keycloak, Microsoft Entra ID)
against its JWKS with RS256. Lab/dev: HS256 with a local secret so tests run offline.

Rules enforced here:
- analysts may create drafts; only credit officers may approve
- four-eyes: the person who requested a draft cannot approve it
- every decision is logged with who, when and what (audit trail)
"""
from __future__ import annotations

import os
import time
import uuid

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException

SECRET = os.getenv("DEV_JWT_SECRET", "dev-only-secret-change-me-at-least-32-bytes")
ISSUER = os.getenv("OIDC_ISSUER", "https://idp.example.invalid/realms/bank")
AUDIENCE = os.getenv("OIDC_AUDIENCE", "ai-employees")
JWKS_URL = os.getenv("OIDC_JWKS_URL")  # set in production -> RS256 via JWKS

app = FastAPI(title="AI employee with role-based approval")
DRAFTS: dict[str, dict] = {}
AUDIT: list[dict] = []


def issue_dev_token(sub: str, roles: list[str], ttl: int = 3600) -> str:
    now = int(time.time())
    return jwt.encode({"sub": sub, "roles": roles, "iss": ISSUER, "aud": AUDIENCE, "iat": now, "exp": now + ttl}, SECRET, "HS256")


def user(authorization: str = Header(default="")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    token = authorization[7:]
    try:
        if JWKS_URL:
            key = jwt.PyJWKClient(JWKS_URL).get_signing_key_from_jwt(token).key
            claims = jwt.decode(token, key, ["RS256"], audience=AUDIENCE, issuer=ISSUER)
        else:
            claims = jwt.decode(token, SECRET, ["HS256"], audience=AUDIENCE, issuer=ISSUER)
    except jwt.PyJWTError as e:
        raise HTTPException(401, f"invalid token: {e}") from e
    return {"sub": claims["sub"], "roles": set(claims.get("roles", []))}


def need(role: str):
    def check(u: dict = Depends(user)) -> dict:
        if role not in u["roles"]:
            raise HTTPException(403, f"requires role {role}")
        return u
    return check


@app.post("/drafts")
def create(body: dict, u: dict = Depends(need("analyst"))):
    did = uuid.uuid4().hex[:10]
    DRAFTS[did] = {"id": did, "requested_by": u["sub"], "brief": body.get("brief", ""), "status": "awaiting_approval"}
    AUDIT.append({"ts": time.time(), "who": u["sub"], "action": "create", "draft": did})
    return DRAFTS[did]


@app.post("/drafts/{did}/approve")
def approve(did: str, u: dict = Depends(need("credit_officer"))):
    d = DRAFTS.get(did) or {}
    if not d:
        raise HTTPException(404, "no such draft")
    if d["requested_by"] == u["sub"]:
        raise HTTPException(403, "four-eyes rule: requester cannot approve")
    d["status"], d["approved_by"] = "approved", u["sub"]
    AUDIT.append({"ts": time.time(), "who": u["sub"], "action": "approve", "draft": did})
    return d


@app.get("/audit")
def audit(u: dict = Depends(need("auditor"))):
    return AUDIT
