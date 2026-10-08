#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build_ep002.py - Episode 002: the Titan submersible warnings.

Fusion format, second outing:
  Dr Insanity side     cold open on the peak moment, chapters, fact/quote
                       cards, documentary narration, corrections posture
  MidwestSafety side   dialogue subtitles (speaker-colored .ass), source pill,
                       scene labels, roaming watermark, punch-in reframes

Every narration line either comes verbatim from the approved-language list in
research/legal_review.json or is a short factual bridge that only states what
is on screen. Testimony is CAPTIONED, not quoted. The mandatory disclaimer
cards from the legal review all appear.

Footage: USCG Marine Board of Investigation public hearing, Day 2 (Sept 17,
2024) - a work of the U.S. government, public domain under 17 U.S.C. 105.
Third-party exhibits played at the hearing are deliberately NOT cut into this
film; segments use the Coast Guard's own room camera.

    python build_ep002.py            # full build
    python build_ep002.py --script-only
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../TrueCrimeDoc/ep002
ROOT = HERE.parent                              # .../TrueCrimeDoc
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
OUT = ROOT / "out" / "ep002_titan_warning.mp4"

VOICE = "en-US-AndrewNeural"
RATE = "+0%"

# --------------------------------------------------------------------------
# Testimony segments (source seconds). Starts trimmed to clean sentence
# boundaries per the Whisper pass; s3 opens with board counsel's question.
# --------------------------------------------------------------------------

SEGMENTS = {
    "s0_open":       (8326, 8352, "WITNESS", None),
    "s1_role":       (2462, 2500, "WITNESS", None),
    "s2_email":      (7063, 7135, "WITNESS", None),
    "s3_hull":       (7813, 7940, "WITNESS", [(0.0, 2.5, "BOARD")]),
    "s4_dismissed":  (8272, 8360, "WITNESS", None),
    "s5_terminated": (12282, 12420, "WITNESS", None),
    "s6_whistle":    (13382, 13465, "WITNESS", None),
    "s7_threats":    (20383, 20465, "WITNESS", None),
    # The viewport discovery ("I was constantly refused... the manufacturer
    # states the viewport is only good for about 1,000 meters")
    "s8_viewport":   (11500, 11625, "WITNESS", None),
    # He reads his own August 2018 email to OSHA into the record
    "s9_osha":       (21092, 21205, "WITNESS", None),
}

PILL = "USCG HEARING - DAY 2"
WITNESS_LABEL = "DAVID LOCHRIDGE - FMR. DIRECTOR OF MARINE OPERATIONS"
# No punch-in crop: the hearing feed switches between the room camera and
# full-screen exhibit views mid-segment, and cropping an exhibit close-up
# produces an unrecognizable smear. The wide frame is always correct, and the
# exhibits (the tape-measured hull sample, the 2018 report email) are the
# strongest visuals in the film at full frame.
PRECROP = None

# Standing banner for every testimony segment (legal review: allegations card
# must ride with the Lochridge material).
BAN_ALLEG = ("SWORN TESTIMONY AND ALLEGATIONS - NOT FINDINGS OF FACT. "
             "THE 2018 LAWSUITS SETTLED WITH NO RULING ON THE MERITS.")
BAN_NOCHG = ("NO PERSON HAS EVER BEEN CRIMINALLY CHARGED IN CONNECTION "
             "WITH THE LOSS OF THE TITAN.")


def clip(seg_key: str, banner: str = BAN_ALLEG) -> dict:
    a, b, _, _ = SEGMENTS[seg_key]
    return {"type": "clip", "src": str(SRC), "in": a, "out": b,
            "pill": PILL, "label": WITNESS_LABEL,
            "caption_file": str(SUBS / f"{seg_key}.ass"),
            "disclaimer": banner, "grade": None}


# --------------------------------------------------------------------------
# SCRIPT - narration strictly from approved language + minimal bridges
# --------------------------------------------------------------------------

SCRIPT = [

 # ---- COLD OPEN: the peak moment, no branding first (both references) ----
 {"id": "open1", "v": clip("s0_open"), "n": None},

 {"id": "title", "v": {"type": "gfx", "fn": "title"}, "n": None, "tail": 3.5},

 {"id": "disc", "v": {"type": "gfx", "fn": "card_alleg"},
  "n": "This film includes sworn testimony, and allegations from court filings "
       "and United States Coast Guard hearings. Allegations are not findings "
       "of fact. The twenty-eighteen lawsuits between OceanGate and David "
       "Lochridge were settled out of court, with no ruling on the merits and "
       "no admission by either side."},

 {"id": "src", "v": {"type": "gfx", "fn": "card_footage"},
  "n": "The hearing footage in this documentary was recorded and published by "
       "the United States Coast Guard. As a work of the U.S. government it is "
       "in the public domain. Third-party exhibits shown at the hearing are "
       "not included in this film."},

 # ---- CH 1 - THE DIVE ----------------------------------------------------
 {"id": "c1", "v": {"type": "gfx", "fn": "ch", "num": "01",
                    "t": "The Dive", "s": "June 18, 2023"}, "n": None},

 {"id": "c1a", "v": {"type": "gfx", "fn": "depth"},
  "n": "Shortly after nine fifteen on the morning of June eighteenth, "
       "twenty twenty-three - Father's Day - Titan slipped beneath the surface "
       "above the wreck of the Titanic, with five people aboard."},

 {"id": "c1b", "v": {"type": "gfx", "fn": "card_five"},
  "n": "At the controls was Stockton Rush, sixty-one, OceanGate's co-founder "
       "and chief executive. With him: French deep-sea explorer Paul-Henri "
       "Nargeolet, seventy-seven. British businessman and aviator Hamish "
       "Harding, fifty-eight. British-Pakistani businessman Shahzada Dawood, "
       "forty-eight. And his son Suleman, a nineteen-year-old university "
       "student."},

 {"id": "c1c", "v": {"type": "gfx", "fn": "depth"},
  "n": "Roughly ninety minutes into the descent, at ten forty-seven in the "
       "morning local time, Titan texted its support ship, Polar Prince: "
       "dropped two weights. Seconds later, at a depth of about three thousand "
       "three hundred and forty meters, the last ping arrived. And then "
       "nothing."},

 {"id": "c1d", "v": {"type": "gfx", "fn": "card_instant"},
  "n": "Whether that message meant a routine adjustment or the first sign of "
       "trouble is unknowable. A lawsuit filed by the Nargeolet family "
       "contends the crew was trying to abort. Investigators found the "
       "implosion came without warning, in milliseconds - faster than the "
       "human brain can perceive. All five aboard died instantly."},

 {"id": "c1e", "v": {"type": "gfx", "fn": "tl_search"},
  "n": "That same day, a U.S. Navy acoustic system detected an anomaly "
       "consistent with an implosion near the dive site, and passed it to "
       "search commanders. It was not treated as definitive. The search went "
       "on."},

 {"id": "c1f", "v": {"type": "gfx", "fn": "card_sounds"},
  "n": "For two days, the world clung to reports of rhythmic banging picked up "
       "by sonobuoys. Documents later obtained by the C-B-C show Canadian "
       "analysts were, at the time, highly confident the sounds were man-made. "
       "Investigators ultimately concluded the noises were never linked to "
       "Titan. The sub had been destroyed on day one."},

 {"id": "c1g", "v": {"type": "gfx", "fn": "tl_search"},
  "n": "On the morning of June twenty-second, a remotely operated vehicle from "
       "Pelagic Research Services, working from the ship Horizon Arctic, found "
       "Titan's debris on the seafloor - about sixteen hundred feet from the "
       "bow of the Titanic. That afternoon, Rear Admiral John Mauger announced "
       "the debris was consistent with a catastrophic implosion of the vessel, "
       "and that all five aboard were believed dead."},

 # ---- CH 2 - THE SUB -----------------------------------------------------
 {"id": "c2", "v": {"type": "gfx", "fn": "ch", "num": "02",
                    "t": "The Sub", "s": "An experimental design"}, "n": None},

 {"id": "c2a", "v": {"type": "gfx", "fn": "hull"},
  "n": "Titan was a twenty-two-foot experimental submersible: a cylindrical "
       "carbon-fiber pressure hull about five inches thick, capped by titanium "
       "hemispheres, designed for a depth of four thousand meters, and piloted "
       "with a modified video-game controller. Seats on its Titanic "
       "expeditions sold for as much as a quarter of a million dollars."},

 {"id": "c2b", "v": {"type": "gfx", "fn": "card_unclassed"},
  "n": "Titan was never classed, never certified, never inspected - by any "
       "classification society, any regulator, anywhere."},

 # ---- CH 3 - THE WITNESS -------------------------------------------------
 {"id": "c3", "v": {"type": "gfx", "fn": "ch", "num": "03",
                    "t": "The Witness", "s": "Sworn testimony, Sept. 17, 2024"},
  "n": None},

 {"id": "c3a", "v": {"type": "gfx", "fn": "card_hearing"},
  "n": "In September twenty twenty-four, the Coast Guard's Marine Board of "
       "Investigation convened public hearings in North Charleston, South "
       "Carolina. On day two, the board called the man who had put his "
       "warnings in writing five years before the disaster. What follows is "
       "his sworn testimony, from the Coast Guard's own record."},

 {"id": "c3b", "v": clip("s1_role"), "n": None},

 {"id": "c3c", "v": {"type": "gfx", "fn": "card_report"},
  "n": "In January twenty-eighteen, OceanGate's director of marine operations, "
       "David Lochridge, had put his concerns in writing - a quality-inspection "
       "report, now Coast Guard exhibit C-G-zero-nine-eight, listing roughly "
       "two dozen deficiencies and urging further testing of the hull."},

 {"id": "c3d", "v": clip("s2_email"), "n": None},

 # ---- CH 4 - THE HULL ----------------------------------------------------
 {"id": "c4", "v": {"type": "gfx", "fn": "ch", "num": "04",
                    "t": "The Hull", "s": "Five inches of carbon fiber"},
  "n": None},

 {"id": "c4a", "v": clip("s3_hull"), "n": None},

 {"id": "c4b", "v": {"type": "gfx", "fn": "hull"},
  "n": "I knew that hull would fail, Lochridge testified - speaking of Titan's "
       "first hull, which OceanGate scrapped after deep-dive testing revealed "
       "cracking. A second hull, built by new suppliers in twenty twenty and "
       "twenty twenty-one, made the fatal dive. His warnings, he said, were "
       "about the approach itself: the design, the refusal of independent "
       "testing, the culture."},

 {"id": "c4c", "v": clip("s4_dismissed"), "n": None},

 {"id": "c4c2", "v": clip("s8_viewport"), "n": None},

 {"id": "c4d", "v": {"type": "gfx", "fn": "card_viewport"},
  "n": "The numbers vary by document. In sworn testimony, Lochridge said the "
       "manufacturer put the viewport at about one thousand meters. His "
       "twenty-eighteen court filing said thirteen hundred. The Coast Guard's "
       "final report would later describe the window as rated to just six "
       "hundred and fifty. Every one of those figures agrees on the only thing "
       "that matters: the Titanic lies at roughly thirty-eight hundred."},

 # ---- CH 5 - TEN MINUTES -------------------------------------------------
 {"id": "c5", "v": {"type": "gfx", "fn": "ch", "num": "05",
                    "t": "Ten Minutes", "s": "January 19, 2018"}, "n": None},

 {"id": "c5a", "v": {"type": "gfx", "fn": "card_fired"},
  "n": "Days after he put his concerns in writing, OceanGate fired him. "
       "Lochridge swore - in court filings, and again under oath in twenty "
       "twenty-four - that he was fired for raising the alarm. OceanGate, in "
       "a lawsuit it later settled, claimed otherwise. No court ever decided "
       "who was right."},

 {"id": "c5b", "v": clip("s5_terminated"), "n": None},

 # ---- CH 6 - THE FIGHT ---------------------------------------------------
 {"id": "c6", "v": {"type": "gfx", "fn": "ch", "num": "06",
                    "t": "The Fight", "s": "Whistleblower, then defendant"},
  "n": None},

 {"id": "c6a", "v": clip("s6_whistle"), "n": None},

 {"id": "c6b", "v": clip("s7_threats"), "n": None},

 {"id": "c6b2", "v": {"type": "gfx", "fn": "card_osha18"},
  "n": "Eight months after his termination, still waiting on OSHA, Lochridge "
       "wrote to his case officer. Six years later, at the hearing, he read "
       "that email into the record."},

 {"id": "c6b3", "v": clip("s9_osha"), "n": None},

 {"id": "c6c", "v": {"type": "gfx", "fn": "card_settle"},
  "n": "Lochridge testified that OceanGate pressured him during the legal "
       "fight, and that the system meant to protect him failed. OSHA never "
       "inspected OceanGate, and he withdrew his complaint when the case "
       "settled in November twenty-eighteen - with no admission by either "
       "side."},

 # ---- CH 7 - THE LETTER --------------------------------------------------
 {"id": "c7", "v": {"type": "gfx", "fn": "ch", "num": "07",
                    "t": "The Letter", "s": "The industry warns Rush"},
  "n": None},

 {"id": "c7a", "v": {"type": "gfx", "fn": "quote_mts"},
  "n": "That same spring, dozens of experts on the Marine Technology Society's "
       "manned-submersibles committee signed a letter addressed to Stockton "
       "Rush - now Coast Guard exhibit C-G-zero-six-eight - warning, "
       "unanimously, that OceanGate's current experimental approach could "
       "produce negative outcomes, from minor, to catastrophic."},

 # ---- CH 8 - DIVE 88 -----------------------------------------------------
 {"id": "c8", "v": {"type": "gfx", "fn": "ch", "num": "08",
                    "t": "Dive 88", "s": "The findings"}, "n": None},

 {"id": "c8a", "v": {"type": "gfx", "fn": "card_dive80"},
  "n": "The Coast Guard's final report traced the likely beginning of the end "
       "to a year before the disaster: a loud bang as Titan surfaced from dive "
       "eighty, in July twenty twenty-two, which investigators concluded was "
       "likely the sound of the carbon-fiber hull delaminating. The N-T-S-B "
       "later found the sub should have been removed from service after that "
       "dive. Instead, it kept diving - until dive eighty-eight."},

 {"id": "c8b", "v": {"type": "gfx", "fn": "quote_prevent"},
  "n": "On August fifth, twenty twenty-five, the Marine Board released its "
       "final report. Its chair's conclusion: the loss of five lives was "
       "preventable. The board found the primary cause in OceanGate's own "
       "conduct - a failure to follow established engineering protocols for "
       "safety, testing, and maintenance - and described the company's safety "
       "culture as critically flawed."},

 {"id": "c8c", "v": {"type": "gfx", "fn": "card_cause"},
  "n": "The Coast Guard could not say for certain where the failure began - at "
       "the adhesive joint of the forward titanium dome, or in the carbon "
       "fiber near the forward end. On what mattered, both federal "
       "investigations agreed: it did not have to happen."},

 {"id": "c8d", "v": {"type": "gfx", "fn": "card_referral"},
  "n": "And the board wrote that, had Stockton Rush survived, it would have "
       "recommended revoking his mariner credential, and referring the case to "
       "the Justice Department for investigation under the Seaman's "
       "Manslaughter statute. Because he died aboard Titan, no referral was "
       "ever made - and no one has ever been charged."},

 # ---- CH 9 - WHAT WAS LEFT -----------------------------------------------
 {"id": "c9", "v": {"type": "gfx", "fn": "ch", "num": "09",
                    "t": "What Was Left", "s": ""}, "n": None},

 {"id": "c9a", "v": {"type": "gfx", "fn": "card_rush"},
  "n": "In a recorded interview two years before the disaster, Rush said he "
       "would like to be remembered as an innovator - that you are remembered "
       "for the rules you break. And that he had broken some, with what he "
       "called logic and good engineering behind him."},

 {"id": "c9b", "v": {"type": "gfx", "fn": "card_names"},
  "n": "Stockton Rush. Paul-Henri Nargeolet. Hamish Harding. Shahzada Dawood. "
       "Suleman Dawood. They died instantly, roughly thirty-three hundred "
       "meters down, about five hundred meters from the ship they had come to "
       "see. The warnings - from inside the company, and from the industry "
       "itself - had been in writing for five years."},

 {"id": "end1", "v": {"type": "gfx", "fn": "card_sources"},
  "n": "Sources for this program are listed in the description, along with a "
       "corrections policy. If we have got something wrong, tell us, and we "
       "will correct it."},
]


# --------------------------------------------------------------------------

def probe_dur(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


async def _tts_timed(text: str, mp3: Path) -> list[dict]:
    """Synthesize + capture word-boundary events (for keyword pops)."""
    import edge_tts
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
    words, audio = [], bytearray()
    async for ch in comm.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append({"text": ch.get("text", ""),
                          "start": ch["offset"] / 1e7,
                          "end": (ch["offset"] + ch["duration"]) / 1e7})
    mp3.write_bytes(bytes(audio))
    return words


def narrate(force: bool = False) -> dict[str, float]:
    VO.mkdir(parents=True, exist_ok=True)
    durs: dict[str, float] = {}
    todo = [b for b in SCRIPT if b.get("n")]
    for i, b in enumerate(todo, 1):
        p = VO / f"{b['id']}.mp3"
        wj = VO / f"{b['id']}.words.json"
        if force or not p.exists() or not wj.exists():
            print(f"  [{i:>2}/{len(todo)}] tts {b['id']}")
            words = asyncio.run(_tts_timed(b["n"], p))
            wj.write_text(json.dumps(words), encoding="utf-8")
        durs[b["id"]] = probe_dur(p)
    return durs


# --------------------------------------------------------------------------
# Keyword pops - curated per beat, never auto-picked: on legally sensitive
# sentences the WRONG popped word changes the meaning. match = the spoken
# word that triggers the pop; show = what appears on screen.
# --------------------------------------------------------------------------

POPS = {
    "c1a":  [{"match": "five", "show": "FIVE PEOPLE ABOARD"}],
    "c1c":  [{"match": "weights", "show": "'DROPPED TWO WTS'"},
             {"match": "nothing", "show": "THEN - NOTHING"}],
    "c1d":  [{"match": "milliseconds", "show": "MILLISECONDS"}],
    "c1e":  [{"match": "anomaly", "show": "ACOUSTIC ANOMALY"}],
    "c1f":  [{"match": "man-made", "show": "'MAN-MADE'"},
             {"match": "one", "show": "DESTROYED ON DAY ONE"}],
    "c1g":  [{"match": "sixteen", "show": "1,600 FT FROM TITANIC"}],
    "c2a":  [{"match": "five", "show": "5-INCH HULL"},
             {"match": "quarter", "show": "$250,000 A SEAT"}],
    "c2b":  [{"match": "classed", "show": "NEVER CLASSED"},
             {"match": "certified", "show": "NEVER CERTIFIED"},
             {"match": "inspected", "show": "NEVER INSPECTED"}],
    "c3a":  [{"match": "sworn", "show": "SWORN TESTIMONY"}],
    "c3c":  [{"match": "dozen", "show": "~24 DEFICIENCIES"}],
    "c4b":  [{"match": "fail", "show": "'I KNEW THAT HULL WOULD FAIL'"},
             {"match": "second", "show": "A SECOND HULL DOVE"}],
    "c4d":  [{"match": "thousand", "show": "1,000 M"},
             {"match": "thirteen", "show": "1,300 M"},
             {"match": "fifty", "show": "650 M"},
             {"match": "thirty-eight", "show": "TITANIC: 3,800 M"}],
    "c5a":  [{"match": "fired", "show": "FIRED"},
             {"match": "court", "show": "NO COURT EVER DECIDED"}],
    "c6b2": [{"match": "record", "show": "READ INTO THE RECORD"}],
    "c6c":  [{"match": "osha", "show": "OSHA NEVER INSPECTED"},
             {"match": "admission", "show": "NO ADMISSION"}],
    "c7a":  [{"match": "unanimously", "show": "UNANIMOUSLY"},
             {"match": "catastrophic", "show": "'MINOR TO CATASTROPHIC'"}],
    "c8a":  [{"match": "bang", "show": "A LOUD BANG"},
             {"match": "delaminating", "show": "DELAMINATION"},
             {"match": "eighty-eight", "show": "DIVE 88"}],
    "c8b":  [{"match": "preventable", "show": "'PREVENTABLE'"},
             {"match": "flawed", "show": "'CRITICALLY FLAWED'"}],
    "c8c":  [{"match": "happen", "show": "IT DID NOT HAVE TO HAPPEN"}],
    "c8d":  [{"match": "manslaughter", "show": "SEAMAN'S MANSLAUGHTER"},
             {"match": "charged", "show": "NO ONE EVER CHARGED"}],
    "c9a":  [{"match": "break", "show": "'THE RULES YOU BREAK'"}],
}


def _norm(s: str) -> str:
    return "".join(c for c in s.lower() if c.isalnum() or c == "-")


def pops_for(bid: str) -> list[dict]:
    spec = POPS.get(bid)
    if not spec:
        return []
    wj = VO / f"{bid}.words.json"
    if not wj.exists():
        return []
    words = json.loads(wj.read_text(encoding="utf-8"))
    out, cursor = [], 0
    for item in spec:
        tgt = _norm(item["match"])
        for k in range(cursor, len(words)):
            if _norm(words[k]["text"]).startswith(tgt):
                a = words[k]["start"]
                b = max(words[k]["end"] + 1.1, a + 1.5)
                out.append({"a": round(a, 2), "b": round(b, 2),
                            "text": item["show"]})
                cursor = k + 1
                break
    return out


def make_subs(force: bool = False) -> None:
    SUBS.mkdir(exist_ok=True)
    for name, (a, b, spk, smap) in SEGMENTS.items():
        ass = SUBS / f"{name}.ass"
        if ass.exists() and not force:
            continue
        print(f"  subs {name} [{a}-{b}]")
        cut_segment(SRC, a, b, SUBS / name, speaker=spk, speaker_map=smap)


def make_cards() -> dict[str, Path]:
    CARDS.mkdir(exist_ok=True)
    made: dict[str, Path] = {}

    def note(bid, fn):
        p = CARDS / f"{bid}.png"
        fn(p)
        made[bid] = p

    for b in SCRIPT:
        v = b["v"]
        if v["type"] != "gfx":
            continue
        bid, fn = b["id"], v["fn"]
        p = CARDS / f"{bid}.png"
        made[bid] = p
        if p.exists():
            continue
        print(f"  card {bid} ({fn})")

        if fn == "title":
            G.title_card("The Warning", kicker="Titan - June 18, 2023",
                         sub="A documentary from the public record of the "
                             "U.S. Coast Guard Marine Board of Investigation",
                         out=p)
        elif fn == "ch":
            G.chapter_card(v["num"], v["t"], v.get("s", ""), p)
        elif fn == "depth":
            G.depth_card(p)
        elif fn == "hull":
            G.titan_hull_card(p)
        elif fn == "card_alleg":
            G.quote_card(
                "This film includes sworn testimony and allegations from court "
                "filings and U.S. Coast Guard hearings. Allegations are not "
                "findings of fact. The 2018 lawsuits between OceanGate and "
                "David Lochridge were settled out of court, with no ruling on "
                "the merits and no admission by either side.",
                "", p, kicker="Before we begin")
        elif fn == "card_footage":
            G.fact_card("About This Footage", [
                ("Source", "U.S. Coast Guard Marine Board of Investigation - "
                           "public hearing, September 2024"),
                ("Rights", "A work of the U.S. government - public domain, "
                           "17 U.S.C. 105"),
                ("Exhibits", "Third-party exhibits shown at the hearing are "
                             "not included in this film"),
                ("Affiliation", "This channel is not affiliated with or "
                                "endorsed by the U.S. Coast Guard"),
            ], p)
        elif fn == "card_five":
            G.fact_card("Five Aboard", [
                ("Stockton Rush, 61", "OceanGate co-founder and CEO, piloting"),
                ("Paul-Henri Nargeolet, 77", "French deep-sea explorer"),
                ("Hamish Harding, 58", "British businessman and aviator"),
                ("Shahzada Dawood, 48", "British-Pakistani businessman"),
                ("Suleman Dawood, 19", "University student, his son"),
            ], p, note="Roles as described by OceanGate and news coverage.")
        elif fn == "card_instant":
            G.quote_card(
                "Federal investigators concluded the implosion occurred in "
                "milliseconds - faster than human perception - and that all "
                "five occupants died instantly on June 18, 2023.",
                "- USCG and NTSB findings", p, kicker="For the record")
        elif fn == "tl_search":
            G.timeline_card([
                ("JUN 18", "9:17 a.m. - Titan begins its descent"),
                ("JUN 18", "10:47 a.m. - final message; contact lost"),
                ("JUN 18", "7:10 p.m. - Coast Guard notified"),
                ("JUN 20-21", "Sonobuoys record unexplained noises"),
                ("JUN 22", "ROV finds debris 1,600 ft from Titanic's bow"),
            ], "THE SEARCH", highlight=4, out=p)
        elif fn == "card_sounds":
            G.quote_card(
                "Underwater sounds detected during the search were never "
                "linked to the Titan. Investigators concluded the occupants "
                "had died on June 18, before the sounds were recorded.",
                "- Investigative findings", p, kicker="The banging")
        elif fn == "card_unclassed":
            G.quote_card(
                "Never classed. Never certified. Never inspected - by any "
                "classification society, any regulator, anywhere.",
                "- Status of Titan, per the investigative record", p,
                kicker="The paperwork that did not exist")
        elif fn == "card_hearing":
            G.fact_card("The Hearing", [
                ("Body", "U.S. Coast Guard Marine Board of Investigation - "
                         "the Coast Guard's highest level of inquiry"),
                ("Where", "North Charleston, South Carolina"),
                ("When", "September 16-27, 2024 - nine days of testimony"),
                ("Day 2", "David Lochridge, former Director of Marine "
                          "Operations, under oath"),
            ], p)
        elif fn == "card_report":
            G.quote_card(
                "Now is the time to properly address items that may pose a "
                "safety risk to personnel.",
                "- From the January 2018 report email, as read into the "
                "hearing record (exhibit CG-098)", p, kicker="The report")
        elif fn == "card_viewport":
            G.fact_card("The Viewport", [
                ("Sworn testimony, 2024", "Manufacturer put it at about "
                                          "1,000 meters"),
                ("Lochridge's 2018 filing", "Certified to 1,300 meters"),
                ("USCG final report", "Rated to 650 meters"),
                ("The Titanic", "Lies at roughly 3,800 meters"),
            ], p, note="Figures come from different documents; all agree it "
                       "was never rated for Titanic depth.")
        elif fn == "card_osha18":
            G.quote_card(
                "Just a quick mail to see what, if any, progress has been "
                "made in my claim.",
                "- Lochridge to his OSHA case officer, August 29, 2018, as "
                "read into the hearing record", p, kicker="Eight months on")
        elif fn == "card_fired":
            G.quote_card(
                "Lochridge swore he was fired for raising the alarm. "
                "OceanGate, in a lawsuit it later settled, claimed otherwise. "
                "No court ever decided who was right.",
                "", p, kicker="January 19, 2018")
        elif fn == "card_settle":
            G.fact_card("How It Ended", [
                ("OceanGate sued", "June 2018 - alleged breach and disclosure; "
                                   "Lochridge denied it and countersued"),
                ("OSHA", "Never inspected OceanGate"),
                ("Settled", "November 2018 - confidential, no admission, no "
                            "ruling on the merits"),
            ], p, note="Allegations on both sides were never adjudicated.")
        elif fn == "quote_mts":
            G.quote_card(
                "...the current experimental approach... could result in "
                "negative outcomes (from minor to catastrophic)...",
                "- Marine Technology Society letter addressed to Stockton "
                "Rush, March 2018 (exhibit CG-068)", p, kicker="The industry's warning")
        elif fn == "card_dive80":
            G.timeline_card([
                ("JUL 2022", "Dive 80 - loud bang heard as Titan surfaces"),
                ("2022-23", "Investigators: likely hull delamination; NTSB "
                            "said it should have been removed from service"),
                ("JUN 2023", "Dive 88 - the final dive"),
            ], "THE LAST YEAR", highlight=2, out=p)
        elif fn == "quote_prevent":
            G.quote_card(
                "The loss of five lives was preventable.",
                "- Chair of the Marine Board of Investigation, final report, "
                "August 5, 2025", p, kicker="The finding")
        elif fn == "card_cause":
            G.quote_card(
                "The Coast Guard could not conclusively determine whether the "
                "failure began at the forward dome's adhesive joint or in the "
                "carbon fiber itself.",
                "- USCG Marine Board of Investigation final report", p,
                kicker="Where it began")
        elif fn == "card_referral":
            G.quote_card(
                "Had Stockton Rush survived, the board would have recommended "
                "referring the case for investigation under the Seaman's "
                "Manslaughter statute. No referral was ever made - and no one "
                "has ever been charged.",
                "- Per the USCG final report, August 2025", p,
                kicker="For the record")
        elif fn == "card_rush":
            G.quote_card(
                "You're remembered for the rules you break.",
                "- Stockton Rush, recorded interview, 2021", p,
                kicker="In his own words")
        elif fn == "card_names":
            G.fact_card("June 18, 2023", [
                ("Stockton Rush", "61"),
                ("Paul-Henri Nargeolet", "77"),
                ("Hamish Harding", "58"),
                ("Shahzada Dawood", "48"),
                ("Suleman Dawood", "19"),
            ], p, note="Died instantly, roughly 3,300 meters down.")
        elif fn == "card_sources":
            G.fact_card("Sources", [
                ("Footage", "USCG Marine Board of Investigation public "
                            "hearing, Day 2, Sept. 17, 2024"),
                ("Findings", "USCG MBI final report, Aug. 5, 2025; NTSB "
                             "report, Oct. 2025"),
                ("Records", "Court filings, 2018; USCG exhibits CG-068, "
                            "CG-098"),
                ("Corrections", "Policy and contact in the description"),
            ], p, note="Full source list and corrections policy in the description.")
        else:
            raise ValueError(f"unknown gfx fn {fn!r}")
    return made


# Beats that stay full-frame: pure typography reads better uncarded.
FULLFRAME = {"title"} | {f"c{i}" for i in range(1, 10)}


def build_timeline(durs: dict[str, float], cards: dict[str, Path],
                   sunny: dict) -> dict:
    segs = []
    wm_i = 0
    for b in SCRIPT:
        v, bid = dict(b["v"]), b["id"]
        d = durs.get(bid, 0.0)
        dur = (d + float(b.get("tail", 1.4))) if d else float(b.get("tail", 0.0))

        if v["type"] == "gfx":
            seg = {"type": "clip", "src": str(cards[bid]), "in": 0,
                   "out": dur if dur > 0 else 4.5, "mute": True,
                   "vo": str(VO / f"{bid}.mp3") if d else None,
                   "disclaimer": v.get("disclaimer")}
            if bid not in FULLFRAME:
                seg["style"] = "sunny"
                seg["sunny"] = sunny
                seg["kenburns"] = True
            pops = pops_for(bid)
            if pops:
                seg["pops"] = pops
        else:
            seg = v
            # Testimony rides in the card frame too; the blurred blowup of the
            # hearing room fills the edges. Audio is the hearing room.
            seg["style"] = "sunny"
            seg["sunny"] = sunny
            seg["wm"] = wm_i % 4
            wm_i += 1
        segs.append({k: val for k, val in seg.items() if val is not None})
    return {"segments": segs,
            "music": {"src": str(BUILD / "bed.wav"), "volume": 0.055}}


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--script-only", action="store_true")
    ap.add_argument("--force-tts", action="store_true")
    a = ap.parse_args()

    nwords = sum(len((b.get("n") or "").split()) for b in SCRIPT)
    tmin = sum(SEGMENTS[k][1] - SEGMENTS[k][0] for k in SEGMENTS) / 60
    print(f"\n  EPISODE 002 - the Titan warning")
    print(f"  {len(SCRIPT)} beats | {nwords} narration words | "
          f"{tmin:.1f} min testimony\n")
    if a.script_only:
        return 0

    if not SRC.exists():
        sys.exit(f"source not found: {SRC}")

    print("  [1/4] dialogue subtitles")
    make_subs()
    print("  [2/4] narration")
    durs = narrate(force=a.force_tts)
    print("  [3/4] cards")
    cards = make_cards()
    print("  [4/4] render")
    tl = build_timeline(durs, cards)
    (BUILD / "timeline.json").parent.mkdir(parents=True, exist_ok=True)
    (BUILD / "timeline.json").write_text(json.dumps(tl, indent=1), encoding="utf-8")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    edit.build(tl, OUT, BUILD / "work")
    dur = probe_dur(OUT)
    print(f"\n  DONE  {OUT}\n        {dur/60:.1f} min  "
          f"{OUT.stat().st_size/1e6:.0f} MB\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
