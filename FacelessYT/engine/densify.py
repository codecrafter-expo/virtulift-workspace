"""
Density pass — turn lone icons on white into composed illustrations.

The reference channel almost never shows a bare icon: nearly every frame is a
stick figure DOING something, on a coloured ground band, with the object beside
them. A first-draft script written as `prop` beats reads as an icon slideshow
with narration over it, which is the single biggest visual gap from his format.

This rewrites `prop` beats into `scene` beats, choosing pose, expression, layout
and ground colour from the words actually being spoken, so the result varies
instead of stamping the same figure 150 times.

It also kills the bare-✕ habit: a naked cross negates without naming a subject,
so each one becomes a STRUCK version of whatever the passage is actually about.

    python densify.py ../projects/itch/script.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# what the narration is doing -> how the figure should look
# --------------------------------------------------------------------------

# Ordered: first match wins, so put the specific cues above the generic ones.
POSE_CUES: list[tuple[str, tuple[str, str]]] = [
    (r"\bscratch|scratching|rake|claw\b",            ("reach", "happy")),
    (r"\bitch|itchy|itches\b",                       ("reach", "worried")),
    (r"\bpain|painful|hurt|burn|sting|agony\b",      ("shrug", "angry")),
    (r"\brelief|relieve|better|soothe|calm|stops\b", ("stand", "happy")),
    (r"\bwrong|not |never|cannot|can't|fails?\b",    ("shrug", "sad")),
    (r"\bwhy|question|puzzle|mystery|wonder|how\b",  ("shrug", "surprised")),
    (r"\bsurprise|shock|turns out|actually|but\b",   ("stand", "surprised")),
    (r"\bwatch|watching|see|look|observe|video\b",   ("point", "neutral")),
    (r"\bthink|brain|decide|know|believe|mind\b",    ("point", "neutral")),
    (r"\bsleep|night|bed|rest|tired\b",              ("sit", "sad")),
    (r"\bfall|drop|collapse|crash\b",                ("fall", "surprised")),
    (r"\brun|fast|quick|speed|escape\b",             ("run", "surprised")),
    (r"\bwalk|go|move|travel|journey\b",             ("walk", "neutral")),
    (r"\bdoctor|patient|clinic|hospital|morphine\b", ("stand", "worried")),
    (r"\bmouse|mice|animal|experiment|lab\b",        ("point", "neutral")),
]
FALLBACK = [("stand", "neutral"), ("point", "neutral"), ("shrug", "neutral"),
            ("stand", "worried"), ("walk", "neutral")]

# Muted bands. Rotating these stops 90 consecutive scenes sharing one colour.
GROUNDS = ["green", "tan", "grey", "brown", "teal", "green", "tan", "grey"]

# Four layouts, cycled, so consecutive scenes never share a composition.
# `ps` is the prop scale: the object must carry roughly the same visual weight
# as the figure, or the frame reads as a person standing next to a stray icon.
LAYOUTS = [
    {"fx": 620,  "flip": False, "px": 1300, "py": 520, "ps": 2.8},
    {"fx": 1300, "flip": True,  "px": 620,  "py": 520, "ps": 2.8},
    {"fx": 640,  "flip": False, "px": 1290, "py": 430, "ps": 3.2},
    {"fx": 1290, "flip": True,  "px": 660,  "py": 470, "ps": 2.5},
]

# When a bare cross has no nearby subject to negate, fall back on topic.
KEYWORD_PROP = [
    (r"\bmorphine|opioid|drug|inject\b", "syringe"),
    (r"\bbrain|spinal|cord|central\b",   "brain"),
    (r"\bskin|epiderm|surface\b",        "skin"),
    (r"\bnerve|wire|line|signal|fibre|fiber\b", "wire"),
    (r"\bmouse|mice\b",                  "mouse"),
    (r"\bchilli|chili|capsaicin|pepper\b", "chili"),
    (r"\bpain|hurt\b",                   "bolt"),
    (r"\bheart|pulse\b",                 "heart"),
    (r"\btime|second|minute\b",          "clock"),
    (r"\bdna|gene|genetic\b",            "dna"),
]

DIAGRAM_PROPS = {"wire", "dna", "brain"}   # read best clean; leave them alone


def pick_pose(say: str, i: int) -> tuple[str, str]:
    s = say.lower()
    for pat, pf in POSE_CUES:
        if re.search(pat, s):
            return pf
    return FALLBACK[i % len(FALLBACK)]


def prop_names(scene: dict) -> list[str]:
    out = []
    for key in ("items", "props"):
        for it in scene.get(key) or []:
            n = it if isinstance(it, str) else it.get("name")
            if n:
                out.append(n)
    return out


def subject_for(beats: list[dict], i: int) -> str:
    """What is this passage about? Look back for a real object, then keywords."""
    for j in range(i - 1, max(-1, i - 5), -1):
        for n in prop_names(beats[j].get("scene", {})):
            if n not in ("cross", "check", "question"):
                return n
    s = beats[i]["say"].lower()
    for pat, name in KEYWORD_PROP:
        if re.search(pat, s):
            return name
    return "skin"


def densify(doc: dict) -> dict:
    beats = doc["beats"]
    converted = struck = 0
    layout_i = 0
    last_struck = None      # two identical struck frames in a row reads as a bug

    for i, b in enumerate(beats):
        sc = b["scene"]
        if sc.get("type") != "prop":
            continue
        items = sc.get("items") or []
        names = prop_names(sc)

        # 1. A bare ✕ or ✓ names nothing. Strike the actual subject instead.
        if names and all(n in ("cross", "check") for n in names):
            if "cross" in names:
                subj = subject_for(beats, i)
                if subj == last_struck:
                    s = beats[i]["say"].lower()
                    alt = next((nm for pat, nm in KEYWORD_PROP
                                if re.search(pat, s) and nm != subj), None)
                    subj = alt or ("skin" if subj != "skin" else "wire")
                last_struck = subj
                colour = next((it.get("color") for it in items
                               if isinstance(it, dict) and it.get("color")), "grey")
                b["scene"] = {"type": "prop",
                              "items": [{"name": subj, "color": colour,
                                         "scale": 3.0, "strike": True}]}
                struck += 1
            continue

        # 2. Leave the core diagram motifs clean, and keep every 4th other prop
        #    beat as a bare object so the cutting still has some rhythm.
        if any(n in DIAGRAM_PROPS for n in names) or i % 4 == 3:
            continue

        # 3. Everything else becomes a figure doing something, beside the object.
        lay = LAYOUTS[layout_i % len(LAYOUTS)]
        layout_i += 1
        pose, face = pick_pose(b["say"], i)
        props = []
        n_it = len(items)
        for k, it in enumerate(items):
            d = dict(it) if isinstance(it, dict) else {"name": it}
            if n_it == 1:
                d["scale"] = lay["ps"]
                d["x"], d["y"] = lay["px"], lay["py"]
            else:
                # Several objects: shrink and range them opposite the figure.
                d["scale"] = 1.9
                side = 1 if lay["fx"] < 960 else -1
                d["x"] = 960 + side * (330 + k * 300)
                d["y"] = 500
            props.append(d)
        b["scene"] = {
            "type": "scene",
            "ground": GROUNDS[(i // 7) % len(GROUNDS)],
            "figures": [{"x": lay["fx"], "pose": pose, "face": face, "flip": lay["flip"]}],
            "props": props,
        }
        converted += 1

    return {"converted": converted, "struck": struck}


if __name__ == "__main__":
    p = Path(sys.argv[1])
    doc = json.loads(p.read_text(encoding="utf-8"))
    before = sum(1 for b in doc["beats"]
                 if b["scene"].get("type") in ("stick", "scene"))
    stats = densify(doc)
    after = sum(1 for b in doc["beats"]
                if b["scene"].get("type") in ("stick", "scene"))
    n = len(doc["beats"])
    p.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{p.parent.name}: {stats['converted']} prop -> scene, {stats['struck']} bare cross -> struck subject")
    print(f"  beats with a figure: {before} ({100*before/n:.0f}%) -> {after} ({100*after/n:.0f}%)")
