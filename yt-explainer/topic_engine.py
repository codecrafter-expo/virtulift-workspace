#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
topic_engine.py - Topic & title generator for the 15-item explainer format.

Encodes the rules reverse-engineered from @EverythingProfessor
(see EVERYTHINGPROFESSOR-TEARDOWN.md). The two rules that produced a 39x
view spread on that channel, with everything else held constant:

  1. SELF-ANSWERABILITY  The promise must be something the viewer cannot
     already know about themselves. "Your Blood Type" flopped at 10.8K
     because the viewer already knows it. "Rare DNA Traits You Might Have
     Without Knowing" hit 423.9K because they cannot.

  2. VALENCE  Hidden-advantage framing outperforms clinical/distress
     framing on identical subject matter. Distress imagery also trips
     YouTube's safety classifiers, which suppresses Browse and Suggested.
     Note that TABOO (forbidden, secret, industry tricks) is a separate
     axis and performs well. Taboo pulls; suffering repels.

Deterministic rules engine - no API keys, no network, no cost. Run offline.

Usage:
    python topic_engine.py --generate 25
    python topic_engine.py --generate 40 --min-score 70 --out ranked.csv
    python topic_engine.py --score "Every Rare DNA Trait You Might Have Without Knowing"
    python topic_engine.py --audit          # scores the real hits and flops
"""

import argparse
import csv
import re
import sys
from dataclasses import dataclass, field
from typing import List, Optional

# --------------------------------------------------------------------------
# Lexicons
# --------------------------------------------------------------------------

# Attributes the viewer ALREADY KNOWS about themselves. A title promising to
# reveal one of these has no curiosity gap. Hard reject.
SELF_ANSWERABLE = [
    "blood type", "your age", "your height", "your weight", "your name",
    "your birthday", "your zodiac", "star sign", "your job", "your salary",
    "your eye colour", "your eye color", "your hair colour", "your hair color",
    "your gender", "your nationality", "your hometown",
]

# Curiosity-gap markers. The single highest-weight signal on the channel:
# both videos using "Without Knowing" were the #1 and #3 performers.
CURIOSITY_GAP = [
    "without knowing", "without realizing", "without realising",
    "you never notice", "you don't know", "you didn't know",
    "might have", "you never learned", "nobody tells you",
    "without you knowing", "you can't see", "you never see",
    "without saying", "without noticing", "without telling",
]

# Titles that correct a SPECIFIC false belief the viewer currently holds.
# "Beyond The Five" names the wrong answer the viewer is confident about.
# This is a distinct mechanism from a plain curiosity gap and it is arguably
# stronger - the viewer has to click to find out they were wrong.
FALSE_BELIEF = [
    "beyond the", "you were taught", "you were told", "more than you",
    "the truth about", "isn't what", "wrong about", "still has",
    "nobody ever taught", "we still can't",
]

# Positive / hidden-advantage framing.
ADVANTAGE = [
    "hidden advantage", "hidden talent", "superpower", "secret ability",
    "advantage", "talent", "gift", "strength", "boost", "edge",
    "still has", "beyond the", "you already have",
]

# Forbidden-knowledge framing. Distinct from distress - this axis performs.
TABOO = [
    "secret", "forbidden", "banned", "they don't want", "casinos", "casino",
    "industry", "classified", "hidden rule", "trick", "tricks", "loophole",
    "craziest", "strangest", "disturbing", "insane",
]

# Distress / clinical framing. Suppressed by safety classifiers and
# unappealing on the thumbnail grid.
DISTRESS = [
    "disorder", "disease", "illness", "suffering", "trauma", "dying",
    "death of", "abuse", "victim", "tragedy", "grief", "depression",
    "self-harm", "terminal", "fatal", "agony", "torture",
]

# Softer clinical vocabulary. Penalised unless rescued by advantage framing.
CLINICAL = [
    "syndrome", "diagnosis", "diagnosed", "condition", "symptom",
    "pathology", "deficiency", "dysfunction",
]

# Topics carrying Your-Money-Or-Your-Life sourcing burden. Not a reject -
# a flag. Every factual claim needs a citable source held on file.
YMYL = [
    "health", "medical", "medicine", "drug", "drugs", "diet", "cure",
    "treatment", "brain", "body", "sleep", "mental", "血",
    "invest", "money", "financial", "tax", "legal",
]

OPENERS = ["every ", "everything "]


# --------------------------------------------------------------------------
# Data model
# --------------------------------------------------------------------------

@dataclass
class Topic:
    """A topic seed.

    subject MUST be a bare noun phrase with no hook language in it - the
    template supplies the hook. Putting "You Never Notice" in the subject
    produces "...You Never Notice You Never Notice".

    item_pool is how many DISTINCT concrete items exist. The format needs
    15, so anything under 15 cannot be produced.

    templates whitelists which grammars actually read well for this subject.
    custom holds hand-written titles that beat anything combinatorial.
    """
    subject: str            # bare noun, singular, no hook language
    payload: str            # the ONE word set in red on the thumbnail
    domain: str
    item_pool: int
    templates: List[str] = field(default_factory=list)
    custom: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    note: str = ""


@dataclass
class Scored:
    title: str
    score: int
    payload: str
    domain: str
    item_pool: int
    reasons: List[str]
    rejected: bool
    ymyl: bool


# --------------------------------------------------------------------------
# Title grammars, lifted from the channel
# --------------------------------------------------------------------------

MIGHT_HAVE   = "Every {subject} You Might Have Without Knowing"
HAVE_WITHOUT = "Every {subject} You Have Without Knowing"
HIDDEN_HAVE  = "Every Hidden {subject} You Already Have"
NEVER_NOTICE = "Every {subject} You Never Notice"
NOBODY_TAUGHT= "Every {subject} Nobody Ever Taught You"
PLAIN_SIGHT  = "Every {subject} Hiding in Plain Sight"
BODY_STILL   = "Every {subject} Your Body Still Has"
BRAIN_USES   = "Every {subject} Your Brain Uses Without Asking You"
EXPLAINED    = "Every {subject} Explained"
CRAZIEST     = "The Craziest {subject} in History, Explained"
SHOULD_KNOW  = "Everything About {subject} You SHOULD Know"

TITLE_TEMPLATES = [MIGHT_HAVE, HAVE_WITHOUT, HIDDEN_HAVE, NEVER_NOTICE,
                   NOBODY_TAUGHT, PLAIN_SIGHT, BODY_STILL, BRAIN_USES,
                   EXPLAINED, CRAZIEST, SHOULD_KNOW]


def grammar_ok(title: str) -> bool:
    """Reject combinatorial garbage before it ever reaches the scorer."""
    t = title.lower()
    # A hook phrase appearing twice: "You Never Notice You Never Notice"
    for phrase in CURIOSITY_GAP:
        if t.count(phrase) > 1:
            return False
    # Stacked hooks from subject and template colliding
    gap_count = sum(t.count(p) for p in CURIOSITY_GAP)
    if gap_count > 1:
        return False
    # Second person piling up
    if len(re.findall(r"\byou\b|\byour\b", t)) > 3:
        return False
    # Adjacent duplicate words
    if re.search(r"\b(\w+)\s+\1\b", t):
        return False
    return True


# --------------------------------------------------------------------------
# Seed bank
# --------------------------------------------------------------------------

TOPIC_BANK: List[Topic] = [
    Topic("Sense", "SENSES", "neuroscience", 18,
          [HIDDEN_HAVE, NEVER_NOTICE],
          ["Every Sense You Have Beyond The Five"],
          ["proprioception", "interoception", "equilibrioception", "nociception",
           "thermoception", "chronoception"],
          "Everyone believes they have five. Cannot be self-answered."),
    Topic("Mental Superpower", "TALENTS", "neuroscience", 20,
          [HIDDEN_HAVE, MIGHT_HAVE],
          ["Every Hidden Talent Your Brain Has Without Telling You"],
          ["blindsight", "chronostasis", "cocktail party effect", "change blindness",
           "subitizing", "echoic memory"]),
    Topic("Survival Reflex", "INSTINCTS", "evolution", 17,
          [BODY_STILL, NEVER_NOTICE, HIDDEN_HAVE],
          ["Every Survival Instinct Your Body Still Has"],
          ["dive reflex", "goosebumps", "palmar grasp", "vestigial ear muscles",
           "startle reflex", "vasovagal response"]),
    Topic("Casino Trick", "TRICKS", "industry secrets", 20,
          [NEVER_NOTICE, PLAIN_SIGHT, NOBODY_TAUGHT],
          ["Every Trick Casinos Use That You Never Notice"],
          ["no clocks", "near-miss reels", "oxygen myth", "chip abstraction",
           "maze carpet", "free drinks"]),
    Topic("Silent Signal", "SIGNALS", "social psychology", 18,
          [NEVER_NOTICE, PLAIN_SIGHT],
          ["Every Signal You Send Without Saying A Word"],
          ["microexpressions", "pupil dilation", "postural echo", "gaze triangle",
           "vocal fry", "proxemics"]),
    Topic("Genetic Trait", "TRAITS", "genetics", 22,
          [MIGHT_HAVE, HAVE_WITHOUT, HIDDEN_HAVE],
          [],
          ["ABCC11", "ACTN3", "FOXO3", "MC1R", "OR6A2", "CCR5"]),
    Topic("Optical Illusion", "ILLUSION", "perception", 20,
          [NEVER_NOTICE, PLAIN_SIGHT],
          ["Every Optical Illusion Your Eyes Fall For Daily"],
          ["size constancy", "colour constancy", "motion aftereffect",
           "McGurk effect", "checker shadow"]),
    Topic("Ancient Technology", "ANCIENT", "history", 15,
          [PLAIN_SIGHT, EXPLAINED],
          ["Every Ancient Technology We Still Can't Reproduce"],
          ["Roman concrete", "Damascus steel", "Greek fire", "Antikythera mechanism",
           "Lycurgus cup"]),
    Topic("Mental Shortcut", "RULES", "psychology", 20,
          [BRAIN_USES, NEVER_NOTICE],
          ["Every Hidden Rule Your Brain Follows Automatically"],
          ["anchoring", "peak-end rule", "availability heuristic", "priming",
           "loss aversion", "halo effect"]),
    Topic("Vestigial Trait", "LEFTOVERS", "evolution", 16,
          [BODY_STILL, HIDDEN_HAVE, MIGHT_HAVE],
          [],
          ["palmaris longus", "auricular muscles", "plica semilunaris",
           "coccyx", "wisdom teeth", "arrector pili"]),
    Topic("Secret Design", "DESIGN", "design", 20,
          [NEVER_NOTICE, PLAIN_SIGHT],
          ["Every Hidden Design You Use Without Noticing"],
          ["jeans rivets", "pen cap hole", "bottle punt", "car ceiling handles",
           "keyboard bumps", "tape measure notch"]),
    Topic("Animal Superpower", "ALMOST", "evolution", 17,
          [EXPLAINED, PLAIN_SIGHT],
          ["Every Animal Superpower Humans Almost Evolved"],
          ["magnetoreception", "echolocation", "tetrachromacy", "regeneration",
           "electroreception", "UV vision"]),
    Topic("Memory Glitch", "MEMORY", "psychology", 18,
          [NEVER_NOTICE, BRAIN_USES],
          ["Every Memory Glitch Your Brain Hides From You"],
          ["reconsolidation", "source monitoring error", "Mandela effect",
           "flashbulb decay", "misinformation effect"]),
    Topic("Lost Skill", "LOST", "anthropology", 16,
          [NOBODY_TAUGHT, EXPLAINED],
          ["Every Skill Your Ancestors Had That You Lost"],
          ["persistence hunting", "celestial navigation", "fire-by-friction",
           "seasonal foraging", "oral memory palaces"]),
    Topic("Airline Secret", "AIRLINES", "industry secrets", 18,
          [NEVER_NOTICE, NOBODY_TAUGHT],
          ["Every Thing Airlines Never Tell Passengers"],
          ["dim cabin lights", "water tank hygiene", "oxygen duration",
           "brace position rationale", "crew rest compartments"]),
    Topic("Supermarket Trick", "SUPERMARKETS", "industry secrets", 18,
          [NEVER_NOTICE, PLAIN_SIGHT],
          ["Every Supermarket Trick Designed For Your Brain"],
          ["decompression zone", "eye-level margin", "loss leaders",
           "slow music tempo", "anchor pricing", "no windows"]),
    Topic("Inaudible Sound", "SOUNDS", "physics", 15,
          [NEVER_NOTICE, PLAIN_SIGHT],
          ["Every Sound You Can't Consciously Hear"],
          ["infrasound", "ultrasound", "otoacoustic emissions",
           "standing waves", "the hum"]),
    Topic("Left-Handed Advantage", "LEFT", "biology", 15,
          [HIDDEN_HAVE, EXPLAINED],
          [],
          ["fighting hypothesis", "divergent thinking", "sport advantage",
           "bilateral language", "faster interhemispheric transfer"]),
]


# --------------------------------------------------------------------------
# Scoring
# --------------------------------------------------------------------------

def _hits(text: str, terms: List[str]) -> List[str]:
    t = text.lower()
    return [w for w in terms if w in t]


def score_title(title: str, topic: Optional[Topic] = None) -> Scored:
    """Score a candidate title. Returns Scored with an explanation trail."""
    t = title.lower()
    score = 50
    reasons: List[str] = []
    rejected = False

    # --- Hard reject: viewer already knows the answer -------------------
    sa = _hits(t, SELF_ANSWERABLE)
    if sa:
        rejected = True
        reasons.append(
            "REJECT self-answerable ({}) - viewer already knows this about "
            "themselves, so there is no curiosity gap".format(", ".join(sa))
        )

    # --- Curiosity gap ---------------------------------------------------
    cg = _hits(t, CURIOSITY_GAP)
    if cg:
        score += 18
        reasons.append("+18 curiosity gap ({}) - the highest-weight signal "
                       "on the reference channel".format(cg[0]))
    else:
        score -= 6
        reasons.append("-6 no curiosity-gap phrase")

    # --- False-belief correction -----------------------------------------
    fb = _hits(t, FALSE_BELIEF)
    if fb:
        score += 10
        reasons.append("+10 corrects a specific false belief ({}) - viewer "
                       "must click to discover they were wrong".format(fb[0]))

    # --- Self relevance --------------------------------------------------
    if re.search(r"\byou\b|\byour\b", t):
        score += 12
        reasons.append("+12 second person (you/your)")
    else:
        score -= 8
        reasons.append("-8 no second person - title is about the world, "
                       "not about the viewer")

    # --- Completeness opener ---------------------------------------------
    if any(t.startswith(o) for o in OPENERS):
        score += 10
        reasons.append("+10 'Every/Everything' opener - completeness promise")

    # --- Valence ---------------------------------------------------------
    adv = _hits(t, ADVANTAGE)
    if adv:
        score += 8
        reasons.append("+8 advantage framing ({})".format(adv[0]))

    tab = _hits(t, TABOO)
    if tab:
        score += 8
        reasons.append("+8 taboo/forbidden framing ({}) - separate axis from "
                       "distress, performs well".format(tab[0]))

    dis = _hits(t, DISTRESS)
    if dis:
        score -= 25
        reasons.append("-25 DISTRESS framing ({}) - suppressed by safety "
                       "classifiers in Browse/Suggested".format(", ".join(dis)))

    clin = _hits(t, CLINICAL)
    if clin and not adv:
        score -= 10
        reasons.append("-10 clinical vocabulary ({}) with no advantage "
                       "reframe".format(", ".join(clin)))
    elif clin and adv:
        reasons.append("+/-0 clinical vocabulary rescued by advantage framing")

    # --- Authority suffix -------------------------------------------------
    if t.rstrip().endswith("explained"):
        score += 6
        reasons.append("+6 'Explained' authority suffix")

    # --- Enumerability ----------------------------------------------------
    pool = topic.item_pool if topic else 15
    if topic:
        if pool < 15:
            rejected = True
            reasons.append("REJECT item pool {} < 15 - format requires 15 "
                           "distinct items".format(pool))
        elif pool >= 18:
            score += 5
            reasons.append("+5 deep item pool ({}) - room to cut the weakest "
                           "and still make 15".format(pool))

    # --- Length -----------------------------------------------------------
    if len(title) > 70:
        score -= 5
        reasons.append("-5 title over 70 chars - truncates on mobile")

    # --- YMYL flag --------------------------------------------------------
    ymyl = bool(_hits(t, YMYL))
    if ymyl:
        reasons.append("FLAG YMYL - every factual claim needs a citable "
                       "source held on file before publish")

    score = max(0, min(100, score))
    if rejected:
        score = 0

    return Scored(
        title=title,
        score=score,
        payload=topic.payload if topic else "",
        domain=topic.domain if topic else "",
        item_pool=pool,
        reasons=reasons,
        rejected=rejected,
        ymyl=ymyl,
    )


def generate(limit: int = 25, min_score: int = 0) -> List[Scored]:
    """Cross each seed with only its whitelisted grammars, plus any
    hand-written custom titles. Lint for grammar, score, dedupe, rank."""
    out: List[Scored] = []
    seen = set()
    for topic in TOPIC_BANK:
        candidates = list(topic.custom)
        for tpl in (topic.templates or [EXPLAINED]):
            candidates.append(tpl.format(subject=topic.subject))
        for title in candidates:
            title = re.sub(r"\s+", " ", title).strip()
            if title.lower() in seen or not grammar_ok(title):
                continue
            seen.add(title.lower())
            s = score_title(title, topic)
            if s.score >= min_score and not s.rejected:
                out.append(s)
    out.sort(key=lambda x: (-x.score, x.title))
    return out[:limit]


# --------------------------------------------------------------------------
# Known-outcome audit - validates the scorer against real view counts
# --------------------------------------------------------------------------

AUDIT_SET = [
    ("Every Rare DNA Trait You Might Have Without Knowing", 423920),
    ("The Craziest Drugs in History, Explained", 201572),
    ("Common Health Conditions You Might Have (Without Knowing)", 124353),
    ("Every Afterlife Theory Explained in 12 Minutes", 106580),
    ("Everyday Habits That Boost Brain Power", 84322),
    ("The Most Disturbing Events in Space History", 77653),
    ("Everything About Sleep You SHOULD Know", 76419),
    ("Weird Signs Your Body is Unhealthy", 74541),
    ("Every Feeling You Can't Name & Why You Have Them, Explained", 47200),
    ("Every Insecurity & How It Shapes YOUR Personality", 37912),
    ("Everything School SHOULD Teach But Doesn't, Explained", 26993),
    ("Every Hidden Advantage Of Your Ancestry", 21026),
    ("Every Sign Of Burn Out Explained", 18214),
    ("Every Complex Mental Disorder Explained", 10934),
    ("Every Hidden Advantage of YOUR Blood Type Explained", 10798),
]


def audit() -> None:
    print("Scoring the reference channel's real titles against known views.\n")
    rows = [(score_title(t).score, v, t) for t, v in AUDIT_SET]
    print("{:>5}  {:>9}  {}".format("SCORE", "VIEWS", "TITLE"))
    print("-" * 78)
    for sc, v, t in sorted(rows, key=lambda r: -r[1]):
        print("{:>5}  {:>9,}  {}".format(sc, v, t[:52]))

    top = [r for r in rows if r[1] >= 100000]
    bot = [r for r in rows if r[1] < 30000]
    if top and bot:
        ta = sum(r[0] for r in top) / len(top)
        ba = sum(r[0] for r in bot) / len(bot)
        print("\nMean score, videos over 100K views : {:.1f}".format(ta))
        print("Mean score, videos under 30K views : {:.1f}".format(ba))
        print("Separation                         : {:+.1f}".format(ta - ba))


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main() -> int:
    p = argparse.ArgumentParser(
        description="Topic & title generator for the 15-item explainer format.")
    p.add_argument("--generate", type=int, metavar="N",
                   help="generate and rank the top N titles from the seed bank")
    p.add_argument("--min-score", type=int, default=0,
                   help="drop candidates below this score (default 0)")
    p.add_argument("--score", type=str, metavar="TITLE",
                   help="score a single title and explain the reasoning")
    p.add_argument("--audit", action="store_true",
                   help="score the reference channel's titles against real views")
    p.add_argument("--out", type=str, metavar="CSV",
                   help="also write results to a CSV file")
    a = p.parse_args()

    if not any([a.generate, a.score, a.audit]):
        p.print_help()
        return 1

    if a.audit:
        audit()
        return 0

    if a.score:
        s = score_title(a.score)
        print("\n{}\n".format(s.title))
        print("SCORE: {}/100{}".format(s.score, "  [REJECTED]" if s.rejected else ""))
        print("-" * 66)
        for r in s.reasons:
            print("  " + r)
        print()
        return 0

    results = generate(a.generate, a.min_score)
    print("\n{:>5}  {:<12}  {}".format("SCORE", "PAYLOAD", "TITLE"))
    print("-" * 82)
    for s in results:
        flag = " [YMYL]" if s.ymyl else ""
        print("{:>5}  {:<12}  {}{}".format(s.score, s.payload, s.title, flag))
    print("\n{} candidates.".format(len(results)))

    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["score", "title", "payload_word", "domain",
                        "item_pool", "ymyl", "reasons"])
            for s in results:
                w.writerow([s.score, s.title, s.payload, s.domain,
                            s.item_pool, "yes" if s.ymyl else "no",
                            " | ".join(s.reasons)])
        print("Wrote {}".format(a.out))

    return 0


if __name__ == "__main__":
    sys.exit(main())
