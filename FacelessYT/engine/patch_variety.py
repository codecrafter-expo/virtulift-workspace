"""
One-off script surgery: kill the bare-tick/bare-cross filler.

A lone red X on white negates without naming its subject, and it was 13-16% of
every video. Every one becomes either a struck version of the thing being
denied, or a concrete prop. Run once per script, then rebuild with --clean.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
VALID = {"bolt", "brain", "building", "car", "check", "clock", "cross", "dna", "gecko",
         "heart", "muscle", "question", "radiation", "skull", "spider", "syringe",
         "web", "weight"}
COLORS = {"red", "blue", "yellow", "green", "brown", "tan", "teal", "pink", "grey"}
ALIAS = {"flask": "syringe", "chip": "brain"}          # props that never existed

# Hand-authored replacements for video 1, keyed by beat index.
# (prop, colour, strike?) — chosen so the picture states the actual claim.
V1 = {
    11: ("spider", "red", True),      21: ("spider", "brown", True),
    35: ("dna", "red", False),        38: ("muscle", "grey", True),
    56: ("syringe", "red", True),     67: ("dna", "red", False),
    68: ("dna", "green", False),      70: ("dna", "red", True),
    73: ("brain", "grey", True),      77: ("web", "grey", True),
    79: ("car", "grey", True),        85: ("dna", "green", False),
    90: ("dna", "red", True),         94: ("muscle", "grey", True),
    101: ("syringe", "blue", False),  103: ("dna", "blue", False),
    105: ("syringe", "green", False), 110: ("brain", "grey", True),
    113: ("dna", "red", True),        120: ("dna", "red", True),
    123: ("bolt", "grey", True),      129: ("web", "green", False),
    131: ("dna", "green", False),     139: ("building", "grey", False),
    148: ("spider", "brown", False),  159: ("muscle", "grey", True),
    161: ("building", "grey", False), 162: ("dna", "green", False),
}


def bare(scene):
    """True if this scene is nothing but a tick and/or a cross."""
    if scene.get("type") != "prop":
        return False
    names = [i if isinstance(i, str) else i.get("name") for i in scene.get("items") or []]
    return bool(names) and all(n in ("cross", "check") for n in names)


def meaningful_prop(beats, i, back=7):
    """Nearest earlier concrete prop, so a denial can strike its own subject."""
    for j in range(i - 1, max(-1, i - back), -1):
        s = beats[j].get("scene", {})
        for key in ("items", "props"):
            for it in s.get(key) or []:
                n = it if isinstance(it, str) else it.get("name")
                if n in VALID and n not in ("cross", "check", "question"):
                    return n
    return "question"


def patch(path: Path, explicit=None):
    doc = json.loads(path.read_text(encoding="utf-8"))
    beats = doc["beats"]
    fixed_bare = fixed_alias = 0

    for i, b in enumerate(beats):
        s = b["scene"]

        # 1. props that were never implemented would silently fall back to "?"
        for key in ("items", "props"):
            for it in s.get(key) or []:
                if isinstance(it, dict) and it.get("name") in ALIAS:
                    it["name"] = ALIAS[it["name"]]
                    fixed_alias += 1
        for side in ("left", "right"):
            sd = s.get(side)
            if isinstance(sd, dict) and sd.get("name") in ALIAS:
                sd["name"] = ALIAS[sd["name"]]
                fixed_alias += 1

        # 2. the actual point: give every negation a subject
        if bare(s):
            if explicit and i in explicit:
                name, col, strike = explicit[i]
            else:
                names = [x if isinstance(x, str) else x.get("name") for x in s["items"]]
                if names[0] == "check":
                    name, col, strike = meaningful_prop(beats, i), "green", False
                else:
                    name, col, strike = meaningful_prop(beats, i), "grey", True
            item = {"name": name, "color": col}
            if strike:
                item["strike"] = True
            s["items"] = [item]
            s["scale"] = s.get("scale", 2.6)
            fixed_bare += 1

    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    return fixed_bare, fixed_alias


if __name__ == "__main__":
    for name, exp in (("spider1_bite", V1), ("spider2_walls", None)):
        p = ROOT / "projects" / name / "script.json"
        if not p.exists():
            continue
        nb, na = patch(p, exp)
        print(f"{name}: {nb} bare tick/cross beats given a subject, {na} invalid props remapped")
