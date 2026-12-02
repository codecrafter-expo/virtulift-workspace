"""Minimal Shopify Admin GraphQL client (stdlib only).

Handles throttling, transient errors, and the two failure modes that matter
for this project: a missing access scope and blocked protected-customer-data.
"""
import json
import time
import urllib.error
import urllib.request

from . import config

REQUIRED_SCOPES = [
    "read_shopify_payments_disputes",
    "read_shopify_payments_dispute_evidences",
    "write_shopify_payments_dispute_evidences",
    "read_orders",
    "read_fulfillments",
]


class ShopifyError(RuntimeError):
    pass


class ScopeMissing(ShopifyError):
    """The token lacks an access scope. Carries the scope Shopify named."""

    def __init__(self, message, scope=None):
        super().__init__(message)
        self.scope = scope


class ProtectedDataBlocked(ShopifyError):
    """The app is not approved for protected customer data (PII)."""


class Client(object):
    def __init__(self, cfg=None, timeout=30):
        self.cfg = cfg or config.load()
        self.timeout = timeout
        self.endpoint = "https://%s/admin/api/%s/graphql.json" % (
            self.cfg["shop"],
            self.cfg["api_version"],
        )
        self.calls = 0
        self.denied_paths = []

    # -- transport ---------------------------------------------------------
    def _post(self, payload):
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.endpoint,
            data=body,
            headers={
                "X-Shopify-Access-Token": self.cfg["token"],
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": config.USER_AGENT,
            },
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    def execute(self, query, variables=None, tolerate=()):
        """Run a query. `tolerate` lists error codes to return rather than raise.

        Returns (data, errors). Raises on anything not tolerated.
        """
        payload = {"query": query, "variables": variables or {}}
        last_error = None

        for attempt in range(5):
            try:
                self.calls += 1
                result = self._post(payload)
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 500, 502, 503, 504) and attempt < 4:
                    time.sleep(1.5 * (attempt + 1))
                    last_error = exc
                    continue
                detail = exc.read().decode("utf-8", "replace")[:400]
                raise ShopifyError("HTTP %s from Shopify: %s" % (exc.code, detail))
            except urllib.error.URLError as exc:
                if attempt < 4:
                    time.sleep(1.5 * (attempt + 1))
                    last_error = exc
                    continue
                raise ShopifyError("Network error reaching Shopify: %s" % exc)

            errors = result.get("errors") or []
            throttled = any(
                (e.get("extensions") or {}).get("code") == "THROTTLED" for e in errors
            )
            if throttled and attempt < 4:
                time.sleep(2.0 * (attempt + 1))
                continue

            data = result.get("data") or {}
            self._raise_for_errors(errors, tolerate, data)
            self.denied_paths.extend(
                ".".join(str(p) for p in (e.get("path") or []))
                for e in errors
                if e.get("path")
            )
            return data, errors

        raise ShopifyError("Gave up after retries: %s" % last_error)

    @staticmethod
    def _is_protected_data(message):
        lowered = (message or "").lower()
        return "protected" in lowered or "customer object" in lowered

    def _raise_for_errors(self, errors, tolerate, data):
        """Raise only when an error actually cost us the result.

        Shopify reports a denied field as a path-scoped error and still returns
        every other field. The store is on a plan without protected-customer-data
        API access, so those partial denials are routine: losing the whole order
        because the carrier scan carried a city name would be the real bug.
        """
        usable = any(value is not None for value in (data or {}).values())

        for error in errors:
            extensions = error.get("extensions") or {}
            code = extensions.get("code")
            message = error.get("message", "")
            if code in tolerate:
                continue
            scoped = bool(error.get("path"))

            if self._is_protected_data(message):
                if scoped and usable:
                    continue  # partial denial; the rest of the payload is good
                if "PROTECTED_DATA" in tolerate:
                    continue
                raise ProtectedDataBlocked(message)
            if code == "ACCESS_DENIED":
                if scoped and usable:
                    continue
                required = extensions.get("requiredAccess", "")
                scope = required.strip("`").split("`")[0] if required else None
                raise ScopeMissing(message, scope=scope)
            if code in ("undefinedField", "GRAPHQL_VALIDATION_FAILED"):
                raise ShopifyError("Query rejected by Shopify: %s" % message)
            if not scoped:
                raise ShopifyError(message)

    # -- helpers -----------------------------------------------------------
    def mutate(self, query, variables, result_key):
        """Run a mutation and raise on userErrors."""
        data, _ = self.execute(query, variables)
        block = (data or {}).get(result_key) or {}
        user_errors = block.get("userErrors") or []
        if user_errors:
            rendered = "; ".join(
                "%s: %s" % (".".join(e.get("field") or []) or "-", e.get("message"))
                for e in user_errors
            )
            raise ShopifyError("Shopify rejected the write: %s" % rendered)
        return block

    def granted_scopes(self):
        query = "{ currentAppInstallation { accessScopes { handle } app { title } } }"
        data, _ = self.execute(query)
        install = (data or {}).get("currentAppInstallation") or {}
        handles = {s["handle"] for s in install.get("accessScopes") or []}
        title = ((install.get("app") or {}).get("title") or "").strip()
        return handles, title

    def missing_scopes(self):
        handles, _ = self.granted_scopes()
        return [s for s in REQUIRED_SCOPES if s not in handles]
