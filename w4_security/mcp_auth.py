"""Week 4 · Put token authentication in front of an MCP server's HTTP app (ASGI middleware).

The MCP spec's authorization model is OAuth 2.1; in an enterprise, issue tokens from your identity
provider and validate them here. This lab uses a static bearer token per client so it runs offline.
"""
from __future__ import annotations

import hmac


class BearerAuth:
    def __init__(self, app, tokens: dict[str, set[str]]):
        """tokens: {token: {allowed tool names}}; scope tools per client (least privilege)."""
        self.app, self.tokens = app, tokens

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict(scope.get("headers") or [])
        auth = headers.get(b"authorization", b"").decode()
        tok = auth[7:] if auth.startswith("Bearer ") else ""
        if not any(hmac.compare_digest(tok, t) for t in self.tokens):
            await send({"type": "http.response.start", "status": 401, "headers": [(b"content-type", b"application/json")]})
            return await send({"type": "http.response.body", "body": b'{"error":"unauthorized"}'})
        scope.setdefault("state", {})["allowed_tools"] = self.tokens[tok]
        return await self.app(scope, receive, send)


def protect(mcp_server, tokens: dict[str, set[str]]):
    """Wrap an MCPServer's streamable-HTTP app. Run with: uvicorn module:app"""
    return BearerAuth(mcp_server.streamable_http_app(), tokens)
