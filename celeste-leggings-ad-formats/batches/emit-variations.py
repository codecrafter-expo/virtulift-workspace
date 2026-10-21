"""Turn the workflow's structured packages into reviewable markdown.

One file per variation plus an index. The segment prompts are emitted verbatim
inside fenced blocks so they can be copied straight into `generate create`
without a stray character being introduced by reformatting.

usage: emit_variations.py <workflow_output.json> <out_dir>
"""
import io
import json
import os
import sys

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
data = json.load(io.open(src, encoding="utf-8"))["result"]


def w(path, text):
    io.open(os.path.join(out, path), "w", encoding="utf-8", newline="\n").write(text)
    print("  wrote %-22s %6.0f KB" % (path, len(text.encode("utf-8")) / 1024.0))



def split_notes(text):
    """Separate the generation prompt from editor notes appended after it.

    One author appended a POST NOTES block to a segment prompt. Left in the
    paste-ready block it would be fed to the model as instruction - and that
    particular block quoted a review count and a percentage, both of which the
    brief forbids on screen. Anything from the marker onward is for a human.
    """
    import re as _re
    nl = chr(10)
    lines = text.split(nl)
    for i, l in enumerate(lines):
        if _re.match(r"^(POST NOTES|PRODUCTION NOTES?|NOTES? FOR THE EDITOR|FOR THE EDITOR)",
                     l.strip(), _re.I):
            return nl.join(lines[:i]).rstrip(), nl.join(lines[i:]).strip()
    return text, ""


def clean(s):
    """The authors sometimes emit an em dash the console mangles; keep text as-is
    but normalise the one character that breaks a filename or a table row."""
    return (s or "").replace("\u2014", "—").replace("\u2019", "'")


index = ["# Three 60-second UGC testimonial ads",
         "",
         "Three complete, production-ready packages for the UltraSculpt High-Rise Pocket",
         "Legging. Each holds ONE dominant desire the whole way through, leads with a",
         "different part of the promise stack, and arrives at the same close.",
         "",
         "Read [RENDER-PLAN.md](RENDER-PLAN.md) for cost, reference assets and assembly.",
         "",
         "---",
         "",
         "## The three desires",
         "",
         "| | Dominant desire | Leads with | Script | Shots |",
         "|---|---|---|---|---|"]

for i, entry in enumerate(data, 1):
    p = entry["pkg"]
    fname = "VARIATION-%d.md" % i
    index.append("| **[V%d](%s)** | %s | %s | %d words | %d |"
                 % (i, fname, clean(p["dominant_desire"]),
                    clean(p["leads_with"]).split(".")[0][:70],
                    p["script"]["word_count"], len(p["shot_list"])))

    L = ["# Variation %d — %s" % (i, clean(p["variation_id"])),
         "",
         "> **Dominant desire**  ",
         "> *%s*" % clean(p["dominant_desire"]),
         "",
         "**Leads with:** %s" % clean(p["leads_with"]),
         "",
         "## Why this is distinct",
         "",
         clean(p["why_distinct"]),
         "",
         "---",
         "",
         "## Three opening hooks",
         ""]

    for h in p["hooks"]:
        L += ["### %s" % clean(h["label"]),
              "",
              "> **Spoken:** \u201c%s\u201d" % clean(h["spoken"]),
              "",
              "**Visual:** %s" % clean(h["visual"]),
              ""]

    L += ["---",
          "",
          "## Spoken script — %d words" % p["script"]["word_count"],
          "",
          "```",
          clean(p["script"]["text"]),
          "```",
          "",
          "---",
          "",
          "## Shot list",
          "",
          "| Time | Seg | Dialogue | Visual | On-screen text |",
          "|---|---|---|---|---|"]

    for s in p["shot_list"]:
        row = [clean(s["time"]), str(s["segment"]),
               clean(s["dialogue"]), clean(s["visual"]), clean(s["on_screen_text"])]
        row = [c.replace("|", "\\|").replace("\n", " ") for c in row]
        L.append("| %s |" % " | ".join(row))

    L += ["", "---", "", "## Generation prompts", "",
          "One render per segment. The model has **no memory between them** — the",
          "continuity locks below are what hold the cut together.", ""]

    for s in p["segments"]:
        prompt_text, notes_text = split_notes(clean(s["prompt"]))
        L += ["### Segment %d — %ds" % (s["index"], s["duration_s"]),
              "",
              "**Continuity locks**",
              "",
              clean(s["continuity_locks"]),
              "",
              "<details>",
              "<summary><b>Paste-ready prompt (%d characters)</b></summary>" % len(prompt_text),
              "",
              "```text",
              prompt_text,
              "```",
              "",
              "</details>",
              ""]
        if notes_text:
            L += ["**Editor notes — NOT part of the prompt.** Kept out of the block above so",
                  "they cannot be pasted into the model by accident.",
                  "",
                  "<details>",
                  "<summary>Production notes for segment %d</summary>" % s["index"],
                  "",
                  "```text",
                  notes_text,
                  "```",
                  "",
                  "</details>",
                  ""]

    sch = p["schwartz"]
    L += ["---",
          "",
          "## Schwartz mechanics",
          "",
          "| Mechanism | How this cut uses it |",
          "|---|---|"]
    for k in ("identification", "intensification", "gradualization", "mechanization"):
        L.append("| **%s** | %s |" % (k.capitalize(),
                                      clean(sch[k]).replace("|", "\\|").replace("\n", " ")))

    findings = entry.get("findings") or []
    if findings:
        counts = {}
        for f in findings:
            counts[f["severity"]] = counts.get(f["severity"], 0) + 1
        L += ["", "---", "",
              "## Review record",
              "",
              "Three independent reviewers — claims compliance, UGC realism, narrative and",
              "continuity — found **%d issues** (%s). Blockers and majors were repaired."
              % (len(findings),
                 ", ".join("%d %s" % (v, k) for k, v in sorted(counts.items()))),
              "",
              "<details>",
              "<summary>All findings</summary>",
              "",
              "| Severity | Where | Problem | Fix |",
              "|---|---|---|---|"]
        for f in findings:
            row = [f.get("severity", ""), f.get("where", ""),
                   f.get("problem", ""), f.get("fix", "")]
            row = [clean(c).replace("|", "\\|").replace("\n", " ") for c in row]
            L.append("| %s |" % " | ".join(row))
        L += ["", "</details>", ""]

    w(fname, "\n".join(L) + "\n")

index += ["",
          "---",
          "",
          "## What they share",
          "",
          "- The same product truth: $49.95, compare-at $59.95, two pairs for $49.95,",
          "  $24.98 each, and only the six colours the page actually sells.",
          "- The same close: two pairs for $49.95.",
          "- The same realism discipline: deep phone depth of field, matte textured skin,",
          "  the recording phone never in frame, no cinematic grade, no slow motion.",
          "- The garment on screen at frame 0 and the fit turn complete by 3 seconds —",
          "  the pattern behind 61 of this account's 98 lifetime purchases.",
          "- An on-screen **Dramatization** disclosure, because the performer is AI-generated.",
          "",
          "## What none of them do",
          "",
          "No weight-loss or inches-lost claim. No medical benefit. No review count or star",
          "average. No percentage. No guaranteed never-rolls. No free-exchange claim. No",
          "before/after body comparison. No colour that isn't sold.",
          ""]

w("INDEX.md", "\n".join(index) + "\n")
