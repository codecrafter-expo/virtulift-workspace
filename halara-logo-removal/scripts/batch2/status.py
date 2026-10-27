"""Where every review run actually stands, counted so the numbers mean something.

A journal is append-only across resumes, so an agent the usage limit killed
stays in it as a "started" with no result and its replacement is a second
"started" with a different id. Counting starts therefore over-reports the work:
the batch-1 verify stage looked like 173 tasks when it is 111, because 62 of
those starts are corpses from the run that died. That nearly went into a report
to the owner as real progress.

So nothing here counts agent starts. It counts DISTINCT labels, which are one
per unit of work by construction - a chunk, a sighting, a track.

Usage: status.py
"""
import os, sys, json, collections

SESS = ("C:/Users/keita/.claude/projects/"
        "C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/"
        "741bef1c-4397-4618-8712-58664518e59a/subagents/workflows")

RUNS = [
    ("garment review (batch 2)", "wf_f6d35158-2ad"),
    ("bands review",             "wf_92d307a4-947"),
    ("locate shard 0",           "wf_7e23bb3a-db7"),
    ("locate shard 1",           "wf_8929ed79-fe2"),
    ("tail check (shard 0)",     "wf_9df62bb0-83f"),
    ("tail check (shard 1)",     "wf_76d527aa-72f"),
]


def read(run):
    p = os.path.join(SESS, run, "journal.jsonl")
    lab, res = {}, {}
    if not os.path.exists(p):
        return None, None
    for ln in open(p, encoding="utf-8"):
        try:
            d = json.loads(ln)
        except Exception:
            continue
        if d.get("type") == "started":
            lab[d["agentId"]] = d.get("label", "")
        elif d.get("type") == "result":
            res[d["agentId"]] = d.get("result")
    return lab, res


def kind_of(l):
    if l.startswith("verify:"):
        rest = l.split(":", 1)[1]
        return "verify/" + (rest.split("#")[0] if "#" in rest else "?")
    return l.split(":")[0]


def main():
    for name, run in RUNS:
        lab, res = read(run)
        if lab is None:
            print("%-26s  no journal" % name)
            continue
        by = collections.defaultdict(lambda: [set(), set()])
        for a, l in lab.items():
            k = kind_of(l)
            by[k][0].add(l)
            if a in res:
                by[k][1].add(l)
        tot = sum(len(v[0]) for v in by.values())
        dn = sum(len(v[1]) for v in by.values())
        zombies = len([a for a in lab if a not in res]) - (tot - dn)
        print("%-26s  %d/%d done%s"
              % (name, dn, tot,
                 "   (+%d dead start(s) from a killed run, not counted)" % zombies
                 if zombies > 0 else ""))
        for k in sorted(by):
            s, d = by[k]
            if len(s) == len(d):
                continue
            print("      %-16s %d/%d" % (k, len(d), len(s)))

    # the one number the owner is waiting on
    lab, res = read("wf_92d307a4-947")
    if lab:
        real = rej = 0
        ranks = collections.Counter()
        for a, l in lab.items():
            if not l.startswith("verify:garment#") or a not in res:
                continue
            r = res[a]
            if not isinstance(r, dict):
                continue
            if r.get("real"):
                real += 1
                ranks[int(l.split("#")[1].split("@")[0])] += 1
            else:
                rej += 1
        seen = {l for a, l in lab.items() if l.startswith("verify:garment#")}
        print()
        print("BATCH 1, renders already delivered:")
        print("  %d of %d sighting(s) judged - %d CONFIRMED unremoved, %d rejected"
              % (real + rej, len(seen), real, rej))
        print("  affected videos so far: %d of 20  %s"
              % (len(ranks), dict(sorted(ranks.items()))))


if __name__ == "__main__":
    main()
