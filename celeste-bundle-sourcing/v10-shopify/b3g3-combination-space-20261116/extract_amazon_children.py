"""Extract every child ASIN and its colour/size from a SAVED Amazon listing page.

Amazon refuses automated access to its product pages, so this does not fetch anything.
Save the listing from a browser ("Webpage, HTML only") and pass the file:

    python -I extract_amazon_children.py <saved-page.html> [out.csv]

It reads the twister payload Amazon embeds in the page - dimensionValuesDisplayData,
which maps each child ASIN to its [colour, size] - the same structure the November 10
pack-routing research captured.
"""
import json, re, sys, csv, io, os

def extract(html):
    out = {}
    for key in ("dimensionValuesDisplayData", "asinVariationValues"):
        for m in re.finditer(r'"%s"\s*:\s*\{' % key, html):
            start = html.index("{", m.end() - 1)
            depth, i = 0, start
            while i < len(html):                      # walk to the matching brace
                if html[i] == "{": depth += 1
                elif html[i] == "}":
                    depth -= 1
                    if depth == 0: break
                i += 1
            try:
                blob = json.loads(html[start:i + 1])
            except Exception:
                continue
            for asin, val in blob.items():
                if not re.fullmatch(r"[A-Z0-9]{10}", asin): continue
                if isinstance(val, list):
                    vals = [str(v) for v in val]
                elif isinstance(val, dict):
                    vals = [str(val.get(k, "")) for k in ("color_name", "size_name", "fit_type")]
                    vals = [v for v in vals if v]
                else:
                    continue
                if vals: out.setdefault(asin, vals)
    return out

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 1
    path = sys.argv[1]
    html = io.open(path, encoding="utf-8", errors="replace").read()
    kids = extract(html)
    if not kids:
        print("No twister payload found in %s." % path)
        print("Re-save with 'Webpage, HTML only' (not 'Complete'), or send the .html as-is.")
        return 2
    width = max(len(v) for v in kids.values())
    hdr = ["ASIN"] + ["Dim%d" % (i + 1) for i in range(width)]
    rows = [[a] + v + [""] * (width - len(v)) for a, v in sorted(kids.items(), key=lambda x: x[1])]
    print("%d child ASINs found in %s\n" % (len(rows), os.path.basename(path)))
    for r in rows: print("  " + " | ".join(r))
    out = sys.argv[2] if len(sys.argv) > 2 else None
    if out:
        with io.open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
        print("\nWrote %s" % out)
    return 0

if __name__ == "__main__":
    sys.exit(main())
