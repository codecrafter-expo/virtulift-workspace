"""Compare a live AutoDS Variants dump against what the cascade says it should be.

    python check_live_mapping.py pack3 dumps/pack3.txt

The dump is one line per variant, `Colour|Size|ASIN`, scraped from the product's
Variants tab. This exists because "Completed" on an import job is a statement
about the job, not about the 56 rows it wrote - and the one mechanism that has
silently written wrong rows here was a UI that also reported success.
"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    product, path = sys.argv[1], sys.argv[2]
    exp = {(r["Colour"].strip(), r["SizeShown"].strip()): r
           for r in csv.DictReader(open(os.path.join(HERE, "AUTODS-TODO.csv"), encoding="utf-8"))
           if r["Product"] == product}
    live = [l.strip() for l in open(path, encoding="utf-8") if l.strip()]
    seen, wrong, unmapped = set(), [], []
    for line in live:
        c, s, a = line.split("|")
        e = exp.get((c, s))
        if not e:
            wrong.append(("UNEXPECTED", c, s, a, "-"))
            continue
        seen.add((c, s))
        if a == "NONE":
            unmapped.append((c, s, e["ASIN"]))
        elif a != e["ASIN"]:
            wrong.append(("WRONG", c, s, a, e["ASIN"]))
    missing = [k for k in exp if k not in seen]
    bad = [w for w in wrong if w[0] == "WRONG"]
    print("%-7s expected %3d   live %3d   correct %3d   wrong %d   unmapped %d   missing %d"
          % (product, len(exp), len(live), len(seen) - len(bad), len(bad),
             len(unmapped), len(missing)))
    for w in wrong[:8]:
        print("    %-11s %-40s %-4s live=%-12s want=%s" % w)
    for m in missing[:8]:
        print("    MISSING     %-40s %s" % m)
    subs = [(c, s) for (c, s) in seen if exp[(c, s)]["Note"]]
    print("    substitutions correctly mapped: %d" % len(subs))
    return 0 if (not bad and not missing and not unmapped) else 1


if __name__ == "__main__":
    sys.exit(main())
