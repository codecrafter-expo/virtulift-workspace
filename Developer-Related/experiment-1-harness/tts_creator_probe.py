#!/usr/bin/env python3
"""
TikTok Shop — Experiment 1 probe
================================

Answers the single highest-leverage question in the multi-brand plan:

    "Can a 0-follower account (bound as Official/Marketing to a shop) obtain a
     creator token (user_type=1) and POST a shoppable video via the API?"

It walks the full creator-side pipeline against a DEVELOPMENT shop:

    creator auth -> token exchange -> Get Shop Products -> Upload video file
      -> Precheck -> poll Precheck Result -> Post Shoppable Video -> poll Status

and prints a clear VERDICT plus every TikTok error code it hits, so you get an
unambiguous yes/no instead of guessing.

--------------------------------------------------------------------------------
PREREQUISITES
--------------------------------------------------------------------------------
1. A TikTok Shop app (custom app) in Partner Center with the CREATOR scope
   `creator.video.write` enabled, and a Redirect URL configured.
2. A development shop + a TikTok account bound to it as Official/Marketing.
3. app_key / app_secret from the app.
4. A test video file (MP4, <=100MB, aspect 9:16..16:9, >=~30s recommended).
5. Python 3.9+  and  `pip install -r requirements.txt`.

--------------------------------------------------------------------------------
USAGE  (PowerShell)
--------------------------------------------------------------------------------
  $env:TTS_APP_KEY   = "your_app_key"
  $env:TTS_APP_SECRET= "your_app_secret"

  # 1) Print the creator authorization link + a state to paste back:
  python tts_creator_probe.py auth-url

  #    Open the link, sign in with the 0-follower bound account, approve.
  #    Your Redirect URL receives ?code=XXXX&state=YYYY

  # 2) Exchange the code for tokens (saved to .tts_tokens.json).
  #    This step ALONE answers half the question: does it return user_type=1?
  python tts_creator_probe.py token --auth-code XXXX

  # 3) Run the full posting probe:
  python tts_creator_probe.py probe --video .\test.mp4
  #    (optionally --product-id 123 --anchor-title "Shop now" --caption "...")

--------------------------------------------------------------------------------
NOTES / THINGS TO VERIFY EMPIRICALLY
--------------------------------------------------------------------------------
* Region host: token service = https://auth.tiktok-shops.com , business API =
  https://open-api.tiktokglobalshop.com  (both global; no region host swap seen).
* Signing: HMAC-SHA256; the request BODY is included in the signed string for
  JSON requests and EXCLUDED for multipart uploads. Implemented below.
* cover_uri / music_id on Post are treated as optional here. If Post rejects
  without a cover, re-run with --cover-uri / --cover-ms.
* This is a probe, not production: single file, synchronous, tokens in plaintext
  JSON. Do not ship as-is.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import secrets
import sys
import time
from pathlib import Path
from typing import Any, Optional

import requests

# --------------------------------------------------------------------------- #
# Constants
# --------------------------------------------------------------------------- #
AUTH_HOST = "https://auth.tiktok-shops.com"          # token get/refresh
API_HOST = "https://open-api.tiktokglobalshop.com"   # signed business APIs
CREATOR_AUTH_URL = "https://shop.tiktok.com/alliance/creator/auth"

TOKENS_FILE = Path(__file__).with_name(".tts_tokens.json")

# Human-readable messages for the gate error codes that decide Experiment 1.
ERROR_HINTS = {
    "105001": "Token invalid / revoked — re-authorize.",
    "105002": "Access token expired — refresh.",
    "105005": "Missing required scope (app scope OR token granted_scopes). Enable creator.video.write.",
    "101000": "Wrong token identity — you are using a non-creator token on a creator API.",
    "170001002": "Creator TikTok Shop permission check FAILED — the account may not be eligible to post.",
    "170001003": "Creator TikTok Shop permission temporarily banned.",
    "170001004": "Creator TikTok Shop permission permanently banned.",
    "170001005": "Creator terms of service not signed.",
    "170001007": "Creator did not sign the EU data share agreement.",
    "170001008": "Creator age verification failed.",
    "170001009": "Product belongs to an unsupported category.",
    "170001010": "Commission plan failed/rejected (product not in a usable collaboration).",
    "170001011": "The product doesn't exist.",
    "170001012": "The product is not available.",
    "170001014": "Blocked by spam check.",
    "170001015": "Blocked by TikTok Shop risk control.",
    "170001018": "Creator pay account not set up.",
    "170001019": "Exceeded daily quota for precheck.",
    "170001020": "Exceeded frequency to post EC short videos (the weekly cap — note the number).",
}


class TTSError(RuntimeError):
    def __init__(self, code: Any, message: str, request_id: str = ""):
        self.code = str(code)
        self.message = message
        self.request_id = request_id
        hint = ERROR_HINTS.get(self.code, "")
        super().__init__(
            f"[code {code}] {message}"
            + (f"\n   -> {hint}" if hint else "")
            + (f"\n   request_id={request_id}" if request_id else "")
        )


# --------------------------------------------------------------------------- #
# Client
# --------------------------------------------------------------------------- #
class TTSClient:
    def __init__(self, app_key: str, app_secret: str):
        if not app_key or not app_secret:
            sys.exit("ERROR: set TTS_APP_KEY and TTS_APP_SECRET environment variables.")
        self.app_key = app_key
        self.app_secret = app_secret

    # --- signing ---------------------------------------------------------- #
    def _sign(self, path: str, query: dict, body: Optional[str]) -> str:
        """
        TikTok Shop v2 signature:
          1. drop `sign` and `access_token`
          2. sort remaining query params by key
          3. concat  key+value  (no separators)
          4. prepend the request path
          5. append the raw JSON body  (SKIP for multipart uploads)
          6. wrap the whole string with app_secret on both ends
          7. HMAC-SHA256 with app_secret as key -> lowercase hex
        """
        params = {k: v for k, v in query.items() if k not in ("sign", "access_token")}
        base = path + "".join(f"{k}{params[k]}" for k in sorted(params))
        if body is not None:
            base += body
        wrapped = f"{self.app_secret}{base}{self.app_secret}"
        return hmac.new(self.app_secret.encode(), wrapped.encode(), hashlib.sha256).hexdigest()

    # --- low-level signed call -------------------------------------------- #
    def call(
        self,
        method: str,
        path: str,
        access_token: str,
        query: Optional[dict] = None,
        body_dict: Optional[dict] = None,
        files: Optional[dict] = None,
    ) -> dict:
        query = {k: str(v) for k, v in (query or {}).items() if v is not None}
        query["app_key"] = self.app_key
        query["timestamp"] = str(int(time.time()))

        headers = {"x-tts-access-token": access_token}
        body_str: Optional[str] = None
        if files is None and body_dict is not None:
            body_str = json.dumps(body_dict)          # sign & send the SAME bytes
            headers["content-type"] = "application/json"
        # multipart: requests sets content-type w/ boundary; body excluded from sign

        query["sign"] = self._sign(path, query, body_str)

        resp = requests.request(
            method,
            API_HOST + path,
            params=query,
            data=body_str.encode() if body_str is not None else None,
            files=files,
            headers=headers,
            timeout=120,
        )
        try:
            payload = resp.json()
        except ValueError:
            raise TTSError(resp.status_code, f"non-JSON response: {resp.text[:300]}")
        if payload.get("code", -1) != 0:
            raise TTSError(payload.get("code"), payload.get("message", "?"),
                           payload.get("request_id", ""))
        return payload.get("data", {}) or {}

    # --- token endpoints (unsigned) --------------------------------------- #
    def exchange_token(self, auth_code: str) -> dict:
        r = requests.get(
            f"{AUTH_HOST}/api/v2/token/get",
            params={
                "app_key": self.app_key,
                "app_secret": self.app_secret,
                "auth_code": auth_code,
                "grant_type": "authorized_code",
            },
            timeout=60,
        ).json()
        if r.get("code", -1) != 0:
            raise TTSError(r.get("code"), r.get("message", "?"), r.get("request_id", ""))
        return r["data"]

    def refresh(self, refresh_token: str) -> dict:
        r = requests.get(
            f"{AUTH_HOST}/api/v2/token/refresh",
            params={
                "app_key": self.app_key,
                "app_secret": self.app_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
            timeout=60,
        ).json()
        if r.get("code", -1) != 0:
            raise TTSError(r.get("code"), r.get("message", "?"), r.get("request_id", ""))
        return r["data"]

    # --- affiliate creator endpoints -------------------------------------- #
    def get_shop_products(self, tok: str, keyword: Optional[str] = None, page_size: int = 20) -> list:
        data = self.call(
            "GET", "/affiliate_creator/202509/shop_products", tok,
            query={"page_size": page_size, "sort_field": "PRODUCT_ID",
                   "sort_order": "DESC", "title_keyword": keyword},
        )
        return data.get("products", [])

    def upload_video(self, tok: str, file_path: Path) -> dict:
        with open(file_path, "rb") as fh:
            files = {"data": (file_path.name, fh, "video/mp4")}
            data = self.call(
                "POST", "/affiliate_creator/202505/videos/video_files", tok, files=files
            )
        return data["video_file"]          # {id, md5}

    def precheck(self, tok: str, file_id: str, product_id: str, anchor_title: str) -> str:
        data = self.call(
            "POST", "/affiliate_creator/202511/videos/precheck_task", tok,
            body_dict={
                "video_info": {"file_id": file_id},
                "product_link_info": {"product_id": product_id, "title": anchor_title},
            },
        )
        return data["precheck"]["task_id"]

    def precheck_result(self, tok: str, task_id: str) -> dict:
        return self.call(
            "GET", f"/affiliate_creator/202601/videos/precheck_tasks/{task_id}", tok
        ).get("precheck_task", {})

    def post_video(self, tok: str, file_id: str, product_id: str, anchor_title: str,
                   caption: str = "", cover_uri: Optional[str] = None,
                   cover_ms: Optional[int] = None, music_id: Optional[str] = None) -> str:
        video_info: dict[str, Any] = {"file_id": file_id, "title": caption}
        if cover_uri:
            video_info["cover_uri"] = cover_uri
        if cover_ms is not None:
            video_info["cover_timestamp_ms"] = cover_ms
        if music_id:
            video_info["music_id"] = music_id
        data = self.call(
            "POST", "/affiliate_creator/202603/videos", tok,
            body_dict={
                "video_info": video_info,
                "product_link_info": {"product_id": product_id, "title": anchor_title},
            },
        )
        return data["video"]["id"]

    def video_status(self, tok: str, video_id: str) -> dict:
        return self.call(
            "GET", f"/affiliate_creator/202509/videos/{video_id}/status", tok
        ).get("video", {})


# --------------------------------------------------------------------------- #
# Token persistence
# --------------------------------------------------------------------------- #
def save_tokens(d: dict) -> None:
    TOKENS_FILE.write_text(json.dumps(d, indent=2))
    print(f"  tokens saved -> {TOKENS_FILE}")


def load_tokens() -> dict:
    if not TOKENS_FILE.exists():
        sys.exit("ERROR: no tokens yet. Run:  python tts_creator_probe.py token --auth-code <CODE>")
    return json.loads(TOKENS_FILE.read_text())


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
def cmd_auth_url(client: TTSClient, _args) -> None:
    state = secrets.token_urlsafe(16)
    url = f"{CREATOR_AUTH_URL}?app_key={client.app_key}&state={state}"
    print("\nOpen this link, sign in with the 0-follower BOUND account, and approve:\n")
    print("  " + url + "\n")
    print(f"Expected callback:  {{your_redirect_url}}?code=<AUTH_CODE>&state={state}")
    print("Then run:           python tts_creator_probe.py token --auth-code <AUTH_CODE>\n")


def cmd_token(client: TTSClient, args) -> None:
    print("Exchanging auth_code for tokens ...")
    data = client.exchange_token(args.auth_code)
    save_tokens(data)
    user_type = data.get("user_type")
    scopes = data.get("granted_scopes", [])
    print(f"\n  open_id       : {data.get('open_id')}")
    print(f"  user_type     : {user_type}   (1 = creator identity)")
    print(f"  granted_scopes: {scopes}")

    print("\n--- EXPERIMENT 1, GATE A (token identity) ---")
    if str(user_type) == "1":
        print("  PASS: the bound account returned a CREATOR token. API posting is on the table.")
        if "creator.video.write" not in scopes:
            print("  WARN: creator.video.write NOT in granted_scopes — posting will 105005. Re-auth with it enabled.")
    else:
        print(f"  BLOCKED: user_type={user_type}, not 1. This account cannot hold a creator token,")
        print("           so the API post path is closed for it. (Self-sell stays manual/scheduler.)")


def _poll(fn, is_done, *, tries=20, delay=6, label="task"):
    for i in range(1, tries + 1):
        result = fn()
        if is_done(result):
            return result
        print(f"    {label}: not final (attempt {i}/{tries}) -> {result}")
        time.sleep(delay)
    print(f"    {label}: gave up after {tries} attempts (still processing).")
    return result


def cmd_probe(client: TTSClient, args) -> None:
    tok = load_tokens().get("access_token")
    verdict = {"gate_a_creator_token": "see `token` step",
               "gate_b_post": "not reached", "video_id": None, "post_status": None}

    # 1. product to tag
    product_id = args.product_id
    if not product_id:
        print("Fetching shop products the creator can tag ...")
        products = client.get_shop_products(tok, keyword=args.keyword)
        if not products:
            sys.exit("  No shop products returned. Bind the account to a shop that has ACTIVE products.")
        for p in products[:10]:
            print(f"    {p['id']}  [{p.get('added_status','?').strip()}]  {p['title'][:50]}")
        pick = next((p for p in products if p.get("added_status", "").strip() == "ADDABLE"), products[0])
        product_id = pick["id"]
        if not args.anchor_title:
            args.anchor_title = pick["title"][:30]
        print(f"  -> using product_id={product_id}")

    anchor = (args.anchor_title or "Shop now")[:30]

    # 2. upload
    print(f"\nUploading {args.video} ...")
    vf = client.upload_video(tok, Path(args.video))
    file_id = vf["id"]
    print(f"  file_id={file_id}  md5={vf.get('md5')}")

    # 3. precheck + poll
    print("\nSubmitting precheck ...")
    task_id = client.precheck(tok, file_id, product_id, anchor)
    print(f"  precheck task_id={task_id}")

    def _pc_done(r):
        v = (r.get("violation_check_result") or {}).get("status", "")
        q = (r.get("good_quality_check_result") or {}).get("status", "")
        return v in ("PASS", "FAIL") and q in ("PASS", "FAIL")

    pc = _poll(lambda: client.precheck_result(tok, task_id), _pc_done, label="precheck")
    print(f"  precheck result: {json.dumps(pc, indent=2)[:800]}")

    # 4. post (attempt regardless of precheck, to learn the true gate)
    print("\nPosting shoppable video ...")
    try:
        video_id = client.post_video(
            tok, file_id, product_id, anchor,
            caption=args.caption, cover_uri=args.cover_uri, cover_ms=args.cover_ms,
        )
        verdict["gate_b_post"] = "ACCEPTED"
        verdict["video_id"] = video_id
        print(f"  POST accepted. video_id={video_id}")

        # 5. status + poll
        st = _poll(lambda: client.video_status(tok, video_id),
                   lambda r: r.get("post_status") in ("SUCCESS", "FAIL"),
                   label="post_status")
        verdict["post_status"] = st.get("post_status")
        print(f"  final post_status={st.get('post_status')}  post_time={st.get('post_time')}")
    except TTSError as e:
        verdict["gate_b_post"] = f"REJECTED [{e.code}]"
        print(f"  POST rejected: {e}")

    # 6. verdict
    print("\n" + "=" * 68)
    print("EXPERIMENT 1 VERDICT")
    print("=" * 68)
    print(json.dumps(verdict, indent=2))
    ok = verdict["gate_b_post"] == "ACCEPTED" and verdict["post_status"] == "SUCCESS"
    if ok:
        print("\n>>> API posting from this 0-follower bound account WORKS. Pipeline can be automated. <<<")
    else:
        print("\n>>> API posting did NOT fully succeed. Record the code(s) above:")
        print("    - token gate failed  -> account can't get a creator token")
        print("    - 170001002/010/etc  -> eligibility/collaboration gate; self-sell stays manual")
        print("    - 170001020          -> you hit the weekly cap (that's Experiment 2's number) <<<")


# --------------------------------------------------------------------------- #
def main() -> None:
    ap = argparse.ArgumentParser(description="TikTok Shop Experiment 1 probe")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("auth-url", help="print the creator authorization link")

    t = sub.add_parser("token", help="exchange auth_code -> tokens (answers gate A)")
    t.add_argument("--auth-code", required=True)

    p = sub.add_parser("probe", help="run the full upload->precheck->post pipeline")
    p.add_argument("--video", required=True, help="path to test .mp4")
    p.add_argument("--product-id", help="product to tag (else auto-picked from shop products)")
    p.add_argument("--anchor-title", help="product anchor text (<=30 chars)")
    p.add_argument("--caption", default="", help="video caption / title")
    p.add_argument("--keyword", help="title keyword to filter shop products")
    p.add_argument("--cover-uri", help="optional cover uri")
    p.add_argument("--cover-ms", type=int, help="optional cover timestamp (ms)")

    args = ap.parse_args()
    client = TTSClient(os.getenv("TTS_APP_KEY", ""), os.getenv("TTS_APP_SECRET", ""))

    {"auth-url": cmd_auth_url, "token": cmd_token, "probe": cmd_probe}[args.cmd](client, args)


if __name__ == "__main__":
    main()
