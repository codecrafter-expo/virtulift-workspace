"""Round-2 visual fixes (audit/r2/visual/REPORT.md) applied to clx-pack.next.liquid."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit

edit("r2vis", "N1 TC renders a space between 'tap to customize' and its arrow",
"""<pk-t class="clx-pk__cta-d">click to customize</pk-t><pk-t class="clx-pk__cta-m">tap to customize</pk-t>""",
"""<pk-t class="clx-pk__cta-d">click to customize </pk-t><pk-t class="clx-pk__cta-m">tap to customize </pk-t>""")
edit("r2vis", "N2 desktop slots: every size line on one baseline when a name wraps",
"""    .clx-pk__slots .clx-pk__slot-text { font-size: 12px; }""",
"""    .clx-pk__slots .clx-pk__slot-text { font-size: 12px; }
    .clx-pk__slots .clx-pk__slot--filled .clx-pk__slot-text { flex: 1 1 auto; }
    .clx-pk__slots .clx-pk__slot-text > pk-t:last-child { margin-top: auto; }""")
edit("r2vis", "N3 TC also slides in its delivery row and its buy form",
"""    ['.clx-pk__qty', '.clx-pk__colors', '.clx-pk__bundle-inner', '.clx-pk__price-row'].forEach(function (s) {
      var el = R.querySelector(s); if (el) { el.classList.add('clx-pk-anim'); io.observe(el); }""",
"""    ['.clx-pk__qty', '.clx-pk__colors', '.clx-pk__bundle-inner', '.clx-pk__price-row', '.clx-pk__ship', '.clx-pk__buy'].forEach(function (s) {
      var el = R.querySelector(s); if (el) { el.classList.add('clx-pk-anim'); io.observe(el); }""")
edit("r2vis", "N4 Top Seller pill centred on its tile (an over-wide auto-margin box overhangs right only)",
"""    position: absolute; top: -6px; left: 0; right: 0; margin: 0 auto; z-index: 3; width: fit-content;
    padding: 4px 7px; border-radius: 100px; background: var(--clx-ink); color: #fff;""",
"""    position: absolute; top: -6px; left: 50%; right: auto; margin: 0; transform: translateX(-50%); z-index: 3; width: fit-content;
    padding: 4px 7px; border-radius: 100px; background: var(--clx-ink); color: #fff;""")
edit("r2vis", "N5 desktop popup arrow chevron 7x13 (TC's swiper glyph)",
"""  .clx-pk-sheet__arrow svg { display: block; width: 6px; height: 11px;""",
"""  .clx-pk-sheet__arrow svg { display: block; width: 7px; height: 13px;""")
if __name__ == "__main__":
    P.main()
