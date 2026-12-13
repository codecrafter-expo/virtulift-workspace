"""A thin Meta Graph API client.

Surfaces Meta's error payload verbatim instead of a generic HTTP error, because
the subcode is usually the only thing that says what is actually wrong.
"""
from __future__ import annotations

import sys
import time
from typing import Any

import requests

from . import config

BASE = "https://graph.facebook.com"
TIMEOUT = 120

# Transient Meta error codes worth retrying.
RETRY_CODES = {1, 2, 4, 17, 32, 341, 368, 613}


class GraphError(RuntimeError):
    def __init__(self, payload: dict, status: int, endpoint: str):
        err = (payload or {}).get("error", {}) or {}
        self.code = err.get("code")
        self.subcode = err.get("error_subcode")
        self.type = err.get("type")
        self.message = err.get("message") or f"HTTP {status}"
        self.user_title = err.get("error_user_title")
        self.user_msg = err.get("error_user_msg")
        self.trace = err.get("fbtrace_id")
        # Meta's own word for "this will work again shortly". Worth keeping,
        # because a caller that counts a throttle as a failure throws away a
        # slot that nothing was wrong with.
        self.is_transient = bool(err.get("is_transient"))
        self.status = status
        self.endpoint = endpoint
        parts = [f"{self.message} (code {self.code}"]
        if self.subcode:
            parts.append(f", subcode {self.subcode}")
        parts.append(f") on {endpoint}")
        if self.user_msg:
            parts.append(f" -- {self.user_title}: {self.user_msg}")
        super().__init__("".join(parts))

    @property
    def retryable(self) -> bool:
        return self.status >= 500 or self.code in RETRY_CODES


class Graph:
    def __init__(self, token: str, version: str | None = None):
        self.token = token
        self.version = version or config.graph_version()
        self.session = requests.Session()

    def _url(self, path: str) -> str:
        path = path.lstrip("/")
        if path.startswith("v"):
            return f"{BASE}/{path}"
        return f"{BASE}/{self.version}/{path}"

    def _call(
        self,
        method: str,
        path: str,
        params: dict | None = None,
        data: dict | None = None,
        files: dict | None = None,
        token: str | None = None,
        retries: int = 3,
    ) -> Any:
        params = dict(params or {})
        params.setdefault("access_token", token or self.token)
        url = self._url(path)
        last: GraphError | None = None
        for attempt in range(retries):
            try:
                resp = self.session.request(
                    method, url, params=params, data=data, files=files, timeout=TIMEOUT
                )
            except requests.RequestException as exc:
                if attempt == retries - 1:
                    raise RuntimeError(f"network failure on {path}: {exc}") from exc
                time.sleep(2 ** attempt * 2)
                continue
            try:
                payload = resp.json()
            except ValueError:
                payload = {}
            if resp.ok and "error" not in payload:
                return payload
            err = GraphError(payload, resp.status_code, path)
            last = err
            if err.retryable and attempt < retries - 1:
                time.sleep(2 ** attempt * 5)
                continue
            raise err
        if last:
            raise last
        raise RuntimeError(f"unreachable: {path}")

    def get(self, path: str, params: dict | None = None, token: str | None = None) -> Any:
        return self._call("GET", path, params=params, token=token)

    def post(
        self,
        path: str,
        data: dict | None = None,
        params: dict | None = None,
        files: dict | None = None,
        token: str | None = None,
    ) -> Any:
        return self._call("POST", path, params=params, data=data, files=files, token=token)

    def delete(self, path: str, token: str | None = None) -> Any:
        return self._call("DELETE", path, token=token)

    # ---- token inspection -------------------------------------------------

    def debug_token(self, token: str | None = None, inspector: str | None = None) -> dict:
        """Inspect a token. `inspector` is the token doing the inspecting --
        an app access token works even when the subject cannot inspect itself.
        """
        target = token or self.token
        payload = self.get(
            "debug_token",
            params={"input_token": target, "access_token": inspector or self.token},
        )
        return payload.get("data", {})

    def paged(self, path: str, params: dict | None = None, token: str | None = None,
              cap: int = 400):
        """Yield every item across paged edges, bounded by `cap` pages.

        The cap used to be 20. Meta's default page is 25 items, so any edge
        with more than 500 rows was silently cut off at exactly 500 -- and a
        round number like that reads as a limit at Meta's end rather than
        ours. On 2026-12-12 that made `{page}/scheduled_posts` report 500 held
        posts out of 574, which looked exactly like 74 scheduled posts having
        been lost. Nothing was lost; the listing was truncated here.

        So the cap is high enough not to bite in practice, and hitting it is
        no longer silent -- truncation is the one outcome a caller must never
        mistake for "that is all of them". Pass a small cap deliberately if
        you only want the first few pages.
        """
        payload = self.get(path, params=params, token=token)
        pages = 0
        while True:
            for item in payload.get("data", []):
                yield item
            nxt = (payload.get("paging") or {}).get("next")
            pages += 1
            if not nxt:
                return
            if pages >= cap:
                sys.stderr.write(
                    f"graph.paged: TRUNCATED {path} after {cap} pages -- there is "
                    f"another page. The result is incomplete; raise cap.\n"
                )
                return
            resp = self.session.get(nxt, timeout=TIMEOUT)
            try:
                payload = resp.json()
            except ValueError:
                return
            if "error" in payload:
                raise GraphError(payload, resp.status_code, path)
