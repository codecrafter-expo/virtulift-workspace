"""
Write the four desktop-drawer files into the LIVE theme.

This is the only script here that touches live, and it is deliberately separate from
push_desktop_drawer.py so a live write is never a flag away from a sandbox push.

It does NOT publish a theme. Nothing is ever published by this tooling: publishing is the
owner's action, by hand, in the Shopify admin. This writes four files into the theme that
is already live, which is the owner's established route for this store - see the note in
celeste-cart-simplify/README.md round 19.

Usage
  python publish_to_live.py                      # PRE-FLIGHT. Reads only. Writes nothing.
  python publish_to_live.py --write --i-have-approval
  python publish_to_live.py --restore --i-have-approval    # put live-backup/ back

What it does before writing a byte
  1. Confirms the live theme is the one this build was made from.
  2. DRIFT GATE - each live file must still be byte-identical to baseline/, the pristine
     copy this build was patched from. If anything changed on live since, it stops and
     names the file rather than burying someone else's edit.
  3. BACKUP - saves live's current copy of all four files into live-backup/ first. The shop
     is at the 20-theme cap, so a full duplicate as rollback is not available; these four
     files are the whole change, so they are the whole rollback.
  4. Writes stylesheets first, layout/theme.liquid LAST, so a page rendered mid-push cannot
     reference a stylesheet the CDN has not caught up with.
  5. Reads every file back - polling, because asset reads are eventually consistent and an
     immediate read hands back the OLD body, which looks exactly like a failed write.
"""
import io, json, os, sys, time, urllib.request, urllib.error, urllib.parse

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))

EXPECT_LIVE = 146022301747   # "Sep 29 - wallet button in place of PLACE ORDER"
BUILD = "."   # the build IS this folder: assets/ and layout/ beside this script
ORDER = ["assets/hl-bag.css", "assets/hl-quick.css", "assets/sb-cart.css", "layout/theme.liquid"]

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


def read_asset(tid, key):
    return api("GET", "themes/%d/assets.json?asset[key]=%s" % (tid, urllib.parse.quote(key)))["asset"]["value"]


def local(folder, key):
    return io.open(os.path.join(HERE, folder, key), encoding="utf-8", newline="").read()


write = "--write" in sys.argv
restore = "--restore" in sys.argv
approved = "--i-have-approval" in sys.argv
if (write or restore) and not approved:
    sys.exit("REFUSED: --write and --restore need --i-have-approval on the same command line.\n"
             "Run with no flags first; that is the pre-flight and it writes nothing.")

theme = [t for t in api("GET", "themes.json")["themes"] if t["role"] == "main"][0]
print("live theme: %d  %s" % (theme["id"], theme["name"]))
if theme["id"] != EXPECT_LIVE:
    sys.exit("REFUSED: live is %d, this build was made against %d. A different theme was published "
             "since. Re-pull the baselines and re-verify before writing anything."
             % (theme["id"], EXPECT_LIVE))

if restore:
    print("\nRESTORE from live-backup/")
    for key in ORDER:
        value = local("live-backup", key)
        print("  %-20s %d B" % (key, len(value)))
        api("PUT", "themes/%d/assets.json" % theme["id"], {"asset": {"key": key, "value": value}})
    for key in ORDER:
        value = local("live-backup", key)
        for attempt in range(8):
            back = read_asset(theme["id"], key)
            if back == value:
                break
            time.sleep(3)
        print("  read-back %-20s %s" % (key, "MATCH" if back == value else "MISMATCH"))
    sys.exit(0)

# ---------------------------------------------------------------- drift gate
print("\ndrift gate - live must still match baseline/:")
drift = []
current = {}
for key in ORDER:
    live_now = read_asset(theme["id"], key)
    current[key] = live_now
    base = local("baseline", key)
    same = live_now == base
    print("  %-20s live %7d B   baseline %7d B   %s"
          % (key, len(live_now), len(base), "same" if same else "*** DIFFERS ***"))
    if not same:
        drift.append(key)
if drift:
    sys.exit("\nREFUSED: live has changed since this build's baseline was taken: %s\n"
             "Something or someone edited live. Look at it before writing - an unguarded write "
             "would bury that change." % ", ".join(drift))

print("\nwhat would change:")
for key in ORDER:
    print("  %-20s %7d B  ->  %7d B" % (key, len(current[key]), len(local(BUILD, key))))

if not write:
    print("\nPRE-FLIGHT ONLY. Nothing was written.")
    print("To write:  python publish_to_live.py --write --i-have-approval")
    sys.exit(0)

# ---------------------------------------------------------------- backup
print("\nbackup -> live-backup/")
for key in ORDER:
    out = os.path.join(HERE, "live-backup", key)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="").write(current[key])
    print("  saved %-20s %7d B" % (key, len(current[key])))

# ---------------------------------------------------------------- write
print("\nwriting (stylesheets first, layout last):")
for key in ORDER:
    value = local(BUILD, key)
    api("PUT", "themes/%d/assets.json" % theme["id"], {"asset": {"key": key, "value": value}})
    print("  wrote %-20s %7d B" % (key, len(value)))

print("\nread-back:")
bad = []
for key in ORDER:
    value = local(BUILD, key)
    for attempt in range(10):
        back = read_asset(theme["id"], key)
        if back == value:
            break
        time.sleep(3)
    ok = back == value
    if not ok:
        bad.append(key)
    print("  %-20s %s (%d B, %d attempt(s))" % (key, "MATCH" if ok else "MISMATCH", len(back), attempt + 1))

print("\nrollback:  python publish_to_live.py --restore --i-have-approval")
if bad:
    sys.exit("MISMATCH on: %s - live may be half-written. Roll back and investigate." % ", ".join(bad))
print("done. Verify the storefront now - do not assume.")
