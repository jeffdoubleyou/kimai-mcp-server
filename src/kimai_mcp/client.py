"""Thin async client for the Kimai REST API."""

from __future__ import annotations

import contextvars
from typing import Any

import httpx

from .config import Settings, get_settings

# Set per request by the HTTP middleware when a client supplies X-Kimai-Token.
request_token: contextvars.ContextVar[str | None] = contextvars.ContextVar("kimai_token", default=None)


class KimaiError(RuntimeError):
    def __init__(self, status: int, message: str):
        super().__init__(f"Kimai API error {status}: {message}")
        self.status = status


def _field_errors(errors: Any, prefix: str = "") -> str:
    """Flatten Symfony form errors ({"errors": [...], "children": {field: {...}}}) into 'field: message'."""
    out: list[str] = []
    if isinstance(errors, dict):
        out += [f"{prefix.rstrip('.') or 'form'}: {m}" for m in errors.get("errors", []) if isinstance(m, str)]
        for name, child in (errors.get("children") or {}).items():
            nested = _field_errors(child, f"{prefix}{name}.")
            if nested:
                out.append(nested)
    return "; ".join(out)


def _error_message(resp: httpx.Response) -> str:
    try:
        body = resp.json()
    except ValueError:
        return resp.text[:300] or resp.reason_phrase
    if isinstance(body, dict):
        problems = _field_errors(body.get("errors"))
        if body.get("message"):
            return f"{body['message']}: {problems}" if problems else str(body["message"])
        if body.get("errors"):
            return str(body["errors"])
    return str(body)[:300]


class KimaiClient:
    def __init__(self, settings: Settings | None = None, http: httpx.AsyncClient | None = None):
        self.settings = settings or get_settings()
        self._http = http
        self._owns_http = http is None

    def _token(self) -> str:
        token = request_token.get()
        if not token and self.settings.kimai_api_token:
            token = self.settings.kimai_api_token.get_secret_value()
        if not token:
            raise KimaiError(401, "No Kimai API token configured (set KIMAI_API_TOKEN or send X-Kimai-Token)")
        return token

    def _client(self) -> httpx.AsyncClient:
        if self._http is None:
            self._http = httpx.AsyncClient(
                timeout=self.settings.http_timeout,
                verify=self.settings.kimai_verify_tls,
                follow_redirects=True,
            )
        return self._http

    async def aclose(self) -> None:
        if self._http is not None and self._owns_http:
            await self._http.aclose()
            self._http = None

    async def raw(self, method: str, path: str, params: dict | None = None, json: Any = None) -> httpx.Response:
        clean = {k: v for k, v in (params or {}).items() if v is not None}
        resp = await self._client().request(
            method,
            self.settings.api_root + path,
            params=clean,
            json=json,
            headers={"Authorization": f"Bearer {self._token()}", "Accept": "application/json"},
        )
        if resp.status_code >= 400:
            raise KimaiError(resp.status_code, _error_message(resp))
        return resp

    async def request(self, method: str, path: str, params: dict | None = None, json: Any = None) -> Any:
        resp = await self.raw(method, path, params, json)
        return resp.json() if resp.content else None

    async def get(self, path: str, **params: Any) -> Any:
        return await self.request("GET", path, params)

    async def page(self, path: str, page: int = 1, size: int = 50, **params: Any) -> dict:
        """One page of a list endpoint, with pagination metadata."""
        resp = await self.raw("GET", path, {**params, "page": page, "size": size})
        h = resp.headers
        return {
            "items": resp.json(),
            "page": int(h.get("X-Page", page)),
            "total_pages": int(h.get("X-Total-Pages", 1)),
            "total": int(h.get("X-Total-Count", 0)) or None,
        }

    async def all(self, path: str, limit: int | None = None, size: int = 200, **params: Any) -> tuple[list, bool]:
        """Fetch every page. Returns (items, truncated)."""
        limit = limit or self.settings.report_max_entries
        items: list = []
        page = 1
        while True:
            res = await self.page(path, page=page, size=size, **params)
            items.extend(res["items"])
            if len(items) >= limit:
                return items[:limit], len(items) > limit or page < res["total_pages"]
            if page >= res["total_pages"] or not res["items"]:
                return items, False
            page += 1


_client: KimaiClient | None = None


def get_client() -> KimaiClient:
    global _client
    if _client is None:
        _client = KimaiClient()
    return _client


def reset_client() -> None:
    global _client
    _client = None
