"""
Stage 4 - the text that ships alongside the file: readable script, chapter
markers taken from the real section timings, and a description block.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"

CHAPTERS = {
    "cold-open":      "The advice that keeps failing",
    "the-hormone":    "Insulin, and the lock on the fat cell",
    "hyperinsulinism": "Why the craving always comes back",
    "lipolysis":      "Ketosis is not ketoacidosis",
    "four-phases":    "The four phases almost nobody finishes",
    "half-measures":  "The half-measure that backfires",
    "bloodwork":      "The numbers that actually matter",
    "evidence":       "How well it has held up",
    "safety":         "Who should not do this",
    "close":          "The durable idea",
}


def ts(sec: float) -> str:
    m, s = divmod(int(sec), 60)
    return f"{m}:{s:02d}"


def main():
    spec = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
    tl = json.loads((OUT / "timeline.json").read_text(encoding="utf-8"))
    scenes = tl["scenes"]

    starts: dict[str, float] = {}
    for sc in scenes:
        starts.setdefault(sc["section"], sc["start"])

    # ---- readable script ---------------------------------------------------
    lines = [f"# {spec['title']}", f"_{spec['subtitle']}_", "",
             f"> {spec['disclaimer']}", "",
             f"Runtime {ts(tl['total'])} · {len(scenes)} scenes · "
             f"{len(tl['words'])} words", "", "---", ""]
    cur = None
    for sc in scenes:
        if sc["section"] != cur:
            cur = sc["section"]
            lines += ["", f"## {ts(starts[cur])} — {CHAPTERS.get(cur, cur)}", ""]
        lines.append(sc["text"])
        lines.append("")
    (OUT / "SCRIPT.md").write_text("\n".join(lines), encoding="utf-8")

    # ---- chapters + description -------------------------------------------
    chaps = [f"0:00 {CHAPTERS[list(starts)[0]]}"] + [
        f"{ts(t)} {CHAPTERS.get(n, n)}" for n, t in list(starts.items())[1:]]

    desc = f"""# Publishing pack

## Title options
1. What Dr. Atkins Actually Said (And Why Almost Everyone Gets It Wrong)
2. The Atkins Diet Explained Properly — In 9 Minutes
3. "Eat Less, Move More" Was Never A Mechanism — It Was A Scoreboard

## Description
For fifty years the official answer to obesity was eat less and move more.
Dr. Robert Atkins argued that answer was not merely incomplete — it was the
reason the advice kept failing, because it treats the body like a bank account
when the body is a chemistry set.

This is a plain-language walkthrough of the essential ideas in *Dr. Atkins' New
Diet Revolution*: the insulin mechanism the whole book rests on, the difference
between dietary ketosis and diabetic ketoacidosis, the four phases that are
almost always skipped, the two personal numbers the diet exists to find, the
half-measure that makes things worse, and an honest look at where the later
evidence backed him up and where it did not.

{spec['disclaimer']} Speak to your doctor before changing your diet,
especially if you take insulin, oral diabetes medication, diuretics or blood
pressure medication, or have kidney disease.

### Chapters
""" + "\n".join(chaps) + """

### Credits
All footage from Pexels under the Pexels License. Full source list in CREDITS.md.

### Tags
atkins diet, low carb, insulin resistance, ketosis, metabolic syndrome,
dr atkins new diet revolution, carbohydrate, weight loss science, net carbs,
book summary, nutrition explained
"""
    (OUT / "YOUTUBE.md").write_text(desc, encoding="utf-8")
    print("wrote out/SCRIPT.md and out/YOUTUBE.md")
    print("\nchapters:")
    for c in chaps:
        print("  " + c)


if __name__ == "__main__":
    main()
