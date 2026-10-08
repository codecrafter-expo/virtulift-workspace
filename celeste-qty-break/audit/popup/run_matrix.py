"""Run p10_measure.py pairs: one TC + one Celeste at a time (different hosts), pairs sequential."""
import subprocess, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(os.path.dirname(HERE), "data", "popup")
PAIRS = [a.split("+") for a in sys.argv[1:]]   # e.g. "tc6:d+us:m375:3,6"
env = dict(os.environ, PYTHONIOENCODING="utf-8")
for pair in PAIRS:
    procs = []
    for job in pair:
        parts = job.split(":")
        log = open(os.path.join(LOGS, "run_%s.log" % "_".join(parts[:2])), "w", encoding="utf-8")
        procs.append((job, subprocess.Popen([sys.executable, os.path.join(HERE, "p10_measure.py")] + parts, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=HERE), log))
    t0 = time.time()
    for job, p, log in procs:
        try:
            p.wait(timeout=600)
        except subprocess.TimeoutExpired:
            p.kill()
        log.close()
        print(job, "exit", p.returncode, "%.0fs" % (time.time() - t0), flush=True)
