"""Round-2 behaviour fixes (audit/r2/behaviour/REPORT.md) applied to clx-pack.next.liquid."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit

edit("r2beh", "R2-1 'Mixed Sizes': out-rank the theme's ID-scoped active size style",
"""  .pdp-size-option-block.clx-pk-mixed .pdp-size-btn.active, .pdp-size-option-block.clx-pk-mixed .pdp-option-selector.active { border-color: #ddd !important; box-shadow: none !important; }""",
"""  .pdp-size-option-block.clx-pk-mixed .pdp-size-btn.active, .pdp-size-option-block.clx-pk-mixed .pdp-option-selector.active,
  body.hl-pdp-page #MainContent .shopdev .pdp-size-option-block.clx-pk-mixed .pdp-size-btn.active { border-color: #ddd !important; box-shadow: none !important; }""")

edit("r2beh", "R2-3/R2-4 parse-time: TC's entrance class from first paint; sticky guard ahead of the theme's size gate",
"""(function () {
  var SID = {{ pk_sid | json }};""",
"""(function () {
  var SID = {{ pk_sid | json }};

  /* TC's .anim-slide-up is in its markup from first paint, so a block never shows and then hides. This script runs
     while the page is still parsing (right after the widget's markup), so set the class and start the reveal
     observer HERE, not in boot() below - booting waits for the whole page, and fading out what the shopper already
     sees was the round-2 finding. Rise 40px + fade .6s, once; the tiers wait 500ms on desktop. */
  (function () {
    var R = document.getElementById('clx-pk-' + SID);
    if (!R || typeof IntersectionObserver === 'undefined' || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    var desk = window.matchMedia && matchMedia('(min-width: 769px)').matches;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var el = en.target;
        setTimeout(function () { el.classList.add('is-visible'); }, desk && el.classList.contains('clx-pk__qty') ? 500 : 0);
      });
    });
    ['.clx-pk__qty', '.clx-pk__colors', '.clx-pk__bundle-inner', '.clx-pk__price-row'].forEach(function (s) {
      var el = R.querySelector(s); if (el) { el.classList.add('clx-pk-anim'); io.observe(el); }
    });
  }());

  /* The theme's sticky-bar size gate is a window capture listener registered while the page parses; it fires in
     registration order, so the widget's guard must be registered now (this script sits earlier in the page) and
     filled in once the widget boots. */
  var stickyGuard = null;
  window.addEventListener('click', function (e) { if (stickyGuard) stickyGuard(e); }, true);""")

edit("r2beh", "R2-3 drop the boot-time entrance block (moved to parse time)",
"""  (function () {
    if (typeof IntersectionObserver === 'undefined' || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    var desk = window.matchMedia && matchMedia('(min-width: 769px)').matches;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var el = en.target;
        setTimeout(function () { el.classList.add('is-visible'); }, desk && el.classList.contains('clx-pk__qty') ? 500 : 0);
      });
    });
    ['.clx-pk__qty', '.clx-pk__colors', '.clx-pk__bundle-inner', '.clx-pk__price-row'].forEach(function (s) {
      var el = $(s); if (el) { el.classList.add('clx-pk-anim'); io.observe(el); }
    });
  }());

  var pq = parseInt(new URLSearchParams(location.search).get('pack'), 10);
  if (pq === 3 || pq === 6) setQty(pq);
  render();
  });""",
"""  var pq = parseInt(new URLSearchParams(location.search).get('pack'), 10);
  if (pq === 3 || pq === 6) setQty(pq);
  render();
  booting = false;
  });""")

edit("r2beh", "R2-4 the sticky guard: no size -> show + shake the picker; unfinished pack -> back to the pack",
"""  window.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('#pp-sticky-atc-btn-' + CSS.escape(SID));
    if (!t || packReady()) return;
    e.preventDefault(); e.stopImmediatePropagation();
    ROOT.scrollIntoView({ block: 'start', behavior: 'smooth' });
    var g = $('[data-pk-slots]');
    if (S.mode === 'bundle' && g) { g.classList.remove('is-shaking'); void g.offsetWidth; g.classList.add('is-shaking'); }
  }, true);""",
"""  stickyGuard = function (e) {
    var t = e.target.closest && e.target.closest('#pp-sticky-atc-btn-' + CSS.escape(SID));
    if (!t || (mainSize() && packReady()) || (S.mode === 'bundle' && packReady())) return;
    e.preventDefault(); e.stopImmediatePropagation();
    if (!mainSize() && S.mode !== 'bundle') {   /* no size: show the picker and shake it, as the main button does - no toast */
      var lbl = document.getElementById('pdp-size-label-' + SID), blk = lbl && lbl.closest('.pdp-size-option-block');
      if (blk) blk.scrollIntoView({ block: 'center', behavior: 'smooth' });
      shakeSize(); return;
    }
    ROOT.scrollIntoView({ block: 'start', behavior: 'smooth' });
    var g = $('[data-pk-slots]');
    if (S.mode === 'bundle' && g) { g.classList.remove('is-shaking'); void g.offsetWidth; g.classList.add('is-shaking'); }
  };""")

edit("r2beh", "R2-2 booting flag",
"""  var S = {""",
"""  var booting = true;   /* the sold-out switch to the editor scrolls it into view, except while the page boots */
  var S = {""")
edit("r2beh", "R2-2 the sold-out switch brings the editor into view (TC scrolls it to the centre)",
"""{ customizePreset(S.preset, true); return; }""",
"""{ customizePreset(S.preset, booting); return; }""")

if __name__ == "__main__":
    P.main()
