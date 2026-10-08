import os, re, yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
MOD = os.path.join(os.path.dirname(__file__), "..", "modules")
LINKS_PATH = os.path.join(os.path.dirname(__file__), "..", "links.yaml")
env = Environment(loader=FileSystemLoader(MOD), autoescape=False)

def _load_links():
    with open(LINKS_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)

LINKS = _load_links()

def _link_context():
    """Real-URL defaults injected into every macro. A flow's seed_copy/by_module
    can override any of these (e.g. set its own shop_url), but never to a dead link —
    qa() enforces that every surviving href is a real celestelamour.com / social URL."""
    d = LINKS.get("defaults", {})
    return {
        "links": LINKS,
        "nav": LINKS.get("nav", []),
        "social": LINKS.get("social", []),
        "img": LINKS.get("images", {}),
        "shop_url": d.get("shop_url"),
        "story_url": d.get("story_url"),
        "company_address": d.get("company_address"),
    }

def render(email, copy):
    kit = env.get_template("kit.html.j2").module
    flat = {**_link_context(), **{k: v for k, v in copy.items() if k != "by_module"}}
    by = copy.get("by_module", {}) or {}
    parts = []
    for name in email["modules"]:
        macro = getattr(kit, name, None)
        if macro is None:
            raise SystemExit(f"unknown module macro: {name}")
        ctx = {**flat, **by.get(name, {})}
        parts.append(str(macro(ctx)))
    body = "\n".join(parts)
    title = f"Celeste L'Amour — {email['id']}"
    preheader = copy.get("preview_final") or email["preview"]
    return env.get_template("_base.html.j2").render(title=title, preheader=preheader, body=body)

class QA:
    def __init__(self): self.errors = []
    @property
    def ok(self): return not self.errors

# Hosts an embedded <a href> may legitimately point to. Everything else fails the build.
ALLOWED_LINK_HOSTS = {
    "celestelamour.com", "www.celestelamour.com",
    "instagram.com", "www.instagram.com",
    "tiktok.com", "www.tiktok.com",
    "youtube.com", "www.youtube.com",
    "pinterest.com", "www.pinterest.com",
    "facebook.com", "www.facebook.com",
}

def _link_ok(href):
    h = (href or "").strip()
    if not h or h == "#":
        return False                       # dead / placeholder anchor
    if h.startswith("{%") or h.startswith("{{") or "{{ event" in h or "{%" in h:
        return True                        # Klaviyo Liquid: unsubscribe / manage_preferences / event.*
    if h.startswith("mailto:") or h.startswith("tel:"):
        return True
    m = re.match(r"https?://([^/]+)", h)
    if not m:
        return False                       # relative / malformed — require absolute real URLs
    return m.group(1).lower() in ALLOWED_LINK_HOSTS

# Hosts an <img src> may load from. Real store assets only — no placeholders.
ALLOWED_IMG_HOSTS = {"cdn.shopify.com", "celestelamour.com", "www.celestelamour.com"}

def _img_src_ok(src):
    s = (src or "").strip()
    if not s:
        return False
    if "{{" in s or "{%" in s:
        return True                        # dynamic Klaviyo image (event.*)
    m = re.match(r"https?://([^/]+)", s)
    if not m:
        return False
    return m.group(1).lower() in ALLOWED_IMG_HOSTS

def qa(html, email):
    r = QA()
    subj = email["subject_variants"][0]
    if len(subj) >= 50: r.errors.append(f"subject >=50 chars: {subj!r}")
    if email["preview"].strip() == subj.strip(): r.errors.append("preview == subject")
    if "{% unsubscribe %}" not in html: r.errors.append("missing unsubscribe tag")
    if "{% manage_preferences %}" not in html: r.errors.append("missing manage_preferences tag")
    if "@media only screen and (max-width:600px)" not in html: r.errors.append("missing mobile media query")
    if "prefers-color-scheme:dark" not in html: r.errors.append("missing dark-mode rules")
    for img in re.findall(r"<img[^>]*>", html):
        if 'alt="' not in img or 'alt=""' in img: r.errors.append("img missing alt")
        m = re.search(r'src="([^"]*)"', img)
        if not _img_src_ok(m.group(1) if m else ""):
            r.errors.append(f"placeholder/foreign image: src={(m.group(1) if m else '')!r}")
    for href in re.findall(r'href="([^"]*)"', html):
        if not _link_ok(href): r.errors.append(f"dead/foreign link: href={href!r}")
    return r
