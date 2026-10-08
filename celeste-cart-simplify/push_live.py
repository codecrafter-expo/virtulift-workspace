"""
Write the cart build to the LIVE theme.

This is the only script here that may touch a published theme, and it is deliberately
separate from push_cart.py so that script's "unpublished only" guard is never weakened.

Authorised by the owner on 2026-10-05 ("write the 10 files straight onto live").

Three safety gates, all of which must pass before a single byte is written:

  1. The target must be the theme whose role is 'main', and its id must match LIVE below.
  2. Every file's CURRENT live content must still be byte-identical to the local live/
     baseline this build was patched against. If anything has drifted since the rebase,
     the push ABORTS and names the files - because writing would silently revert whoever
     made that change. This gate already paid for itself once: the Oct-5 baseline was
     four files stale (a mojibake repair) and an unguarded push would have undone it.
  3. Every file must exist locally and be non-empty.

Rollback, if needed:
  - file level: `python push_live.py --restore` rewrites the 10 files from live-backup/
  - theme level: publish theme 146165923891 ("ROLLBACK of LIVE before cart push - Oct 5")
"""
import io, json, os, sys, time, urllib.parse, urllib.request, urllib.error

LIVE = 146022301747
ROLLBACK_THEME = 146165923891
ROOT = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
NEW = ROOT + "/new/"
BASE = ROOT + "/live/"            # what new/ was patched against
BACKUP = ROOT + "/live-backup/"   # byte-exact copy taken by this script before writing
DEPLOYED = ROOT + "/deployed/"    # what this script last wrote to live, so a later run can
                                  # tell OUR earlier build from a third party's edit

# Sections before templates: Shopify strips any template setting its section schema
# does not yet know about, so cart.json must land after hl-bag.liquid.
FILES = [
    "sections/hl-bag.liquid",
    "sections/hl-quick-data.liquid",   # the quick-view payload
    "templates/cart.json",
    "templates/cart.halara.json",   # /cart?view=halara - the canonical cart
    "snippets/hl-header.liquid",
    "snippets/hl-bag-line.liquid",
    "snippets/hl-bag-pack.liquid",   # new file, no live counterpart
    "snippets/hl-rec-card.liquid",
    "assets/hl-bag.css",
    "assets/hl-bag.js",
    "assets/hl-quick.css",
    "assets/hl-quick.js",
]
NEW_FILES = {"snippets/hl-bag-pack.liquid"}   # expected to be absent on live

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


def fetch(theme_id, key):
    try:
        q = urllib.parse.urlencode({"asset[key]": key})
        return api("GET", "themes/%d/assets.json?%s" % (theme_id, q))["asset"]["value"]
    except SystemExit:
        return None


def local(path, root):
    return io.open(root + path, encoding="utf-8", newline="").read()


def put(theme_id, key, value):
    api("PUT", "themes/%d/assets.json" % theme_id, {"asset": {"key": key, "value": value}})


def norm_json(text):
    data = json.loads(text)
    for sec in (data.get("sections") or {}).values():
        if not sec.get("blocks"):
            sec.pop("blocks", None)
        if not sec.get("block_order"):
            sec.pop("block_order", None)
    return data


# ----------------------------------------------------------------------------- restore
if "--restore" in sys.argv:
    if not os.path.isdir(BACKUP):
        sys.exit("No live-backup/ directory - nothing to restore from.")
    print("RESTORING the live theme from live-backup/ ...")
    for f in FILES:
        p = BACKUP + f
        if not os.path.exists(p):
            print("  %-34s was ABSENT on live before the push - leaving as is" % f)
            continue
        put(LIVE, f, local(f, BACKUP))
        print("  restored %s" % f)
    print("\nDone. Verify the storefront, and remember snippets/hl-bag-pack.liquid is a NEW")
    print("file that restore does not remove; it is inert once nothing renders it.")
    raise SystemExit

# ----------------------------------------------------------------------------- gate 1
theme = api("GET", "themes/%d.json" % LIVE)["theme"]
print("target: %d  role=%s  name=%s" % (theme["id"], theme["role"], theme["name"]))
if theme["role"] != "main":
    sys.exit("REFUSED: theme %d has role %r, expected 'main'. Live theme may have changed."
             % (LIVE, theme["role"]))

# ----------------------------------------------------------------------------- gate 3
for f in FILES:
    if not os.path.exists(NEW + f) or not os.path.getsize(NEW + f):
        sys.exit("REFUSED: %s is missing or empty in new/." % f)

# ----------------------------------------------------------------------------- gate 2
print("\ndrift check - live NOW vs the baseline new/ was patched against:")
drift, backup_now = [], {}
for f in FILES:
    now = fetch(LIVE, f)
    backup_now[f] = now
    if f in NEW_FILES:
        print("  %-34s %s" % (f, "absent on live (new file)" if now is None else "ALREADY EXISTS - will overwrite"))
        continue
    # Four-way, because after the first push live legitimately holds OUR work and a plain
    # live-vs-baseline test would flag it as someone else's change:
    #   live == new/       -> already pushed, nothing to do
    #   live == live/      -> still the pre-patch content, this push updates it
    #   live == deployed/  -> an EARLIER build of ours, this push updates it
    #   none of those      -> a third party changed it; refuse, exactly as before
    base, want = local(f, BASE), local(f, NEW)
    prior = local(f, DEPLOYED) if os.path.exists(DEPLOYED + f) else None
    if now is not None and prior is not None and now == prior:
        print("  %-34s will update (live holds an earlier build of ours)" % f)
        continue
    if f.endswith(".json"):
        # Shopify reformats JSON templates on upload and drops empty blocks/block_order,
        # so a byte compare reports a change that is not one. Compare the parsed data.
        try:
            # The `now == prior` byte compare above never fires for a JSON template:
            # Shopify reformats what it stores (it re-adds empty blocks/block_order), so our
            # own last deploy reads back different byte-for-byte. Without this the gate calls
            # every second push a third-party edit. Caught 2026-10-06 on cart.json, where the
            # ONLY difference from deployed/ was Shopify's own empty blocks:{} scaffolding.
            if now is not None and prior is not None and norm_json(now) == norm_json(prior):
                print("  %-34s will update (earlier build of ours, JSON normalised)" % f)
                continue
            if now is not None and norm_json(now) == norm_json(want):
                print("  %-34s already current (JSON normalised)" % f)
                continue
            if now is not None and norm_json(now) == norm_json(base):
                print("  %-34s will update" % f)
                continue
        except ValueError:
            pass
    if now == want:
        print("  %-34s already current" % f)
    elif now == base:
        print("  %-34s will update" % f)
    else:
        drift.append(f)
        print("  %-34s DRIFTED  (live %s B; baseline %d B; build %d B)"
              % (f, len(now) if now is not None else "absent", len(base), len(want)))
if drift:
    sys.exit("\nREFUSED: %d file(s) on live match neither the baseline this build was patched\n"
             "from nor the build itself, so a third party changed them:\n  %s\n"
             "Pushing would silently revert that. Re-pull live into live/, re-run "
             "patch_cart.py, re-verify, then push again." % (len(drift), "\n  ".join(drift)))

# ------------------------------------------------------------------- backup, then write
os.makedirs(BACKUP, exist_ok=True)
for f, content in backup_now.items():
    if content is None:
        continue
    p = BACKUP + f
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="").write(content)
print("\nbacked up %d live file(s) to live-backup/" % sum(1 for v in backup_now.values() if v is not None))

print("\nwriting to LIVE:")
for f in FILES:
    value = local(f, NEW)
    put(LIVE, f, value)
    print("  pushed %-34s %7d B" % (f, len(value)))


print("\nread-back check:")
ok = True
for f in FILES:
    want = local(f, NEW)
    got = None
    for _ in range(4):               # an asset PUT settles asynchronously
        got = fetch(LIVE, f)
        if got == want:
            break
        time.sleep(1.5)
    if got == want:
        note = "identical"
    elif f.endswith(".json") and got is not None and norm_json(got) == norm_json(want):
        note = "identical (JSON normalised, %d vs %d B)" % (len(got), len(want))
    else:
        note = "MISMATCH (%s vs %d B)" % (len(got) if got is not None else "absent", len(want))
        ok = False
    print("  %-34s %s" % (f, note))

if ok:
    # Snapshot exactly what is now on live, so the next run's drift gate recognises it as
    # ours instead of refusing. Written only on a clean read-back.
    import shutil
    for f in FILES:
        out = DEPLOYED + f
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copyfile(NEW + f, out)
    print("\nrecorded %d file(s) to deployed/" % len(FILES))

print("\nALL MATCH - the cart is LIVE." if ok else "\nSOME FILES DID NOT MATCH - consider --restore")
print("Rollback: python push_live.py --restore   |   or publish theme %d" % ROLLBACK_THEME)
