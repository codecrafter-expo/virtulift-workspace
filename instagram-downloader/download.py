# /// script
# requires-python = ">=3.10"
# dependencies = ["instaloader", "yt-dlp"]
# ///
"""Download every video, with its caption, from public Instagram accounts. No login.

    uv run --script download.py USERNAME [USERNAME ...] [--limit 25] [--photos]

Reel links work too, for Reels an account hides from its main grid. Each account gets
a folder and a ZIP holding NAME.mp4 + NAME.txt pairs and videos.csv (views, likes, comments).
Instagram shows views only to logged-in visitors, so those come from --import-counts.

How it stays reliable:
  1. The whole account is listed first, so the expected number of posts is known.
  2. yt-dlp fetches each video (usually 1080p); Instaloader's 720p copy is the fallback.
  3. ffprobe must find a playable video stream before a file counts as saved.
  4. Rate limits are waited out. Failures and 720p fallbacks are retried at the end.
  5. Anything still missing is named, with its link, in report.txt.
Re-running resumes: verified videos are skipped.

With --json (used by app.pyw) each output line is a JSON event, and any line on stdin
ends the run cleanly.
"""
import argparse
import csv
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

BLOCK_WAITS = (120, 300, 600, 1200, 1800, 1800)  # seconds; starts over after any success
FAILS_MEAN_BLOCKED = 3  # posts failing in a row before we assume a rate limit
RETRY_WAITS = (60, 300)  # pause before each end-of-batch retry round
MIN_FREE_BYTES = 2 * 1024**3
VIDEO, CAROUSEL = 2, 8  # Instagram's media_type values
MANIFEST = "manifest.json"
STOP = threading.Event()
AS_JSON = False


class Stopped(Exception):
    """The user pressed Stop."""


class Fatal(Exception):
    """Ends the whole batch. The message is written for the user."""


class AccountError(Exception):
    """Ends one account. The message is written for the user."""


def emit(event, text="", **extra):
    if AS_JSON:
        print(json.dumps({"event": event, "text": text, **extra}), flush=True)
    else:
        print(f"{'@' + extra['name'] + ': ' if 'name' in extra else ''}{text}", flush=True)


def parse_targets(texts):
    """Split pasted text into (usernames, post shortcodes, unusable entries)."""
    users, codes, bad = [], [], []
    for item in re.split(r"[\s,;]+", " ".join(texts)):
        if not item:
            continue
        link = re.match(r"(?:https?://)?(?:www\.|m\.)?instagram\.com/([^?#]*)", item, re.I)
        parts = [p for p in link[1].split("/") if p] if link else [item.lstrip("@")]
        post = next((i for i, p in enumerate(parts[:2]) if p.lower() in ("p", "reel", "reels", "tv")), None)
        if link and post is not None and len(parts) > post + 1 and re.fullmatch(r"[\w-]{5,}", parts[post + 1]):
            codes.append(parts[post + 1])
        elif parts and re.fullmatch(r"[a-z0-9_](?:[a-z0-9._]{0,28}[a-z0-9_])?", parts[0], re.I) \
                and not (link and parts[0].lower() in ("p", "reel", "reels", "tv", "stories", "explore")):
            users.append(parts[0].lower())
        else:
            bad.append(item)
    return list(dict.fromkeys(users)), list(dict.fromkeys(codes)), bad


def count(n, noun):
    return f"{n} {noun}{'' if n == 1 else 's'}"


def counts(views, likes, comments):
    """Engagement as of now. None means Instagram didn't disclose the number."""
    known = {k: v if isinstance(v, int) and v >= 0 else None
             for k, v in (("views", views), ("likes", likes), ("comments", comments))}
    return {**known, "counted": f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M}"}


def merge_counts(old, new):
    """Prefer new numbers, but never replace a known number with a blank."""
    return {**(old or {}), **{k: v for k, v in new.items() if v is not None}}


def csv_safe(text):
    """Stop Excel from running a caption that starts like a formula."""
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def pause(seconds, reason=""):
    end = time.monotonic() + seconds
    while (left := end - time.monotonic()) > 0:
        if reason:
            emit("status", f"{reason} Continuing in {int(left) // 60}:{int(left) % 60:02d}")
        if STOP.wait(min(left, 1 if AS_JSON else 30)):
            raise Stopped


def replace_text(path, text):
    part = path.with_name(path.name + ".part")
    part.write_text(text, "utf-8")
    os.replace(part, path)


def probe(path):
    """(width, height) if ffprobe finds a playable video stream, else raise."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, timeout=60,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    info = json.loads(r.stdout or "{}")
    if not info.get("streams") or float(info.get("format", {}).get("duration") or 0) <= 0:
        raise RuntimeError("the file has no playable video")
    return info["streams"][0]["width"], info["streams"][0]["height"]


def ytdlp(shortcode, tmp):
    """Fetch a post's videos. Returns ({position in post: path}, caption, timestamp, counts)."""
    import yt_dlp

    errors = []

    class Log:
        def debug(self, _): pass
        info = warning = debug
        def error(self, msg): errors.append(msg)

    def check_stop(_):
        if STOP.is_set():
            raise yt_dlp.utils.DownloadCancelled

    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    with yt_dlp.YoutubeDL({
        "quiet": True, "noprogress": True, "logger": Log(), "progress_hooks": [check_stop],
        "outtmpl": str(tmp / "%(playlist_index|1)s.%(ext)s"),
        # Sharpest first; between equal sizes prefer H.264, which every editor opens.
        "format": "bv*+ba/b", "format_sort": ["res", "vcodec:h264", "acodec:aac"],
        "merge_output_format": "mp4", "socket_timeout": 30, "retries": 3,
        "ignoreerrors": True,  # photos inside a mixed carousel are "errors" to yt-dlp
    }) as ydl:
        info = ydl.extract_info(f"https://www.instagram.com/p/{shortcode}/")
    if STOP.is_set():
        raise Stopped
    files = {int(p.stem): p for p in tmp.glob("*.mp4") if p.stem.isdigit()}
    if not info or not files:
        raise RuntimeError(errors[-1] if errors else "yt-dlp returned nothing")
    return files, info.get("description") or "", info.get("timestamp"), \
        counts(info.get("view_count"), info.get("like_count"), info.get("comment_count"))


def write_csv(path, rows):
    part = path.with_name(path.name + ".part")
    with open(part, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["account", "file", "link", "posted (UTC)", "views", "likes", "comments",
                    "counted (UTC)", "size", "caption"])
        w.writerows(rows)
    try:
        os.replace(part, path)
    except PermissionError:
        part.unlink()
        emit("log", f"{path.name} is open in another program, so it wasn't updated.")


def write_combined(out):
    """all-videos.csv: every account ever saved here, most viewed first."""
    rows = [row for d in sorted(out.glob("@*")) for row in Account(d.name[1:], out, full=False).rows()]
    rows.sort(key=lambda r: [-(x or 0) for x in r[4:7]])
    write_csv(out / "all-videos.csv", rows)


def organize(out):
    """Rebuild "Sorted videos": the same files by account and by views, most viewed = 001.

    Entries are hard links, so they take no extra space. Only files this function made
    (listed in .index.json) are ever removed; anything else in the folder is left alone.
    """
    root = out / "Sorted videos"
    index = root / ".index.json"
    videos = []
    for d in sorted(out.glob("@*")):
        for code, r in Account(d.name[1:], out, full=False).saved.items():
            views = (r.get("counts") or {}).get("views")
            videos += [(views, d.name[1:], code, d / f) for f in r["files"]
                       if f.endswith(".mp4") and (d / f).exists()]
    videos.sort(key=lambda v: (-1 if v[0] is None else v[0], v[3].name), reverse=True)

    wanted = {}
    def add(folder, ranked, show_account):
        for n, (views, name, _, src) in enumerate(ranked, 1):
            seen = "views unknown" if views is None else f"{views:,} view{'' if views == 1 else 's'}"
            stem = f"{n:0{max(3, len(str(len(ranked))))}} - {seen} - {name + ' - ' if show_account else ''}{src.stem}"
            for path in (src, src.with_suffix(".txt")):
                if path.exists():
                    wanted[f"{folder}/{stem}{path.suffix}"] = path

    add("By views", videos, True)
    for name in sorted({v[1] for v in videos}):
        add(f"By account/{name}", [v for v in videos if v[1] == name], False)

    root.mkdir(parents=True, exist_ok=True)
    try:
        ours = set(json.loads(index.read_text("utf-8")))
    except (OSError, ValueError):
        ours = set()
    # Record everything we may create before creating it, so a crash can't orphan files.
    replace_text(index, json.dumps(sorted(ours | set(wanted)), ensure_ascii=False))
    busy = set()
    for rel in ours:
        path = root / rel
        if path.exists() and not (rel in wanted and path.samefile(wanted[rel])):
            try:
                path.unlink()
            except PermissionError:  # open in a player; the next rebuild gets it
                busy.add(rel)
    for rel, src in wanted.items():
        path = root / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(src, path)
            except OSError:  # a drive without hard links
                shutil.copy2(src, path)
    replace_text(index, json.dumps(sorted(set(wanted) | busy), ensure_ascii=False))
    if busy:
        emit("log", f"{count(len(busy), 'file')} in Sorted videos were in use and will update next time.")
    return len(videos)


def import_counts(out, path):
    """Merge {shortcode: {views, likes, comments}} into the saved accounts."""
    new, done = json.loads(path.read_text("utf-8")), 0
    for d in sorted(out.glob("@*")):
        acct = Account(d.name[1:], out, full=False)
        hits = [c for c in acct.saved if c in new]
        for c in hits:
            n = new[c]
            acct.saved[c]["counts"] = merge_counts(
                acct.saved[c].get("counts"), counts(n.get("views"), n.get("likes"), n.get("comments")))
        if hits:
            acct.write_manifest()
            acct.make_zip()
        done += len(hits)
        emit("account", f"counts added to {count(len(hits), 'post')} of {len(acct.saved)}", name=acct.name)
    write_combined(out)
    organize(out)
    return done


class Account:
    def __init__(self, name, out, full):
        self.name, self.full = name, full
        self.dir = out / f"@{name}"  # the @ also keeps names like "con" legal on Windows
        self.zip_path = out / f"{name}.zip"
        self.posts = {}  # shortcode -> (media type, caption), in Instagram's order
        self.listed = not full
        self.error = None
        self.errors = {}  # shortcode -> why it failed
        try:
            self.saved = json.loads((self.dir / MANIFEST).read_text("utf-8"))
        except (OSError, ValueError):
            self.saved = {}

    def complete(self, code, photos):
        row = self.saved.get(code)
        if not row or (photos and not row["photos"]):
            return False
        try:
            return all((self.dir / f).stat().st_size == size for f, size in row["files"].items())
        except OSError:
            return False

    def todo(self, photos):
        return [c for c in self.posts if not self.complete(c, photos) or self.saved[c]["low"]]

    def missing(self, photos):
        return [c for c in self.posts if not self.complete(c, photos)]

    def videos(self):
        return [(c, f) for c in self.posts if c in self.saved
                for f in self.saved[c]["files"] if f.endswith(".mp4")]

    def save(self, code, row):
        self.saved[code] = row
        self.write_manifest()

    def write_manifest(self):
        replace_text(self.dir / MANIFEST, json.dumps(self.saved, ensure_ascii=False, indent=1))

    def rows(self):
        """One spreadsheet row per saved photo or video, newest first."""
        for code, r in sorted(self.saved.items(), key=lambda kv: kv[1]["date"], reverse=True):
            c = r.get("counts") or {}
            for name in r["files"]:
                if not name.endswith(".txt"):
                    yield [self.name, name, f"https://www.instagram.com/p/{code}/", r["date"][:16].replace("T", " "),
                           *("" if c.get(k) is None else c[k] for k in ("views", "likes", "comments", "counted")),
                           r["sizes"].get(name, ""), csv_safe(r["caption"])]

    def make_zip(self):
        files = [f for r in self.saved.values() for f in r["files"] if (self.dir / f).exists()]
        if not files:
            return
        table = self.dir / "videos.csv"
        write_csv(table, self.rows())
        part = self.zip_path.with_suffix(".zip.part")
        with zipfile.ZipFile(part, "w", zipfile.ZIP_STORED) as z:  # video is already compressed
            for name in [table.name, *files]:
                z.write(self.dir / name, f"{self.name}/{name}")
        os.replace(part, self.zip_path)


class Batch:
    def __init__(self, out, limit, photos, pace=0.5):
        import instaloader

        class Rate(instaloader.RateController):
            def sleep(self, secs):
                pause(secs, "Pacing requests so Instagram doesn't block us." if secs > 5 else "")

        self.ig, self.exc = instaloader, instaloader.exceptions
        self.loader = instaloader.Instaloader(quiet=True, max_connection_attempts=1, sleep=True,
                                              rate_controller=lambda ctx: Rate(ctx))
        self.out, self.limit, self.photos, self.pace = out, limit, photos, pace
        self.blocks = self.fails = 0

    # --- rate limits ---
    def worked(self):
        self.blocks = self.fails = 0

    def wait_out_block(self):
        if self.blocks >= len(BLOCK_WAITS):
            raise Fatal("Instagram has blocked this connection for over an hour. "
                        "Run the same list later and it will continue where it stopped.")
        self.blocks += 1
        self.fails = 0
        pause(BLOCK_WAITS[self.blocks - 1], "Instagram asked us to slow down.")

    def patiently(self, action):
        while True:
            try:
                result = action()
            except self.exc.QueryReturnedNotFoundException:
                raise
            except self.exc.ConnectionException as e:
                emit("log", f"Instagram paused us: {str(e)[:200]}")
                self.wait_out_block()
            else:
                self.worked()
                return result

    # --- listing ---
    def profile(self, name):
        for last in (False, True):
            try:
                return self.patiently(lambda: self.ig.Profile.from_username(self.loader.context, name))
            except (self.exc.ProfileNotExistsException, self.exc.QueryReturnedNotFoundException):
                if last:
                    raise AccountError("Not found. Check the spelling.")
                pause(5)

    def list_posts(self, acct):
        profile = self.profile(acct.name)
        if profile.is_private:
            raise AccountError("Private account. Only public ones work.")
        posts = self.patiently(profile.get_posts)
        # Take the raw listing entries. By default Instaloader spends one request per post
        # here; the listing already has the type and caption, 12 posts to a request.
        posts._node_wrapper, posts._is_first = (lambda node: node), None
        wanted = 0
        while not (self.limit and wanted >= self.limit):
            if STOP.is_set():
                raise Stopped
            try:
                node = self.patiently(lambda: next(posts))  # resumes in place after an error
            except StopIteration:
                break
            kind = node["media_type"]
            if self.photos or kind in (VIDEO, CAROUSEL):
                caption = (node.get("caption") or {}).get("text") or ""
                acct.posts.setdefault(node["code"], (kind, caption))
                wanted += self.photos or kind == VIDEO
            if len(acct.posts) % 12 == 0:
                emit("account", f"Finding posts… {len(acct.posts)}", name=acct.name)
        acct.listed = True

    # --- one post ---
    def fetch(self, acct, code):
        kind, caption = acct.posts[code]
        if shutil.disk_usage(acct.dir).free < MIN_FREE_BYTES:
            raise Fatal("Less than 2 GB of disk space is left. Free some up and run it again.")
        old = acct.saved.get(code, {})
        post = when = None
        nodes = [(True, None, None)]
        if kind != VIDEO:
            post = self.ig.Post.from_shortcode(self.loader.context, code)
            nodes = self.nodes(post)
        wanted = [i for i, n in enumerate(nodes, 1) if n[0]]
        tmp = acct.dir / ".tmp"
        got, low, why, seen = {}, False, None, {}
        try:
            if wanted:
                try:
                    found, text, when, seen = ytdlp(code, tmp)
                    # In a one-video post yt-dlp doesn't number the file by its position.
                    got = {wanted[0]: next(iter(found.values()))} if len(nodes) == 1 else \
                          {i: found[i] for i in wanted if i in found}
                    sizes = {i: probe(p) for i, p in got.items()}
                    caption = caption or text
                except Stopped:
                    raise
                except Exception as e:
                    got, why = {}, e
                if len(got) < len(wanted):
                    emit("log", f"{code}: yt-dlp fell short ({str(why or 'missing videos')[:200]})")
                    if old and acct.complete(code, self.photos):
                        return  # we already hold a standard-quality copy
                    low = True
                    post = post or self.ig.Post.from_shortcode(self.loader.context, code)
                    nodes = self.nodes(post)
                    tmp.mkdir(parents=True, exist_ok=True)
                    for i in wanted:
                        if i not in got:
                            got[i] = tmp / f"low{i}.mp4"
                            self.save_url(nodes[i - 1][2], got[i])
                    sizes = {i: probe(p) for i, p in got.items()}
            if post:
                caption, when = post.caption or caption, post.date_utc.replace(tzinfo=timezone.utc).timestamp()
                seen = merge_counts(seen, counts(post.video_play_count or post.video_view_count,
                                                 post.likes, post.comments))
            when = datetime.fromtimestamp(when, timezone.utc) if when else None
            stem = f"{when:%Y-%m-%d}_{code}" if when else code
            files, dims = {}, {}

            def keep(src, name, size=""):
                os.replace(src, acct.dir / name)
                files[name], dims[name] = (acct.dir / name).stat().st_size, size

            for i, node in enumerate(nodes, 1):
                base = f"{stem}_{i}" if len(nodes) > 1 else stem
                if node[0]:
                    keep(got[i], f"{base}.mp4", "x".join(map(str, sizes[i])))
                elif self.photos:
                    tmp.mkdir(parents=True, exist_ok=True)
                    self.save_url(node[1], tmp / "photo.jpg")
                    keep(tmp / "photo.jpg", f"{base}.jpg")
                else:
                    continue
                (tmp / "caption.txt").write_text(caption, "utf-8")
                keep(tmp / "caption.txt", f"{base}.txt")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        acct.save(code, {"date": when.isoformat() if when else "", "caption": caption, "files": files,
                         "sizes": dims, "low": low, "photos": self.photos,
                         "counts": merge_counts(old.get("counts"), seen)})

    @staticmethod
    def nodes(post):
        if post.typename == "GraphSidecar":
            return [(n.is_video, n.display_url, n.video_url) for n in post.get_sidecar_nodes()]
        return [(post.is_video, post.url, post.video_url if post.is_video else None)]

    def save_url(self, url, path):
        if not url:
            raise RuntimeError("Instagram gave no download link")
        with self.loader.context.get_raw(url) as r, open(path, "wb") as f:
            for chunk in r.iter_content(1 << 18):
                if STOP.is_set():
                    raise Stopped
                f.write(chunk)
        expected = r.headers.get("Content-Length")
        if not path.stat().st_size or (expected and path.stat().st_size != int(expected)):
            raise RuntimeError("the download was cut short")

    # --- one account ---
    def run_account(self, acct):
        acct.error = None
        try:
            if not acct.listed:
                self.list_posts(acct)
        except AccountError as e:
            acct.error = str(e)
            acct.listed = True  # retrying won't help
            emit("account", acct.error, name=acct.name)
            return
        except self.exc.InstaloaderException as e:
            acct.error = "Couldn't read the whole post list."
            emit("log", f"@{acct.name}: {type(e).__name__}: {str(e)[:200]}")
        acct.dir.mkdir(parents=True, exist_ok=True)
        todo = acct.todo(self.photos)
        for code in todo:
            left = len(acct.missing(self.photos))
            emit("account", f"{len(acct.posts) - left} of {len(acct.posts)} posts", name=acct.name,
                 n=len(acct.posts) - left, total=len(acct.posts))
            emit("status", f"Downloading @{acct.name}")
            if STOP.is_set():
                raise Stopped
            try:
                self.fetch(acct, code)
                acct.errors.pop(code, None)
                self.worked()
            except (Stopped, Fatal):
                raise
            except Exception as e:
                acct.errors[code] = f"{type(e).__name__}: {str(e)[:200]}"
                emit("log", f"{code}: {acct.errors[code]}")
                self.fails += 1
                if self.fails >= FAILS_MEAN_BLOCKED:
                    self.wait_out_block()
            pause(self.pace)
        if todo or not acct.zip_path.exists():
            emit("account", "Making the ZIP…", name=acct.name)
            acct.make_zip()
        emit("account", self.verdict(acct), name=acct.name)

    def unfinished(self, acct):
        return not acct.listed or bool(acct.todo(self.photos))

    def verdict(self, acct):
        videos = acct.videos()
        text = f"{count(len(videos), 'video')} saved with captions"
        if missing := len(acct.missing(self.photos)):
            text += f", {count(missing, 'post')} missing"
        if low := sum(acct.saved[c]["low"] for c in acct.posts if c in acct.saved):
            text += f", {low} in 720p"
        return f"{acct.error} {text}." if acct.error else text

    # --- the batch ---
    def run(self, users, codes, known=None):
        accounts = {n: Account(n, self.out, full=True) for n in users}
        for code, info in (known or {}).items():  # Reels listed elsewhere: no listing or lookup needed
            name = info["account"]
            acct = accounts.setdefault(name, Account(name, self.out, full=False))
            acct.posts[code] = (VIDEO, "")
        for a in accounts.values():
            emit("account", "Waiting", name=a.name)
        problems, ending = [], "All done."
        try:
            for code in codes:
                emit("status", "Looking up links…")
                try:
                    post = self.patiently(lambda: self.ig.Post.from_shortcode(self.loader.context, code))
                    name = post.owner_username.lower()
                    kind = CAROUSEL if post.typename == "GraphSidecar" else VIDEO if post.is_video else 1
                    if kind == 1 and not self.photos:
                        problems.append(f"https://www.instagram.com/p/{code}/ is a photo, not a video.")
                        continue
                except self.exc.InstaloaderException:
                    problems.append(f"https://www.instagram.com/p/{code}/ couldn't be opened.")
                    continue
                acct = accounts.setdefault(name, Account(name, self.out, full=False))
                acct.posts[code] = (kind, post.caption or "")
            for acct in accounts.values():
                self.run_account(acct)
            for wait in RETRY_WAITS:
                again = [a for a in accounts.values() if self.unfinished(a)]
                if not again:
                    break
                pause(wait, "Retrying what was missed.")
                for acct in again:
                    self.run_account(acct)
        except (Stopped, KeyboardInterrupt):
            ending = "Stopped early. Run the same list again to continue."
        except Fatal as e:
            ending = str(e)
        if ending != "All done.":
            STOP.clear()
            for acct in accounts.values():
                if acct.posts and acct.saved:
                    acct.make_zip()
                    emit("account", ("Unfinished. " if self.unfinished(acct) else "") + self.verdict(acct),
                         name=acct.name)
        write_combined(self.out)
        organize(self.out)
        self.report(accounts.values(), problems, ending)

    def report(self, accounts, problems, ending):
        lines, videos, blank, missing = [], 0, 0, 0
        for a in accounts:
            lines.append(f"@{a.name}: {self.verdict(a) if a.posts else a.error or 'Not started.' if not a.listed or a.error else 'No videos found.'}")
            videos += len(a.videos())
            blank += sum(not a.saved[c]["caption"] for c, _ in a.videos())
            for c in a.missing(self.photos):
                missing += 1
                lines.append(f"  MISSING https://www.instagram.com/p/{c}/  {a.errors.get(c, 'not reached')}")
        ok = ending == "All done." and not missing and not problems and not any(a.error for a in accounts)
        text = f"{ending} {count(videos, 'video')} saved with captions."
        if blank:
            text += f" {blank} of them have no caption on Instagram."
        if not ok:
            text += " Some things need a look: see report.txt."
        self.out.mkdir(parents=True, exist_ok=True)
        replace_text(self.out / "report.txt", "\n".join(
            [f"{datetime.now():%Y-%m-%d %H:%M}", text, "", *lines, *problems, "",
             "Reels an account hides from its main grid can't be listed without a login.",
             "If you spot one, paste its link into the downloader."]) + "\n")
        emit("done", text, path=str(self.out), ok=ok)


def keep_awake(on):
    if os.name == "nt":  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if on else 0x80000000)


def main():
    global AS_JSON
    p = argparse.ArgumentParser(description="Download every video and caption from public Instagram accounts.")
    p.add_argument("targets", nargs="*", help="usernames, profile links or Reel links")
    p.add_argument("--limit", type=int, default=0, help="only the newest N video posts per account")
    p.add_argument("--pace", type=float, default=0.5, metavar="SECONDS",
                   help="wait between posts; about 10 avoids rate limits on big batches (default 0.5)")
    p.add_argument("--photos", action="store_true", help="save photos as well")
    p.add_argument("--out", type=Path, default=Path.home() / "Downloads" / "instagram")
    p.add_argument("--import-counts", type=Path, metavar="FILE",
                   help="add {shortcode: {views, likes, comments}} from a JSON file to saved videos")
    p.add_argument("--organize", action="store_true", help='rebuild the "Sorted videos" folder and exit')
    p.add_argument("--reels-from", type=Path, metavar="FILE",
                   help='download the Reels in a counts file whose entries also have "account"')
    p.add_argument("--json", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args()
    AS_JSON = args.json
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if AS_JSON:
        threading.Thread(target=lambda: sys.stdin.readline() and STOP.set(), daemon=True).start()
    try:
        if args.organize:
            print(organize(args.out), "videos sorted into", args.out / "Sorted videos")
            return 0
        if args.import_counts:
            print(import_counts(args.out, args.import_counts), "posts updated")
            return 0
        users, codes, bad = parse_targets(args.targets)
        for item in bad:
            emit("account", "Not a username or Instagram link. Skipped.", name=item, bad=True)
        known = json.loads(args.reels_from.read_text("utf-8")) if args.reels_from else {}
        if not users and not codes and not known:
            raise Fatal("No usernames found.")
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise Fatal("ffmpeg is missing. Install it with: winget install Gyan.FFmpeg")
        keep_awake(True)
        Batch(args.out, args.limit, args.photos, args.pace).run(users, codes, known)
    except Fatal as e:
        emit("fail", str(e))
        return 1
    except Exception as e:
        emit("fail", f"Something went wrong: {type(e).__name__}: {str(e)[:300]}")
        return 1
    finally:
        keep_awake(False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
