"""Manage named pipeline runs (attempts). Each run is its own data/output/logs
workspace under runs/<name>/; config/ and images/ are shared.

  python runs.py list                 # list runs (* = active) with counts
  python runs.py show                 # active run + resolved paths
  python runs.py new <name> [--from X] # create a run (optionally branch data from X) and switch to it
  python runs.py use <name>           # switch the active run
  python runs.py path                 # print active run's data/output dirs

Switching the active run affects every other script (they resolve paths from it).
You can also override per-command without switching:  HALARA_RUN=<name> python build_import.py
"""
import sys
import halara_common as hc


def _counts(run):
    d = hc.RUNS / run / "data"
    prods = hc.read_json(d / "halara-products.json", default={}) or {}
    n_prod = len(prods) if isinstance(prods, dict) else len(prods)
    n_rev = len(list((d / "reviews").glob("*.json"))) if (d / "reviews").exists() else 0
    o = hc.RUNS / run / "output"
    xls = len(list(o.glob("*.xlsx"))) + len(list(o.glob("**/*.xlsx"))) if o.exists() else 0
    return n_prod, n_rev, xls


def cmd_list():
    active = hc.active_run_name()
    runs = hc.list_runs() or ["main"]
    print("%-3s %-20s %10s %10s %8s" % ("", "run", "products", "reviews", "xlsx"))
    for r in runs:
        p, rv, x = _counts(r)
        print("%-3s %-20s %10d %10d %8d" % ("*" if r == active else " ", r, p, rv, x))
    print("\nactive run: %s   (HALARA_RUN overrides; or `python runs.py use <name>`)" % active)


def cmd_show():
    print("active run :", hc.RUN)
    print("data       :", hc.DATA)
    print("output     :", hc.OUTPUT)
    print("logs       :", hc.LOGS)
    print("config     :", hc.CONFIG, "(shared)")
    print("images     :", hc.images_root(), "(shared)")


def cmd_new(argv):
    if not argv:
        print("usage: python runs.py new <name> [--from <existing>]"); return 2
    name = argv[0]
    branch = argv[argv.index("--from") + 1] if "--from" in argv else None
    try:
        dest = hc.create_run(name, branch_from=branch)
    except FileExistsError as e:
        print("ERROR:", e); return 1
    hc.set_active_run(name)
    print("created run '%s'%s and set active." %
          (name, (" (branched data from '%s')" % branch) if branch else ""))
    print("path:", dest)
    return 0


def cmd_use(argv):
    if not argv:
        print("usage: python runs.py use <name>"); return 2
    name = argv[0]
    if name not in hc.list_runs():
        print("ERROR: run '%s' does not exist. Existing: %s" % (name, hc.list_runs()))
        return 1
    hc.set_active_run(name)
    print("active run -> %s" % name)
    return 0


def main(argv):
    if not argv:
        cmd_list(); return 0
    cmd, rest = argv[0], argv[1:]
    if cmd in ("list", "ls"):
        cmd_list(); return 0
    if cmd == "show":
        cmd_show(); return 0
    if cmd == "new":
        return cmd_new(rest)
    if cmd == "use":
        return cmd_use(rest)
    if cmd == "path":
        print(hc.DATA); print(hc.OUTPUT); return 0
    print("unknown command:", cmd); print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
