"""Install the Higgsfield Workflow tab into the deployed ad-library app.

The app itself lives at Desktop/leggings-ad-library — it is git-ignored and is
the source Vercel deploys from, so it is not part of this branch. This script
copies the tab's two files there and patches the three integration points.

Idempotent: every patch checks for itself first, so re-running changes nothing.

usage: sync-workflow-tab.py <app_dir> [--check]
"""
import io
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = sys.argv[1]
CHECK = "--check" in sys.argv

NAV = ('      <a href="#/workflow" data-view="workflow">Higgsfield Workflow</a>\n'
       '      <a href="#/livedata" data-view="livedata">Live ad data</a>')
NAV_ANCHOR = '      <a href="#/livedata" data-view="livedata">Live ad data</a>'

SCRIPT = '<script src="workflow.js"></script>\n<script src="live.js"></script>'
SCRIPT_ANCHOR = '<script src="live.js"></script>'

CSS = ('<link rel="stylesheet" href="styles.css">\n'
       '<link rel="stylesheet" href="workflow.css">')
CSS_ANCHOR = '<link rel="stylesheet" href="styles.css">'

ROUTE_OLD = "state.view = ['dashboard', 'library', 'favorites', 'livedata'].includes(v) ? v : 'dashboard';"
ROUTE_NEW = "state.view = ['dashboard', 'library', 'favorites', 'workflow', 'livedata'].includes(v) ? v : 'dashboard';"

DISPATCH_ANCHOR = "  window.__liveActive = state.view === 'livedata';"
DISPATCH_NEW = """  window.__liveActive = state.view === 'livedata';
  if (state.view === 'workflow') {
    // the workflow tab owns its own data file: fetch once, then paint
    window.Workflow.ensure(changed => { if (changed && state.view === 'workflow') window.Workflow.paint(); });
    window.Workflow.paint();
    window.scrollTo({ top: 0 });
    return;
  }"""

SEARCH_OLD = "  if (state.view === 'livedata') return;   // the live tab has its own search"
SEARCH_NEW = ("  if (state.view === 'livedata') return;   // the live tab has its own search\n"
              "  if (state.view === 'workflow') return;   // the workflow tab is a reference page, not searchable")

report = []


def patch(path, pairs):
    p = os.path.join(APP, path)
    if not os.path.exists(p):
        report.append("MISSING  " + path)
        return
    import re
    s = orig = io.open(p, encoding="utf-8").read()
    # Compare against a copy with the cache-busting stamps stripped. Without
    # this the stamp defeats the "already present" check - the file says
    # workflow.js?v=abc123 while the check looks for a bare workflow.js - and
    # every run re-inserts the tags. Three copies accumulated before it showed.
    bare = re.sub(r"\?v=[0-9a-f]+", "", s)
    for anchor, new, name in pairs:
        # The route list grows as other tabs are added, so match on our own
        # entry rather than on the exact line, which another tab will change.
        done = (new.strip() in s or new.strip() in bare
                or (name == "route" and "'workflow'" in s))
        if done:
            report.append("already  %s / %s" % (path, name))
            continue
        if anchor not in s:
            report.append("ANCHOR MISSING  %s / %s" % (path, name))
            continue
        s = s.replace(anchor, new, 1)
        report.append("patched  %s / %s" % (path, name))
    if s != orig and not CHECK:
        io.open(p, "w", encoding="utf-8", newline="\n").write(s)


for f in ("workflow.js", "workflow.css"):
    src, dst = os.path.join(HERE, f), os.path.join(APP, f)
    if CHECK:
        report.append(("present  " if os.path.exists(dst) else "WOULD COPY  ") + f)
    else:
        shutil.copy2(src, dst)
        report.append("copied   %s  (%.1f KB)" % (f, os.path.getsize(dst) / 1024))

patch("index.html", [
    (NAV_ANCHOR, NAV, "nav link"),
    (SCRIPT_ANCHOR, SCRIPT, "script tag"),
    (CSS_ANCHOR, CSS, "stylesheet link"),
])
patch("app.js", [
    (ROUTE_OLD, ROUTE_NEW, "route"),
    (DISPATCH_ANCHOR, DISPATCH_NEW, "dispatch"),
    (SEARCH_OLD, SEARCH_NEW, "search guard"),
])


# Cache-bust. Vercel serves these with caching and the filenames never change,
# so without a version stamp a returning visitor keeps running the old script -
# which is exactly what happened after the first gallery deploy: the server had
# the new file and the browser ran the cached one. The stamp is a content hash,
# so it only changes when the file does.
def stamp():
    import hashlib
    import re
    idx = os.path.join(APP, "index.html")
    if not os.path.exists(idx):
        return
    s = orig = io.open(idx, encoding="utf-8").read()
    for f in ("workflow.js", "workflow.css"):
        p = os.path.join(APP, f)
        if not os.path.exists(p):
            continue
        h = hashlib.sha1(io.open(p, "rb").read()).hexdigest()[:8]
        s = re.sub(re.escape(f) + r"(\?v=[0-9a-f]+)?", f + "?v=" + h, s)
        report.append("stamped  %s?v=%s" % (f, h))
    if s != orig and not CHECK:
        io.open(idx, "w", encoding="utf-8", newline="\n").write(s)


stamp()

print(("CHECK ONLY\n" if CHECK else "") + "\n".join("  " + r for r in report))
bad = [r for r in report if r.startswith(("MISSING", "ANCHOR MISSING"))]
print("\n%d problem(s)" % len(bad) if bad else "\nall integration points OK")
sys.exit(1 if bad else 0)
