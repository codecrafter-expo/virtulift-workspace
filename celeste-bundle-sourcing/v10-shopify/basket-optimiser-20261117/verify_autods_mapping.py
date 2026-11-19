"""Check an AutoDS Variants tab against what the catalogue says it should be.

    python verify_autods_mapping.py mirror autods-dumps/mirror.txt
    python verify_autods_mapping.py pack2  autods-dumps/pack2.txt

Dump the page text of the product's Variants tab into a file, then run this. It
reports every variant whose mapped ASIN is not the one the owner's cascade
resolves, every variant with no ASIN at all, and every expected variant the dump
does not contain.

Why this exists
---------------
The AutoDS mapping UI has silently committed selections to the WRONG ROW before:
on 2026-11-18 a run of 30 produced six wrong ASINs and ten empty ones while the
UI reported success throughout. A mapping is not done because the UI said so; it
is done when it reads back correct.

It also catches the subtler error. Where a 3XL variant must map to an XX-Large
ASIN, the AutoDS search will happily offer the 3XL listing for that colour, and
picking it looks right in the UI and is wrong. Only a comparison against the
catalogue catches that, because both are plausible ASINs for "Carbon 3XL".

Reading the dump
----------------
Rows in the Variants tab look like:

    Color: Black, Size: XS
    MAPPED | Buy ID: B0CBS1RSBD | Price: $7.99

so colour/size and the ASIN are parsed independently and paired by order of
appearance, which is exactly how a row-drift bug shows up: the pairing goes out
of step and every later row is wrong by one.
"""
import csv, os, re, sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
TODO = os.path.join(HERE, "AUTODS-TODO.csv")

SIZES = ["XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL"]
# The band names AutoDS may still be showing if the product was never refreshed.
BAND_TO_SIZE = {"Small-Medium": "XS", "Large-X-Large": "L", "XX-Large": "2XL",
                "3X-Large": "3XL", "4X-Large": "4XL",
                "Small": "XS", "Medium": "M", "Large": "L", "X-Large": "XL"}


def expected(product):
    out = OrderedDict()
    with open(TODO, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["Product"] == product:
                out[(r["Colour"].strip(), r["SizeShown"].strip())] = r
    return out


def parse_dump(text):
    """[(colour, size, asin_or_None)] in the order the page lists them."""
    rows = []
    pending = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"^Color:\s*(.+?),\s*Size:\s*(.+?)\s*$", line)
        if m:
            if pending:
                rows.append((pending[0], pending[1], None))
            pending = (m.group(1).strip(), m.group(2).strip())
            continue
        if pending:
            a = re.search(r"\b(B0[A-Z0-9]{8})\b", line)
            if a:
                rows.append((pending[0], pending[1], a.group(1)))
                pending = None
            elif re.search(r"Add Product|N/A", line):
                rows.append((pending[0], pending[1], None))
                pending = None
    if pending:
        rows.append((pending[0], pending[1], None))
    return rows


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    product, path = sys.argv[1], sys.argv[2]
    exp = expected(product)
    rows = parse_dump(open(path, encoding="utf-8", errors="replace").read())

    print("product        : %s" % product)
    print("expected       : %d variants" % len(exp))
    print("found in dump  : %d rows" % len(rows))
    print("")

    seen, wrong, empty, unknown = set(), [], [], []
    for colour, size, asin in rows:
        key = (colour, BAND_TO_SIZE.get(size, size))
        e = exp.get(key)
        if not e:
            unknown.append((colour, size, asin))
            continue
        seen.add(key)
        if not asin:
            empty.append((colour, size, e["ASIN"]))
        elif asin != e["ASIN"]:
            wrong.append((colour, size, asin, e["ASIN"], e["Note"]))

    missing = [k for k in exp if k not in seen]

    if wrong:
        print("WRONG ASIN (%d) - these would buy the wrong garment:" % len(wrong))
        for c, s, got, want, note in wrong:
            print("   %-34s %-4s  has %-12s should be %-12s %s"
                  % (c[:34], s, got, want, note))
        print("")
    if empty:
        print("NOT MAPPED (%d) - an order for these cannot be bought:" % len(empty))
        for c, s, want in empty:
            print("   %-34s %-4s  needs %s" % (c[:34], s, want))
        print("")
    if missing:
        print("MISSING FROM AUTODS (%d) - the variant exists in Shopify but AutoDS"
              " has not imported it:" % len(missing))
        for c, s in missing[:40]:
            print("   %-34s %s" % (c[:34], s))
        if len(missing) > 40:
            print("   ... and %d more" % (len(missing) - 40))
        print("")
    if unknown:
        print("IN AUTODS BUT NOT EXPECTED (%d) - stale rows, usually a size band"
              " that no longer exists:" % len(unknown))
        for c, s, a in unknown[:20]:
            print("   %-34s %-14s %s" % (c[:34], s, a or "-"))
        print("")

    ok = len(seen) - len(wrong) - len(empty)
    print("-" * 66)
    print("correct %d / %d expected   (wrong %d, unmapped %d, missing %d, stale %d)"
          % (ok, len(exp), len(wrong), len(empty), len(missing), len(unknown)))
    return 0 if (not wrong and not empty and not missing) else 1


if __name__ == "__main__":
    sys.exit(main())
