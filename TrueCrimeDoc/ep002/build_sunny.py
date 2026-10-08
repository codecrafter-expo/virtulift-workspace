#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build_sunny.py - Episode 002, video-essay recut (measured @SunnyV2 grammar).

What the recon verified, and what this build implements:
  * Wall-to-wall narration (~170 wpm); testimony trimmed to 7-20s soundbites
  * Full-bleed evidence with constant Ken Burns - nothing static, ever
  * Stat pops on a two-tone red radial-ray background
  * White document cards with filled red highlight boxes on the key phrase
  * Cold open: the most extreme contrast in the first 10 seconds; title ~25s
  * Continuous original music bed (music_bed.py - both copyrights ours)
  * Target runtime ~10-11 min (his measured median 10.2)

Unchanged from the fusion cut, deliberately: every narration line is approved
language or a factual bridge; testimony is captioned; the mandatory disclaimer
cards and standing banners all remain. The law does not care about the edit.

    python build_sunny.py
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import edit                                     # noqa: E402
import graphics as G                            # noqa: E402
from subtitles import cut_segment               # noqa: E402

SRC = HERE / "footage" / "day2_lochridge.mp4"
BUILD = HERE / "build"
VO = BUILD / "vo"
CARDS = HERE / "cards"
SUBS = HERE / "subs"
OUT = ROOT / "out" / "ep002_titan_warning_v2.mp4"

VOICE = "en-US-AndrewNeural"
RATE = "+8%"        # essay cadence: his measured 168-182 wpm vs our 150

LABEL = "USCG HEARING, DAY 2 - DAVID LOCHRIDGE, FMR. DIR. OF MARINE OPS"
BAN_ALLEG = ("SWORN TESTIMONY AND ALLEGATIONS - NOT FINDINGS OF FACT. "
             "THE 2018 LAWSUITS SETTLED WITH NO RULING ON THE MERITS.")
BAN_NOCHG = ("NO PERSON HAS EVER BEEN CRIMINALLY CHARGED IN CONNECTION "
             "WITH THE LOSS OF THE TITAN.")

# Soundbites: source seconds, cut on whisper word boundaries.
BITES = {
    "sb_dismissed":  (8329.6, 8339.4),
    "sb_hull710":    (7830.9, 7846.0),
    "sb_inspect":    (8289.5, 8296.5),
    "sb_terminated": (12288.4, 12299.0),
    "sb_impasse":    (12322.5, 12330.5),
    "sb_whistle":    (13382.0, 13390.5),
    "sb_sue":        (20392.8, 20402.0),
    "sb_viewport":   (11533.9, 11553.5),
    "sb_email":      (21132.0, 21150.5),
}


def bite(key: str) -> dict:
    a, b = BITES[key]
    return {"type": "clip", "src": str(SRC), "in": a, "out": b,
            "label": LABEL, "caption_file": str(SUBS / f"{key}.ass"),
            "disclaimer": BAN_ALLEG}


def card(png_id: str, kb: bool = True, disclaimer: str | None = None) -> dict:
    """Reuse an already-rendered card PNG from the fusion cut, full-bleed."""
    return {"type": "gfx", "file": str(CARDS / f"{png_id}.png"),
            "kenburns": kb, "disclaimer": disclaimer}


def new(fn: str, kb: bool = True, **kw) -> dict:
    return {"type": "gfx", "fn": fn, "kenburns": kb, **kw}


# --------------------------------------------------------------------------
# SCRIPT. Narration: unchanged lines keep their beat ids (TTS cache hit);
# changed or new lines get NEW ids so the cache cannot serve stale audio.
# --------------------------------------------------------------------------

SCRIPT = [
 # ---- HOOK: extreme contrast in the first ten seconds ---------------------
 {"id": "h1", "v": new("st_warned"),
  "n": "In January twenty-eighteen, OceanGate's own director of marine "
       "operations put the warnings in writing."},
 {"id": "h2", "v": new("st_imploded"),
  "n": "Five years later, Titan imploded on its way to the Titanic. All five "
       "people aboard died instantly."},
 {"id": "h3", "v": new("st_charged"),
  "n": "And to this day, no one has ever been charged."},
 {"id": "h4", "v": bite("sb_dismissed"), "n": None},

 {"id": "t2", "v": new("title2", kb=False), "n": None, "tail": 3.2},

 {"id": "disc", "v": card("disc", kb=False),
  "n": "This film includes sworn testimony, and allegations from court filings "
       "and United States Coast Guard hearings. Allegations are not findings "
       "of fact. The twenty-eighteen lawsuits between OceanGate and David "
       "Lochridge were settled out of court, with no ruling on the merits and "
       "no admission by either side."},
 {"id": "src", "v": card("src", kb=False),
  "n": "The hearing footage in this documentary was recorded and published by "
       "the United States Coast Guard. As a work of the U.S. government it is "
       "in the public domain. Third-party exhibits shown at the hearing are "
       "not included in this film."},

 # ---- THE DIVE -------------------------------------------------------------
 {"id": "c1a", "v": card("c1a"),
  "n": "Shortly after nine fifteen on the morning of June eighteenth, "
       "twenty twenty-three - Father's Day - Titan slipped beneath the surface "
       "above the wreck of the Titanic, with five people aboard."},
 {"id": "c1b", "v": card("c1b"),
  "n": "At the controls was Stockton Rush, sixty-one, OceanGate's co-founder "
       "and chief executive. With him: French deep-sea explorer Paul-Henri "
       "Nargeolet, seventy-seven. British businessman and aviator Hamish "
       "Harding, fifty-eight. British-Pakistani businessman Shahzada Dawood, "
       "forty-eight. And his son Suleman, a nineteen-year-old university "
       "student."},
 {"id": "c1c", "v": card("c1c"),
  "n": "Roughly ninety minutes into the descent, at ten forty-seven in the "
       "morning local time, Titan texted its support ship, Polar Prince: "
       "dropped two weights. Seconds later, at a depth of about three thousand "
       "three hundred and forty meters, the last ping arrived. And then "
       "nothing."},
 {"id": "c1d", "v": card("c1d"),
  "n": "Whether that message meant a routine adjustment or the first sign of "
       "trouble is unknowable. A lawsuit filed by the Nargeolet family "
       "contends the crew was trying to abort. Investigators found the "
       "implosion came without warning, in milliseconds - faster than the "
       "human brain can perceive. All five aboard died instantly."},
 {"id": "c1f", "v": card("c1f"),
  "n": "For two days, the world clung to reports of rhythmic banging picked up "
       "by sonobuoys. Documents later obtained by the C-B-C show Canadian "
       "analysts were, at the time, highly confident the sounds were man-made. "
       "Investigators ultimately concluded the noises were never linked to "
       "Titan. The sub had been destroyed on day one."},
 {"id": "c1g", "v": new("st_1600"),
  "n": "On the morning of June twenty-second, a remotely operated vehicle from "
       "Pelagic Research Services, working from the ship Horizon Arctic, found "
       "Titan's debris on the seafloor - about sixteen hundred feet from the "
       "bow of the Titanic. That afternoon, Rear Admiral John Mauger announced "
       "the debris was consistent with a catastrophic implosion of the vessel, "
       "and that all five aboard were believed dead."},

 # ---- THE SUB --------------------------------------------------------------
 {"id": "sv_sub", "v": card("c2a"),
  "n": "Titan was a twenty-two-foot experimental submersible: a cylindrical "
       "carbon-fiber pressure hull about five inches thick, capped by titanium "
       "hemispheres, designed for a depth of four thousand meters, and piloted "
       "with a modified video-game controller."},
 {"id": "sv_seat", "v": new("st_seat"),
  "n": "Seats on its Titanic expeditions sold for as much as a quarter of a "
       "million dollars."},
 {"id": "c2b", "v": new("dq_unclassed"),
  "n": "Titan was never classed, never certified, never inspected - by any "
       "classification society, any regulator, anywhere."},

 # ---- THE WITNESS ----------------------------------------------------------
 {"id": "c3a", "v": card("c3a"),
  "n": "In September twenty twenty-four, the Coast Guard's Marine Board of "
       "Investigation convened public hearings in North Charleston, South "
       "Carolina. On day two, the board called the man who had put his "
       "warnings in writing five years before the disaster. What follows is "
       "his sworn testimony, from the Coast Guard's own record."},
 {"id": "b1", "v": bite("sb_hull710"), "n": None},
 {"id": "b2", "v": bite("sb_inspect"), "n": None},
 {"id": "c3c", "v": new("dq_report"),
  "n": "In January twenty-eighteen, OceanGate's director of marine operations, "
       "David Lochridge, had put his concerns in writing - a quality-inspection "
       "report, now Coast Guard exhibit C-G-zero-nine-eight, listing roughly "
       "two dozen deficiencies and urging further testing of the hull."},
 {"id": "c4b", "v": card("c4b"),
  "n": "I knew that hull would fail, Lochridge testified - speaking of Titan's "
       "first hull, which OceanGate scrapped after deep-dive testing revealed "
       "cracking. A second hull, built by new suppliers in twenty twenty and "
       "twenty twenty-one, made the fatal dive. His warnings, he said, were "
       "about the approach itself: the design, the refusal of independent "
       "testing, the culture."},
 {"id": "b3", "v": bite("sb_viewport"), "n": None},
 {"id": "c4d", "v": card("c4d"),
  "n": "The numbers vary by document. In sworn testimony, Lochridge said the "
       "manufacturer put the viewport at about one thousand meters. His "
       "twenty-eighteen court filing said thirteen hundred. The Coast Guard's "
       "final report would later describe the window as rated to just six "
       "hundred and fifty. Every one of those figures agrees on the only thing "
       "that matters: the Titanic lies at roughly thirty-eight hundred."},

 # ---- FIRED ----------------------------------------------------------------
 {"id": "c5a", "v": card("c5a"),
  "n": "Days after he put his concerns in writing, OceanGate fired him. "
       "Lochridge swore - in court filings, and again under oath in twenty "
       "twenty-four - that he was fired for raising the alarm. OceanGate, in "
       "a lawsuit it later settled, claimed otherwise. No court ever decided "
       "who was right."},
 {"id": "b4", "v": bite("sb_terminated"), "n": None},
 {"id": "b5", "v": bite("sb_impasse"), "n": None},
 {"id": "c6c", "v": card("c6c"),
  "n": "Lochridge testified that OceanGate pressured him during the legal "
       "fight, and that the system meant to protect him failed. OSHA never "
       "inspected OceanGate, and he withdrew his complaint when the case "
       "settled in November twenty-eighteen - with no admission by either "
       "side."},
 {"id": "b6", "v": bite("sb_whistle"), "n": None},
 {"id": "b7", "v": bite("sb_sue"), "n": None},
 {"id": "c6b2", "v": card("c6b2"),
  "n": "Eight months after his termination, still waiting on OSHA, Lochridge "
       "wrote to his case officer. Six years later, at the hearing, he read "
       "that email into the record."},
 {"id": "b8", "v": bite("sb_email"), "n": None},

 # ---- THE LETTER + FINDINGS -------------------------------------------------
 {"id": "c7a", "v": new("dq_mts"),
  "n": "That same spring, dozens of experts on the Marine Technology Society's "
       "manned-submersibles committee signed a letter addressed to Stockton "
       "Rush - now Coast Guard exhibit C-G-zero-six-eight - warning, "
       "unanimously, that OceanGate's current experimental approach could "
       "produce negative outcomes, from minor, to catastrophic."},
 {"id": "c8a", "v": card("c8a"),
  "n": "The Coast Guard's final report traced the likely beginning of the end "
       "to a year before the disaster: a loud bang as Titan surfaced from dive "
       "eighty, in July twenty twenty-two, which investigators concluded was "
       "likely the sound of the carbon-fiber hull delaminating. The N-T-S-B "
       "later found the sub should have been removed from service after that "
       "dive. Instead, it kept diving - until dive eighty-eight."},
 {"id": "c8b", "v": new("dq_prevent"),
  "n": "On August fifth, twenty twenty-five, the Marine Board released its "
       "final report. Its chair's conclusion: the loss of five lives was "
       "preventable. The board found the primary cause in OceanGate's own "
       "conduct - a failure to follow established engineering protocols for "
       "safety, testing, and maintenance - and described the company's safety "
       "culture as critically flawed."},
 {"id": "c8d", "v": card("c8d", disclaimer=BAN_NOCHG),
  "n": "And the board wrote that, had Stockton Rush survived, it would have "
       "recommended revoking his mariner credential, and referring the case to "
       "the Justice Department for investigation under the Seaman's "
       "Manslaughter statute. Because he died aboard Titan, no referral was "
       "ever made - and no one has ever been charged."},

 # ---- CLOSE ------------------------------------------------------------------
 {"id": "c9a", "v": card("c9a"),
  "n": "In a recorded interview two years before the disaster, Rush said he "
       "would like to be remembered as an innovator - that you are remembered "
       "for the rules you break. And that he had broken some, with what he "
       "called logic and good engineering behind him."},
 {"id": "c9b", "v": card("c9b", kb=False),
  "n": "Stockton Rush. Paul-Henri Nargeolet. Hamish Harding. Shahzada Dawood. "
       "Suleman Dawood. They died instantly, roughly thirty-three hundred "
       "meters down, about five hundred meters from the ship they had come to "
       "see. The warnings - from inside the company, and from the industry "
       "itself - had been in writing for five years."},
 {"id": "end1", "v": card("end1", kb=False),
  "n": "Sources for this program are listed in the description, along with a "
       "corrections policy. If we have got something wrong, tell us, and we "
       "will correct it."},
]

NEW_CARDS = {
    "st_warned":   lambda p: G.stat_card("Warned", "2018", p),
    "st_imploded": lambda p: G.stat_card("Imploded", "2023", p),
    "st_charged":  lambda p: G.stat_card("Charged", "NO ONE", p),
    "st_1600":     lambda p: G.stat_card("From the Titanic", "1,600 FT", p),
    "st_seat":     lambda p: G.stat_card("Per seat", "$250,000", p),
    "title2":      lambda p: G.title_sunny("Five years before Titan",
                                           "The Warning", "Warning", p),
    "dq_unclassed": lambda p: G.doc_quote(
        "Never classed. Never certified. Never inspected - by any "
        "classification society, any regulator, anywhere.",
        "Never inspected",
        "- Status of Titan, per the investigative record", p),
    "dq_report": lambda p: G.doc_quote(
        "Now is the time to properly address items that may pose a safety "
        "risk to personnel.",
        "safety risk to personnel",
        "- January 2018 report email, as read into the hearing record "
        "(exhibit CG-098)", p),
    "dq_mts": lambda p: G.doc_quote(
        "...the current experimental approach... could result in negative "
        "outcomes (from minor to catastrophic)...",
        "minor to catastrophic",
        "- Marine Technology Society letter to Stockton Rush, March 2018 "
        "(exhibit CG-068)", p),
    "dq_prevent": lambda p: G.doc_quote(
        "The loss of five lives was preventable.",
        "preventable",
        "- Chair of the Marine Board of Investigation, final report, "
        "August 5, 2025", p),
}


# --------------------------------------------------------------------------

def probe_dur(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


async def _tts(text: str, path: Path) -> None:
    import edge_tts
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(path))


def narrate() -> dict[str, float]:
    VO.mkdir(parents=True, exist_ok=True)
    durs = {}
    todo = [b for b in SCRIPT if b.get("n")]
    for i, b in enumerate(todo, 1):
        p = VO / f"sv_{b['id']}.mp3"      # own namespace: rate differs from v1
        if not p.exists():
            print(f"  [{i:>2}/{len(todo)}] tts {b['id']}")
            asyncio.run(_tts(b["n"], p))
        durs[b["id"]] = probe_dur(p)
    return durs


def make_bite_subs() -> None:
    SUBS.mkdir(exist_ok=True)
    for name, (a, b) in BITES.items():
        if (SUBS / f"{name}.ass").exists():
            continue
        print(f"  subs {name}")
        cut_segment(SRC, a, b, SUBS / name, speaker="WITNESS")


def make_new_cards() -> dict[str, Path]:
    CARDS.mkdir(exist_ok=True)
    made = {}
    for key, fn in NEW_CARDS.items():
        p = CARDS / f"sv_{key}.png"
        made[key] = p
        if not p.exists():
            print(f"  card {key}")
            fn(p)
    return made


def build_timeline(durs, newcards) -> dict:
    segs = []
    wm_i = 0
    for b in SCRIPT:
        v, bid = dict(b["v"]), b["id"]
        d = durs.get(bid, 0.0)
        dur = (d + float(b.get("tail", 1.0))) if d else float(b.get("tail", 0.0))

        if v["type"] == "gfx":
            png = v.get("file") or str(newcards[v["fn"]])
            seg = {"type": "clip", "src": png, "in": 0,
                   "out": dur if dur > 0 else 4.0, "mute": True,
                   "vo": str(VO / f"sv_{bid}.mp3") if d else None,
                   "kenburns": v.get("kenburns"),
                   "disclaimer": v.get("disclaimer")}
        else:
            seg = v
            seg["wm"] = wm_i % 4
            wm_i += 1
        segs.append({k: val for k, val in seg.items() if val is not None and val is not False})
    return {"segments": segs,
            "music": {"src": str(BUILD / "bed.wav"), "volume": 0.055}}


def main() -> int:
    nwords = sum(len((b.get("n") or "").split()) for b in SCRIPT)
    bites_s = sum(b - a for a, b in BITES.values())
    print(f"\n  EPISODE 002 v2 - video-essay recut")
    print(f"  {len(SCRIPT)} beats | {nwords} narration words | "
          f"{bites_s:.0f}s of soundbites\n")

    if not SRC.exists():
        sys.exit(f"source not found: {SRC}")
    if not (BUILD / "bed.wav").exists():
        import music_bed
        music_bed.render()

    print("  [1/4] soundbite subtitles")
    make_bite_subs()
    print("  [2/4] narration")
    durs = narrate()
    print("  [3/4] cards")
    newcards = make_new_cards()
    print("  [4/4] render")
    tl = build_timeline(durs, newcards)
    (BUILD / "timeline_sunny.json").write_text(json.dumps(tl, indent=1),
                                               encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    edit.build(tl, OUT, BUILD / "work_sunny")
    dur = probe_dur(OUT)
    print(f"\n  DONE  {OUT}\n        {dur/60:.1f} min  "
          f"{OUT.stat().st_size/1e6:.0f} MB\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
