"""
Episode generator for the toddler channel.

  python generate.py            # write every episode + report timing risk
  python generate.py --check    # report only, write nothing

Emits projects/kids/episodes/<slug>/script.json, one per episode, ready for
engine/build.py.

TIMING CONSTRAINT (the thing that makes this non-trivial):
assemble.scene_clip cuts each scene at `-t beat_dur`, and beat_dur comes from
where the words actually land in the voiceover. A count scene that staggers ten
objects needs ~5.6s of animation; if the narration for that beat is "Ten
apples" (~1.2s) the clip is truncated and the child sees four objects appear
and then a hard cut. So counting beats must narrate the count aloud. That is
also just how counting content should sound, but here it is load-bearing.

`estimate_speech` below models the delivery, and --check flags any beat whose
narration is too short to cover its own animation.

CONTENT: everything here is original — plain descriptive narration over
original geometry. No rhymes, no songs, no characters from anywhere else.
That is deliberate: this feeds a 24/7 broadcast, which is the worst possible
place to be carrying someone else's melody or mascot.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "engine"))

VOICE = "en-US-JennyNeural"      # warm, unhurried; the friendliest of the free set
RATE = "-12%"                    # toddler pacing
WPM = 132.0                      # measured delivery at that rate
SENTENCE_PAUSE = 0.38            # edge-tts inserts roughly this at a full stop


# --------------------------------------------------------------------------
# timing model
# --------------------------------------------------------------------------

def estimate_speech(text: str) -> float:
    words = len(text.split())
    stops = sum(text.count(c) for c in ".!?")
    return words / WPM * 60.0 + stops * SENTENCE_PAUSE


COUNT_STEP = 0.80   # seconds per counted object — matched to "One. Two." at WPM


def count_beat(lead: str, n: int, item: str, tail: str = "", **scene) -> dict:
    """A beat that counts aloud, with the object stagger aligned to the words.

    `lead` is whatever is said before counting starts; the scene's `start` is
    set to that duration so the first object lands on the word "one" rather
    than while the narrator is still introducing the idea.
    """
    counted = ". ".join(NUM[j].capitalize() for j in range(1, n + 1)) + "."
    say = " ".join(p for p in (lead, counted, tail) if p)
    sc = {"type": "count", "n": n, "item": item, "step": COUNT_STEP,
          "start": round(estimate_speech(lead) + 0.15, 2) if lead else 0.15}
    sc.update(scene)
    return {"say": say, "scene": sc}


def required_burst(scene: dict) -> float:
    """Mirror of render._needed_burst for the scene types used here."""
    t = scene.get("type")
    if t == "count":
        n = int(scene.get("n", 1))
        step = float(scene.get("step", COUNT_STEP))
        start = float(scene.get("start", 0.35))
        last = start + (n - 1) * step
        if scene.get("label"):
            last = start + (n - 1) * step + 0.40
        return last + 1.05
    if t == "animal":
        return (1.15 if scene.get("sound") else 0.7) + 1.05
    if t == "letter":
        return (1.3 if scene.get("word") else 0.95) + 1.05
    if t == "colorcard":
        return 0.8 + int(scene.get("dots", 3)) * 0.28 + 1.05
    if t == "shape":
        return 0.75 + 1.05
    return 1.2


# --------------------------------------------------------------------------
# vocabulary
# --------------------------------------------------------------------------

NUM = ["zero", "one", "two", "three", "four", "five",
       "six", "seven", "eight", "nine", "ten"]

PLURAL = {"leaf": "leaves", "fish": "fish", "sheep": "sheep", "watermelon": "watermelons"}


def plural(word: str, n: int) -> str:
    if n == 1:
        return word
    return PLURAL.get(word, word + "s")


COLORS = [
    ("red",    "#E8503A", "apple",      "an apple"),
    ("orange", "#EF8B3C", "orange",     "an orange"),
    ("yellow", "#F5C445", "sun",        "the sun"),
    ("green",  "#5FB55B", "leaf",       "a leaf"),
    ("blue",   "#4A9BD1", "ball",       "a big ball"),
    ("purple", "#A277C9", "flower",     "a flower"),
    ("pink",   "#F0A0B4", "icecream",   "ice cream"),
    ("brown",  "#A8763E", "bear",       "a bear"),
]

SHAPE_NOTES = [
    ("circle",    "round all the way around", "ball",   "a ball"),
    ("square",    "four sides, all the same", "jar",    "a jar"),
    ("triangle",  "three sides and three corners", "house", "a roof"),
    ("rectangle", "four sides, two long and two short", "van", "a van"),
    ("star",      "five bright points",       "star",   "a star"),
    ("heart",     "two bumps and a point",    "heart",  "a heart"),
    ("oval",      "round, but stretched",     "egg",    "an egg"),
    ("diamond",   "four sides, standing on a point", "kite", "a kite"),
]

ANIMAL_SOUNDS = [
    ("cat",      "Meow",    "meow"),
    ("dog",      "Woof",    "woof"),
    ("cow",      "Moo",     "moo"),
    ("duck",     "Quack",   "quack"),
    ("sheep",    "Baa",     "baa"),
    ("bee",      "Buzz",    "buzz"),
    ("frog",     "Ribbit",  "ribbit"),
    ("bird",     "Tweet",   "tweet"),
    ("elephant", "Toot",    "toot"),
    ("rabbit",   "Hop hop", "hop"),
    ("bear",     "Grrr",    "growl"),
    ("fish",     "Blub",    "blub"),
    ("turtle",   "Shhh",    "quiet"),
]

ALPHABET = [
    ("A", "apple",      "apple"),      ("B", "bee",        "bee"),
    ("C", "cat",        "cat"),        ("D", "duck",       "duck"),
    ("E", "egg",        "egg"),        ("F", "fish",       "fish"),
    ("G", "globe",      "globe"),      ("H", "house",      "house"),
    ("I", "icecream",   "ice cream"),  ("J", "jar",        "jar"),
    ("K", "kite",       "kite"),       ("L", "leaf",       "leaf"),
    ("M", "moon",       "moon"),       ("N", "nest",       "nest"),
    ("O", "orange",     "orange"),     ("P", "pear",       "pear"),
    ("Q", "question",   "question"),   ("R", "rainbow",    "rainbow"),
    ("S", "sun",        "sun"),        ("T", "tree",       "tree"),
    ("U", "umbrella",   "umbrella"),   ("V", "van",        "van"),
    ("W", "watermelon", "watermelon"), ("X", "square",     "box"),
    ("Y", "yarn",       "yarn"),       ("Z", "zigzag",     "zigzag"),
]

COUNT_ITEMS = ["apple", "duck", "star", "flower", "fish", "ball",
               "leaf", "bee", "tree", "heart", "cat", "dog", "rabbit",
               "bird", "sun", "moon", "kite", "egg", "pear", "umbrella"]


def _doc(title: str, beats: list[dict]) -> dict:
    return {"title": title, "engine": "edge", "voice_edge": VOICE,
            "rate": RATE, "pitch": "+0Hz", "beats": beats}


def _outro(subject: str) -> list[dict]:
    return [{"say": f"That was {subject}. Let's do it again soon. Bye bye!",
             "scene": {"type": "title", "text": "BYE|BYE!", "size": 200}}]


# --------------------------------------------------------------------------
# episode families
# --------------------------------------------------------------------------

def ep_counting(item: str, upto: int, ci: int) -> tuple[str, dict]:
    name = plural(item, 2)
    beats = [{"say": f"Hello, friend! Today we are going to count {name}, all the way up to "
                     f"{NUM[upto]}. Are you ready? Let's begin.",
              "scene": {"type": "title", "text": f"COUNT TO|{NUM[upto].upper()}", "size": 170}}]

    for k in range(1, upto + 1):
        # The narration counts from one every time, so the running total grows
        # with the animation — and the beat is always long enough for it.
        beats.append(count_beat(
            "", k, item,
            tail=f"That is {NUM[k]} {plural(item, k)}. Can you say {NUM[k]}?",
            ci=ci, label=f"{NUM[k]} {plural(item, k)}"))

    beats.append(count_beat(
        "Now let's count them all together, nice and slowly.", upto, item,
        tail=f"That is {NUM[upto]} {name}!", ci=ci))
    # Counting backwards is a separate skill, and it nearly doubles the episode
    # without repeating a single composition.
    down = ". ".join(NUM[j].capitalize() for j in range(upto, 0, -1))
    lead_down = "Now let's try counting backwards. Ready?"
    beats.append({
        "say": f"{lead_down} {down}. And now they are all gone!",
        "scene": {"type": "count", "n": upto, "item": item, "ci": (ci + 2) % 6,
                  "step": COUNT_STEP, "start": round(estimate_speech(lead_down) + 0.15, 2),
                  "label": "counting down"},
    })
    beats.append(count_beat(
        "One more time, and this time you lead.", upto, item,
        tail="That was wonderful counting!", ci=(ci + 3) % 6))
    beats += _outro(f"counting {name} to {NUM[upto]}")
    return f"count-{upto}-{item}", _doc(f"Count to {NUM[upto].capitalize()} with {name.capitalize()}", beats)


def ep_colors(chunk: list[tuple], idx: int) -> tuple[str, dict]:
    beats = [{"say": "Hello, friend! Today we are learning colours. Look carefully, "
                     "and say each one out loud with me.",
              "scene": {"type": "title", "text": "LEARN|COLOURS", "size": 180}}]
    for ci, (name, hexv, item, phrase) in enumerate(chunk):
        beats.append({"say": f"This colour is {name}. {name.capitalize()}. Can you say {name}?",
                      "scene": {"type": "colorcard", "color": hexv, "name": name, "dots": 3}})
        beats.append(count_beat(
            f"{phrase.capitalize()} is {name}. Let's count three {name} ones.",
            3, item, tail=f"Three of them, and every one is {name}!",
            color=hexv, label=name))
        beats.append({"say": f"Now look around the room you are in. Can you find something "
                             f"{name}? Point to it when you see it!",
                      "scene": {"type": "colorcard", "color": hexv, "name": name, "dots": 5}})
    names = ", ".join(c[0] for c in chunk[:-1]) + f" and {chunk[-1][0]}"
    beats.append({"say": f"Today we learned {names}. You did so well. "
                         f"Let's say them all once more.",
                  "scene": {"type": "title", "text": "WELL|DONE!", "size": 190}})
    beats += _outro("our colours")
    return f"colours-{idx}", _doc(f"Learn Colours — Part {idx}", beats)


def ep_shapes(chunk: list[tuple], idx: int) -> tuple[str, dict]:
    beats = [{"say": "Hello, friend! Let's learn some shapes today. "
                     "Look carefully at each one, and say its name with me.",
              "scene": {"type": "title", "text": "LEARN|SHAPES", "size": 180}}]
    for ci, (shape, note, item, phrase) in enumerate(chunk):
        beats.append({"say": f"This is a {shape}. A {shape} has {note}. Can you say {shape}?",
                      "scene": {"type": "shape", "shape": shape, "ci": ci}})
        beats.append(count_beat(
            f"{phrase.capitalize()} is shaped like a {shape}. Let's count two of them.",
            2, item, tail=f"Two of them, and both are a {shape}!",
            ci=ci, label=shape))
        beats.append({"say": f"Now trace the {shape} in the air with your finger. "
                             f"Follow every side, all the way around. Lovely!",
                      "scene": {"type": "shape", "shape": shape, "ci": (ci + 3) % 6}})
    beats.append({"say": "You found every single shape today. That was great looking. Well done!",
                  "scene": {"type": "title", "text": "GREAT|LOOKING!", "size": 175}})
    beats += _outro("our shapes")
    return f"shapes-{idx}", _doc(f"Learn Shapes — Part {idx}", beats)


def ep_animals(chunk: list[tuple], idx: int) -> tuple[str, dict]:
    beats = [{"say": "Hello, friend! Let's meet some animals today, and hear what each "
                     "one of them says. Listen very carefully.",
              "scene": {"type": "title", "text": "ANIMAL|SOUNDS", "size": 180}}]
    for ci, (a, sound, spoken) in enumerate(chunk):
        beats.append({"say": f"Look who is here. This is a {a}. A {a}. Can you say {a}?",
                      "scene": {"type": "animal", "animal": a, "ci": ci, "label": a}})
        beats.append({"say": f"The {a} says {spoken}. {sound}! {sound}! Now it is your turn to try.",
                      "scene": {"type": "animal", "animal": a, "ci": ci,
                                "label": a, "sound": f"{sound}!"}})
        beats.append(count_beat(
            "Here comes another one. Let's count them.", 2, a,
            tail=f"Two {plural(a, 2)}, and they both say {sound}!",
            ci=(ci + 2) % 6, label=plural(a, 2)))
    beats.append({"say": "We met so many animals today, and you did a lovely job listening "
                         "to every single one.",
                  "scene": {"type": "title", "text": "GOOD|LISTENING!", "size": 170}})
    beats += _outro("our animal sounds")
    return f"animals-{idx}", _doc(f"Animal Sounds — Part {idx}", beats)


def ep_alphabet(chunk: list[tuple], idx: int) -> tuple[str, dict]:
    letters = "".join(c[0] for c in chunk)
    spoken = ", ".join(c[0] for c in chunk)
    beats = [{"say": f"Hello, friend! Today we are learning the letters {spoken}. "
                     f"Say each one out loud with me.",
              "scene": {"type": "title", "text": f"LEARN|{letters}", "size": 190}}]
    for ci, (L, item, word) in enumerate(chunk):
        beats.append({"say": f"This is the letter {L}. Here is a big {L}, "
                             f"and here is a little {L.lower()}. Can you say {L}?",
                      "scene": {"type": "letter", "letter": L, "ci": ci}})
        beats.append({"say": f"{L} is for {word}. {word.capitalize()}. "
                             f"{L}, {L}, {word}. Now your turn!",
                      "scene": {"type": "letter", "letter": L, "item": item,
                                "word": word, "ci": ci}})
        beats.append(count_beat(
            "Now let's count two of them.", 2, item,
            tail=f"And both of them start with the letter {L}.",
            ci=(ci + 2) % 6, label=word))
    beats.append({"say": f"Today we learned {spoken}. You are learning so well. "
                         f"Let's say them all once more together.",
                  "scene": {"type": "title", "text": "WELL|DONE!", "size": 190}})
    beats += _outro("our letters")
    return f"letters-{letters.lower()}", _doc(f"Learn the Alphabet — {letters}", beats)


# --------------------------------------------------------------------------

def build_all() -> list[tuple[str, dict]]:
    eps: list[tuple[str, dict]] = []

    # Counting: every item gets both a to-five and a to-ten episode. Same
    # concept, different subject — which is exactly how toddler content builds
    # hours without feeling like a rerun.
    for i, item in enumerate(COUNT_ITEMS):
        eps.append(ep_counting(item, 5, i % 6))
    for i, item in enumerate(COUNT_ITEMS):
        eps.append(ep_counting(item, 10, (i + 2) % 6))

    # Chunks of 2–3 rather than 4: shorter subject lists per episode means more
    # episodes, and a toddler episode should hold one small idea, not four.
    for i in range(0, len(COLORS), 2):
        eps.append(ep_colors(COLORS[i:i + 2], i // 2 + 1))
    for i in range(0, len(SHAPE_NOTES), 2):
        eps.append(ep_shapes(SHAPE_NOTES[i:i + 2], i // 2 + 1))
    for i in range(0, len(ANIMAL_SOUNDS), 3):
        eps.append(ep_animals(ANIMAL_SOUNDS[i:i + 3], i // 3 + 1))
    for i in range(0, len(ALPHABET), 2):
        eps.append(ep_alphabet(ALPHABET[i:i + 2], i // 2 + 1))

    return eps


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only, write nothing")
    args = ap.parse_args()

    eps = build_all()
    root = HERE / "episodes"
    total_s = 0.0
    risky = []

    for slug, doc in eps:
        secs = sum(estimate_speech(b["say"]) for b in doc["beats"])
        total_s += secs
        for i, b in enumerate(doc["beats"]):
            need = required_burst(b["scene"])
            have = estimate_speech(b["say"])
            if have < need:
                risky.append((slug, i, b["scene"].get("type"), round(need, 2), round(have, 2)))
        if not args.check:
            d = root / slug
            d.mkdir(parents=True, exist_ok=True)
            (d / "script.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False),
                                           encoding="utf-8")

    print(f"\n  {len(eps)} episodes")
    print(f"  estimated total runtime  {total_s/60:.1f} min  ({total_s/3600:.2f} h)")
    print(f"  voice {VOICE} @ {RATE} · cost $0.00 (edge)\n")

    if risky:
        print(f"  {len(risky)} beat(s) where narration is shorter than the animation")
        print("  (scene will be truncated mid-animation):")
        for slug, i, t, need, have in risky[:12]:
            print(f"    {slug} beat {i:>3} [{t}]  needs {need}s, narration ~{have}s")
        if len(risky) > 12:
            print(f"    ... and {len(risky)-12} more")
        print()
    else:
        print("  timing OK — every beat's narration covers its animation.\n")

    if not args.check:
        print(f"  written to {root}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
