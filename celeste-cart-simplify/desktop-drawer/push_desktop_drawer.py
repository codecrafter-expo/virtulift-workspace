"""
Stage desktop-drawer/assets/hl-bag.css on an UNPUBLISHED theme for preview.

HARD GUARD: refuses any theme whose role is not 'unpublished'. Publishing is the
owner's action, in the Shopify admin, by hand.

SECOND GUARD: the target's current copy of the file has to be one of three things -
live's byte-for-byte, this build's byte-for-byte, or an earlier desktop-drawer build of
ours (it carries MARKER). Anything else is a third party's edit: the push stops rather
than burying it, and the preview would not have been "live plus this one change" anyway.

Usage:  python push_desktop_drawer.py <theme_id>
        python push_desktop_drawer.py <theme_id> --restore   # put live's copy back
"""
import io, json, os, sys, time, urllib.request, urllib.error, urllib.parse

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
# key -> the comment this build adds to it, which nothing else in the theme writes
FILES = {
    "assets/hl-bag.css":   "the bag IS the drawer",
    "assets/hl-quick.css": "the quick-add sheet opens INSIDE the drawer",
    "assets/sb-cart.css":  "the Simple BOGO bag is a DRAWER again",
    "layout/theme.liquid": "_sb_addon COUNTS TOO",
    "assets/sb-cart.js":   "BOTH FIGURES ARE LINE TOTALS",
    "assets/sb-open-on-add.js": "SB OPEN ON ADD",
    "sections/footer-group.json": "quick-view-drawer",
}
# Shopify compiles a layout after an asset, so the layout goes last - a page rendered in
# between would otherwise reference a stylesheet the CDN has not caught up with.
ORDER = ["assets/hl-bag.css", "assets/hl-quick.css", "assets/sb-cart.css", "assets/sb-cart.js",
         "assets/sb-open-on-add.js", "sections/footer-group.json", "layout/theme.liquid"]

env = {}
for line in io.open("C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env", encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
SHOP, TOKEN = env["SHOPIFY_SHOP"], env["SHOPIFY_ADMIN_TOKEN"]


def api(method, path, payload=None):
    req = urllib.request.Request(
        "https://%s/admin/api/2024-10/%s" % (SHOP, path),
        data=json.dumps(payload).encode() if payload else None,
        headers={"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"},
        method=method)
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit("HTTP %s on %s %s\n%s" % (e.code, method, path, e.read().decode()[:900]))


def read_asset_or_blank(tid, key):
    try:
        req = urllib.request.Request(
            "https://%s/admin/api/2024-10/themes/%d/assets.json?asset[key]=%s"
            % (SHOP, tid, urllib.parse.quote(key)),
            headers={"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req))["asset"]["value"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return ""
        raise


def read_asset(tid, key):
    return api("GET", "themes/%d/assets.json?asset[key]=%s" % (tid, urllib.parse.quote(key)))["asset"]["value"]


if len(sys.argv) < 2:
    sys.exit(__doc__)
target_id = int(sys.argv[1])
restore = "--restore" in sys.argv

themes = api("GET", "themes.json")["themes"]
live = [t for t in themes if t["role"] == "main"][0]
target = [t for t in themes if t["id"] == target_id]
if not target:
    sys.exit("REFUSED: theme %d not found." % target_id)
target = target[0]
print("live  : %d  %s" % (live["id"], live["name"]))
print("target: %d  role=%s  %s" % (target["id"], target["role"], target["name"]))
if target["role"] != "unpublished":
    sys.exit("REFUSED: target role is %r, not 'unpublished'. Never write the live theme." % target["role"])

plan = []
for key in ORDER:
    marker = FILES[key]
    # A file this build ADDS does not exist on live or on the target yet. read_asset would
    # 404 and take the whole push with it, so a missing file is treated as empty: it cannot
    # be a third party's edit, because there is nothing there to be edited.
    live_copy = read_asset_or_blank(live["id"], key)
    have = read_asset_or_blank(target_id, key)
    if restore:
        plan.append((key, live_copy, "restore live's copy (%d B, was %d B)" % (len(live_copy), len(have))))
        continue
    local = io.open(os.path.join(HERE, key), encoding="utf-8", newline="").read()
    if have != live_copy and have != local and marker not in have:
        sys.exit("REFUSED: the target's %s is not live's copy, not this build's, and carries no "
                 "desktop-drawer marker (target %d B, live %d B). Something else changed it; "
                 "look before pushing." % (key, len(have), len(live_copy)))
    state = ("live's copy" if have == live_copy else
             "this build" if have == local else "an earlier desktop-drawer build")
    plan.append((key, local, "%s -> this build (%d B, was %d B)" % (state, len(local), len(have))))

for key, value, note in plan:
    print("  %-20s %s" % (key, note))
    api("PUT", "themes/%d/assets.json" % target_id, {"asset": {"key": key, "value": value}})

# Asset reads are eventually consistent - an immediate one reliably hands back the OLD body,
# which looks exactly like a failed write. Poll instead of reporting the race as a mismatch.
for key, value, _ in plan:
    for attempt in range(8):
        back = read_asset(target_id, key)
        if back == value:
            break
        time.sleep(3)
    print("  read-back %-20s %s (%d B, %d attempt(s))"
          % (key, "MATCH" if back == value else "MISMATCH", len(back), attempt + 1))
print("\npreview: https://celestelamour.com/cart?view=halara&preview_theme_id=%d" % target_id)
