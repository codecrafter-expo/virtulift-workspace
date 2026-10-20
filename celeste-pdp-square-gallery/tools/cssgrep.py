# -*- coding: utf-8 -*-
"""Print CSS rules whose selector matches a substring, from a (minified) liquid/css file."""
import re, sys

path, needles = sys.argv[1], sys.argv[2:]
txt = open(path, encoding="utf-8").read()
# split top-level-ish: naive but fine - find "selector{...}" pairs, keeping @media context
out = []
depth = 0
buf = ""
media = []
i = 0
while i < len(txt):
    c = txt[i]
    if c == "{":
        depth += 1
        if depth == 1 and buf.strip().startswith("@media"):
            media.append(buf.strip())
            buf = ""
            i += 1
            continue
        buf += c
    elif c == "}":
        depth -= 1
        if depth == 0:
            if media and buf.strip() == "":
                media.pop()
            else:
                rule = buf.strip() + "}"
                sel = rule.split("{")[0]
                if any(n in sel for n in needles):
                    out.append(("  ".join(media) + " >> " if media else "") + rule)
            buf = ""
            i += 1
            continue
        buf += c
    else:
        buf += c
    i += 1
for r in out:
    print(r)
    print("-" * 4)
