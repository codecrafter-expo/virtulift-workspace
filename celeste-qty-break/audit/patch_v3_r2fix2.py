"""The entrance slide now also moves the buy row (translateY 40px until it is revealed), and getBoundingClientRect
includes transforms - so measure the sticky-bar lift with offsetTop, which ignores them."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit
edit("r2fix2", "sticky lift measured without transforms",
"""    var lift = function () {
      var n = nativeAtc(), a = $('[data-pk-atc]'); if (!n || !a) return;
      n.style.setProperty('position', 'relative', 'important'); n.style.setProperty('top', '0px', 'important');
      n.style.setProperty('top', -Math.round(n.getBoundingClientRect().bottom - a.getBoundingClientRect().bottom) + 'px', 'important');
    };""",
"""    var docBottom = function (el) { var y = el.offsetHeight; while (el) { y += el.offsetTop; el = el.offsetParent; } return y; };   /* ignores the entrance transform */
    var lift = function () {
      var n = nativeAtc(), a = $('[data-pk-atc]'); if (!n || !a) return;
      n.style.setProperty('position', 'relative', 'important'); n.style.setProperty('top', '0px', 'important');
      n.style.setProperty('top', -Math.round(docBottom(n) - docBottom(a)) + 'px', 'important');
    };""")
if __name__ == "__main__":
    P.main()
