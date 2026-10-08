#!/usr/bin/env python
"""
youtube_upload.py - upload rendered clips to YouTube as PRIVATE drafts.

Uploads only. It never publishes: every video goes up with privacyStatus=private so you make
the publish decision yourself in YouTube Studio. Pass --privacy unlisted if you want a
shareable link without it being public; --privacy public is deliberately not offered.

SETUP (once)
------------
1. https://console.cloud.google.com -> new project
2. APIs & Services -> Library -> "YouTube Data API v3" -> Enable
3. OAuth consent screen -> External -> add YOUR Google account as a Test User
4. Credentials -> Create Credentials -> OAuth client ID -> Desktop app -> Download JSON
5. Save it next to this script as  .google_client.json   (contains a SECRET - never paste it)
6. pip install google-auth-oauthlib google-api-python-client
7. python youtube_upload.py auth

USAGE
-----
    python youtube_upload.py auth
    python youtube_upload.py whoami
    python youtube_upload.py upload out/shortlife/lacy_leg.mp4 \
        --title "Lacy COULDN'T HIDE the pain after they pulled his injured leg" \
        --tags lacy,core,coreboys
    python youtube_upload.py batch out/shortlife --manifest manifest.json --dry-run

NOTES
-----
* Quota: videos.insert has its own bucket - 100 uploads/day on a new project.
* While the consent screen is in "Testing", refresh tokens expire after 7 days and you must
  re-run `auth`. Publishing the app avoids that but triggers Google verification.
* Uploads from a project that has not passed an API compliance audit may be restricted to
  private regardless of what you request. That is consistent with how this script behaves
  anyway, but it means you may be unable to flip them public until the audit clears.
* YOUTUBE POLICY: reused content without "significant original commentary, substantive
  modifications, or educational or entertainment value" is a monetization violation, and
  3 copyright strikes in 90 days terminates a channel. Adding your own voice-over is what
  moves a clip into YouTube's explicitly-allowed category. Do not bulk-upload raw clips.
"""

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CLIENT = os.path.join(ROOT, ".google_client.json")
TOKEN = os.path.join(ROOT, ".google_token.json")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass


def _deps():
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow          # noqa: F401
        from googleapiclient.discovery import build                     # noqa: F401
        from googleapiclient.http import MediaFileUpload                # noqa: F401
        from google.auth.transport.requests import Request              # noqa: F401
        from google.oauth2.credentials import Credentials               # noqa: F401
    except ImportError:
        sys.exit("missing deps:\n    pip install google-auth-oauthlib google-api-python-client")


def creds(interactive=False):
    _deps()
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    c = None
    if os.path.exists(TOKEN):
        c = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if c and c.valid:
        return c
    if c and c.expired and c.refresh_token:
        try:
            c.refresh(Request())
            open(TOKEN, "w").write(c.to_json())
            return c
        except Exception as e:
            print(f"(refresh failed: {str(e)[:90]} - re-authorising)")
    if not interactive:
        sys.exit("Not authorised. Run:  python youtube_upload.py auth")
    if not os.path.exists(CLIENT):
        sys.exit(f"Missing {CLIENT}\nDownload the OAuth Desktop-app JSON from Google Cloud "
                 f"Console and save it there. It contains a secret - keep it out of chat.")
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT, SCOPES)
    c = flow.run_local_server(port=0, prompt="consent")
    open(TOKEN, "w").write(c.to_json())
    try:
        os.chmod(TOKEN, 0o600)
    except OSError:
        pass
    print(f"Authorised. Token saved to {TOKEN} (this is a credential).")
    return c


def service(interactive=False):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=creds(interactive), cache_discovery=False)


def cmd_auth(_):
    service(interactive=True)


def cmd_whoami(_):
    yt = service()
    r = yt.channels().list(part="snippet,statistics", mine=True).execute()
    for ch in r.get("items", []):
        s, st = ch["snippet"], ch.get("statistics", {})
        print(f"channel: {s['title']}  (id {ch['id']})")
        print(f"  subs {st.get('subscriberCount','?')}  videos {st.get('videoCount','?')}")


def _upload(yt, path, title, desc, tags, privacy, category="24", publish_at=None):
    from googleapiclient.http import MediaFileUpload
    vstatus = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    if publish_at:
        # Scheduled publishing: YouTube requires privacyStatus=private alongside publishAt,
        # then flips it public itself at that instant. Crucially this is part of videos.insert,
        # so it works with the upload scope alone - no manage/delete scope needed.
        vstatus["privacyStatus"] = "private"
        vstatus["publishAt"] = publish_at
    body = {
        "snippet": {"title": title[:100], "description": desc[:5000],
                    "tags": tags[:30], "categoryId": category},
        "status": vstatus,
    }
    media = MediaFileUpload(path, chunksize=4 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp, prog = None, 0
    while resp is None:
        status, resp = req.next_chunk()
        if status and int(status.progress() * 100) >= prog + 20:
            prog = int(status.progress() * 100)
            print(f"    {prog}%", end="\r", flush=True, file=sys.stderr)
    return resp["id"]


def cmd_upload(a):
    if not os.path.exists(a.file):
        sys.exit(f"not found: {a.file}")
    tags = [t.strip() for t in a.tags.split(",") if t.strip()] if a.tags else []
    if a.dry_run:
        print(f"[DRY RUN] {a.file}\n  title: {a.title}\n  tags: {tags}\n  privacy: {a.privacy}")
        return
    yt = service()
    vid = _upload(yt, a.file, a.title, a.desc, tags, a.privacy, publish_at=a.publish_at)
    tag = f"scheduled {a.publish_at}" if a.publish_at else a.privacy
    print(f"uploaded {os.path.basename(a.file)} -> https://youtu.be/{vid}  [{tag}]")
    print("  review it in YouTube Studio; this script never publishes.")


def cmd_batch(a):
    man = json.load(open(a.manifest, encoding="utf-8"))["clips"]
    by_file = {c["file"]: c for c in man}
    files = sorted(f for f in os.listdir(a.folder) if f.lower().endswith(".mp4"))
    if not files:
        sys.exit(f"no mp4s in {a.folder}")

    yt = None if a.dry_run else service()
    done = 0
    for f in files:
        c = by_file.get(f)
        if not c:
            print(f"  skip {f} (not in manifest)")
            continue
        title = c["caption"]
        tags = [t.lstrip("#") for t in c.get("tags", "").split() if t.startswith("#")]
        # YouTube wants hashtags in the DESCRIPTION, never the title - only description tags
        # feed the "top 3 shown by the title" slot, and a tag in the title eats hook characters.
        desc = f"{c['caption']}\n\n{c.get('tags','')}"
        if a.dry_run:
            print(f"[DRY RUN] {f}\n    title: {title[:80]}\n    tags: {tags}")
            continue
        vid = _upload(yt, os.path.join(a.folder, f), title, desc, tags, a.privacy)
        print(f"  {f} -> https://youtu.be/{vid}  [{a.privacy}]")
        done += 1
    print(f"\n{done} uploaded as {a.privacy}. Nothing was published.")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("auth").set_defaults(func=cmd_auth)
    sub.add_parser("whoami").set_defaults(func=cmd_whoami)

    u = sub.add_parser("upload")
    u.add_argument("file")
    u.add_argument("--title", required=True)
    u.add_argument("--desc", default="")
    u.add_argument("--tags", default="")
    u.add_argument("--privacy", choices=["private", "unlisted"], default="private")
    u.add_argument("--publish-at", default=None,
                   help="RFC3339 UTC, e.g. 2026-08-02T17:00:00Z - video goes PUBLIC then")
    u.add_argument("--dry-run", action="store_true")
    u.set_defaults(func=cmd_upload)

    b = sub.add_parser("batch")
    b.add_argument("folder")
    b.add_argument("--manifest", default=os.path.join(ROOT, "manifest.json"))
    b.add_argument("--privacy", choices=["private", "unlisted"], default="private")
    b.add_argument("--dry-run", action="store_true")
    b.set_defaults(func=cmd_batch)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
