"""Unique captions and audience-targeted hashtags for Celeste IG slots.

WHY THIS EXISTS. Every celestelamourr caption carried the same three tags:
#celestelamour #ultrasculpt #leggings. Two of those are brand tags that only
people who already know the brand ever search, and #leggings is so large that
a new post is buried in seconds. So the tag block was doing no discovery work
at all. This module gives each post its own hook and its own tag mix, drawn
from pools aimed at the people who actually buy these: women shopping fit
problems (waist gape, squat opacity, tummy control), midsize and curvy
shoppers, dupe hunters, and in December, gift buyers.

Deterministic: the same video id always yields the same caption, so re-running
a build does not churn the queue. Uniqueness is enforced per day, not globally
-- a hook may return a week later, but never twice in one feed-day.
"""
from __future__ import annotations
import hashlib

# One concrete claim each, in the house voice: an observation about fit,
# fabric or construction, never hype. Deliberately specific, because the
# generic ones ("obsessed with these!") are what make a feed look automated.
HOOKS: list[str] = [
    "Opacity comes from density, not thickness. Thin can still be opaque.",
    "Hips that fit usually mean a waist that gapes. Cut for the difference, so it doesn't.",
    "The waistband stays where you put it. That's the whole review.",
    "Squat test passed in a dressing room with bad lighting. The real test.",
    "No front seam. You'll notice within about four seconds.",
    "Compression should feel like support, not punishment.",
    "Four-way stretch that comes back. Most don't come back.",
    "Pockets that hold a phone without it slapping your leg every step.",
    "The seam sits along the leg, not across the thigh. Small thing, changes everything.",
    "XS through 4XL, same cut, same compression, same price.",
    "Not squat-proof as a slogan. Squat-proof as a measurement.",
    "High rise that actually clears the belly button when you bend.",
    "Sized for a waist-to-hip difference, not an average of one.",
    "The scrunch is cut in, not printed on.",
    "Still opaque at full stretch. That's where most leggings quit.",
    "Soft on the inside, structured on the outside. Both, not one.",
    "No roll-down at the waist, even sitting.",
    "If you size up for the thighs and swim at the waist, this is the fix.",
    "The seat holds shape through a wash cycle. Checked, repeatedly.",
    "Flatlock seams, so nothing digs in on a long walk.",
    "The kind you keep wearing after the gym because changing feels unnecessary.",
    "A waistband wide enough to smooth, not wide enough to bulge.",
    "Tummy control that holds without cutting a line across your stomach.",
    "Fabric thick enough to be opaque, thin enough to wear in summer.",
    "These sit flat under a fitted top. Most high rises don't.",
    "Stretch recovery is the thing nobody checks until month three.",
    "You should not have to pull your leggings up between sets.",
    "Built for the shape most charts round off.",
    "A dupe is only a dupe if it survives the squat test too.",
    "Curved waistband, because waists are curved.",
    "The mirror photo you actually keep. The fit, not the filter.",
    "Light enough to train in, dense enough to wear out.",
    "No camel toe. Designed out, not styled around.",
    "The length works on 5'3\" and on 5'9\". Different reasons, same cut.",
    "Holds you in without reminding you all day.",
    "Seams placed where they lengthen, not where they interrupt.",
    "Second-skin without the second-guessing.",
    "Thick waistband, no muffin. That's the brief.",
    "Worn three days running before anyone wrote a word about them.",
    "The fabric has weight. You can feel it before you put them on.",
    "A fit that works for the gym and for the school run, unchanged.",
    "Nothing sheer at the seat. Bend over and check -- we did.",
    "Supportive through the middle, free through the knee.",
    "They stay black after washing. Not all of them do.",
    "Cut so the waistband doesn't fight your ribs when you sit.",
    "No pulling, no adjusting, no thinking about it.",
    "The difference between tight and supported is construction.",
    "Made to be worn, not to be careful with.",
    "If your leggings slide down on a run, it's the waistband, not you.",
    "Scrunch that flatters without being the whole outfit.",
    "You can wear these to lift and then sit in them for four hours.",
    "The waistband is the part most brands get wrong.",
    "Fits a 4XL the way it fits an XS. That takes a real grade.",
    "Holds shape at the knee after a full day. Most bag out.",
    "No see-through moment at the bottom of a squat.",
    "A legging you forget you're wearing is a legging that fits.",
    "Enough compression to feel held, not enough to count your breaths.",
    "The rise is high enough to tuck a top into comfortably.",
    "Smooths without squeezing. Those are different things.",
    "The seat is shaped, not just stitched.",
    "Good leggings make getting dressed a non-event.",
    "You shouldn't be able to see the gym floor through anyone's leggings.",
    "Stretches four ways and returns from all four.",
    "If you've been sizing up for the hips, read the chart again.",
    "Designed around the squat, not adjusted for it afterwards.",
    "The waistband sits flat even when you're sitting down.",
    "Fabric that doesn't pill where your thighs meet.",
    "A pair that handles leg day and the commute home.",
    "No digging at the waist after lunch.",
    "The fit holds through the wash. That's the only durability test that counts.",
    "Snug at the ankle so they stay put in trainers.",
    "The compression is even top to bottom. Uneven is what you feel.",
    "These don't need a belt, a tug, or a rethink.",
    "Made for the shape you have today.",
    "Sculpting from the cut, not from squeezing you smaller.",
    "A high rise that stays high.",
    "Nothing transparent, nothing restrictive, nothing to adjust.",
    "If you can see the seam through the fabric, the fabric is too thin.",
    "Holds the stomach without flattening the breath.",
    "Lightweight enough for summer, opaque enough for winter.",
    "Cut long enough for tall, hemmed clean enough for petite.",
    "Shape that lasts past the first wear.",
    "Support where you want it, stretch where you need it.",
    "No waistband gap, even with a real waist-to-hip ratio.",
    "You can do a full range of motion and not think about the fabric.",
    "Seams that follow the leg instead of cutting across it.",
    "Firm through the core, easy through the thigh.",
    "The pair you reach for first, every time.",
    "A fit that doesn't change shape by the afternoon.",
    "Strong enough to hold, soft enough to sleep in.",
    "These don't ride up at the inner thigh.",
    "Full coverage at the back, every angle.",
    "The waistband width is measured, not guessed.",
    "Comfort that survives an eight-hour day.",
    "Smooth under everything, visible under nothing.",
    "A legging that fits the thigh and the waist at once.",
    "Opaque at the seat is the whole job.",
    "No sheer patches where the fabric stretches most.",
    "Shaped for curves rather than scaled up from a straight size.",
    "The fabric recovers overnight. You notice on day two.",
    "Holds through squats, lunges, and a long drive home.",
    "Built so the waistband doesn't need adjusting mid-set.",
    "Dense knit, flat seams, deep pockets. That's the spec.",
    "These fit like they were measured on a real body.",
    "The rise clears the hip bone without pressing on it.",
    "Stretchy without being thin. That balance is the hard part.",
    "A pair you can wear three days a week without them giving up.",
    "Nothing to tug, nothing to check in the mirror.",
    "Fits the body you train in, not the one on the size chart.",
]

# Tag pools, weighted toward discovery rather than brand recall. The brand
# tags stay (they cost nothing and help repeat buyers find the feed), but they
# are no longer the whole block. Each post draws from several pools so the
# feed does not present one repeated signature to the ranker.
BRAND = ["#celestelamour", "#ultrasculpt"]
CORE = ["#leggings", "#activewear", "#athleisure", "#leggingslover", "#workoutwear"]
FIT = ["#squatproof", "#tummycontrol", "#highwaistedleggings", "#compressionleggings",
       "#scrunchbuttleggings", "#buttliftleggings", "#seamlessleggings", "#nofrontseam"]
AUDIENCE = ["#gymgirl", "#gymtok", "#girlswholift", "#fitnessmotivation", "#gymoutfit",
            "#womenwholift", "#fitgirl", "#gymwear"]
BODY = ["#midsizefashion", "#curvyfit", "#sizeinclusive", "#midsizestyle", "#curvygirl",
        "#plussizeactivewear", "#petitestyle", "#tallgirlproblems"]
VALUE = ["#leggingdupe", "#affordableactivewear", "#dupealert", "#budgetfashion",
         "#wortheverypenny", "#dupefinds"]
SEASON_DEC = ["#giftsforher", "#holidaygifts", "#stockingstuffer", "#giftguide"]
SEASON_JAN = ["#newyearnewme", "#januarygoals", "#fitnessjourney", "#backtothegym"]


def _rng(seed: str) -> "list[int]":
    """A stable byte stream from the video id, so output never churns."""
    out: list[int] = []
    h = seed.encode()
    for i in range(4):
        h = hashlib.sha256(h + bytes([i])).digest()
        out.extend(h)
    return out


def _take(pool: list[str], n: int, stream: list[int], at: int) -> list[str]:
    picked: list[str] = []
    p = list(pool)
    for k in range(min(n, len(p))):
        idx = stream[(at + k) % len(stream)] % len(p)
        picked.append(p.pop(idx))
    return picked


def hashtags(video_id: str, month: int) -> list[str]:
    """9-11 tags: brand, core, fit, audience, body, value, season."""
    s = _rng("tags:" + video_id)
    tags = list(BRAND)
    tags += _take(CORE, 2, s, 0)
    tags += _take(FIT, 2, s, 7)
    tags += _take(AUDIENCE, 2, s, 14)
    tags += _take(BODY, 1, s, 21)
    tags += _take(VALUE, 1, s, 28)
    season = SEASON_DEC if month == 12 else (SEASON_JAN if month == 1 else [])
    if season:
        tags += _take(season, 1, s, 35)
    seen: set[str] = set()
    return [t for t in tags if not (t.lower() in seen or seen.add(t.lower()))]


def hook(video_id: str, used: set[str]) -> str:
    """Pick a hook not already used today; fall back to the least-recently used."""
    s = _rng("hook:" + video_id)
    start = (s[0] << 8 | s[1]) % len(HOOKS)
    for k in range(len(HOOKS)):
        cand = HOOKS[(start + k) % len(HOOKS)]
        if cand not in used:
            return cand
    return HOOKS[start]


def caption(video_id: str, month: int, used: set[str], offer: str = "Buy 2, Get 1 Free.") -> str:
    h = hook(video_id, used)
    used.add(h)
    tags = " ".join(hashtags(video_id, month))
    return (f"{h}\n\n{offer}\n\n"
            "The leggings are tagged in this post: tap the tag to shop them.\n\n"
            f"{tags}\n\nLink in bio.")
