"""Pre-flight: say exactly what is wrong with the credentials, and how to fix it."""
from __future__ import annotations

import datetime as dt
import shutil

from . import config, discover
from .graph import Graph, GraphError

OK = "  ok  "
BAD = " FAIL "
WARN = " warn "


def _line(status: str, text: str) -> None:
    print(f"[{status}] {text}")


def check_token() -> tuple[bool, set[str]]:
    token = config.get("META_PUBLISH_TOKEN")
    if not token:
        _line(BAD, "META_PUBLISH_TOKEN is not set.")
        print()
        print("    The token already on this machine (META_ACCESS_TOKEN in")
        print("    BrandSearch-pipeline/.env) is the ads system-user token. It carries")
        print("    ads_management, ads_read, business_management and public_profile")
        print("    only, so it cannot post to a page or to Instagram. Scopes cannot be")
        print("    added to a token that has already been issued, so generate a new one:")
        print()
        print("    business.facebook.com -> Business settings -> Users -> System users")
        print("      1. select the system user already used for ads")
        print("      2. Add assets: the Facebook page AND the Instagram account,")
        print("         both with full control")
        print("      3. Generate new token -> pick the app -> tick:")
        for scope in config.REQUIRED_SCOPES:
            print(f"           {scope}")
        print("      4. save it in this project's .env as META_PUBLISH_TOKEN")
        return False, set()

    g = Graph(token)
    data = None
    errors = []
    # Prefer the app access token: a system user that was not given the app as
    # an asset cannot inspect its own token (error 100).
    for inspector, label in ((config.app_access_token(), "app token"), (token, "itself")):
        if not inspector:
            continue
        try:
            data = g.debug_token(inspector=inspector)
            break
        except GraphError as exc:
            errors.append(f"{label}: {exc.message}")

    if data is None:
        _line(WARN, "could not inspect the token, so scopes cannot be listed:")
        for err in errors:
            print(f"           {err}")
        print("           Checking what it can actually reach instead.")
        return True, set()

    if not data.get("is_valid"):
        _line(BAD, f"token is not valid: {data.get('error')}")
        return False, set()

    exp = data.get("expires_at") or 0
    kind = data.get("type")
    if exp == 0:
        _line(OK, f"token valid, type {kind}, does not expire")
    else:
        when = dt.datetime.fromtimestamp(exp, dt.timezone.utc)
        days = (when - dt.datetime.now(dt.timezone.utc)).days
        _line(OK if days > 14 else WARN,
              f"token valid, type {kind}, expires {when:%Y-%m-%d} ({days}d)")

    scopes = set(data.get("scopes") or [])
    missing = [s for s in config.REQUIRED_SCOPES if s not in scopes]
    if missing:
        _line(BAD, f"missing {len(missing)} publishing scope(s):")
        for s in missing:
            print(f"           {s}  -- {config.REQUIRED_SCOPES[s]}")
        print()
        print("    Regenerate the token with these ticked. If instagram_content_publish")
        print("    is refused, the app needs Advanced Access for it under")
        print("    App review -> Permissions and features.")
        return False, scopes
    _line(OK, f"all {len(config.REQUIRED_SCOPES)} publishing scopes present")
    return True, scopes


def check_accounts() -> list[dict]:
    try:
        rows = discover.run(config.get("META_PAGE_ID"))
    except GraphError as exc:
        _line(BAD, f"could not list pages: {exc}")
        return []

    if not rows:
        _line(BAD, "token reaches 0 pages.")
        print("    Assign the page to the system user (Business settings -> Users ->")
        print("    System users -> Add assets), or set META_PAGE_ID in .env.")
        return []

    _line(OK, f"token reaches {len(rows)} page(s)")
    for r in rows:
        tok = "page token" if r["has_page_token"] else "NO page token"
        ig = f"IG @{r['ig_username']} ({r['ig_id']})" if r["ig_id"] else "no IG linked"
        print(f"           {r['page_name']}  [{r['page_id']}]  {tok}  {ig}")
        if not r["has_page_token"]:
            print("             -> pages_read_engagement is required to read this")
        if not r["ig_id"]:
            print("             -> link an IG business account to post to Instagram")
    return rows


def check_ig_limits(rows: list[dict]) -> None:
    g = Graph(config.publish_token())
    for r in rows:
        if not r["ig_id"]:
            continue
        try:
            payload = g.get(
                f"{r['ig_id']}/content_publishing_limit",
                params={"fields": "config,quota_usage"},
            )
        except GraphError as exc:
            _line(WARN, f"@{r['ig_username']}: could not read quota ({exc.message})")
            continue
        data = (payload.get("data") or [{}])[0]
        used = data.get("quota_usage", 0)
        cap = (data.get("config") or {}).get("quota_total", config.IG_DAILY_LIMIT)
        _line(OK, f"@{r['ig_username']}: {used}/{cap} posts used in the last 24h")


def check_tooling() -> None:
    if shutil.which("ffprobe"):
        _line(OK, "ffprobe found (video specs validated before queueing)")
    else:
        _line(WARN, "ffprobe not found -- duration and codec checks will be skipped")
    try:
        config.tz()
        _line(OK, f"timezone {config.get('CELESTE_TZ') or config.DEFAULT_TZ} resolves")
    except SystemExit as exc:
        _line(BAD, str(exc))

    shop = config.get("SHOPIFY_SHOP")
    if config.get("SHOPIFY_ADMIN_TOKEN") and shop:
        _line(OK, f"Shopify admin token found ({shop}) -- can host videos for Instagram")
    else:
        _line(WARN,
              "no Shopify admin token -- Instagram needs public video URLs, so either "
              "add one or set public_url per video in the manifest")


def run() -> int:
    print("Celeste social scheduler -- preflight")
    print("=" * 72)
    ok, _ = check_token()
    print()
    rows = check_accounts() if ok else []
    if rows:
        print()
        check_ig_limits(rows)
    print()
    check_tooling()
    print("=" * 72)
    if not ok:
        print("Not ready: fix the FAIL lines above, then run doctor again.")
        return 1
    if not rows:
        print("Not ready: the token works but reaches no page.")
        return 1
    print("Ready. Next: 'plan' to build a schedule, then 'preview' to read it back.")
    return 0
