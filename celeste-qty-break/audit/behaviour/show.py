"""Print a behaviour log as step-by-step diffs.  usage: python show.py tc3_m [--full]"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
name = sys.argv[1]
full = "--full" in sys.argv
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "behaviour", name + ".json"), encoding="utf-8"))
prev = {}
SKIP = {"t", "step", "extra"}
for s in d["steps"]:
    print("\n### %s  (t=%s)" % (s.get("step"), s.get("t")))
    for k, v in s.items():
        if k in SKIP:
            continue
        if full or prev.get(k) != v:
            print("   %-16s %s" % (k, json.dumps(v, ensure_ascii=False)[:300]))
    if s.get("extra"):
        for k, v in s["extra"].items():
            if isinstance(v, list):
                print("   + %-14s" % k)
                for x in v:
                    print("        ", json.dumps(x, ensure_ascii=False)[:200])
            else:
                print("   + %-14s %s" % (k, json.dumps(v, ensure_ascii=False)[:400]))
    prev = s
print("\nconsole (%d):" % len(d["console"]))
seen = set()
for c in d["console"]:
    key = c["text"][:90]
    if key in seen:
        continue
    seen.add(key)
    print("   ", c["t"], c["type"], c["text"][:200])
print("pageerrors:", d["pageerrors"])
print("requests:")
for r in d["requests"]:
    print("   ", r["t"], r["m"], r["u"][:150])
