"""Refuse to start phase 1 until phase 2's style anchors are actually on disk.

Phase 1 attaches the phase-2 ghost renders through the chats' `setup_attach_if_present`. That key is
silent by design - if the files are not there the run simply proceeds without them, ChatGPT falls
back on the attached STRAIGHT-size anchor, and every pack picture comes back with a slim legging.
Nothing errors; you only find out when you look at thirteen finished images.

So check first.

    python tools/check_phase1_ready.py                      # uses plus_jobs.json
    python tools/check_phase1_ready.py --jobs <file>

Exit 0 = ready. Exit 1 = do not run phase 1 yet; the message says exactly which file is missing and
where it comes from.
"""
import json, os, sys

KIT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_BYTES = 20_000   # a real 1024-wide render; a stub or an error page is far smaller


def main():
    jobs_file = "plus_jobs.json"
    if "--jobs" in sys.argv:
        jobs_file = sys.argv[sys.argv.index("--jobs") + 1]
    path = jobs_file if os.path.isabs(jobs_file) else os.path.join(KIT_ROOT, jobs_file)
    if not os.path.exists(path):
        raise SystemExit("jobs file not found: " + path)
    data = json.load(open(path, encoding="utf-8"))

    wanted = []
    for c in data.get("chats", []):
        if str(c.get("phase")) != "1":
            continue
        for rel in c.get("setup_attach_if_present") or []:
            wanted.append((c.get("chat") or "?", rel))
    if not wanted:
        print("no phase-1 chat asks for a style anchor - nothing to check")
        return 0

    # which job produces each anchor, so a missing one can name its source
    produced = {j.get("final"): j.get("job") for j in data.get("jobs", []) if j.get("final")}

    bad = []
    seen = set()
    for chat, rel in wanted:
        if rel in seen:
            continue
        seen.add(rel)
        full = os.path.join(KIT_ROOT, rel.replace("/", os.sep))
        if not os.path.exists(full):
            bad.append((rel, "MISSING", produced.get(rel)))
        else:
            n = os.path.getsize(full)
            if n < MIN_BYTES:
                bad.append((rel, "only %d bytes - looks like a stub, not a render" % n, produced.get(rel)))
            else:
                print("  ok  %-56s %d bytes" % (rel, n))

    if not bad:
        print("\nphase 1 is ready: every style anchor is present.")
        return 0

    print("\nDO NOT RUN PHASE 1 YET.\n")
    for rel, why, job in bad:
        print("  %s\n      %s" % (rel, why))
        if job:
            print("      produced by phase-2 job %s" % job)
    print("""
These come out of the PHASE 2 run. Fix it one of two ways:

  a) you have already run phase 2 somewhere else - copy its outputs/plus/final/ folder into this
     folder, keeping the file names, then run this check again; or
  b) you have not run phase 2 yet - run the phase-2 zip first. It makes the clean product-only
     leggings every pack picture copies.

Do not just carry on. Without these, ChatGPT uses the straight-size anchor and quietly draws a slim
legging into all thirteen pack pictures.""")
    return 1


if __name__ == "__main__":
    sys.exit(main())
