"""washu_ai.py - a small, documented helper for the WashU AI API gateway.

The other examples import this file. It handles the parts every app needs:

  1. Settings     Reads your values from environment variables or a .env file
                  (see .env.example). Nothing secret is written in code.
  2. Auth         Gets an OAuth 2.0 access token with the client-credentials
                  flow, caches it, and refreshes it 5 minutes before it expires
                  (tokens last about an hour).
  3. Headers      Sends BOTH required headers on every request:
                      Authorization: Bearer <token>
                      X-Api-Key: <your API key>
                  Missing either one returns 401 Unauthorized.
  4. Retries      Waits and retries on 429 (rate limit) and temporary 5xx errors.
  5. Models       Looks up each model's URL and API format from the discovery
                  endpoint, so you never hard-code gateway paths.
  6. Errors       Turns 401/403/404/429 into plain-English hints.

Where your values come from
    WashU AI API portal: https://askwashu-api.wustl.edu/
      My Apps -> your app   : client ID, client secret, API key
      Test Config           : token URL, scope, gateway URL, model IDs, and
                              ready-made code samples in several languages
    The portal is the source of truth. If anything here differs from it,
    follow the portal.
"""
from __future__ import annotations

import os
import time

import requests


def _load_dotenv() -> None:
    """Load KEY=VALUE lines from .env (current folder, else the repo root).

    Values already set in your environment win. No extra package needed.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [".env", os.path.join(here, "..", "..", ".env")]
    path = next((c for c in candidates if os.path.exists(c)), None)
    if path is None:
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()


def _env(name: str) -> str:
    value = os.environ.get(name, "")
    if not value or value.startswith("YOUR_") or "YOUR_" in value:
        raise SystemExit(f"Set {name} in your environment or .env file (see .env.example).")
    return value


class WashUAI:
    """Small client: token caching, both headers, model lookup, retries."""

    # The discovery endpoint lists every model with its own base_url and api_format.
    DISCOVERY_PATH = "/discovery/v1/getConfiguration"

    # What to add to a model's base_url, by API format.
    SUFFIX = {"openai": "/chat/completions", "anthropic": "/messages"}

    def __init__(self) -> None:
        self.token_url = _env("WASHU_AI_TOKEN_URL")
        self.client_id = _env("WASHU_AI_CLIENT_ID")
        self.client_secret = _env("WASHU_AI_CLIENT_SECRET")
        self.scope = _env("WASHU_AI_SCOPE")
        self.api_key = _env("WASHU_AI_API_KEY")
        self.gateway = _env("WASHU_AI_GATEWAY").rstrip("/")
        self._token: str | None = None
        self._expires_at = 0.0
        self._discovery: dict | None = None
        self.session = requests.Session()

    # -- auth -------------------------------------------------------------
    def token(self) -> str:
        """Return a cached token, refreshing it 5 minutes before it expires."""
        if self._token and time.time() < self._expires_at - 300:
            return self._token
        resp = self.session.post(
            self.token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": self.scope,
            },
            timeout=30,
        )
        resp.raise_for_status()
        body = resp.json()
        self._token = body["access_token"]
        self._expires_at = time.time() + int(body.get("expires_in", 3600))
        return self._token

    def headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token()}",
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json",
        }

    # -- discovery --------------------------------------------------------
    def discovery(self) -> dict:
        """Return (and cache) the gateway's live configuration and model list."""
        if self._discovery is None:
            resp = self.session.get(self.gateway + self.DISCOVERY_PATH, headers=self.headers(), timeout=30)
            if resp.status_code >= 400:
                raise RuntimeError(explain_error(resp))
            self._discovery = resp.json()
        return self._discovery

    def model(self, model_id: str) -> dict:
        """Look up one model's entry (base_url, api_format, streaming, ...)."""
        for m in self.discovery().get("models", []):
            if m.get("id") == model_id:
                return m
        raise SystemExit(f"Model '{model_id}' isn't in the discovery list. "
                         "Run 02_list_models.py or check Test Config in the portal.")

    def url_for(self, model_id: str, stream: bool = False) -> str:
        """Build the request URL for a model the same way the portal's Test Config does."""
        m = self.model(model_id)
        base = m["base_url"].rstrip("/")
        fmt = m.get("api_format", "openai").lower()
        if "embeddings" in m.get("capabilities", []):
            return base + "/embeddings"
        if fmt == "gemini":
            return base + ("/streamGenerateContent" if stream else "/generateContent")
        return base + self.SUFFIX.get(fmt, "/chat/completions")

    # -- requests ---------------------------------------------------------
    def post(self, url: str, payload: dict, retries: int = 3, **kwargs) -> requests.Response:
        """POST JSON to a gateway URL, retrying politely on 429 and 5xx responses."""
        for attempt in range(retries + 1):
            resp = self.session.post(url, headers=self.headers(), json=payload, timeout=120, **kwargs)
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(self._retry_delay(resp, attempt))
                continue
            if resp.status_code >= 400:
                raise RuntimeError(explain_error(resp))
            return resp
        raise RuntimeError("unreachable")

    @staticmethod
    def _retry_delay(resp: requests.Response, attempt: int, cap: float = 60.0) -> float:
        """Seconds to wait before retrying: Retry-After if it's a number, else exponential backoff; never over cap."""
        try:
            delay = float(resp.headers.get("Retry-After", ""))
        except ValueError:          # missing, or the HTTP-date form
            delay = 2 ** attempt
        return max(0.0, min(delay, cap))


def explain_error(resp: requests.Response) -> str:
    hints = {
        401: "Unauthorized: check that BOTH the Bearer token and X-Api-Key header are sent, "
             "and that your token hasn't expired.",
        403: "Forbidden: your app doesn't have access to this model. Check Browse Models / "
             "Test Discovery, then ask the IT Help Desk for access.",
        404: "Not found: the URL is wrong. Build it from the model's base_url in discovery "
             "(this helper's url_for does that) or copy it from Test Config.",
        429: "Too many requests or out of quota: slow down, or check your quota balance in the portal.",
    }
    hint = hints.get(resp.status_code, "See the response body for details.")
    # The body is truncated, but it can still echo parts of your request. Don't send these messages to shared
    # logs if your prompts contain anything sensitive.
    return f"HTTP {resp.status_code}. {hint}\n{resp.text[:300]}"
