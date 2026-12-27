"""Delete the dog-reel batch from Instagram, a day's ceiling at a time.

WHY THIS IS A WORKFLOW AND NOT A SCHEDULED TASK
556 dog reels went out on 2026-12-24 and were cancelled mid-run; what had
already published has to come down. Meta does not delete in bulk. Each
account has its own undocumented per-day deletion ceiling, and once it bites
it returns code 9 subcode 2207074 "maximum number of deletions allowed by the
Content Publishing API" with is_transient false -- nothing retries past it,
only the next day clears it. So the work is inherently spread over days, and
a job that only runs while a laptop is awake stretches that out indefinitely.

TWO LIMITS, NOT ONE. The per-account ceiling above is separate from the
app-wide "(#4) Application request limit reached", which IS transient and
hits every account at once. Both end the run for the account that saw them;
only the app-wide one is worth retrying the same day.

STATE LIVES ON THE STATE BRANCH, next to queue.json, for the same reason the
queue does: the run that deletes is not the run that records it, and losing
the record means deleting nothing on the next pass while burning the
ceiling. deleted_dog.json is keyed by remote_id and is the only thing that
decides what is left, so it is written every 25 deletions, not just at the
end.
"""
import collections, json, os, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scheduler import config  # noqa: E402
import requests  # noqa: E402

STATE = Path(__file__).resolve().parent.parent / "state"
VER = os.environ.get("CELESTE_GRAPH_VERSION") or "v21.0"
# Leave room inside the job's own timeout to still write state and push.
BUDGET_S = int(os.environ.get("DOG_CLEANUP_BUDGET_S") or 1500)
DRY = os.environ.get("DOG_CLEANUP_DRY_RUN") == "true"


def main() -> int:
    posted = json.loads((STATE / "posted_dog.json").read_text(encoding="utf-8"))
    dpath = STATE / "deleted_dog.json"
    done = json.loads(dpath.read_text(encoding="utf-8")) if dpath.exists() else {}
    rows = [x for x in posted if done.get(x["remote_id"]) != "deleted"]
    if not rows:
        print(f"nothing left: all {len(posted)} dog reels are already deleted")
        return 0

    byacct = collections.defaultdict(list)
    for x in rows:
        byacct[x["ig_username"]].append(x)
    print(f"{len(rows)} reels to delete across {len(byacct)} accounts"
          f"  (dry-run={DRY}, budget={BUDGET_S}s)", flush=True)

    tok = config.publish_token()
    started = time.time()
    capped, ok, ran_out = set(), 0, False

    # Round-robin so one account's ceiling never stalls the others.
    while True:
        live = [u for u in byacct if byacct[u] and u not in capped]
        if not live:
            break
        for un in list(live):
            if not byacct[un] or un in capped:
                continue
            if time.time() - started > BUDGET_S:
                ran_out = True
                break
            t = byacct[un].pop(0)
            mid = t["remote_id"]
            if DRY:
                ok += 1
                continue
            try:
                r = requests.delete(f"https://graph.facebook.com/{VER}/{mid}",
                                    params={"access_token": tok}, timeout=30)
                body = r.text
                if r.status_code == 200 and r.json().get("success"):
                    done[mid] = "deleted"; ok += 1
                elif "does not exist" in body:
                    # Already gone -- count it, it is not coming back.
                    done[mid] = "deleted"; ok += 1
                elif "maximum number of deletions" in body:
                    capped.add(un); byacct[un].insert(0, t)
                    print(f"   {un} hit its deletion ceiling, "
                          f"{len(byacct[un])} left", flush=True)
                else:
                    byacct[un].insert(0, t); capped.add(un)
                    print(f"   {un} stopped: {body[:110]}", flush=True)
            except Exception as e:  # noqa: BLE001
                byacct[un].insert(0, t); capped.add(un)
                print(f"   {un} error: {str(e)[:90]}", flush=True)
            if ok and ok % 25 == 0 and not DRY:
                dpath.write_text(json.dumps(done), encoding="utf-8")
                print(f"   deleted {ok} this run", flush=True)
            time.sleep(1.5)
        if ran_out:
            break

    if not DRY:
        dpath.write_text(json.dumps(done), encoding="utf-8")
    left = sum(len(v) for v in byacct.values())
    why = "ran out of time" if ran_out else "every account capped or empty"
    print(f"\nDONE this run: deleted {ok}, still remaining {left}  ({why})")
    for un, v in sorted(byacct.items()):
        if v:
            print(f"   {un:26} {len(v):>4} left "
                  f"({'capped' if un in capped else 'pending'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
