"""Install the Live ad data tab into the mirrored leggings-ad-library source."""
import io, shutil
from pathlib import Path

DST = Path(r"C:\Users\keita\OneDrive\Desktop\leggings-ad-library")
STAGE = Path(__file__).parent / "stage"

# 1. new files
shutil.copy2(STAGE / "live.js", DST / "live.js")
print("+ live.js")

# 2. styles.css  <- append the tab's styles once
css = io.open(DST / "styles.css", encoding="utf-8").read()
MARK = "/* ---------- Live ad data tab ---------- */"
add = io.open(STAGE / "live.css", encoding="utf-8").read()
if MARK in css:
    css = css[:css.index(MARK)].rstrip() + "\n\n" + add
    print("~ styles.css (replaced existing block)")
else:
    css = css.rstrip() + "\n\n" + add
    print("~ styles.css (appended)")
io.open(DST / "styles.css", "w", encoding="utf-8", newline="\n").write(css)

# 3. index.html <- nav link after Favorites + script tag
html = io.open(DST / "index.html", encoding="utf-8").read()
FAV = '<a href="#/favorites" data-view="favorites">Favorites <span id="favCount" class="pill">0</span></a>'
LIVE = '<a href="#/livedata" data-view="livedata">Live ad data</a>'
if LIVE not in html:
    assert FAV in html, "favorites nav link not found"
    html = html.replace(FAV, FAV + "\n      " + LIVE)
    print("+ nav link")
if 'src="live.js"' not in html:
    html = html.replace('<script src="app.js"></script>',
                        '<script src="app.js"></script>\n<script src="live.js"></script>')
    print("+ live.js script tag")
io.open(DST / "index.html", "w", encoding="utf-8", newline="\n").write(html)

# 4. app.js <- route whitelist + render dispatch
js = io.open(DST / "app.js", encoding="utf-8").read()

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

PAINT = """
/* repaint just the live tab, keeping scroll position and focus */
function paintLive() {
  const app = $('#app');
  const y = window.scrollY;
  const active = document.activeElement;
  const keep = active && active.id === 'lq' ? active.selectionStart : null;
  app.innerHTML = window.LiveData.html();
  window.LiveData.wire(paintLive);
  window.scrollTo({ top: y });
  if (keep != null) {
    const q = $('#lq');
    if (q) { q.focus(); try { q.setSelectionRange(keep, keep); } catch {} }
  }
}
"""
if "window.__liveActive" not in js:
    assert OLD_RENDER in js, "render dispatch not found"
    js = js.replace(OLD_RENDER, NEW_RENDER)
    # paintLive lives beside render(), before the favorites section
    anchor = "/* ---------- favorites drag & drop ---------- */"
    assert anchor in js, "favorites anchor not found"
    js = js.replace(anchor, PAINT.strip() + "\n\n" + anchor)
    print("~ render dispatch + paintLive")

# the search box jumps to Library on input; leave the live tab alone
OLD_SEARCH = "  if (state.view !== 'library') { location.hash = '#/library'; return; }"
NEW_SEARCH = ("  if (state.view === 'livedata') return;   // the live tab has its own search\n"
              "  if (state.view !== 'library') { location.hash = '#/library'; return; }")
if "the live tab has its own search" not in js:
    assert OLD_SEARCH in js, "search handler not found"
    js = js.replace(OLD_SEARCH, NEW_SEARCH)
    print("~ search handler")

io.open(DST / "app.js", "w", encoding="utf-8", newline="\n").write(js)
print("done")
