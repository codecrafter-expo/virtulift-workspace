"""Round-trip: do the payloads tools/fix_cloned_size_chart.py proposes normalise cleanly, and would
the snippet render them without a length tab the product cannot sell?

Writes audit/data/sizechart/clone_fix_proposed.json so the owner can read the payloads themselves.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # audit/data/sizechart -> repo root
sys.path.insert(0, os.path.join(ROOT, "tools"))
import normalise_size_chart as N  # noqa: E402

env = dict(os.environ, PYTHONIOENCODING="utf-8")
raw = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "fix_cloned_size_chart.py"), "--json"],
                     capture_output=True, text=True, env=env, cwd=ROOT).stdout
start = raw.index("{\n")
proposed = json.loads(raw[start:])
with open(os.path.join(HERE, "clone_fix_proposed.json"), "w", encoding="utf-8") as f:
    json.dump(proposed, f, indent=1, ensure_ascii=False)

fail = 0
for name, payload in proposed.items():
    # flare and bootcut have NO Length product option
    canon = N.normalise(payload, sold_lengths=None, has_length_option=False,
                        size_order=["XS", "S", "M", "L", "XL"], fit_matrix=payload.get("fit_matrix"))
    print("=== %s" % name)
    print(N.summary(canon))
    checks = [
        ("exactly one length bucket", len(canon["lengths"]) == 1),
        ("no pills", canon["length_pills"] is False),
        ("every size has body data", len(N.visible_rows(canon, "body", canon["default_length"])) == 5),
        ("every size has garment data", len(N.visible_rows(canon, "product", canon["default_length"])) == 5),
        ("model line survives the string-title dialect", bool(canon["model"] and canon["model"]["line"]["in"])),
        ("how-to-measure copy survives", bool(canon["measure"])),
        ("no unmatched sold length", not canon["unmatched_sold_lengths"]),
    ]
    if name == "boot":
        ins = set(r["by_length"][canon["default_length"]]["inseam"]["in"] for r in canon["product"]["rows"])
        outs = [r["by_length"][canon["default_length"]]["outseam"]["in"] for r in canon["product"]["rows"]]
        checks += [("bootcut inseam is the sourced 31 in", ins == {"31"}),
                   ("bootcut outseams grow 40 -> 42 in", outs == ["40", "40.5", "41", "41.5", "42"]),
                   ("all 7 ladders present", len(canon["countries"]) == 7)]
    else:
        checks += [("flare keeps its 4 ladders", len(canon["countries"]) == 4),
                   ("flare EU corrected", [r["country"]["EU"] for r in canon["body"]["rows"]]
                    == ["32 - 34", "34-36", "38-40", "42-44", "46"])]
    for label, cond in checks:
        print("  %s %s" % ("PASS" if cond else "FAIL", label))
        if not cond:
            fail += 1
print("\n%s" % ("ALL PASS" if not fail else "%d FAILED" % fail))
sys.exit(1 if fail else 0)
