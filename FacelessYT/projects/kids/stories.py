"""
Story + song episodes — the character-driven half of the kids library.

  python stories.py        # write episodes/story-* and episodes/song-* folders

Same contract as generate.py: one folder per episode with a script.json that
build.py can run, so build_library.py picks these up with zero changes.

Writing rules learned from the shows this format competes with:
  * One idea per beat, told twice (once by the narrator, once by the screen).
  * Questions to the camera ("Can YOU see it?") — parasocial address is the
    single strongest retention device in the genre.
  * Every story resolves warm: found, shared, hugged, asleep. No stakes that
    a two-year-old would find stressful.
  * Song lyrics here are all public domain (Jane Taylor 1806, trad. 18th-19th
    c.); the beds in style/music are synthesized in-house, so both the
    composition and the recording are clean for a monetized 24/7 loop.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).parent
EPISODES = HERE / "episodes"
MUSIC = HERE.parent.parent / "style" / "music"

VOICE = "en-US-JennyNeural"

C = {"berry": "#F2795E", "sunny": "#F5C445", "leaf": "#6FC46B",
     "ocean": "#5BAEDC", "plum": "#B08BD8", "peach": "#F5A38C"}


def doc(title: str, beats: list[dict], music: str | None, rate: str = "-12%") -> dict:
    d = {"title": title, "engine": "edge", "voice_edge": VOICE,
         "rate": rate, "pitch": "+0Hz", "beats": beats}
    if music:
        d["music"] = str(MUSIC / f"{music}.wav")
    return d


def b(say: str, scene: dict) -> dict:
    return {"say": say, "scene": scene}


def ch(name: str, x: float, **kw) -> dict:
    return {"name": name, "x": x, **kw}


def pr(item: str, x: float, y: float = 780, **kw) -> dict:
    return {"item": item, "x": x, "y": y, **kw}


def em(kind: str, x: float, y: float = 470, **kw) -> dict:
    return {"kind": kind, "x": x, "y": y, **kw}


def title_beat(say: str, text: str) -> dict:
    return b(say, {"type": "story_title", "text": text, "sub": "A Bloomies Story"})


def outro(subject: str) -> list[dict]:
    return [
        b(f"What a lovely day with {subject}. You did such good watching!",
          {"type": "story_scene",
           "chars": [ch("sunny", 560, face="laugh"), ch("berry", 960, face="laugh"),
                     ch("plum", 1360, face="happy")],
           "emotes": [em("heart", 960, 400)]}),
        b("See you next time, friends. Bye bye!",
          {"type": "story_title", "text": "Bye bye!", "sub": "See you soon"}),
    ]


# --------------------------------------------------------------------------
# stories
# --------------------------------------------------------------------------

def story_sunny_ball() -> tuple[str, dict]:
    beats = [
        title_beat("Sunny and the Bouncy Ball! A story about friends who help.",
                   "Sunny and the Bouncy Ball"),
        b("This is Sunny. Sunny has a big red ball. Bounce, bounce, bounce!",
          {"type": "story_scene", "chars": [ch("sunny", 760)],
           "props": [pr("ball", 1150, 800, color=C["berry"], scale=1.3, anim="floaty")]}),
        b("Oh no! The ball bounced away! Where did it go?",
          {"type": "story_scene", "chars": [ch("sunny", 700, face="surprised")],
           "props": [pr("ball", 1780, 760, color=C["berry"], scale=0.7, anim="floaty")],
           "emotes": [em("excl", 700, 440)]}),
        b("Sunny asks Berry. Berry, have you seen my ball?",
          {"type": "story_scene",
           "chars": [ch("sunny", 640, face="worried"), ch("berry", 1160)],
           "emotes": [em("quest", 640, 440)]}),
        b("Hmm. Let's look behind the tree! Can YOU see the ball?",
          {"type": "story_scene",
           "chars": [ch("sunny", 500), ch("berry", 900)],
           # scale 3.2: at 2.2 the "big tree" rendered shorter than the
           # characters and contradicted the narration (QC blocker).
           "props": [pr("tree", 1450, 690, color=C["leaf"], scale=3.2, anim="sway")],
           "emotes": [em("quest", 900, 430)]}),
        b("No ball behind the tree. Let's ask Kiwi in the flower garden!",
          {"type": "story_scene",
           "chars": [ch("kiwi", 1150, face="happy"), ch("sunny", 470), ch("berry", 800, scale=0.85)],
           "props": [pr("flower", 1450, 800, color=C["berry"], scale=1.1),
                     pr("flower", 1640, 820, color=C["plum"], scale=0.9)]}),
        b("Kiwi smiles big. Look! Who is by the pond?",
          {"type": "story_scene",
           "chars": [ch("kiwi", 700)],
           "props": [pr("pond", 1350, 760, scale=1.0),
                     pr("duck", 1350, 680, color=C["sunny"], scale=1.2, anim="floaty")],
           "emotes": [em("excl", 700, 440)]}),
        b("It's Duck! And Duck found the big red ball! Quack, quack!",
          {"type": "story_scene",
           "chars": [ch("sunny", 560, face="laugh")],
           "props": [pr("pond", 1350, 760, scale=1.0),
                     pr("duck", 1220, 680, color=C["sunny"], scale=1.2, anim="floaty"),
                     pr("ball", 1520, 700, color=C["berry"], scale=1.1, anim="floaty")]}),
        b("Here you go, Sunny, says Duck. Thank you, Duck! You are so kind.",
          {"type": "story_scene",
           "chars": [ch("sunny", 700, face="laugh")],
           "props": [pr("duck", 1150, 760, color=C["sunny"], scale=1.2, anim="floaty"),
                     pr("ball", 900, 800, color=C["berry"], scale=1.3, anim="floaty")],
           "emotes": [em("heart", 930, 420)]}),
        b("Everyone is so happy! Let's do the happy dance! Wiggle, wiggle!",
          {"type": "story_scene",
           "chars": [ch("sunny", 460, face="laugh"), ch("berry", 830, face="laugh"),
                     ch("kiwi", 1200, face="happy"), ch("plum", 1560, face="happy")],
           "emotes": [em("note", 640, 420), em("note", 1380, 400)]}),
    ] + outro("Sunny and the bouncy ball")
    return "story-sunny-ball", doc("Sunny and the Bouncy Ball 🎈 A Bloomies Story",
                                   beats, "bloom_bounce")


def story_berry_picnic() -> tuple[str, dict]:
    beats = [
        title_beat("Berry's Big Picnic! A story about sharing.", "Berry's Big Picnic"),
        b("Today Berry is having a picnic. Berry brings a soft, cozy blanket.",
          {"type": "story_scene", "chars": [ch("berry", 640)],
           # Blanket geometry extends ~127px below its anchor; anything under
           # y=770 pushes its corner into the caption zone (QC).
           "props": [pr("blanket", 1250, 770, color=C["berry"], scale=0.95, anim="none")]}),
        b("Let's count the apples for the picnic. Count with me!",
          {"type": "story_scene", "chars": [ch("berry", 640, face="happy")],
           "props": [pr("apple", 1250, 780, color=C["berry"], scale=1.2)],
           "emotes": [em("quest", 640, 440)]}),
        b("One. Two. Three. Four. Five! Five yummy apples!",
          {"type": "story_count", "presenter": "berry", "item": "apple",
           "n": 5, "color": C["berry"], "label": "five apples", "step": 0.85}),
        b("Knock knock! Here comes Sunny! Hello, Sunny!",
          {"type": "story_scene",
           "chars": [ch("berry", 640), ch("sunny", 1250, walk_from=900, face="laugh")],
           "props": [pr("blanket", 960, 770, color=C["berry"], scale=0.95, anim="none")]}),
        b("And here comes Momo and Plum! Hello, hello!",
          {"type": "story_scene",
           "chars": [ch("berry", 480, scale=0.9), ch("sunny", 840, scale=0.9),
                     ch("momo", 1220, scale=0.9, walk_from=800),
                     ch("plum", 1580, scale=0.9, walk_from=500)]}),
        b("Berry shares the apples. One for you, and one for you!",
          {"type": "story_scene",
           "chars": [ch("berry", 560, face="happy"), ch("momo", 1050, face="laugh"),
                     ch("plum", 1450, face="happy")],
           "props": [pr("apple", 810, 700, color=C["berry"], scale=0.8, anim="floaty"),
                     pr("apple", 1250, 700, color=C["berry"], scale=0.8, anim="floaty")],
           "emotes": [em("heart", 960, 380)]}),
        b("Sharing makes everyone smile. And look — a big juicy watermelon!",
          {"type": "story_scene",
           "chars": [ch("berry", 560, face="laugh"), ch("sunny", 960, face="laugh")],
           "props": [pr("watermelon", 1400, 780, color=C["leaf"], scale=1.6)],
           "emotes": [em("excl", 1400, 500)]}),
        b("Munch, munch, munch. Mmm! Picnics with friends are the best.",
          {"type": "story_scene",
           "chars": [ch("berry", 480, scale=0.9, face="laugh"), ch("sunny", 840, scale=0.9, face="laugh"),
                     ch("momo", 1220, scale=0.9, face="laugh"), ch("plum", 1580, scale=0.9, face="happy")],
           "emotes": [em("heart", 640, 400), em("heart", 1380, 380)]}),
    ] + outro("Berry's big picnic")
    return "story-berry-picnic", doc("Berry's Big Picnic 🍎 Counting & Sharing",
                                     beats, "bloom_bounce")


def story_momo_sleepy() -> tuple[str, dict]:
    beats = [
        title_beat("Momo's Sleepy Night. A calm, cozy story for winding down.",
                   "Momo's Sleepy Night"),
        b("The sun went to bed, and the sky turned deep, deep blue.",
          {"type": "story_scene", "bg": "night", "chars": [ch("momo", 960, anim="sway")]}),
        b("Look up high. The little stars are coming out. Twinkle, twinkle.",
          {"type": "story_scene", "bg": "night",
           "chars": [ch("momo", 700, face="surprised", anim="sway")],
           "emotes": [em("excl", 700, 440)]}),
        b("Let's count the stars together. Nice and slow.",
          {"type": "story_scene", "bg": "night",
           "chars": [ch("momo", 960, anim="sway")],
           "emotes": [em("quest", 960, 430)]}),
        b("One. Two. Three. Four. Five. Five sleepy stars.",
          {"type": "story_count", "bg": "night", "presenter": "momo",
           "item": "star", "n": 5, "color": "#F6E7A8", "label": "five stars",
           "step": 0.95, "face": "happy"}),
        b("Momo gives a big yawn. Aaah. Are you sleepy too?",
          {"type": "story_scene", "bg": "night",
           "chars": [ch("momo", 960, face="sleepy", anim="sway")],
           "emotes": [em("zzz", 1180, 430)]}),
        b("Plum brings Momo a soft blanket. Good night, Momo.",
          {"type": "story_scene", "bg": "night",
           "chars": [ch("momo", 840, face="sleepy", anim="sway"),
                     ch("plum", 1300, walk_from=500)],
           "props": [pr("blanket", 620, 770, color=C["ocean"], scale=0.9, anim="none")],
           "emotes": [em("heart", 1070, 400)]}),
        b("Shhh. The stars are singing a quiet song. Twinkle, twinkle.",
          {"type": "story_scene", "bg": "night",
           "chars": [ch("momo", 840, face="sleepy", anim="sway"),
                     ch("plum", 1300, face="happy", anim="sway")],
           "emotes": [em("note", 600, 400), em("zzz", 1060, 430)]}),
        b("Good night, Momo. Good night, little stars. Good night, you.",
          {"type": "story_title", "bg": "night", "text": "Good night",
           "sub": "Sweet dreams, friends"}),
    ]
    return "story-momo-sleepy", doc("Momo's Sleepy Night 🌙 Calm Bedtime Story",
                                    beats, "bloom_lullaby", rate="-18%")


def story_kiwi_colors() -> tuple[str, dict]:
    def find(color_name, item, color, x=1300, y=780, scale=1.4):
        art = "An" if item[0] in "aeiou" else "A"
        return [
            b(f"Kiwi walks and walks. What will Kiwi find? Look!",
              {"type": "story_scene",
               "chars": [ch("kiwi", 700, walk_from=-500)],
               "emotes": [em("quest", 700, 440)]}),
            b(f"{art} {item}! The {item} is {color_name}. Can you say {color_name}?",
              {"type": "story_scene",
               "chars": [ch("kiwi", 700, face="laugh")],
               "props": [pr(item, x, y, color=color, scale=scale)],
               "text": {"value": color_name.upper(), "y": 260, "size": 130, "color": color}}),
        ]
    beats = [
        title_beat("Kiwi Finds the Colors! A walking, looking, naming adventure.",
                   "Kiwi Finds the Colors"),
    ]
    beats += find("red", "apple", C["berry"])
    beats += find("yellow", "sun", C["sunny"], y=720)
    beats += find("blue", "kite", C["ocean"], y=700)
    beats += find("green", "leaf", C["leaf"])
    beats += find("purple", "flower", C["plum"])
    beats += [
        b("Red, yellow, blue, green, purple! Kiwi found ALL the colors!",
          {"type": "story_scene",
           "chars": [ch("kiwi", 560, face="laugh"), ch("sunny", 1000, face="laugh"),
                     ch("plum", 1400, face="happy")],
           "props": [pr("rainbow", 1200, 380, scale=2.4, anim="breathe")]}),
    ] + outro("Kiwi and all the colors")
    return "story-kiwi-colors", doc("Kiwi Finds the Colors 🌈 Color Walk",
                                    beats, "bloom_bounce")


def story_plum_shapes() -> tuple[str, dict]:
    def spot(shape, where, item, color, x=1300, y=740, scale=1.5):
        return [
            b(f"Plum looks {where}. Do you see a {shape}? Look closely!",
              {"type": "story_scene", "chars": [ch("plum", 640)],
               "props": [pr(item, x, y, color=color, scale=scale)],
               "emotes": [em("quest", 640, 440)]}),
            b(f"Yes! The {item} is a {shape}! You found it!",
              {"type": "story_scene", "chars": [ch("plum", 640, face="laugh")],
               "props": [pr(item, x, y, color=color, scale=scale),
                         pr(shape, 800, 320, color=color, scale=0.9, anim="breathe")],
               "text": {"value": shape.upper(), "x": 800, "y": 210, "size": 110, "color": color}}),
        ]
    beats = [
        title_beat("Plum's Shape Hunt! Shapes are hiding everywhere.",
                   "Plum's Shape Hunt"),
    ]
    beats += spot("circle", "up at the sky", "sun", C["sunny"], y=700)
    beats += spot("triangle", "at the little house", "house", C["peach"], scale=1.8)
    beats += spot("diamond", "up in the air", "kite", C["ocean"], y=680)
    beats += spot("star", "at the twinkly light", "star", C["sunny"], y=700, scale=1.3)
    beats += [
        b("Circle, triangle, diamond, star! Plum found shapes everywhere!",
          {"type": "story_scene",
           "chars": [ch("plum", 560, face="laugh"), ch("berry", 1000, face="laugh"),
                     ch("momo", 1400, face="happy")],
           "emotes": [em("excl", 560, 430), em("heart", 1200, 400)]}),
    ] + outro("Plum's shape hunt")
    return "story-plum-shapes", doc("Plum's Shape Hunt ⭐ Find the Shapes",
                                    beats, "bloom_bounce")


# --------------------------------------------------------------------------
# songs — PD lyrics over in-house instrumental beds
# --------------------------------------------------------------------------

def _night_star(extra_chars=None):
    return {"type": "story_scene", "bg": "night",
            "chars": extra_chars or [ch("momo", 560, anim="sway"), ch("plum", 1360, anim="sway")],
            "props": [pr("star", 960, 420, color="#F6E7A8", scale=2.2, anim="breathe")],
            "emotes": [em("note", 640, 300), em("note", 1300, 280)]}


def song_twinkle() -> tuple[str, dict]:
    v = ["Twinkle, twinkle, little star,", "How I wonder what you are.",
         "Up above the world so high,", "Like a diamond in the sky.",
         "Twinkle, twinkle, little star,", "How I wonder what you are."]
    beats = [b("Let's sing Twinkle Twinkle Little Star! Sing with me!",
               {"type": "story_title", "bg": "night", "text": "Twinkle Twinkle",
                "sub": "Sing along!"})]
    beats += [b(line, _night_star()) for line in v]
    beats += [b("One more time! Nice and gentle.", _night_star()),
              *[b(line, _night_star()) for line in v[:4]],
              b("Beautiful singing! Good night, little star.",
                {"type": "story_title", "bg": "night", "text": "Good night, star",
                 "sub": "You sang so well!"})]
    return "song-twinkle", doc("Twinkle Twinkle Little Star ⭐ Sing Along",
                               beats, "twinkle", rate="-14%")


def song_abc() -> tuple[str, dict]:
    def board(text, size=170):
        return {"type": "story_scene",
                "chars": [ch("sunny", 350, scale=0.85), ch("berry", 1570, scale=0.85)],
                "text": {"value": text, "y": 400, "size": size},
                "emotes": [em("note", 640, 640), em("note", 1280, 620)]}
    beats = [
        b("Let's sing the A B C song! Are you ready? Here we go!",
          {"type": "story_title", "text": "The ABC Song", "sub": "Sing along!"}),
        b("A, B, C, D, E, F, G,", board("A B C D E F G", 150)),
        b("H, I, J, K, L, M, N, O, P,", board("H I J K L M N O P", 130)),
        b("Q, R, S,", board("Q R S")),
        b("T, U, V,", board("T U V")),
        b("W, X,", board("W X")),
        b("Y and Z!", board("Y Z")),
        b("Now I know my A, B, Cs,", board("A B C", 200)),
        b("Next time won't you sing with me!", board("Sing with me!", 120)),
        b("Hooray! You know your letters! Clap, clap, clap!",
          {"type": "story_scene",
           "chars": [ch("sunny", 560, face="laugh"), ch("berry", 960, face="laugh"),
                     ch("kiwi", 1360, face="happy")],
           "emotes": [em("excl", 560, 430), em("note", 1160, 400)]}),
    ]
    return "song-abc", doc("The ABC Song 🔤 Sing Along", beats, "twinkle", rate="-8%")


def song_macdonald() -> tuple[str, dict]:
    def farm(animal, color, sound):
        base = {"type": "story_scene",
                "chars": [ch("berry", 420, scale=0.9)],
                "props": [pr("house", 1620, 740, color=C["peach"], scale=1.6, anim="none"),
                          pr(animal, 1050, 760, color=color, scale=1.5)],
                "emotes": [em("note", 700, 420)]}
        return base
    def verse(animal, color, sound):
        return [
            b(f"Old MacDonald had a farm, E, I, E, I, O!", farm(animal, color, sound)),
            b(f"And on that farm he had a {animal}, E, I, E, I, O!", farm(animal, color, sound)),
            b(f"With a {sound}, {sound} here, and a {sound}, {sound} there,",
              farm(animal, color, sound)),
            b(f"Here a {sound}, there a {sound}, everywhere a {sound}, {sound}!",
              farm(animal, color, sound)),
        ]
    beats = [b("Let's sing Old MacDonald Had a Farm! Sing the animal sounds with me!",
               {"type": "story_title", "text": "Old MacDonald", "sub": "Sing along!"})]
    beats += verse("cow", C["peach"], "moo")
    beats += verse("duck", C["sunny"], "quack")
    beats += verse("sheep", C["plum"], "baa")
    beats += [b("Old MacDonald had a farm, E, I, E, I, O! Wonderful singing!",
                {"type": "story_scene",
                 "chars": [ch("berry", 500, face="laugh"), ch("sunny", 900, face="laugh")],
                 "props": [pr("cow", 1300, 740, color=C["peach"], scale=1.2),
                           pr("duck", 1650, 780, color=C["sunny"], scale=1.1)],
                 "emotes": [em("note", 700, 400)]})]
    return "song-macdonald", doc("Old MacDonald Had a Farm 🐮 Animal Sounds Song",
                                 beats, "old_macdonald", rate="-8%")


def song_rowboat() -> tuple[str, dict]:
    boat_scene = {"type": "story_scene",
                  "chars": [ch("sunny", 830, y=580, scale=0.8, anim="sway"),
                            ch("momo", 1090, y=580, scale=0.8, anim="sway")],
                  "props": [pr("pond", 960, 760, scale=1.5, anim="none"),
                            pr("boat", 960, 700, color=C["berry"], scale=1.5, anim="sway")],
                  "emotes": [em("note", 500, 400), em("note", 1420, 380)]}
    v = ["Row, row, row your boat,", "Gently down the stream.",
         "Merrily, merrily, merrily, merrily,", "Life is but a dream!"]
    beats = [b("Let's row the little boat and sing! Row with me!",
               {"type": "story_title", "text": "Row Your Boat", "sub": "Sing along!"})]
    beats += [b(line, boat_scene) for line in v] * 2
    beats += [b("What a lovely boat ride. You rowed so well!",
                {"type": "story_scene",
                 "chars": [ch("sunny", 700, face="laugh"), ch("momo", 1200, face="laugh")],
                 "props": [pr("boat", 1550, 800, color=C["berry"], scale=1.0, anim="sway")],
                 "emotes": [em("heart", 950, 400)]})]
    return "song-rowboat", doc("Row Row Row Your Boat 🚣 Sing Along",
                               beats, "row_boat", rate="-12%")


def song_baabaa() -> tuple[str, dict]:
    sheep_scene = {"type": "story_scene",
                   "chars": [ch("plum", 480, scale=0.9)],
                   "props": [pr("sheep", 1000, 760, color=C["plum"], scale=1.6),
                             pr("sack", 1420, 800, color="#8A7B6B", scale=1.1, anim="none"),
                             pr("sack", 1600, 810, color="#8A7B6B", scale=1.0, anim="none"),
                             pr("sack", 1510, 720, color="#8A7B6B", scale=0.9, anim="none")],
                   "emotes": [em("note", 700, 420)]}
    v = ["Baa, baa, black sheep, have you any wool?", "Yes sir, yes sir, three bags full.",
         "One for the master, and one for the dame,",
         "And one for the little boy who lives down the lane."]
    beats = [b("Let's sing Baa Baa Black Sheep with the woolly sheep!",
               {"type": "story_title", "text": "Baa Baa Black Sheep", "sub": "Sing along!"})]
    beats += [b(line, sheep_scene) for line in v] * 2
    beats += [b("Baa, baa! Thank you, little sheep! Let's count the bags — one, two, three!",
                {"type": "story_count", "presenter": "plum", "item": "sack",
                 "n": 3, "color": "#8A7B6B", "label": "three bags full", "step": 0.9})]
    return "song-baabaa", doc("Baa Baa Black Sheep 🐑 Sing Along",
                              beats, "baa_baa", rate="-10%")


def song_spider() -> tuple[str, dict]:
    def spider_scene(spider_y, rain=False):
        props = [pr("spout", 1350, 620, scale=1.3, anim="none"),
                 pr("spider", 1350, spider_y, color=C["plum"], scale=1.1, anim="floaty")]
        if rain:
            props.append(pr("umbrella", 700, 720, color=C["ocean"], scale=1.4))
        return {"type": "story_scene",
                "chars": [ch("kiwi", 500, scale=0.9)],
                "props": props, "emotes": [em("note", 800, 400)]}
    v = [("The itsy bitsy spider climbed up the water spout.", spider_scene(480)),
         ("Down came the rain and washed the spider out!", spider_scene(760, rain=True)),
         ("Out came the sun and dried up all the rain,", spider_scene(760)),
         ("And the itsy bitsy spider climbed up the spout again!", spider_scene(460))]
    beats = [b("Let's sing the Itsy Bitsy Spider! Climb, little spider, climb!",
               {"type": "story_title", "text": "Itsy Bitsy Spider", "sub": "Sing along!"})]
    beats += [b(s, sc) for s, sc in v] * 2
    beats += [b("Hooray for the itsy bitsy spider! You never give up, little friend!",
                {"type": "story_scene",
                 "chars": [ch("kiwi", 600, face="laugh"), ch("sunny", 1050, face="laugh")],
                 "props": [pr("spider", 1500, 700, color=C["plum"], scale=1.2, anim="floaty")],
                 "emotes": [em("heart", 1280, 420)]})]
    return "song-spider", doc("The Itsy Bitsy Spider 🕷️ Sing Along",
                              beats, "itsy_spider", rate="-10%")


EPISODE_FNS = [story_sunny_ball, story_berry_picnic, story_momo_sleepy,
               story_kiwi_colors, story_plum_shapes,
               song_twinkle, song_abc, song_macdonald, song_rowboat,
               song_baabaa, song_spider]


def main() -> int:
    made = 0
    for fn in EPISODE_FNS:
        slug, d = fn()
        folder = EPISODES / slug
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
        (folder / "script.json").write_text(
            json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
        n = len(d["beats"])
        words = sum(len(x["say"].split()) for x in d["beats"])
        print(f"  {slug:22s} {n:3d} beats  {words:4d} words  music={Path(d.get('music','-')).stem}")
        made += 1
    print(f"\n  {made} story/song episodes -> {EPISODES}")
    print("  Build: python build_library.py --confirm --only story   (or song)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
