"""Build the font-study specs from TC's inventories: every distinct (rendered string, size, face, spacing, numerics)."""
import json, os, collections
from labels import tc_label, face, rendered, load, visible, sid, EMOJI, D

specs = collections.OrderedDict()
unlabeled = collections.Counter()
for site in ("tc1", "tc3", "tc6"):
    for vp in ("m", "d"):
        d = load("tc", site, vp)
        for st, items in d["states"].items():
            for o in items:
                if not visible(o) or o.get("tag") == "select":
                    continue
                t = o["text"]
                if EMOJI.match(t) or t in ("✎",):
                    continue
                lab = tc_label(o)
                if lab is None:
                    unlabeled[(o["root"], o["path"][-80:], t[:20])] += 1
                    continue
                fw = face(o)
                ls = o["letterSpacing"] if o["letterSpacing"] != "normal" else "0px"
                txt = rendered(t, o["textTransform"])
                key = sid(txt, o["fontSize"], fw, ls, o["fontFeatureSettings"], o["fontVariantNumeric"])
                s = specs.get(key)
                if not s:
                    s = specs[key] = {"id": key, "text": txt, "fs": o["fontSize"], "fw": fw, "ls": ls,
                                      "ffs": o["fontFeatureSettings"], "fvn": o["fontVariantNumeric"], "kern": o["fontKerning"],
                                      "labels": [], "vps": [], "tw_inv": []}
                if lab not in s["labels"]:
                    s["labels"].append(lab)
                if vp not in s["vps"]:
                    s["vps"].append(vp)
                s["tw_inv"].append(o["tw"])
out = list(specs.values())
json.dump(out, open(os.path.join(D, "tc_specs.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(out), "specs")
for s in out:
    print("%-26s %-5s %s ls=%-6s %-34s %s" % (s["text"][:26], s["fs"], s["fw"], s["ls"], ",".join(s["labels"])[:34], s["vps"]))
print("UNLABELED:")
for k, v in unlabeled.most_common(40):
    print(v, k)
