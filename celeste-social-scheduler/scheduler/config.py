"""Configuration and credential loading.

Credentials are read from this project's .env first, then from the known
workspace .env files, so an existing token does not have to be copied around.
Nothing here ever prints a secret.
"""
from __future__ import annotations

import os
import socket
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT_DIR = Path(__file__).resolve().parent.parent
STATE_DIR = PROJECT_DIR / "state"
VIDEO_DIR = PROJECT_DIR / "videos"

QUEUE_PATH = STATE_DIR / "queue.json"
ACCOUNTS_PATH = STATE_DIR / "accounts.json"
HOSTED_PATH = STATE_DIR / "hosted.json"
LOG_PATH = STATE_DIR / "runner.log"
LOCK_PATH = STATE_DIR / "runner.lock"

DESKTOP = Path(os.path.expanduser("~")) / "OneDrive" / "Desktop"

# Fallback .env locations already present in the workspace.
FALLBACK_ENVS = [
    PROJECT_DIR / ".env",
    DESKTOP / "BrandSearch-pipeline" / ".env",
    DESKTOP / "Claude Code" / "halara-pipeline" / ".env",
]

DEFAULT_GRAPH_VERSION = "v23.0"
DEFAULT_TZ = "America/New_York"

# The product every post in this project points at.
#
# PRODUCT_URL goes into the caption as text. It is NOT a clickable link and
# cannot be made one from here: the reel container has no link parameter, so
# Meta One's "links in organic posts and reels" is unreachable from an API
# publisher and has to be added in the Instagram app. See scheduler/shop.py.
#
# PRODUCT_QUERY is what catalog_product_search is asked for when attaching a
# product tag, which IS tappable -- once the account has an approved
# Instagram Shop.
DEFAULT_PRODUCT_URL = (
    "https://celestelamour.com/products/"
    "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
)
DEFAULT_PRODUCT_QUERY = "UltraSculpt High-Waisted Tummy Control Leggings V10.0"

# The exact catalog id to tag: "Black, 7/8 Length, XS" (Shopify variant
# 45292178112563). Searching by name instead would resolve to the catalog's
# PARENT item, 27666062959758159, whose retailer_id is 45292181028915 --
# "Evening Red / 7/8 Length / 4XL". A name search therefore puts a RED
# legging on the tag. The colourway only exists at variant level: all 96
# variants are colour x length x size, so naming black means naming a size
# too, and XS is the product's own first variant, which is where the PDP
# opens anyway.
DEFAULT_PRODUCT_TAG_ID = "29931114303152894"

# The offer named in the caption and in the comment under each post.
#
# It is "Buy 1, Get 1 Free", and that is checked against what Shopify actually
# CHARGES, not against what the product's own data claims. On 2026-12-12 a real
# cart on the myshopify origin (CelesteQAbot UA), two pairs added the way the
# PDP adds them -- two lines of quantity 1 carrying _clx_v10_slot 0 and 1 --
# came back:
#
#   slot 0   original 64.95   final 64.95   --
#   slot 1   original 64.95   final  0.00   "Buy 1, Get 1 Free"
#   cart total_price $64.95 for two pairs.
#
# An earlier pass here concluded the opposite and was wrong. It scanned all 837
# discount nodes for a BXGY that LISTS this product and found none, so it
# recorded the offer as b2g1f. The real discount is a Shopify FUNCTION
# (DiscountAutomaticApp), which has no buys/gets product list to find -- it
# prices lines at runtime. Lesson that belongs next to the number: a discount
# that is not in the listing is not absent, and the product's own fields are
# not the offer. The product still carries stale values that say otherwise:
#   tag                            "promo: Buy 2 Get 1 Free"
#   custom.offer_family            b2g1f
#   custom.offer_primary_label     ["Buy 2 Get 1 free"]
# Those are the ones that are wrong, and the live PDP ignores them: its tier
# strip reads Buy 1 Get 1 Free / Buy 2 Get 2 Free / Buy 3 Get 3 Free, priced
# [6495, 9995, 12995] against a struck 6495*n*2.
#
# Re-check with a cart before changing this string, never from a metafield.
DEFAULT_OFFER_LABEL = "Buy 1, Get 1 Free"

# Appended as the last line of every caption, because that is where the eye
# lands after the text. Plain ASCII on purpose: this string is printed by the
# unattended runner, and a Windows console defaulting to cp1252 raises
# UnicodeEncodeError on an emoji and would take the whole run down with it.
DEFAULT_BIO_CTA = "Link in bio."

# The comment posted under each reel once it is live. {url} and {offer} are
# filled in; nothing else is substituted.
#
# The two platforms get different words because they are not the same post.
# A product tag is an Instagram-only feature -- a Facebook page reel has no
# product_tags field and no product_items edge, verified 2026-12-12 -- so the
# Facebook comment must not tell anyone to tap a tag that is not there. The
# upside on Facebook is that a URL in a comment is a live link, which on
# Instagram it is not.
# The caption carries no link. The owner had the product URL taken out of
# every caption on 2026-12-12 -- an Instagram caption is not clickable, so a
# URL there is text the shopper has to retype. That makes the COMMENT the only
# tappable link on Instagram, and these templates say so. They used to open
# with "Link's in the caption", which now points at nothing: if a caption ever
# carries a URL again, change these two strings back in the same commit.
DEFAULT_COMMENT_TEMPLATE_IG = (
    "The leggings are tagged on this reel -- tap the tag to shop them.\n"
    "Here is the direct link too:\n"
    "{url}\n"
    "{offer} on UltraSculpt."
)
DEFAULT_COMMENT_TEMPLATE_FB = (
    "Here is the direct link:\n"
    "{url}\n"
    "{offer} on UltraSculpt."
)

# Scopes a token must carry to publish organically.
REQUIRED_SCOPES = {
    "pages_show_list": "list the pages the token can reach",
    "pages_read_engagement": "read page metadata and the page access token",
    "pages_manage_posts": "create and schedule posts on a page",
    "instagram_basic": "read the linked Instagram business account",
    "instagram_content_publish": "publish media to Instagram",
}

# Facebook rejects a scheduled time outside this window.
FB_MIN_LEAD_SECONDS = 10 * 60
FB_MAX_LEAD_SECONDS = 180 * 24 * 60 * 60

# Instagram publishes at most this many posts per rolling 24h per account.
# 100, not the 50 that GET /{ig-user-id}/content_publishing_limit reports for
# this account. That figure is a floor, not the truth: 58 reels published on
# 2026-12-13 without a single quota refusal, and the owner confirms the real
# allowance is 100 per rolling 24 hours. This value is only a fallback anyway
# -- instagram.quota() prefers whatever Meta returns live, so raising it
# widens planning headroom rather than overriding the API.
IG_DAILY_LIMIT = 100

# What counts as a publishable source, and why both halves are needed.
#
# Every ad-library video is fetched with GET /{video_id}?fields=source, and
# that field does not hand back the upload -- it hands back whatever rendition
# Meta chose to keep. For 134 of the 191 videos in the December batch that was
# 360x640 at a median 392 kbps, which on a phone looks like a thumbnail
# stretched to fill the frame. Twenty-five reels went out that way before
# anyone noticed, because nothing in the pipeline ever looked at what it was
# about to publish.
#
# SHORT SIDE, not height. These are portrait videos, so the short side is the
# width, and that is the number that reads as 360p / 576p / 720p. Gating on
# height would call a 540x960 rendition "960p" and wave it through -- which it
# did: six slots sat armed at a 540 or 576 short side until this was fixed.
#
# BITRATE as well, because resolution alone never was the signal. The grain
# that prompted this was 390 kbps. A 540x960 file at 368 kbps is just as bad
# as a 360x640 one, and re-encoding it larger would not add back detail that
# was never stored. Every master recovered from disk clears 788 kbps.
#
# 600 rather than 800 because the floor has to sit below the worst master
# that is genuinely the best copy in existence. 705-ig's only source is a
# logo-removal render at 720x1280 and 788 kbps -- four times the pixels and
# twice the bitrate of the rendition it replaced. An 800 floor held the very
# slot the re-source had just fixed, which is the one thing a hold must
# never do: a slot that flaps between armed and held is worse than either.
#
# A slot has to fail only one of the two to be held. Set
# CELESTE_MIN_SOURCE_SHORT_SIDE=0 and CELESTE_MIN_SOURCE_BITRATE=0 to disable.
MIN_SOURCE_SHORT_SIDE = 540
MIN_SOURCE_BITRATE_KBPS = 600

# Instagram Reels constraints worth checking before a slot is queued.
IG_REEL_MIN_SECONDS = 3
IG_REEL_MAX_SECONDS = 15 * 60
IG_MAX_BYTES = 1_000_000_000


def _parse_env_file(path: Path) -> dict:
    out = {}
    if not path.is_file():
        return out
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        # An empty value is "not set", not "set to blank". Skipping it lets a
        # commented-out placeholder in this project's .env fall through to the
        # workspace .env files instead of masking a real value there.
        if key and val and key not in out:
            out[key] = val
    return out


_cache: dict | None = None


def env() -> dict:
    """Merged environment: real environment variables win, then each .env in order."""
    global _cache
    if _cache is None:
        merged = {}
        for path in FALLBACK_ENVS:
            for k, v in _parse_env_file(path).items():
                merged.setdefault(k, v)
        for k, v in os.environ.items():
            if k.startswith(("META_", "SHOPIFY_", "GRAPH_", "CELESTE_")):
                merged[k] = v
        _cache = merged
    return _cache


def get(key: str, default: str | None = None) -> str | None:
    val = env().get(key, default)
    return val if val not in ("", None) else default


def require(key: str) -> str:
    val = get(key)
    if not val:
        raise SystemExit(
            f"Missing {key}. Add it to {PROJECT_DIR / '.env'} "
            f"(see .env.example) and run 'python -m scheduler.cli doctor' again."
        )
    return val


def graph_version() -> str:
    # The workspace .env pins v21.0 for the ads scripts; publishing uses a current
    # version unless one is pinned for this project specifically.
    return get("CELESTE_GRAPH_VERSION") or DEFAULT_GRAPH_VERSION


def product_url() -> str:
    return get("CELESTE_PRODUCT_URL") or DEFAULT_PRODUCT_URL


def product_query() -> str:
    return get("CELESTE_PRODUCT_QUERY") or DEFAULT_PRODUCT_QUERY


def product_tag_id() -> str:
    """The catalog id new reels should be tagged with.

    Set CELESTE_PRODUCT_TAG_ID to "" to fall back to searching by name --
    but see DEFAULT_PRODUCT_TAG_ID above: the search resolves to the parent
    item, which images Evening Red, not Black.
    """
    val = get("CELESTE_PRODUCT_TAG_ID")
    return DEFAULT_PRODUCT_TAG_ID if val is None else val


def offer_label() -> str:
    """The offer wording. See DEFAULT_OFFER_LABEL for why it is not B1G1F."""
    return get("CELESTE_OFFER_LABEL") or DEFAULT_OFFER_LABEL


def bio_cta() -> str:
    return get("CELESTE_BIO_CTA") or DEFAULT_BIO_CTA


def comment_template(platform: str) -> str:
    """The raw template for one platform, before substitution."""
    if platform == "facebook":
        return get("CELESTE_COMMENT_TEMPLATE_FB") or DEFAULT_COMMENT_TEMPLATE_FB
    return get("CELESTE_COMMENT_TEMPLATE_IG") or DEFAULT_COMMENT_TEMPLATE_IG


def comment_text(platform: str) -> str:
    """The comment to post under a reel on this platform, fully rendered."""
    return comment_template(platform).format(
        url=product_url(), offer=offer_label()
    )


def tz() -> ZoneInfo:
    name = get("CELESTE_TZ") or DEFAULT_TZ
    try:
        return ZoneInfo(name)
    except Exception as exc:
        raise SystemExit(
            f"Timezone {name!r} could not be loaded ({exc}). "
            "Run: python -m pip install tzdata"
        ) from exc


def app_access_token() -> str | None:
    """The app access token, '{app-id}|{app-secret}'.

    debug_token refuses to inspect a token unless the *inspecting* token is an
    app token or belongs to an owner/developer of the app. A system user that
    has not been given the app as an asset cannot inspect its own token, so
    prefer this when the app credentials are on hand.
    """
    app_id = get("META_APP_ID")
    secret = get("META_APP_SECRET")
    if app_id and secret:
        return f"{app_id}|{secret}"
    return None


def _int_env(key: str, fallback: int) -> int:
    raw = get(key)
    if raw is None or str(raw).strip() == "":
        return fallback
    try:
        return max(0, int(str(raw).strip()))
    except ValueError:
        return fallback


def min_source_short_side() -> int:
    """Short side below which a video is a rendition rather than a master.

    0 disables the check -- the escape hatch for a batch where a low source
    really is the best that exists and posting it is the decision.
    """
    return _int_env("CELESTE_MIN_SOURCE_SHORT_SIDE", MIN_SOURCE_SHORT_SIDE)


def min_source_bitrate_kbps() -> int:
    """Bitrate below which a video looks like a rendition however big it is."""
    return _int_env("CELESTE_MIN_SOURCE_BITRATE", MIN_SOURCE_BITRATE_KBPS)


def runner_id() -> str:
    """Which machine this process claims to be, for the publisher check.

    A queue names the publisher allowed to post it, and a runner whose id does
    not match stands down. That check exists because state/runner.lock is a
    file on one disk: it serialises two runs on the same machine and says
    nothing whatsoever about a second machine on the other side of the
    internet. Instagram cannot be scheduled -- a reel is published by whatever
    process happens to be awake when it comes due -- so if the laptop task and
    a hosted runner ever point at the same queue, every reel goes out twice,
    publicly, with no way to tell which copy to delete.

    The default is the hostname, so an existing checkout keeps working without
    configuration. A hosted runner sets CELESTE_RUNNER_ID to the name stamped
    into the queue.
    """
    return get("CELESTE_RUNNER_ID") or socket.gethostname()


def publish_token() -> str:
    """The token used for organic publishing.

    Deliberately a different variable from META_ACCESS_TOKEN: that one is the
    ads system-user token and carries no publishing scopes.
    """
    return require("META_PUBLISH_TOKEN")


def ensure_state() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
