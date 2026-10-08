"""Round-2 buy/type fixes (audit/r2/buy/REPORT.md) applied to clx-pack.next.liquid."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit

edit("r2buy", "F1 the code row's grid column may not grow past the widget (Apply Code was cut off at 390)",
"""  .clx-pk__dc { grid-column: 1 / -1; display: grid; gap: 6px; width: 100%; }""",
"""  .clx-pk__dc { grid-column: 1 / -1; display: grid; grid-template-columns: minmax(0, 1fr); gap: 6px; width: 100%; }""")
edit("r2buy", "F1 comment",
"""     (140 -> 104px). Below a 350px column TC wraps too (it does at 375), so the offer wraps there. */""",
"""     (140 -> 92px). Below a 350px column TC wraps too (it does at 375), so the offer wraps there. */""")
edit("r2buy", "F1 button floor 92px, 8px side padding",
"""    flex: 0 1 140px; width: 140px; min-width: 104px; margin-top: 4px; padding: 6px 12px;""",
"""    flex: 0 1 140px; width: 140px; min-width: 92px; margin-top: 4px; padding: 6px 8px;""")
edit("r2buy", "F3 desktop slot labels back to TC's 12px",
"""    .clx-pk__slots .clx-pk__slot-text { font-size: 11px; }""",
"""    .clx-pk__slots .clx-pk__slot-text { font-size: 12px; }""")
edit("r2buy", "F2 theme margin under the widget's block; F5 TC's .5s sticky fade",
"""      '@media (min-width:768px){' + SB + '.pp-sticky-atc,' + SB + '.pp-sticky-atc.visible{display:none!important}}';
    document.head.appendChild(css);""",
"""      /* TC fades its bar in and out over .5s */
      SB + '.pp-sticky-atc{opacity:0;transition:opacity .5s,display .5s allow-discrete}' + SB + '.pp-sticky-atc.visible{opacity:1}' +
      '@starting-style{' + SB + '.pp-sticky-atc.visible{opacity:0}}' +
      '@media (min-width:768px){' + SB + '.pp-sticky-atc,' + SB + '.pp-sticky-atc.visible{display:none!important}}' +
      /* the theme puts 14px (phone) / 16px (desktop) under the block that holds this widget; TC's next module sits 12px under the button */
      'body.hl-pdp-page #MainContent .shopdev [data-hl-block="custom_liquid"]:has(> #clx-pk-' + CSS.escape(SID) + '){margin-bottom:0!important}';
    document.head.appendChild(css);
    /* TC shows its sticky bar as soon as the buy button leaves the top of the screen. The theme's bar watches its own
       (hidden) Add to Bag, which sits ~73px further down, so lift that hidden button onto ours. It stays invisible and
       inert (visibility:hidden, pointer-events:none). */
    var lift = function () {
      var n = nativeAtc(), a = $('[data-pk-atc]'); if (!n || !a) return;
      n.style.setProperty('position', 'relative', 'important'); n.style.setProperty('top', '0px', 'important');
      n.style.setProperty('top', -Math.round(n.getBoundingClientRect().bottom - a.getBoundingClientRect().bottom) + 'px', 'important');
    };
    lift(); window.addEventListener('resize', lift);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(lift);""")
if __name__ == "__main__":
    P.main()
