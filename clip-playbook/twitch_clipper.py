#!/usr/bin/env python
"""
twitch_clipper.py - create Twitch clips through Twitch's official API.

This uses POST /helix/clips (scope: clips:edit), the endpoint Twitch publishes for exactly
this purpose. It is not a downloader and not a scraper: it presses Twitch's own clip button
on your behalf, and the clip lands in your account with you as its creator.

Auth is the OAuth Device Code Grant Flow. You approve on Twitch's own consent screen and this
script only ever holds a token. It never sees, asks for, or stores your password.

SETUP (once)
------------
1. Go to https://dev.twitch.tv/console/apps  ->  Register Your Application
      Name:           anything, e.g. "clip-playbook"
      OAuth Redirect: http://localhost
      Category:       Application Integration
      Client Type:    Public          <- important, avoids needing a secret
2. Copy the Client ID (it is not a secret, but keep it out of chat logs anyway).
3. Put it in a file next to this script called `.twitch` :
      TWITCH_CLIENT_ID=your_client_id_here
4. python twitch_clipper.py auth      # opens Twitch's approval screen

USAGE
-----
    python twitch_clipper.py auth                 # one-time authorisation
    python twitch_clipper.py whoami               # confirm the token works
    python twitch_clipper.py live --channel lacy  # is the channel live?
    python twitch_clipper.py clip --channel lacy  # CLIP NOW (last ~90s)
    python twitch_clipper.py list --channel lacy --mine   # clips you created

NOTE ON RETRIEVING THE FILE
---------------------------
This creates the clip; it does not download it. Because you are the clip's creator, the
download option is available to you in Twitch's own UI at the returned edit_url. That is the
sanctioned export path. This script deliberately does not derive media URLs from thumbnails.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Stream titles carry emoji; the Windows console is cp1252 and a bare print() of one raises
# UnicodeEncodeError. Force UTF-8 with replacement before anything prints.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(ROOT, ".twitch")
TOKENS = os.path.join(ROOT, ".twitch_tokens.json")

DEVICE_URL = "https://id.twitch.tv/oauth2/device"
TOKEN_URL = "https://id.twitch.tv/oauth2/token"
API = "https://api.twitch.tv/helix"
SCOPES = "clips:edit user:read:chat"


# ---------------------------------------------------------------- http helpers
def _req(url, data=None, headers=None, method=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    r = urllib.request.Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw or "{}")
        except json.JSONDecodeError:
            return e.code, {"raw": raw[:400]}


def client_id():
    if os.path.exists(CFG):
        for line in open(CFG, encoding="utf-8"):
            if line.strip().startswith("TWITCH_CLIENT_ID="):
                return line.split("=", 1)[1].strip()
    env = os.environ.get("TWITCH_CLIENT_ID")
    if env:
        return env
    sys.exit(
        f"No client id.\nCreate {CFG} containing:\n    TWITCH_CLIENT_ID=xxxxx\n"
        "Register a PUBLIC app at https://dev.twitch.tv/console/apps"
    )


def save_tokens(d):
    d["obtained_at"] = int(time.time())
    with open(TOKENS, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    try:                                   # best-effort: keep it out of other users' reach
        os.chmod(TOKENS, 0o600)
    except OSError:
        pass


def load_tokens():
    if not os.path.exists(TOKENS):
        sys.exit("Not authorised yet - run:  python twitch_clipper.py auth")
    return json.load(open(TOKENS, encoding="utf-8"))


def auth_headers():
    t = load_tokens()
    return {"Client-Id": client_id(), "Authorization": f"Bearer {t['access_token']}"}


def refresh_if_needed():
    """Access tokens last ~4h. Refresh transparently when close to expiry."""
    t = load_tokens()
    if time.time() - t.get("obtained_at", 0) < t.get("expires_in", 14400) - 300:
        return
    if not t.get("refresh_token"):
        return
    status, out = _req(TOKEN_URL, {
        "client_id": client_id(),
        "grant_type": "refresh_token",
        "refresh_token": t["refresh_token"],
    })
    if status == 200:
        save_tokens(out)
        print("(token refreshed)")


# ---------------------------------------------------------------- commands
def cmd_auth(_):
    cid = client_id()
    status, out = _req(DEVICE_URL, {"client_id": cid, "scopes": SCOPES})
    if status != 200:
        sys.exit(f"device request failed ({status}): {out}")

    print("\n" + "=" * 58)
    print("  Open this page and approve:")
    print(f"    {out['verification_uri']}")
    if out.get("user_code"):
        print(f"  Code: {out['user_code']}")
    print("=" * 58 + "\n")
    print("Waiting for approval", end="", flush=True)

    interval = max(int(out.get("interval", 5)), 3)
    deadline = time.time() + int(out.get("expires_in", 1800))
    while time.time() < deadline:
        time.sleep(interval)
        st, tok = _req(TOKEN_URL, {
            "client_id": cid,
            "scopes": SCOPES,
            "device_code": out["device_code"],
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        })
        if st == 200 and tok.get("access_token"):
            save_tokens(tok)
            print(f"\n\nAuthorised. Token saved to {TOKENS}")
            print("That file is a credential - do not paste its contents anywhere.")
            return
        if tok.get("message", "").lower() not in ("authorization_pending", ""):
            if "pending" not in tok.get("message", "").lower():
                print(f"\n  ...{tok.get('message')}", end="", flush=True)
        print(".", end="", flush=True)
    sys.exit("\nTimed out waiting for approval.")


def _user_id(login):
    refresh_if_needed()
    st, out = _req(f"{API}/users?login={urllib.parse.quote(login)}", headers=auth_headers())
    if st != 200 or not out.get("data"):
        sys.exit(f"could not resolve channel '{login}' ({st}): {out}")
    return out["data"][0]["id"], out["data"][0]["display_name"]


def cmd_whoami(_):
    refresh_if_needed()
    st, out = _req(f"{API}/users", headers=auth_headers())
    if st != 200:
        sys.exit(f"token check failed ({st}): {out}")
    u = out["data"][0]
    print(f"authorised as: {u['display_name']}  (id {u['id']})")


def cmd_live(a):
    uid, name = _user_id(a.channel)
    st, out = _req(f"{API}/streams?user_id={uid}", headers=auth_headers())
    d = out.get("data") or []
    if not d:
        print(f"{name} is OFFLINE")
        return False
    s = d[0]
    print(f"{name} is LIVE - {s.get('game_name')} - {s.get('viewer_count'):,} viewers")
    print(f"  {s.get('title','')[:110]}")
    return True


def cmd_clip(a):
    uid, name = _user_id(a.channel)
    st, out = _req(f"{API}/clips?broadcaster_id={uid}", headers=auth_headers(), method="POST")

    if st == 202 and out.get("data"):
        c = out["data"][0]
        print(f"\nCLIPPED {name}")
        print(f"  id       : {c['id']}")
        print(f"  edit url : {c['edit_url']}")
        print(f"  watch    : https://clips.twitch.tv/{c['id']}")
        print("\nTwitch takes ~15s to process. Open the edit url to trim and download.")
        return
    if st == 401:
        sys.exit("401 - token expired or missing clips:edit scope. Re-run: auth")
    if st == 404:
        sys.exit(f"404 - {name} is not live (you can only clip a live stream).")
    sys.exit(f"clip failed ({st}): {out}")


def cmd_list(a):
    uid, name = _user_id(a.channel)
    st, out = _req(f"{API}/clips?broadcaster_id={uid}&first={a.limit}", headers=auth_headers())
    if st != 200:
        sys.exit(f"list failed ({st}): {out}")
    me = None
    if a.mine:
        s2, o2 = _req(f"{API}/users", headers=auth_headers())
        me = o2["data"][0]["id"] if s2 == 200 else None
    for c in out.get("data", []):
        if me and c.get("creator_id") != me:
            continue
        print(f"{c['view_count']:>6} views  {c['duration']:>5}s  {c['title'][:44]:<46} {c['url']}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("auth").set_defaults(func=cmd_auth)
    sub.add_parser("whoami").set_defaults(func=cmd_whoami)
    for n, f in (("live", cmd_live), ("clip", cmd_clip)):
        s = sub.add_parser(n)
        s.add_argument("--channel", required=True)
        s.set_defaults(func=f)
    s = sub.add_parser("list")
    s.add_argument("--channel", required=True)
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--mine", action="store_true")
    s.set_defaults(func=cmd_list)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
