"""What the same pause rule produces on today / last 7d / lifetime.

Read-only. Operates on the kill_audit.json snapshot taken before any pausing,
so all 28 then-live ad sets are judged, not just the survivors.

The point of this is to show that the window IS the decision. An ad set with
lifetime purchases but none today reads as a failure on a today-only window -
the rule would pause the thing that is actually working.
"""
import io
import json
from pathlib import Path

HERE = Path(__file__).parent
MIN_CTR = 5.00
MAX_CPC = 3.00


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def verdict(m, link=False):
    ctrk, cpck = ("lctr", "lcpc") if link else ("ctr", "cpc")
    if m["imp"] == 0:
        return "nodata", "never delivered"
    if m["pur"] > 0:
        return "exempt", f"{m['pur']:.0f} purchase(s)"
    why = []
    if m["atc"] == 0:
        why.append("0 ATC")
    if m[cpck] > MAX_CPC:
        why.append(f"CPC ${m[cpck]:.2f}")
    if m[ctrk] < MIN_CTR:
        why.append(f"CTR {m[ctrk]:.2f}%")
    return ("pause", " + ".join(why)) if why else ("keep", "")


audit = json.load(io.open(HERE / "kill_audit.json", encoding="utf-8"))
W = (("today", "today"), ("d7", "last 7 days"), ("life", "LIFETIME"))

print(f"{len(audit)} ad sets that were live before any pausing\n")
print(f"{'window':<14} {'spend':>10} {'PAUSE':>6} {'keep':>5} {'exempt':>7} "
      f"{'nodata':>7}   budget paused")
for key, lbl in W:
    for link in (False, True):
        rows = [(r, verdict(r[key], link)) for r in audit]
        c = {k: 0 for k in ("pause", "keep", "exempt", "nodata")}
        bud = 0.0
        for r, (v, _) in rows:
            c[v] += 1
            if v == "pause":
                bud += r["budget"]
        sp = sum(r[key]["spend"] for r in audit)
        tag = f"{lbl} / link" if link else f"{lbl}"
        print(f"{tag:<14} ${sp:>9,.2f} {c['pause']:>6} {c['keep']:>5} "
              f"{c['exempt']:>7} {c['nodata']:>7}   -${bud:,.2f}/day")

print("\n" + "=" * 96)
print("WHAT A TODAY-ONLY WINDOW WOULD HAVE DONE TO THE EARNERS")
print("=" * 96)
print("Ad sets with LIFETIME purchases that today's data alone would have "
      "paused:\n")
hit = []
for r in audit:
    lv, _ = verdict(r["life"])
    tv, tw = verdict(r["today"])
    if lv == "exempt" and tv == "pause":
        hit.append((r, tw))
if not hit:
    print("  none")
for r, tw in sorted(hit, key=lambda x: -x[0]["life"]["spend"]):
    L, T = r["life"], r["today"]
    print(f"  ${r['budget']:>6.2f}/day  {sa(r['name'])[:44]:<46}")
    print(f"      lifetime: ${L['spend']:>7.2f}  {L['atc']:>3.0f} ATC  "
          f"{L['pur']:>2.0f} PUR  CTR {L['ctr']:.2f}%  CPC ${L['cpc']:.2f}")
    print(f"      today   : ${T['spend']:>7.2f}  {T['atc']:>3.0f} ATC  "
          f"{T['pur']:>2.0f} PUR  CTR {T['ctr']:.2f}%  CPC ${T['cpc']:.2f}"
          f"   -> would pause: {tw}")

lost = sum(r["life"]["pur"] for r, _ in hit)
print(f"\n{len(hit)} ad set(s), carrying {lost:.0f} lifetime purchases, "
      f"would have been switched off on a today-only read.")
