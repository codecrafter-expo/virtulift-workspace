"""Map inventory entries (TC or Celeste) to shared element labels, and helpers."""
import re, json, os, hashlib

D = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type"
EMOJI = re.compile(r"^[\U0001F300-\U0001FAFF\u2700-\u27BF\u2600-\u26FF\u270E]+$")


def tc_label(o):
    p, t, root = o["path"], o["text"], o["root"]
    if o.get("tag") == "select":
        return "qty select"
    if "fs-overlay" in root:
        if "js-selected-size-display" in p: return "popup size value"
        if "size-chart-button" in p: return "popup Size Guide"
        if "variant-selector-button-text" in p: return "popup size chip"
        if "color-heading" in p and p.endswith("strong"): return "popup colour value"
        if "color-heading" in p: return "popup Color:"
        if "singles-swatches__toggle" in p: return "popup swatch More"
        if "fs-confirm" in p: return "popup CTA"
        if p.endswith("p > span") and t.startswith("Size"): return "popup Size:"
        return None
    if "pack-selector-current-value" in p: return "qty value"
    if p.endswith("p > span") and t.startswith("Quantity"): return "qty label"
    if "best-deal-badge" in p: return "BEST DEAL badge"
    if "saving-amount" in p or "shop-singles-label > small" in p: return "tier sub"
    if re.search(r"label(\.best-deal)? > div$", p) or "shop-singles-label > span" in p: return "tier name"
    if "colors-heading > span" in p: return "colors label"
    if "color-display" in p: return "colors value"
    if "toggle-colors" in p: return "colors +N More"
    if "singles-swatches__toggle" in p: return "swatch More"
    if "badge-glow--top-seller" in p: return "Top Seller" if not EMOJI.match(t) else None
    if "color-button-edit > span" in p and "edit-icon" not in p: return "Customize"
    if "show-more-button--tile" in p: return "tiles +"
    if "t-custom-pack__header-divider" in p: return "bundle |"
    if "header-cta-text" in p: return "bundle cta"
    if "t-custom-pack__count" in p: return "bundle count"
    if p.endswith("t-custom-pack__header > span"): return "Your Bundle"
    if "slot-plus" in p: return "slot +"
    if "slot-color" in p or "slot-size" in p: return "slot label"
    if "per-item-label" in p: return "per-unit /noun"
    if "per-item-price" in p: return "per-unit price"
    if re.search(r"price-inner > s( |$)", p): return "compare-at"
    if "price-inner > span" in p: return "price"
    if "discount-code__price" in p: return "code price"
    if "discount-code__offer" in p: return "offer text"
    if "discount-code__button-text" in p: return "Apply Code"
    if "delivery-text" in p: return "Arrives"
    if "expected-shipping__date" in p: return "ship date"
    if "ships-free" in p: return "Ships Free"
    if "js-button-text" in p: return "main button"
    return None


def cl_label(o):
    p, t = o["path"], o["text"]
    if o.get("tag") == "select":
        return "qty select"
    if "clx-pk-sheet" in o["root"]:
        if "opt-label > strong" in p: return "popup size value" if "Length" not in (o.get("prev") or "") else "popup length value"
        if "opt-label > pk-t" in p: return "popup Size:" if t.startswith("Size") else "popup Length:"
        if "clx-pk-sheet__guide" in p: return "popup Size Guide"
        if "clx-pk-sheet__chip" in p: return "popup size chip"
        if "colorhead > strong" in p: return "popup colour value"
        if "colorhead > pk-t" in p: return "popup Color:"
        if "clx-pk__more" in p: return "popup swatch More"
        if "confirm" in p: return "popup CTA"
        return None
    if "clx-pk__qty" in p and p.endswith("clx-pk__label > strong"): return "qty value"
    if "clx-pk__qty" in p and p.endswith("clx-pk__label > pk-t"): return "qty label"
    if "tierbadge" in p: return "BEST DEAL badge"
    if "clx-pk__tier" in p and p.endswith("small"): return "tier sub"
    if "tier-name" in p: return "tier name"
    if "clx-pk__colors" in p and p.endswith("clx-pk__label > pk-t"): return "colors label"
    if "clx-pk__colors" in p and p.endswith("clx-pk__label > strong"): return "colors value"
    if "clx-pk__toggle" in p: return "colors +N More"
    if "clx-pk__more" in p: return "swatch More"
    if "clx-pk__badge" in p: return "Top Seller" if not EMOJI.match(t) else None
    if "tile-edit" in p: return "Customize"
    if "custom-label" in p: return "custom tile label"
    if "custom-brand" in p: return "custom tile brand"
    if "clx-pk__plus" in p: return "tiles +"
    if "bundle-div" in p: return "bundle |"
    if "cta-m" in p or "cta-d" in p: return "bundle cta"
    if "bundle-count" in p: return "bundle count"
    if p.endswith("bundle-head > pk-t"): return "Your Bundle"
    if "slot-plus" in p: return "slot +"
    if "slot-text" in p: return "slot label"
    if "per-label" in p: return "per-unit /noun"
    if "clx-pk__per" in p: return "per-unit price"
    if "clx-pk__pi > s" in p: return "compare-at"
    if "clx-pk__pi > pk-t" in p: return "price"
    if "dc-btn-text" in p: return "Apply Code"
    if "dc-offer" in p: return "offer text"
    if "dc-price" in p: return "code price"
    if "ship-date" in p: return "ship date"
    if "ship-free" in p: return "Ships Free"
    if "clx-pk__ship" in p: return "Arrives"
    if "clx-pk__atc" in p: return "main button"
    return None


def face(o):
    pf = o.get("platformFonts") or []
    names = " ".join((f.get("familyName") or "") + " " + (f.get("postScriptName") or "") for f in pf if f.get("isCustomFont"))
    if names:
        return 700 if "Bold" in names else 400
    return 700 if int(re.sub(r"\D", "", str(o["fontWeight"])) or 400) >= 600 else 400


def rendered(text, tt):
    if tt == "uppercase":
        return text.upper()
    if tt == "lowercase":
        return text.lower()
    if tt == "capitalize":
        return re.sub(r"(^|\s)(\w)", lambda m: m.group(1) + m.group(2).upper(), text)
    return text


def load(kind, site, vp):
    return json.load(open(os.path.join(D, "%s_inv_%s_%s.json" % (kind, site, vp)), encoding="utf-8"))


def visible(o):
    return not o.get("vh") and not o.get("pseudo") and (o.get("effOpacity") is None or o.get("effOpacity", 1) > 0)


def sid(*parts):
    return hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:10]
