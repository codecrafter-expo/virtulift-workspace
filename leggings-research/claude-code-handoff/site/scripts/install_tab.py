"""Install the Live ad data tab into the canonical leggings-ad-library source.

Additive only: a new live.js, one nav link, one script tag, one entry in the
route whitelist, one branch in render(), one guard in the search handler, and a
CSS block appended at the end. Nothing the Dashboard, Library or Favorites tabs
rely on is modified.

Each file is written back with the line ending it already used, so a CRLF file
does not come out as a whole-file diff.
"""
import io
import shutil
import sys
from pathlib import Path

DST = Path(sys.argv[1] if len(sys.argv) > 1 else
           "C:/Users/keita/OneDrive/Desktop/.claude/worktrees/"
           "leggings-research-30-brands-a2857e/leggings-research/"
           "claude-code-handoff/site/public")
STAGE = Path(__file__).parent / "stage"
CR = "\r\n"
LF = "\n"


def nl_of(path):
    return CR if CR.encode() in io.open(path, "rb").read() else LF


def read(path):
    return io.open(path, encoding="utf-8").read()


def write(path, text, nl):
    io.open(path, "w", encoding="utf-8", newline=nl).write(text)


# ---- 1. live.js (new file, matches the repo's CRLF convention for .js) ----
js_src = read(STAGE / "live.js")
write(DST / "live.js", js_src, CR)
print("+ live.js")

# ---- 2. styles.css: append the tab's block once ----
p = DST / "styles.css"
nl = nl_of(p)
css = read(p)
MARK = "/* ---------- Live ad data tab ---------- */"
add = read(STAGE / "live.css")
css = (css[:css.index(MARK)].rstrip() if MARK in css else css.rstrip()) + "\n\n" + add
write(p, css, nl)
print("~ styles.css (css block %s)" % ("replaced" if MARK in add else "appended"))

# ---- 3. index.html: nav link after Favorites + script tag ----
p = DST / "index.html"
nl = nl_of(p)
html = read(p)
FAV = ('<a href="#/favorites" data-view="favorites">Favorites '
       '<span id="favCount" class="pill">0</span></a>')
LIVE = '<a href="#/livedata" data-view="livedata">Live ad data</a>'
if LIVE not in html:
    assert FAV in html, "favorites nav link not found"
    html = html.replace(FAV, FAV + "\n      " + LIVE)
    print("+ nav link")
if 'src="live.js"' not in html:
    html = html.replace('<script src="app.js"></script>',
                        '<script src="app.js"></script>\n<script src="live.js"></script>')
    print("+ live.js script tag")
write(p, html, nl)

# ---- 4. app.js: route whitelist + render branch + search guard ----
p = DST / "app.js"
nl = nl_of(p)
js = read(p)

OLD_ROUTE = "  state.view = ['dashboard', 'library', 'favorites'].includes(v) ? v : 'dashboard';"
NEW_ROUTE = "  state.view = ['dashboard', 'library', 'favorites', 'livedata'].includes(v) ? v : 'dashboard';"
if NEW_ROUTE not in js:
    assert OLD_ROUTE in js, "route whitelist not found"
    js = js.replace(OLD_ROUTE, NEW_ROUTE)
    print("~ route whitelist")

OLD_RENDER = """  const app = $('#app');
  app.innerHTML = state.view === 'library' ? viewLibrary()
    : state.view === 'favorites' ? viewFavorites() : viewDashboard();"""
NEW_RENDER = """  const app = $('#app');
  window.__liveActive = state.view === 'livedata';
  if (state.view === 'livedata') {
    // the live tab owns its own data file: fetch once, then paint
    window.LiveData.ensure(changed => { if (changed && state.view === 'livedata') paintLive(); });
    paintLive();
    return;
  }
  app.innerHTML = state.view === 'library' ? viewLibrary()
    : state.view === 'favorites' ? viewFavorites() : viewDashboard();"""

PAINT = """/* repaint just the live tab, keeping scroll position and the search caret */
function paintLive() {
  const app = $('#app');
  const y = window.scrollY;
  const active = document.activeElement;
  const caret = active && active.id === 'lq' ? active.selectionStart : null;
  app.innerHTML = window.LiveData.html();
  window.LiveData.wire(paintLive);
  window.scrollTo({ top: y });
  if (caret != null) {
    const q = $('#lq');
    if (q) { q.focus(); try { q.setSelectionRange(caret, caret); } catch {} }
  }
}"""

if "window.__liveActive" not in js:
    assert OLD_RENDER in js, "render dispatch not found"
    js = js.replace(OLD_RENDER, NEW_RENDER)
    anchor = "/* ---------- favorites drag & drop ---------- */"
    assert anchor in js, "favorites anchor not found"
    js = js.replace(anchor, PAINT + "\n\n" + anchor)
    print("~ render dispatch + paintLive")

OLD_SEARCH = "  if (state.view !== 'library') { location.hash = '#/library'; return; }"
NEW_SEARCH = ("  if (state.view === 'livedata') return;   // the live tab has its own search\n"
              "  if (state.view !== 'library') { location.hash = '#/library'; return; }")
if "the live tab has its own search" not in js:
    assert OLD_SEARCH in js, "search handler not found"
    js = js.replace(OLD_SEARCH, NEW_SEARCH)
    print("~ search handler")

write(p, js, nl)
print("done ->", DST)
