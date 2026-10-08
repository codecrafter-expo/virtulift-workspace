"""v5b: QA fixes on the v5 gallery build (dev, 2026-10-06).
- the Length row's link tile out-ranked the packpage rule: hl-pdp-parity.css sets .pdp-size-btn display with an ID-scoped
  !important, so the hide is keyed on #MainContent as well (plus the plain rule for pages without the parity sheet)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit

edit("v5b", "packpage hide out-ranks hl-pdp-parity.css",
r"""    if (FEAT.packpage) css.textContent += '.pp-section-' + SID.replace(/[^\w-]/g, '') + ' .pdp-length-option-block a.bsc-tile--link{display:none!important}';""",
r"""    if (FEAT.packpage) css.textContent += '.pp-section-' + SID.replace(/[^\w-]/g, '') + ' .pdp-length-option-block a.bsc-tile--link,' +
      'body.hl-pdp-page #MainContent .pp-section-' + SID.replace(/[^\w-]/g, '') + ' .pdp-length-option-block a.pdp-size-btn.bsc-tile--link{display:none!important}';""")

if __name__ == "__main__":
    P.main()
