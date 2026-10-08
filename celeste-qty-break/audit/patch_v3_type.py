"""Third batch: typography (audit/type/FINDINGS.md) applied to clx-pack.next.liquid.
Figtree (SIL OFL 1.1) carrying Sk-Modernist's vertical metrics replaces the DM Sans stand-in, plus the per-element
line-height / tracking fixes. Same contract: every (old, new) must match exactly once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P

P.E.clear()
edit = P.edit

LATIN = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, "
         "U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD")
LATIN_EXT = ("U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, "
             "U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF")
W_LATIN = "https://fonts.gstatic.com/s/figtree/v9/_Xms-HUzqDCFdgfMm4S9DQ.woff2"
W_EXT = "https://fonts.gstatic.com/s/figtree/v9/_Xms-HUzqDCFdgfMm4q9DbZs.woff2"

def face(weight, url, rng, asc, desc):
    return ("  @font-face { font-family: 'Clx Pk Sans'; font-style: normal; font-weight: %d; font-display: swap;\n"
            "    src: url(%s) format('woff2');\n    unicode-range: %s;\n"
            "    ascent-override: %s; descent-override: %s; line-gap-override: 0%%; }\n") % (weight, url, rng, asc, desc)

FACES = ("  /* ---------------------------------------------------------------------------\n"
         "     Font. TC sets everything in Sk-Modernist (Sean Kane). Its web licence is sold per domain\n"
         "     ($25-$50+, seankanedesign.gumroad.com/l/sk-modernist); until Celeste holds one, Figtree (SIL OFL\n"
         "     1.1, the closest of 91 open faces measured) stands in, carrying Sk-Modernist's own vertical metrics\n"
         "     (hhea 1974/441 Regular, 2048/591 Bold, upm 2048) so its x-height and every baseline land on TC's\n"
         "     pixel. To switch to the real font: upload the licensed WOFFs and point --clx-pk-font at them.\n"
         "     --------------------------------------------------------------------------- */\n"
         + face(400, W_LATIN, LATIN, "96.39%", "21.53%") + face(700, W_LATIN, LATIN, "100%", "28.86%")
         + face(400, W_EXT, LATIN_EXT, "96.39%", "21.53%") + face(700, W_EXT, LATIN_EXT, "100%", "28.86%")
         + "  :root { --clx-pk-font: 'Clx Pk Sans', system-ui, -apple-system, 'Segoe UI', sans-serif; }   /* the sticky bar lives outside the widget */\n")

edit("type", "load Figtree instead of DM Sans",
"""<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700&display=swap">""",
"""<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>""" % W_LATIN)

edit("type", "@font-face + token",
"""<style>
  /* ---------------------------------------------------------------------------
     Tokens. Every colour is True Classic's own (brand vars read 2026-10-06).""",
"""<style>
""" + FACES + """
  /* ---------------------------------------------------------------------------
     Tokens. Every colour is True Classic's own (brand vars read 2026-10-06).""")

edit("type", "font token -> Clx Pk Sans; TC's text-rendering",
"""    --clx-pk-font: 'DM Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;""",
"""    --clx-pk-font: 'Clx Pk Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;""")
edit("type", "TC computes text-rendering: optimizeSpeed on its buy box",
"""    font-family: var(--clx-pk-font);
    -webkit-font-smoothing: antialiased;
  }""",
"""    font-family: var(--clx-pk-font);
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeSpeed;
  }""")

edit("type", "TY-11 size/length chips line-height 21px",
"""    border: 1px solid var(--clx-line); border-radius: 5px; background: #fff; color: var(--clx-ink);
    font-size: 14px; font-weight: 400; cursor: pointer;
  }""",
"""    border: 1px solid var(--clx-line); border-radius: 5px; background: #fff; color: var(--clx-ink);
    font-size: 14px; font-weight: 400; line-height: 1.5; cursor: pointer;
  }""")

edit("type", "TY-13 ships-free line-height 21px",
"""    color: var(--clx-green); font-size: 14px; font-weight: 700; animation: clx-pop .6s ease both;""",
"""    color: var(--clx-green); font-size: 14px; font-weight: 700; line-height: 1.5; animation: clx-pop .6s ease both;""")

edit("type", "3.4 Figtree width tracking toward Sk-Modernist's wide figures",
"""  @media screen and (max-width: 399px) {
    .clx-pk__tier { font-size: 15px; }
    .clx-pk__tier small { font-size: 12px; }
  }""",
"""  @media screen and (max-width: 399px) {
    .clx-pk__tier { font-size: 15px; }
    .clx-pk__tier small { font-size: 12px; }
  }
  /* Sk-Modernist's figures are tabular-width (0.600em) and its hyphen wide; Figtree's are narrower, so a little
     tracking brings these strings back to TC's measured widths (worst case: per-unit 8.0% -> 1.7%, code price
     7.5% -> 3.4%, tier names 7.2% -> 4.0%, total 4.1% -> 1.5%, date 3.6% -> 0.2%). Drop with the licensed font. */
  .clx-pk__tier-name { letter-spacing: .02em; }
  [data-pk-per-val] { letter-spacing: .035em; }
  .clx-pk .clx-pk__dc-price { letter-spacing: .035em; }
  [data-pk-total] { letter-spacing: .015em; }
  .clx-pk__ship-date { letter-spacing: -.0175em; }""")

if __name__ == "__main__":
    P.main()
