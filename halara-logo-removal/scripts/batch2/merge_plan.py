"""Assemble the final batch-2 plan: cuts, caption masks, tracked marks.

Kept separate from the tools that produced each part, so the plan can be rebuilt
from its inputs and each entry still says where it came from and why. Three
sources:

  cuts        spoken brand mentions, from the aligned transcript
  captions    brand words burned into the picture, box fitted by re-reading
  tracked     marks printed on something that moves, as keyframes

Every mask carries its own 'why'. A plan that only carries coordinates is
unreviewable six months from now, and this one has already been wrong once -
the caption list was typed by hand and missed a whole video.

Usage: merge_plan.py OUT.json
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")

TRACKED = {
    "7573113474851589390": ("move/r41_final.json", "rank 41: Halara packaging, mirrored, hand-held"),
    "7455499514678381870": ("move/r53.json", "rank 53: Halara size label held to camera"),
    "7565727248020409614": ("move/r65_final.json", "rank 65: Halara packaging, hand-held"),
}


def main(outp):
    plan = json.load(open(os.path.join(HERE, "plan2.json")))
    # captions the hand-written list missed
    extra = os.path.join(W, "cap53_fit.json")
    if os.path.exists(extra):
        for vid, lst in json.load(open(extra)).items():
            ent = plan.setdefault(vid, {})
            if not isinstance(ent, dict):
                continue
            ent.setdefault("masks", [])
            for m in lst:
                m = dict(m)
                m["decided"] = "owner chose inpaint 2026-10-27"
                m["source"] = "cap53.py - re-derived from the reader's own output after " \
                              "the hand-written job list was found incomplete"
                ent["masks"].append(m)
            print("  %s: +%d caption mask(s) (was missing from the plan entirely)"
                  % (vid, len(lst)))
    for vid, (rel, note) in TRACKED.items():
        p = os.path.join(W, rel)
        if not os.path.exists(p):
            print("  %s: MISSING %s" % (vid, rel))
            continue
        rec = json.load(open(p))
        ent = plan.setdefault(vid, {})
        if not isinstance(ent, dict):
            continue
        ent.setdefault("masks", [])
        rec = dict(rec)
        rec["note"] = note
        ent["masks"].append(rec)
        print("  %s: +tracked mask f%d-%d, %d keyframes  (%s)"
              % (vid, rec["f0"], rec["f1"], len(rec["keyframes"]), note))
    nm = sum(len(v.get("masks") or []) for v in plan.values() if isinstance(v, dict))
    nc = sum(len(v.get("cuts") or []) for v in plan.values() if isinstance(v, dict))
    vids = [k for k, v in plan.items() if isinstance(v, dict)]
    plan["_note"] = ("batch 2 (Kalodata ranks 21-65). %d videos, %d cut window(s), "
                     "%d mask(s). Captions are inpainted by the owner's decision of "
                     "2026-10-27." % (len(vids), nc, nm))
    json.dump(plan, open(outp, "w"), indent=1)
    print("wrote %s: %d videos, %d cuts, %d masks" % (outp, len(vids), nc, nm))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "plan2_final.json"))
