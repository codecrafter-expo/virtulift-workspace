"""Fix 1 after the first deploy: the code row still wrapped at 390 - any shrink of the details box, however small,
wraps its text, so the details must not shrink at all until the container is genuinely too narrow (TC wraps at 375)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit
edit("fix1", "code row: details never shrink; the button gives way (140 -> 104px) first",
"""  /* TC fits "$80 20% OFF with FALLSALE" + a 140px button on one line in its 370px phone column. Celeste's column is
     358px and "$79.84" is wider than "$80", so let the button give up to 36px first (shrink 1 vs .01) and only
     then wrap the offer - TC itself wraps at 375. */
  .clx-pk__dc-details { flex: 1 .01 auto; min-width: 0; }""",
"""  /* TC fits "$80 20% OFF with FALLSALE" + a 140px button on one line in its 370px phone column. Celeste's column is
     358px and "$79.84" is wider than "$80", so the offer keeps its one line and the button gives way instead
     (140 -> 104px). Below a 350px column TC wraps too (it does at 375), so the offer wraps there. */
  .clx-pk__dc-details { flex: 1 0 auto; min-width: 0; }
  .clx-pk__dc-offer { white-space: nowrap; }
  @container clxpk (max-width: 350px) {
    .clx-pk__dc-details { flex: 1 1 auto; }
    .clx-pk__dc-offer { white-space: normal; }
    .clx-pk__dc-btn { flex: 0 0 140px; }
  }""")
if __name__ == "__main__":
    P.main()
