"""Write each variation's segment prompts out as plain text files to render from.

Editor notes are stripped. One author appended a POST NOTES block to a prompt,
and that block quoted a review count and a percentage - both forbidden on screen.
Passed to the model it would read as instruction, so anything from the marker
onward is cut here rather than relied on being ignored.

usage: ugc-extract-prompts.py <workflow_output.json> <out_dir>
"""
import io
import json
import os
import re
import sys

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
data = json.load(io.open(src, encoding="utf-8"))["result"]

MARK = re.compile(r"^(POST NOTES|PRODUCTION NOTES?|NOTES? FOR THE EDITOR|FOR THE EDITOR)",
                  re.I)
BANNED = ["REVIEWER FINDINGS", "80.9", "2,602", "59.99", "NOT APPLIED"]

for n, entry in enumerate(data, 1):
    for seg in entry["pkg"]["segments"]:
        text = seg["prompt"]
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if MARK.match(line.strip()):
                lines = lines[:i]
                break
        body = "\n".join(lines).rstrip() + "\n"

        leaks = [b for b in BANNED if b in body]
        path = os.path.join(out, "V%d-seg%d.txt" % (n, seg["index"]))
        io.open(path, "w", encoding="utf-8", newline="\n").write(body)
        print("  %-14s %6d chars  %ds  %s"
              % (os.path.basename(path), len(body), seg["duration_s"],
                 "clean" if not leaks else "*** LEAK: %s ***" % ", ".join(leaks)))
