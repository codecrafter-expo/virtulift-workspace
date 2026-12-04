# -*- coding: utf-8 -*-
"""Build the real document and report, per sheet, how far ink runs past the
content box.  The footer is excluded: it lives in the page's padding."""
import pymupdf
import build

TOP = 0.34 * 72          # @page top margin
BOXH = 735 - 14          # .page height minus its padding-bottom
LIMIT = TOP + BOXH       # absolute y content must not pass


def main():
    build.write()
    p = build.pdf()
    doc = pymupdf.open(p)
    print("sheets:", doc.page_count, " content must end by y%.1f" % LIMIT)
    for i, pg in enumerate(doc, 1):
        worst, what = 0.0, ""
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for sp in l["spans"]:
                    if abs(sp["size"] - 7.0) < 0.05:   # the footer rule itself
                        continue
                    if sp["bbox"][3] > worst:
                        worst, what = sp["bbox"][3], sp["text"][:46]
        over = worst - LIMIT
        flag = ("OK  %.0fpt spare" % -over) if over <= 0 else ("OVER by %.0fpt" % over)
        print("  sheet %d: ink ends y%.1f  %-18s  <- %s" % (i, worst, flag, what))

    doc.close()


if __name__ == "__main__":
    main()
