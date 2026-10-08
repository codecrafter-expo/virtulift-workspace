#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
title_engine.py - Title generator and scorer for the police-documentary format.

Encodes the rules measured from @DrInsanityCrime's last 15 uploads
(see FORMAT-SPEC.md). All 15 of those titles fit one shape:

    [WITNESS] + [DISCOVERY VERB] + [CONCRETE HORROR]

and obey six hard constraints, with 15/15 compliance on every one:
45-59 characters, 7-10 words, Title Case, no punctuation, no proper names,
no question form. The 60-char ceiling is the mobile search truncation point.

Three scored rules separate his shape from generic true-crime titling:

  1. RELATIONAL PROXIMITY  A family role in the witness slot (Daughter, Mother,
     Son, Twin Brother, Wife) beats a detective. 8/15 use one. The format sells
     horror discovered from INSIDE the family, not solved from outside it.

  2. DISCOVERY MOMENT      The verb must be finding or realizing. Never a case
     name, never a docket. The title sells the second someone found out.

  3. CONCRETE OBJECT       "Head Inside Garbage Bag", not "gruesome discovery".
     Abstract horror nouns are rejected; the title must land on something
     imageable, because the thumbnail has to show it.

Deterministic rules engine - no API keys, no network, no cost. Runs offline.

Usage:
    python title_engine.py --audit
    python title_engine.py --score "Daughter Finds Her Father's Body In The Freezer"
    python title_engine.py --generate cases/example.json
    python title_engine.py --generate cases/example.json --min-score 70
"""

import argparse
import itertools
import json
import re
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# Lexicons, derived from the 15 measured titles
# --------------------------------------------------------------------------

# Family roles. Their presence in the witness slot is the format's core engine.
RELATIONAL = [
    "daughter", "son", "mother", "mom", "father", "dad", "family", "wife",
    "husband", "brother", "sister", "twin brother", "twin sister", "grandmother",
    "grandfather", "stepson", "stepdaughter", "uncle", "aunt", "cousin", "nephew",
    "niece", "widow", "fiancee", "girlfriend", "boyfriend", "neighbor", "roommate",
]

# Non-family witnesses. Valid, but score lower - they carry no relational shock.
CIVILIAN = [
    "teens", "teen", "man", "woman", "boy", "girl", "hiker", "hikers", "jogger",
    "fisherman", "delivery driver", "landlord", "tenant", "janitor", "student",
    "trucker", "camper", "campers", "diver", "divers", "contractor", "realtor",
]

LAW_ENFORCEMENT = [
    "police", "cops", "cop", "officers", "officer", "deputy", "deputies",
    "detective", "detectives", "swat", "trooper", "troopers", "rangers", "fbi",
    # Investigative roles. Added after episode 001, where the natural witness
    # was a ballistics examiner rather than a responding patrol officer.
    "investigators", "investigator", "examiners", "examiner", "forensics",
    "sheriff", "sheriffs", "agents", "agent", "marshals", "coroner",
    "medical examiner", "state police", "prosecutors", "ballistics",
]

# Rule 2 comes in three flavours. All three appear in the reference set; the
# common thread is a LIVE MOMENT OF TENSION, not a case file.
#
#   DISCOVERY     someone finds out                   - 11/15, the house default
#   CONFRONTATION someone faces it down               -  2/15
#   HUBRIS        the perpetrator thinks they've won  -  2/15
#
# The first cut of this engine only encoded DISCOVERY and the --audit run
# rejected three of his own titles. That is what the audit is for.

DISCOVERY_VERBS = [
    "leads", "lead", "runs into", "run into", "realizes", "realize", "catches",
    "catch", "discovers", "discover", "finds", "find", "walks into", "walk into",
    "stumbles onto", "stumble onto", "uncovers", "uncover", "opens", "open",
    "returns to", "return to", "recognizes", "recognize", "notices", "notice",
    "hears", "hear", "witnesses", "witness", "faints after realizing",
    "captured", "capture", "captures",
]

CONFRONTATION_VERBS = [
    "face", "faces", "corner", "corners", "confronts", "confront", "surrounds",
    "surround", "storms", "storm", "raids", "raid", "chases", "chase",
    "stops", "stop", "traps", "trap",
]

# The perpetrator believes they have gotten away with it. The tension is
# dramatic irony - the viewer knows they haven't.
HUBRIS_PHRASES = [
    "thinks she can", "thinks he can", "think they can", "thinks they can",
    "gets away with", "get away with", "almost got away", "nearly got away",
    "believes she", "believes he", "was sure", "swore",
]

# Case-name / docket language. Rule 2 violations - hard reject.
CASE_NAME_MARKERS = [
    "the case of", "case file", "what happened to", "the murder of",
    "the disappearance of", "the story of", "explained", "documentary",
    "part 1", "part 2", "full episode", "compilation", "recap", "timeline",
]

# Concrete, imageable horror. Rule 3. These are what the thumbnail can show.
CONCRETE_HORROR = [
    "body", "bodies", "body dump", "body parts", "head", "skull", "remains",
    "freezer", "garbage bag", "suitcase", "trunk", "basement", "crawlspace",
    "septic tank", "barrel", "well", "shallow grave", "storage unit", "chest",
    "duffel bag", "car", "van", "shed", "attic", "bathtub", "furnace", "woods",
    "river", "lake", "mansion", "house", "apartment", "motel room", "cabin",
    # Ballistic / scene objects - the imageable nouns of a shooting case.
    "bullet hole", "bullet holes", "bullet", "bullets", "casing", "casings",
    "shell casing", "shell casings", "rifle", "handgun", "roadblock",
    "snowbank", "truck", "pickup", "dashcam", "bodycam", "roof",
]

# Abstract stand-ins for horror. Rule 3 violations - they give the thumbnail
# nothing to show and the viewer nothing to picture.
ABSTRACT_HORROR = [
    "gruesome discovery", "shocking find", "horrifying secret", "dark secret",
    "chilling truth", "disturbing scene", "terrible tragedy", "shocking truth",
    "horrific crime", "unspeakable act", "sinister plot", "grisly scene",
]

# Modifiers that mark the perpetrator as hidden among us. Rule 4. "Secret" x4.
HIDDEN_MODIFIERS = [
    "secret", "psycho", "psychotic", "quiet", "trusted", "beloved", "respected",
    "longest active", "undetected", "unsuspecting", "ordinary",
]

# Hard rejects on tone. None appear in any of the 15.
BANNED_TOKENS = [
    "!", "?", "...", "|", "*", "#", "@", "😱", "🔴", "⚠", "💀",
]

BANNED_WORDS = [
    "insane", "crazy", "wtf", "omg", "you won't believe", "gone wrong",
    "must watch", "shocking!!", "exposed", "exclusive", "viral",
]

# --------------------------------------------------------------------------
# Measured constraints (FORMAT-SPEC.md section 3)
# --------------------------------------------------------------------------

CHAR_MIN, CHAR_MAX = 45, 59
WORD_MIN, WORD_MAX = 7, 10

# The 15 real titles, for --audit. Every one must clear the bar the engine sets.
REFERENCE_TITLES = [
    "Victim's Dog Leads Officers To Owner's Dismembered Body",
    "Teens Accidentally Run Into Secret Cult's Body Dump",
    "How Police Captured The Texas Church Assassin",
    "Daughter Leads Police To Her Father's Deadly Murder Rampage",
    "13 Year Old Realizes His Twin Brother Just Killed Someone",
    "Mother Catches Son Bringing Chopped Up Body Into Her House",
    "Family Discovers Missing Dad's Head Inside Garbage Bag",
    "How Police Captured Florida's Longest Active Serial Killer",
    "Cop Runs Into Secret Killer Dumping Body Parts In River",
    "Cops Realize Psycho Daughters Car Is Filled With Bodies",
    "Secret Killer Leads Cops Into Her $3,000,000 Murder Mansion",
    "Man Faints After Realizing He Accidentally Killed His Wife",
    "Abandoned Car Leads Cops To Secret Killer's Body Dump",
    "Psychotic Mom Thinks She Can Get Away With Double Murder",
    "40 SWAT Officers Face Utah's Deadliest Shooter Situation",
]

# Known proper nouns that ARE allowed: places, not people. He uses Texas,
# Florida, Utah. He never uses a victim's or defendant's name.
ALLOWED_PROPER = {
    "texas", "florida", "utah", "ohio", "georgia", "alabama", "nevada", "arizona",
    "michigan", "oregon", "montana", "alaska", "maine", "iowa", "kansas", "idaho",
    "swat", "fbi", "police", "vegas", "detroit", "chicago", "phoenix", "denver",
}


# --------------------------------------------------------------------------
# Scoring
# --------------------------------------------------------------------------

def _words(title):
    return [w for w in re.split(r"\s+", title.strip()) if w]


def _lower(title):
    return title.lower()


def _contains_any(text, needles):
    """Substring match on word-ish boundaries, so 'cop' doesn't fire on 'copper'."""
    hits = []
    for n in needles:
        if re.search(r"(?<![a-z])" + re.escape(n) + r"(?![a-z])", text):
            hits.append(n)
    return hits


def _is_title_case(title):
    """Every word capitalized, bar short connectives. Numbers and $ are fine."""
    small = {"to", "in", "of", "the", "a", "an", "and", "or", "his", "her",
             "into", "with", "on", "at", "for", "from", "just", "after"}
    for i, w in enumerate(_words(title)):
        core = w.strip("'\"")
        if not core or not core[0].isalpha():
            continue                                   # 13, $3,000,000, 40
        if i > 0 and core.lower() in small:
            continue                                   # lowercase connectives ok
        if not core[0].isupper():
            return False
    return True


def _has_person_name(title):
    """
    Flag a likely victim/defendant proper name: a capitalized word that isn't a
    known place, isn't sentence-initial, and isn't ordinary vocabulary.
    Deliberately conservative - it only fires on obvious given-name shapes.
    """
    common = set("""victim dog leads officers owner dismembered teens accidentally run
    into secret cults body dump how police captured the church assassin daughter her
    father deadly murder rampage year old realizes his twin brother just killed someone
    mother catches son bringing chopped up house family discovers missing dads head
    inside garbage bag longest active serial killer cop runs dumping parts river cops
    realize psycho daughters car is filled with bodies mansion man faints after
    realizing he accidentally wife abandoned to psychotic mom thinks she can get away
    double swat face deadliest shooter situation finds found freezer basement suitcase
    trunk neighbor discovered walks stumbles onto uncovers opens returns recognizes
    notices hears witnesses confronts corner and or of in on at for from a an with
    their our my its this that they them who what when where new own home room""".split())
    for i, w in enumerate(_words(title)):
        core = re.sub(r"[^A-Za-z]", "", w)
        if not core or i == 0:
            continue
        if core[0].isupper() and core.lower() not in common \
                and core.lower() not in ALLOWED_PROPER:
            return core
    return None


def score(title):
    """
    Return (score 0-100, list of notes). Notes prefixed OK / WARN / FAIL.
    Any FAIL caps the score at 45 - the title is off-format regardless of
    how well it does on everything else.
    """
    t = title.strip()
    low = _lower(t)
    ws = _words(t)
    notes = []
    pts = 0
    failed = False

    # --- Hard constraints -------------------------------------------------
    n_chars, n_words = len(t), len(ws)

    if CHAR_MIN <= n_chars <= CHAR_MAX:
        pts += 12
        notes.append(f"OK    length {n_chars} chars (target {CHAR_MIN}-{CHAR_MAX})")
    elif n_chars > CHAR_MAX:
        failed = True
        notes.append(f"FAIL  {n_chars} chars - truncates in mobile search "
                     f"(hard ceiling {CHAR_MAX})")
    else:
        pts += 4
        notes.append(f"WARN  {n_chars} chars - short; he never goes below {CHAR_MIN}")

    if WORD_MIN <= n_words <= WORD_MAX:
        pts += 8
        notes.append(f"OK    {n_words} words (target {WORD_MIN}-{WORD_MAX})")
    else:
        notes.append(f"WARN  {n_words} words - outside observed {WORD_MIN}-{WORD_MAX}")

    if _is_title_case(t):
        pts += 6
        notes.append("OK    Title Case")
    else:
        failed = True
        notes.append("FAIL  not Title Case - 15/15 of his titles are")

    bad_tok = [b for b in BANNED_TOKENS if b in t]
    bad_wrd = _contains_any(low, BANNED_WORDS)
    if bad_tok or bad_wrd:
        failed = True
        notes.append(f"FAIL  banned tone markers: {bad_tok + bad_wrd} - the format "
                     f"is restrained; loud punctuation reads as low-trust")
    else:
        pts += 6
        notes.append("OK    no clickbait punctuation or hype words")

    name = _has_person_name(t)
    if name:
        notes.append(f"WARN  possible proper name '{name}' - he never names victims "
                     f"or defendants; use the relationship instead")
    else:
        pts += 6
        notes.append("OK    no victim/defendant proper name")

    # --- Rule 1: relational proximity ------------------------------------
    rel = _contains_any(low, RELATIONAL)
    civ = _contains_any(low, CIVILIAN)
    le = _contains_any(low, LAW_ENFORCEMENT)

    # NOTE ON WEIGHTING: this scores FORMAT FIDELITY, not predicted views.
    # Mean views by witness type in the n=14 mature sample: relational 14.24M,
    # law-enforcement 14.09M, civilian 9.70M (n=1). Relational and LE are
    # indistinguishable. Relational scores higher only because it is the house
    # style at 8/15 - it is what makes the channel sound like itself. Do not
    # read these weights as a view forecast; the sample cannot support one.
    if rel:
        pts += 22
        notes.append(f"OK    RULE 1 relational witness: {rel} (house style, 8/15)")
    elif le:
        pts += 18
        notes.append(f"OK    RULE 1 law-enforcement witness: {le} (6/15) - views "
                     f"match relational; procedural framing is fully on-format")
    elif civ:
        pts += 15
        notes.append(f"WARN  RULE 1 civilian witness {civ} - only 1/15, and his "
                     f"lowest mature view count. Thin evidence either way.")
    else:
        failed = True
        notes.append("FAIL  RULE 1 no witness in the title - the format needs "
                     "someone who found out, faced it, or thought they'd won")

    # --- Rule 2: a live moment, not a case name ---------------------------
    disc = _contains_any(low, DISCOVERY_VERBS)
    conf = _contains_any(low, CONFRONTATION_VERBS)
    hub = [p for p in HUBRIS_PHRASES if p in low]
    casey = _contains_any(low, CASE_NAME_MARKERS)

    if casey:
        failed = True
        notes.append(f"FAIL  RULE 2 case-file framing {casey} - sell the moment, "
                     f"not the docket")
    elif disc:
        pts += 20
        notes.append(f"OK    RULE 2 discovery verb: {disc} (house default, 11/15)")
    elif conf:
        pts += 17
        notes.append(f"OK    RULE 2 confrontation verb: {conf} (2/15 variant)")
    elif hub:
        pts += 17
        notes.append(f"OK    RULE 2 hubris framing: {hub} (2/15 variant)")
    else:
        failed = True
        notes.append("FAIL  RULE 2 no live moment - needs a discovery, a "
                     "confrontation, or a perpetrator who thinks they've won")

    if t.rstrip().endswith("?"):
        failed = True
        notes.append("FAIL  question form - 0/15 of his titles ask a question")

    # --- Rule 3: concrete object ------------------------------------------
    conc = _contains_any(low, CONCRETE_HORROR)
    abst = _contains_any(low, ABSTRACT_HORROR)

    if abst:
        notes.append(f"WARN  RULE 3 abstract horror {abst} - gives the thumbnail "
                     f"nothing to show")
    if conc:
        pts += 14
        notes.append(f"OK    RULE 3 concrete object: {conc}")
    else:
        notes.append("WARN  RULE 3 no concrete imageable noun")

    # --- Rule 4: hidden-perpetrator modifier -------------------------------
    hidden = _contains_any(low, HIDDEN_MODIFIERS)
    if hidden:
        pts += 6
        notes.append(f"OK    RULE 4 hidden-among-us modifier: {hidden}")

    pts = min(pts, 100)
    if failed:
        pts = min(pts, 45)
    return pts, notes


# --------------------------------------------------------------------------
# Generation
# --------------------------------------------------------------------------

# Subjects that take a plural verb. "Family" is singular in US English
# ("Family Discovers"), which is why it is not in here.
PLURAL_SUBJECTS = {
    "teens", "cops", "officers", "deputies", "police", "detectives", "hikers",
    "campers", "divers", "troopers", "rangers", "twins", "neighbors", "parents",
    "fishermen", "students", "workers", "responders", "medics", "agents", "swat",
}

# Irregular third-person singular forms, for anything -s/-es gets wrong.
IRREGULAR_3PS = {"have": "has", "do": "does", "go": "goes", "be": "is"}


def _is_plural_subject(witness):
    """Plurality is decided by the LAST word: 'Teen Daughter' is singular."""
    last = re.sub(r"[^a-z]", "", witness.lower().split()[-1]) if witness.split() else ""
    if last in PLURAL_SUBJECTS:
        return True
    # A bare trailing -s that isn't a known singular noun (e.g. "Witnesses").
    return last.endswith("s") and last not in {"boss", "witness", "class"}


def _conjugate(verb_phrase, plural):
    """
    Agree the FIRST word of the verb phrase with the subject's number.
    'Opens Freezer And Finds' + plural -> 'Open Freezer And Finds' is wrong, so
    conjugate every top-level verb: we only touch words that look like verbs by
    position (first word, and any word directly after ' And ').
    """
    words = verb_phrase.split()
    if not words:
        return verb_phrase

    def conj(w):
        core, low = w, w.lower()
        if plural:
            if low in IRREGULAR_3PS.values():
                inv = {v: k for k, v in IRREGULAR_3PS.items()}
                return inv[low].capitalize()
            if low.endswith("es") and low[:-2].endswith(("ch", "sh", "s", "x", "z")):
                return core[:-2]
            if low.endswith("s") and not low.endswith("ss"):
                return core[:-1]
            return core
        # singular: base -> third person
        if low in IRREGULAR_3PS:
            return IRREGULAR_3PS[low].capitalize()
        if low.endswith("s"):
            return core                                   # already 3ps
        if low.endswith(("ch", "sh", "s", "x", "z")):
            return core + "es"
        return core + "s"

    out, conj_next = [], True
    for w in words:
        out.append(conj(w) if conj_next else w)
        conj_next = w.lower() == "and"
    return " ".join(out)


def _attach_modifier(phrase, mod):
    """
    Place a modifier where English wants it, not blindly in front.
    'Secret' + 'A Body'            -> 'A Secret Body'
    'Secret' + "Her Father's Body" -> "Her Father's Secret Body"
    'Secret' + 'Killer'            -> 'Secret Killer'
    """
    if not mod:
        return phrase
    words = phrase.split()
    if not words:
        return mod
    # Slot the modifier after any leading determiner / possessive run.
    dets = {"a", "an", "the", "her", "his", "their", "its", "our", "my"}
    i = 0
    while i < len(words) and (words[i].lower() in dets or words[i].endswith("'s")):
        i += 1
    if i >= len(words):
        i = len(words) - 1
    return " ".join(words[:i] + [mod] + words[i:])


def generate(case, limit=25, min_score=0):
    """
    Build candidate titles from a case dict and rank them.

    The engine never invents facts. Every slot is filled from the case file, so
    a generated title is only as true as what you put in cases/*.json.

    It handles subject-verb agreement and modifier placement. It does NOT do
    semantics: if you pair a clause-taking verb ("Realizes") with a bare noun
    ("A Body") you get "Realizes A Body". Write `alt_objects` as complete
    phrases that read correctly after each verb you list.

    Required keys:
      witness       e.g. "Daughter"           - who found out
      verb          e.g. "Leads Police To"    - how they found out (3rd-person sing.)
      object        e.g. "Her Father's Body"  - what was found
    Optional keys:
      perpetrator   e.g. "Killer"  - modifiers attach here, as he uses them
      modifiers     list, e.g. ["Secret", "Psychotic"]
      places        list, e.g. ["In The Freezer"]
      alt_witness / alt_verbs / alt_objects   lists of other true framings
    """
    witnesses = [case["witness"]] + case.get("alt_witness", [])
    verbs = [case["verb"]] + case.get("alt_verbs", [])
    objects = [case["object"]] + case.get("alt_objects", [])
    places = [""] + case.get("places", [])
    mods = [""] + case.get("modifiers", [])
    perp = case.get("perpetrator", "")

    seen, out = set(), []
    for w, v, o, p, m in itertools.product(witnesses, verbs, objects, places, mods):
        # He attaches "Secret"/"Psycho" to the PERPETRATOR, never to the remains.
        # "Secret Killer's Body Dump" - not "Her Father's Secret Body".
        # If a perpetrator is declared but absent from this object phrase there
        # is nowhere correct to put the modifier, so drop the combination
        # rather than emit "Her Father's Quiet Body".
        if m:
            if perp:
                if perp not in o:
                    continue
                obj = o.replace(perp, _attach_modifier(perp, m), 1)
            else:
                obj = _attach_modifier(o, m)
        else:
            obj = o
        verb = _conjugate(v, _is_plural_subject(w))
        title = " ".join(x for x in (w, verb, obj, p) if x)
        title = re.sub(r"\s+", " ", title).strip()
        if title.lower() in seen:
            continue
        seen.add(title.lower())
        s, notes = score(title)
        if s >= min_score:
            out.append((s, title, notes))

    out.sort(key=lambda r: (-r[0], len(r[1])))
    return out[:limit]


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def cmd_audit():
    """Score his 15 real titles. The rubric is only trustworthy if they pass."""
    print("Auditing the 15 measured @DrInsanityCrime titles against the rubric.\n")
    scores = []
    worst = []
    for t in REFERENCE_TITLES:
        s, notes = score(t)
        scores.append(s)
        fails = [n for n in notes if n.startswith("FAIL")]
        flag = "  <-- FAIL" if fails else ""
        print(f"  {s:3d}  {t}{flag}")
        for f in fails:
            print(f"       {f}")
            worst.append((t, f))
    mean = sum(scores) / len(scores)
    print(f"\n  mean {mean:.1f}   min {min(scores)}   max {max(scores)}")
    print(f"  {sum(1 for s in scores if s >= 70)}/15 at or above 70")
    if worst:
        print("\n  Rubric is mis-calibrated - reference titles should not FAIL.")
        return 1
    print("\n  No reference title fails. Rubric calibrated.")
    return 0


def cmd_score(title):
    s, notes = score(title)
    print(f"\n  {title}")
    print(f"  score {s}/100\n")
    for n in notes:
        print(f"    {n}")
    print()
    if s >= 80:
        print("  VERDICT  on-format, ship it")
    elif s >= 70:
        print("  VERDICT  usable, tighten the warnings")
    elif s >= 50:
        print("  VERDICT  off-format, rewrite")
    else:
        print("  VERDICT  reject")
    return 0


def cmd_generate(path, limit, min_score):
    case = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = generate(case, limit=limit, min_score=min_score)
    if not rows:
        print("No candidates cleared the score floor. Loosen --min-score or add "
              "more alt_* variants to the case file.")
        return 1
    print(f"\n  {len(rows)} candidates for: {case.get('slug', path)}\n")
    for s, t, _ in rows:
        print(f"  {s:3d}  [{len(t):2d}ch]  {t}")
    print(f"\n  Re-run with --score \"<title>\" to see the full rubric on one.\n")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--audit", action="store_true",
                   help="score the 15 reference titles to validate the rubric")
    g.add_argument("--score", metavar="TITLE", help="score one title")
    g.add_argument("--generate", metavar="CASE_JSON", help="generate from a case file")
    ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--min-score", type=int, default=0)
    a = ap.parse_args()

    if a.audit:
        return cmd_audit()
    if a.score:
        return cmd_score(a.score)
    return cmd_generate(a.generate, a.limit, a.min_score)


if __name__ == "__main__":
    sys.exit(main())
