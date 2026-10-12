"""Minimal Keepa API client: token-aware, stdlib only, dry-run by default.

Token costs, from keepa.com/api-docs (verified 2026-10-12):
  /product        1 token per ASIN, plus 6 per offer page when `offers` is set
  /query          10 tokens, plus 1 per 100 ASINs returned
                  (+30 and 1 per 1,000,000 matched when stats=1)
Unused tokens expire after 60 minutes and exhaustion returns HTTP 429, so every
call here reports tokensLeft and waits on refillIn rather than hammering.
"""
import gzip
import io
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib

BASE_URL = "https://api.keepa.com"
DOMAIN_US = 1
MAX_ASINS_PER_PRODUCT_CALL = 100  # Keepa states no hard cap; 100 keeps URLs sane.
USER_AGENT = "celeste-sourcing/1.0 (+Amazon sourcing qualification)"


def _decode_body(response_or_bytes):
    """Decode a Keepa body, which arrives gzipped.

    Keepa compresses responses, and urllib does not decompress for us: the raw
    bytes start with the gzip magic 0x1f 0x8b and json.loads sees a decode
    error. Sniff the magic rather than trusting Content-Encoding, since the
    header is absent on some error responses.
    """
    if hasattr(response_or_bytes, "read"):
        encoding = (response_or_bytes.headers.get("Content-Encoding") or "").lower()
        raw = response_or_bytes.read()
    else:
        encoding, raw = "", response_or_bytes

    if raw[:2] == b"\x1f\x8b" or "gzip" in encoding:
        raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
    elif "deflate" in encoding:
        raw = zlib.decompress(raw, -zlib.MAX_WBITS)
    return raw.decode("utf-8")


class KeepaError(RuntimeError):
    pass


class TokensExhausted(KeepaError):
    def __init__(self, wait_seconds):
        super().__init__("Keepa token bucket empty; wait %.0fs" % wait_seconds)
        self.wait_seconds = wait_seconds


class KeepaClient:
    def __init__(self, key=None, domain=DOMAIN_US, dry_run=False, timeout=60,
                 max_wait_seconds=300, log=print):
        self.key = key or os.environ.get("KEEPA_API_KEY")
        self.domain = domain
        self.dry_run = dry_run
        self.timeout = timeout
        self.max_wait_seconds = max_wait_seconds
        self.log = log
        self.tokens_left = None
        self.tokens_consumed_total = 0
        if not self.dry_run and not self.key:
            raise KeepaError(
                "No API key. Set KEEPA_API_KEY or pass --key, or use --dry-run.")

    # -- transport ---------------------------------------------------------
    def _request(self, path, params, body=None):
        query = dict(params)
        query["key"] = self.key or "DRY-RUN-NO-KEY"
        query["domain"] = self.domain
        url = "%s%s?%s" % (BASE_URL, path, urllib.parse.urlencode(query))

        if self.dry_run:
            shown = url.replace(query["key"], "***")
            self.log("DRY RUN %s %s" % ("POST" if body else "GET", shown))
            if body:
                self.log("DRY RUN body: %s" % json.dumps(body, sort_keys=True))
            return None

        data = None
        headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"}
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(_decode_body(response))
        except urllib.error.HTTPError as error:
            if error.code == 429:
                raise TokensExhausted(self._retry_delay(error)) from error
            raise KeepaError("Keepa HTTP %s: %s" % (error.code, error.reason)) from error

        self._record_tokens(payload)
        return payload

    def _retry_delay(self, error):
        """Seconds to wait after a 429, from the response body or a safe default."""
        try:
            body = json.loads(_decode_body(error))
            refill_ms = body.get("refillIn")
            if refill_ms:
                return min(refill_ms / 1000.0 + 1, self.max_wait_seconds)
        except Exception:
            pass
        return 60.0

    def _record_tokens(self, payload):
        if not isinstance(payload, dict):
            return
        if payload.get("tokensLeft") is not None:
            self.tokens_left = payload["tokensLeft"]
        self.tokens_consumed_total += payload.get("tokensConsumed") or 0

    def _request_with_retry(self, path, params, body=None, attempts=4):
        for attempt in range(attempts):
            try:
                return self._request(path, params, body)
            except TokensExhausted as exhausted:
                if attempt == attempts - 1:
                    raise
                wait = min(exhausted.wait_seconds, self.max_wait_seconds)
                self.log("Out of tokens; waiting %.0fs (attempt %d/%d)"
                         % (wait, attempt + 1, attempts))
                time.sleep(wait)
        raise KeepaError("unreachable")

    # -- endpoints ---------------------------------------------------------
    def products(self, asins, stats_days=90, history=True, with_variations=False):
        """Yield product objects for the ASINs, batching to stay within limits.

        with_variations sets `offers`, which Keepa requires to populate the
        `variations` list -- and which costs 6 tokens per offer page on top of
        the 1 token per ASIN. Leave it off unless child ASINs are actually needed.
        """
        asins = [a.strip().upper() for a in asins if a and a.strip()]
        for start in range(0, len(asins), MAX_ASINS_PER_PRODUCT_CALL):
            batch = asins[start:start + MAX_ASINS_PER_PRODUCT_CALL]
            params = {"asin": ",".join(batch)}
            if stats_days:
                params["stats"] = stats_days
            if history:
                params["history"] = 1
            if with_variations:
                params["offers"] = 20
            payload = self._request_with_retry("/product", params)
            if payload is None:          # dry run
                continue
            for product in payload.get("products") or []:
                yield product

    def find(self, selection, stats=False):
        """Product Finder. Returns (asin_list, total_results)."""
        params = {}
        if stats:
            params["stats"] = 1
        payload = self._request_with_retry("/query", params, body=selection)
        if payload is None:              # dry run
            return [], 0
        return payload.get("asinList") or [], payload.get("totalResults") or 0

    def find_all(self, selection, limit=2000, per_page=100):
        """Page the Product Finder up to `limit` ASINs.

        Keepa does not cache initial results, so ordering can shift between
        pages and duplicates are possible; they are de-duplicated here.
        """
        seen, ordered = set(), []
        page = 0
        while len(ordered) < limit:
            request = dict(selection)
            request["page"] = page
            request["perPage"] = min(per_page, limit - len(ordered))
            if request["perPage"] < 50 and page > 0:
                request["perPage"] = 50   # Keepa's minimum page size past page 0
            asins, total = self.find(request)
            if not asins:
                break
            for asin in asins:
                if asin not in seen:
                    seen.add(asin)
                    ordered.append(asin)
            self.log("  page %d: +%d ASINs (%d total matched, %d collected)"
                     % (page, len(asins), total, len(ordered)))
            if len(asins) < 50:
                break
            page += 1
            if page * per_page >= 10000:  # Keepa's documented paging ceiling
                self.log("  reached Keepa's 10,000-result paging ceiling")
                break
        return ordered[:limit]
