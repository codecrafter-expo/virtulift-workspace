# Batch 2 de-branding — resume state

Written 2026-10-27, mid-run, so work can restart cleanly after a pause.
Branch `claude/remove-halara-videos-934527`.

## Scope

**Batch 2 = Kalodata ranks 21–65.** 45 ranks, **44 videos**. Rank 33
(`7572630361138597133`, @cuddlylittleb, $119.58k) is deleted from TikTok and
unrecoverable; no cached top-600 list goes past rank 65, so a rank-66
substitute needs a fresh Kalodata scrape. **Not yet reported to the owner.**

**Batch 1 = ranks 1–20**, already delivered in `renders/top20/`, being re-read
as a regression check on work that shipped.

Owner decisions in force:
- **Product names stay in** (Rumpalicious, Sew Cinch, Rumpy Lift). Only the
  Halara brand name and logos come out. `work/prodcuts.json` is costed but
  deliberately unapplied.
- Captions are **inpainted**, not retyped. All 8 caption masks `mode:"inpaint"`.
- Ranks 31, 44 and 63 are @vivianinvegas-family footage. The recorded refusal
  was **superseded 2026-10-21** — cleared for commercial Celeste use,
  owner-stated, no licence document on file. All three are processed normally.

## Review runs

### 1. `wf_f6d35158-2ad` — batch 2, garment band — **COMPLETE**

324 agents, 0 errors. 94 look chunks over 1,847 pages → 242 sightings → 230
verified → **143 confirmed, 87 rejected**, across 31 of the 44 videos.

12 sightings got no verifier in this run (ranks 31, 44, 45, 49 — the chunks the
old silent cap had truncated). They were moved into the bands run as `dropped:`
chunks and **all 12 are verified there: 9 real, 3 rejected.** Rank 31's chest
wordmark was rejected — it reads "NEW YORK", not Halara.

Script: `workflows/scripts/garment-mark-review-wf_6db8f694-971.js`
Journal: `subagents/workflows/wf_f6d35158-2ad/journal.jsonl`

### 2. `wf_92d307a4-947` — torso + wide + batch-1 re-sweep — **RUNNING**

**239 look chunks over 4,659 pages, plus 12 standalone verify agents** for the
dropped sightings. 108 page sets: 44 torso + 44 wide + 20 batch-1.

First attempt ended on the session usage limit: **175 agents done, 388 killed**
mid-flight (all wide chunks, most torso verifies, all batch-1 verifies).
Resumed 2026-10-27 as task **`w54xvgce1`** — same run id, so the 175 replay
from cache and only the killed agents re-run.

Keep that task id. Last time the run had to be abandoned rather than stopped
cleanly because `TaskStop` wants the task id, not the run id, and it was no
longer in context.

**No verify agents have started yet.** The concurrency cap is ~10 and the
scheduler is FIFO, so all 251 look agents queue ahead of any verify call. This
is scheduling, not a defect — verify drains after the looks. Do not "fix" it.

Unverified look output so far: batch-1 **112 sightings** (39 sure / 28 probable
/ 45 possible); torso **151 sightings** over 55 chunks.

Script: `workflows/scripts/bands-review.js`
Journal: `subagents/workflows/wf_92d307a4-947/journal.jsonl`

**If it died during the pause**, resume rather than restart — agents whose
(prompt, opts) are unchanged replay from cache, so the ~159 already done cost
nothing:

```
Workflow({scriptPath: '<session>/workflows/scripts/bands-review.js',
          resumeFromRunId: 'wf_92d307a4-947',
          args: <contents of scripts/batch2/state/bands_args.json>})
```

The Workflow tool does not persist args beside a run, so they were
**reconstructed and verified**: `scripts/batch2/bands_args.py` rebuilds them
from the pages on disk and the first review's journal, and the result
reproduces the original run exactly — 239 chunks, 4,659 pages, and all 12
dropped sighting labels matching the journal one for one. The output is saved
at `scripts/batch2/state/bands_args.json`.

Cards: torso `work/refband_torso.png` and garment `work/refcard2.png` are
confirmed from the prompts of agents that actually ran. `card_wide` is
`work/refwide.png` by design — calibrated on rank 41's packaging, not on the
small glyph that band cannot resolve — but no wide agent has run, so nothing
confirms it from the record. Nothing is cached for the wide band either way.

## The rule that must not regress

**Agents judge pictures; code computes coordinates.**

Measuring the verify agents' boxes against their own frames showed about half
unusable — the mark pinned to an edge, boxes 286 and 320px wide for a 20px
glyph, one with no mark in it at all. The agents see and describe the glyph
correctly; reading a box off a coordinate grid is where they break.

So the locate pass is: `cellzoom.py` draws an A1–H6 lattice → agent names a
cell → `cellzoom --cell=` redraws it with its own lattice → agent names a
sub-cell → `cellbox.resolve/snap` converts labels to pixels → `blobfollow`
tracks by blob identity → `boxcheck` sheet → agent says whether the drawn boxes
sit on the glyph. No number passes through an agent.

Three replacements failed their own tests before this settled, all caught by
drawing them, none by their own report:
- snapping to the nearest bright blob moved 3 boxes 200–460px onto a shoe, a
  chrome rail and a highlight
- chain ranking put a chrome rail above the real glyph
- the template tracker reported 101 of 101 frames while sitting on a pink
  garment edge from ~f218

`blobfollow` replaced the template tracker: it keys on what the mark *is*
(small, bright, compact, aspect ≤ 4), which a long bright edge fails however
bright it gets. Detection is top-hat, not mean+kσ — the threshold version found
or missed the same glyph depending on window size.

## Next steps, in order

1. **Let `wf_92d307a4-947` finish** (or resume it). It still owes 79 wide
   chunks, ~22 torso chunks, and every verify agent.
2. `merge_sightings.py OUT.json [journals...]` — harvests confirmed sightings
   from both journals, merges ranges within 12 frames. Last partial run:
   32 confirmed → 21 merged ranges over 9 videos.
3. Launch `workflows/scripts/locate-marks.js` with
   `args: {kalo, card: <refcard2.png>, sightings: <merged>}`. Written and
   syntax-checked, **not yet launched**.
4. ~~`paintlist.py` still seeds `movemask`~~ — **fixed 2026-10-27.** It now
   consumes checked `locate.py`/`blobfollow` tracks, gates on both `located`
   and `boxes_on_mark`, and **never** paints a frame the track did not cover;
   uncovered frames are reported for re-seeding instead. The line that did the
   damage was `frames.setdefault(f, m["box"])` over the whole reported range —
   one static disc on a mark that travels up to 270px, which is a stripe of
   destroyed fabric. Rank 44's own verifier had written the warning for it.
5. Render all 44 via `render_b2.py`, then `verify_b2.py` to convergence.
6. Build `BATCH2.md` from `batch2_prose.md` + `sheet.py`.
7. Commit and push.

## Running now (2026-10-27)

Three workflows in parallel. The concurrency cap is `min(16, cpus-2)` = **10
per workflow** on this 12-core machine, and it is PER WORKFLOW - queuing more
agents into one changes nothing, so the only way to go faster is more
workflows. Three gives 30 slots.

| task id | run id | what | size |
|---|---|---|---|
| `w54xvgce1` | `wf_92d307a4-947` | bands review (torso, wide, batch-1 re-sweep) | 239 chunks + verifies |
| ~~`wsl66f22t`~~ | `wf_7e23bb3a-db7` | locate shard 0 - **DONE** | 35 ranges, 21 claimed |
| ~~`wp10qj71f`~~ | `wf_9df62bb0-83f` | tail check - **DONE** | 40 tracks |
| `w1xyqjvtn` | `wf_8929ed79-fe2` | locate shard 1 (relaunched with fixed tools) | 42 ranges, 16 videos |

**Two workflows is this machine's ceiling, not three.** Three ran at 100% CPU
with RAM at 15.1 of 15.7 GB and 24 python processes - one step from swapping,
which would have been slower than running fewer and risked OOM failures that
waste the tokens already spent. Stopping shard 1 took it to 13.5 GB and 10
python processes. CPU stays at 100% either way, which at that RAM level is
honest utilisation rather than thrashing.

The reason agents are heavy here is that each one spawns cellzoom/locate, and
those load MediaPipe pose plus OpenCV per process. The agent-slot cap is not
the binding constraint on this box; memory is. Resume shard 1 with
`resumeFromRunId: wf_8929ed79-fe2` once the bands review finishes.

The locate shards are split BY VIDEO, deliberately: no video appears in both,
so two agents never decode the same file at once and two tracks can never
collide on a `<vid>_f<seed>.json` name. Seeds were checked for duplicates
first - there are none.

The locate pass runs on the garment band only (77 merged ranges from 152
confirmed sightings over 31 videos). That band is finished and final, so its
marks can be located now instead of after. Torso and wide confirms will need a
second locate pass when the bands review finishes.

Keep the task ids. `TaskStop` wants the task id, not the run id.

## Reading progress: run `scripts/batch2/status.py`, do not count agent starts

A workflow journal is append-only across resumes. An agent the usage limit
killed stays in it as a `started` with no result, and its replacement is a
second `started` with a different id. Counting starts therefore over-reports
the work left: the batch-1 verify stage looked like 173 tasks when it is 111,
because 62 of those starts are corpses from the run that died. That nearly went
into a progress report as real.

`status.py` counts DISTINCT LABELS instead, which are one per unit of work by
construction, and prints the dead starts separately so the discrepancy is
visible rather than silently absorbed.

## The pipeline, as it now stands

    sweep -> look -> verify -> merge -> locate -> TAIL CHECK -> paintlist -> render -> QC

**The tail check is not optional and not a one-off repair.** It is a second
reviewer, one per track, reading every page of the full check sheet with no
knowledge of the first verdict. On shard 0 it rejected 4 of the 21 tracks the
locate pass had claimed - and two of those are wrong in EVERY row, including
the rows the first reviewer saw and approved (#53 f00020 and f00760 are a
blown-out specular, not a glyph). Two people looking at the same picture
disagreed about 10% of the time, and the optimistic answer paints a disc into
clean fabric.

Run it for every locate shard:

    resheet.py work/resheet.json          # redraw full sheets, no recompute
    <launch tail-check.js with those tracks>
    paintlist.py LOCATED.json OUTDIR --tailcheck=work/tailcheck.json

paintlist refuses a track the tail check rejects outright and trims one it
rejects from a point onward (`trim_to`) rather than discarding it.

### Shard 0 outcome

35 ranges -> 21 tracks claimed -> 17 clean, 3 refused by the tail check, 1
trimmed. Paint written for 12 videos. **1419 reported frames have no checked
track covering them** and are deliberately left unpainted; they need re-seeding
inside those ranges, not a widened box. That re-seed pass is the next real
piece of work after shard 1.

## Review folder for the owner

`review/` — 255 evidence images plus `index.html`, `README.md` and two
`INDEX.md` tables. Deliberately **untracked** (45MB, regenerable).

- `batch2-garment/` — 143 **confirmed** marks over 31 videos
- `batch1-resweep/` — 112 **unverified** first-pass reports on delivered renders

Rebuild with `review_build.py <dir>` then `review_index.py <dir>` (both in the
session scratchpad, copied to `scripts/review/` in this repo).

Open question the owner is waiting on: **did a logo ship in batch 1?** Not
answerable yet. Spot check of rank 1 frame 3000 (reported "sure"): the
calibrated detector finds a compact 5×6px bright blob holding position across
32 frames, which is mark-like, but at 10× it shows no legible
butterfly-over-bar structure. Genuinely ambiguous — the queued verify agents
decide it. Several batch-1 reports are on **packaging** (polybags, mailers,
printed slips) rather than the garment; packaging was in batch 1's scope.

## Tooling notes

- Python: `C:/Users/keita/.venvs/video-edit/Scripts/python.exe`, always `-I`.
  `-I` implies `-P`, so every script needs `sys.path.insert(0, HERE)`.
- Scratchpad root: `.../741bef1c-4397-4618-8712-58664518e59a/scratchpad/kalo/`
- ffmpeg's expression parser gives up at ~101 `eq(n,N)` terms — use
  `between(n,lo,hi)` for ranges, chunk explicit frame lists at 20.
- Workflow scripts must be ASCII with no inner backticks.
- Kalodata session cookie lives at `kalo/cookie.txt`, outside the repo, never
  printed.

## Other open threads

- Forked session `local_2b1302c5-c98a-4ab4-924c-d12b65e364d6` ("Remove Halara
  mentions and logos from videos (fork)") finished a turn and is waiting on the
  owner. **Still not mentioned to them.**
- Offset re-sweep (stride 4, offset 2) on the garment band for videos reporting
  clean would give effective stride-2 coverage. Considered, not done.
