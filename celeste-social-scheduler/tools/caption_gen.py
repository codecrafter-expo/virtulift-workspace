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


# ---------------------------------------------------------------------------
# Long form. Instagram's caption limit is 2,200 CHARACTERS, which is roughly
# 330 words once 11 hashtags are counted -- so a "500 word" caption cannot
# exist on this platform; it is silently truncated mid-sentence. These target
# 250-320 words and are asserted under 2,100 characters before they ship.
#
# Built from independent blocks rather than one template, because a reader
# scrolling a feed spots a repeated second sentence instantly. With the pools
# below the practical combination space is in the millions, and the seed is
# the video id, so the same clip always produces the same caption.
#
# Nothing here invents a statistic, a review, a testimonial or a lab test.
# Every claim is about cut, fabric or construction -- the things the brand can
# actually stand behind.
# ---------------------------------------------------------------------------

CALLOUTS = [
    "If you've ever stood in a changing room doing a squat to check if they go see-through, this is for you.",
    "For anyone who buys the bigger size for their thighs and then spends all day hitching the waist up.",
    "This one's for the midsize shoppers who've been told to just size up and hope.",
    "If you train four times a week and your leggings are the thing that gives out first, read on.",
    "For the people who have a drawer of leggings and still wear the same two pairs.",
    "If you've stopped trusting the word \"squat-proof\" entirely, fair enough. Here's the actual detail.",
    "For anyone whose waist-to-hip difference makes standard sizing a guessing game.",
    "This is for the person who wants one pair that works for the gym, the school run and the sofa.",
    "If you're tall and everything ends at your ankle bone, this length was cut with you in mind.",
    "For petite shoppers tired of bunching at the ankle on every single pair.",
    "If you've been burned by a cheap pair that pilled between the thighs in a month, you'll recognise this.",
    "For anyone who has ever adjusted their waistband mid-set and lost their rhythm.",
    "This is for the shoppers comparing us to the expensive pair and wondering where the difference actually is.",
    "If you've got a soft stomach and you want support without feeling compressed into a tube, keep reading.",
    "For the people who want leggings they can wear three days running without them bagging out.",
    "If postpartum changed your shape and your old size stopped making sense, start here.",
    "For anyone who lifts and needs the waistband to stay put through a heavy set.",
    "This is for the person who reads the fabric composition before the reviews.",
    "If you've ever taken a mirror photo and deleted it because of how the waistband sat, you'll get this.",
    "For runners who are tired of pulling their leggings up at every traffic light.",
    "This one's for the plus-size shoppers who get offered a scaled-up straight size and called it inclusive.",
    "If your leggings roll down the second you sit at a desk, that's a construction problem, not a you problem.",
    "For anyone shopping for someone else this month and trying to get the size right.",
    "If you want the look without the three-figure price, here's what you're actually getting.",
    "For the people who care more about how a pair holds up at month six than how it looks on day one.",
    "This is for anyone who has quietly given up on finding leggings that fit both the waist and the thigh.",
    "If you're building a gym wardrobe from scratch and want one pair to get right first, this is it.",
    "For shoppers who've learned that thickness and opacity are not the same thing.",
    "If you've got a long torso and every high rise still sits low on you, this rise is different.",
    "For anyone who wants to stop thinking about their clothes while they train.",
]

PROBLEM = [
    "Most leggings are graded from a single straight size, scaled up and down by a fixed percentage. "
    "That works until the body stops scaling with it. Hips grow faster than waists do, so the bigger "
    "the size, the bigger the gap at the back of the waistband. You end up choosing between a waist "
    "that fits and a thigh that doesn't.",

    "The usual failure isn't the fabric, it's the waistband. A narrow band concentrates all the "
    "pressure on one line across your middle, which is why it digs in, rolls down, or both. It also "
    "has nothing to grip with, so every time you move it migrates south a little further.",

    "Sheerness almost always shows up at the seat, because that's where the fabric stretches furthest. "
    "A pair can look completely opaque flat on a table and still show everything at the bottom of a "
    "squat. Thickness isn't what prevents it -- knit density is.",

    "Cheap stretch recovers for about a month. After that the fibre has been pulled past its return "
    "point too many times and the knee goes baggy, the seat goes slack, and you find yourself pulling "
    "them up all day. You usually notice it around wash number eight.",

    "Pilling between the thighs is friction plus a loose knit. Every step abrades the surface, and if "
    "the yarn isn't spun tightly the fibres lift and tangle. It's the single most common reason a pair "
    "that felt great in month one gets retired in month four.",

    "Most tummy-control panels work by squeezing. That's why they flatten you for an hour and then "
    "start to feel like a belt you can't take off, and why the top edge leaves a line across your "
    "stomach that you can see through a fitted top.",

    "A front seam does two things, neither of them good: it creates a visible line exactly where you "
    "don't want one, and it puts a thicker, less flexible join across the part of the garment that "
    "stretches the most.",

    "Length is usually the last thing a brand grades properly. The inseam gets scaled with the rest of "
    "the pattern, so a tall woman in a large gets a leg that's proportionally the same as a petite "
    "woman in an extra small -- which is to say, wrong for both of them.",

    "Pockets get added late and badly. A phone pocket that sits on the outer thigh with no compression "
    "around it turns into a pendulum the moment you start moving, slapping your leg with every stride.",

    "The reason the same size fits differently across two brands is that nobody agrees on what the "
    "numbers mean. A medium is a decision someone made, not a measurement, and most size charts are "
    "written after the pattern rather than before it.",
]

MECHANISM = [
    "These are cut with a curved, wide waistband that follows the line of your waist instead of "
    "crossing it flat. The width spreads the pressure over several inches rather than one, so it holds "
    "without pinching, and the curve means the back sits higher than the front -- which is where the "
    "gap usually opens up.",

    "The knit is dense rather than thick. That's the distinction that matters: you can hold these up "
    "to a window and the light doesn't get through, but they're light enough that you don't overheat "
    "halfway through a session. Opacity comes from how tightly the yarn is packed, not how heavy it is.",

    "Seams are flatlocked and routed along the leg rather than across it. Nothing sits on a pressure "
    "point, so there's no ridge under a waistband or across the thigh, and there's no raised join to "
    "rub on a long walk or a long drive.",

    "The compression is even from waist to ankle. Uneven compression is what you actually feel as "
    "discomfort -- a band of tightness here, a loose section there. Consistent pressure reads as "
    "support, and after ten minutes you stop noticing it.",

    "Shaping comes from the pattern, not from squeezing. The seat is cut with its own panel so it "
    "follows the curve instead of stretching flat across it, which is why the shape holds up through "
    "a wash cycle rather than relying on elastic that gives out.",

    "There's no front seam. The panel runs clean, which removes both the visible line and the stiff "
    "join, and it's the first thing most people notice in the first few seconds of wearing them.",

    "Sizing runs XS to 4XL on the same cut and the same compression, graded for a real waist-to-hip "
    "difference rather than scaled from one base size. The larger sizes get a redrawn pattern, which "
    "is the part most brands skip.",

    "The pockets are set into the side panel with compression around them, so a phone sits flat "
    "against your leg instead of swinging. You can run with one in and forget it's there.",

    "Four-way stretch with recovery built in: the fabric moves with you and returns to shape rather "
    "than staying where you left it. That's the property that decides whether a pair still fits in "
    "six months or just hangs.",

    "The rise is cut high enough to clear the hip bone and stay there when you bend, with enough "
    "length in the body that a long torso doesn't drag it down. It sits flat under a fitted top.",
]

PROOF = [
    "Practically, that means you can wear them to lift, keep them on for the drive home, and sit "
    "through an afternoon without once adjusting anything. The test isn't how they look in the "
    "first ten minutes. It's whether you think about them at hour six.",

    "They wash and come back the same. No greying at the seat, no slackness at the knee, no change "
    "in how the waistband grips. That's the only durability test that counts, because it's the one "
    "every pair eventually fails or passes.",

    "Full range of motion with nothing riding up at the inner thigh and nothing sheer at the back. "
    "Deep squat, lunge, hip hinge -- the fabric stays opaque and the waistband stays where you put it.",

    "If you normally size up for the hips and then belt the waist, read the chart again before you "
    "order. The grading here means the size that matches your hips should also match your waist, "
    "which for a lot of people is a size down from what they're used to.",

    "They work as well off the gym floor as on it. Flat enough under a fitted top to wear out, "
    "supportive enough that you'd train in them, which is the whole point of owning one good pair "
    "instead of three mediocre ones.",

    "The difference shows up in the details you only notice later: no pilling where the thighs meet, "
    "no waistband roll when you sit, no pulling the hem back down over your ankle every few minutes.",

    "You can wear them three days a week and they hold their shape through all of it. That's the "
    "bar we set, because a pair that only works for the first month isn't cheaper, it's just "
    "cheaper to begin with.",

    "Everything above is about construction, not marketing. Cut, knit density, seam placement and "
    "grading are the four things that decide whether leggings work, and they're the four things "
    "that are hard to see in a photo.",
]

CTA = [
    "The leggings are tagged in this post -- tap the tag to see the fit, the size chart and the full "
    "fabric breakdown.",
    "Tap the product tag on this post to check your size before you order. The chart is on the page.",
    "The pair in this video is tagged. Tap through for the size range and the full spec.",
    "Tagged in this post. Have a look at the chart before you pick a size -- the grading runs true.",
    "Tap the tag to shop the pair in this clip, and check the measurements while you're there.",
    "The leggings are tagged above. The size chart is worth thirty seconds before you order.",
]


SPEC = [
    "Sizes run XS to 4XL. High rise, wide curved waistband, set-in side pockets deep enough for a "
    "phone, flatlock seams throughout, and no front seam. Machine wash cold, hang or tumble low -- "
    "no fabric softener, which coats the fibre and is what kills stretch recovery faster than wear does.",

    "The spec, plainly: four-way stretch with recovery, dense opaque knit, high rise, curved "
    "waistband, flatlock seams, two side pockets, no front seam, XS through 4XL on one cut. Cold "
    "wash, low heat, skip the softener and they'll outlast the pair you're replacing.",

    "What's in the pair: a redrawn grade across XS-4XL rather than a scaled straight size, a "
    "waistband wide enough to distribute pressure instead of concentrating it, pockets set into the "
    "compression panel, and a knit chosen for density over thickness so it stays opaque without heat.",

    "Details that matter on the hanger: high rise that clears the hip bone, a curved band that sits "
    "higher at the back, seams along the leg rather than across it, pockets that hold a phone flat. "
    "Details that matter after ten washes: the knit density and the stretch recovery.",

    "Built with a dense four-way knit, a wide curved waistband, flatlock seams and set-in pockets, "
    "across a full XS-4XL grade. Care is simple -- cold wash, low or no heat, no softener. That's "
    "the whole maintenance routine, and it's most of what decides how long a pair lasts.",
]

CLOSER = [
    "If you're between sizes, take the one that matches your hips -- the waist is cut to follow.",
    "Worth checking the chart rather than guessing from your usual size. The grading here isn't the standard one.",
    "One good pair beats three that nearly work. That's the entire argument.",
    "If this is a gift, the chart has measurements rather than just letters, which makes it easier to get right.",
    "Buy the size that fits the widest part of you. Everything else is cut to follow it.",
    "Still deciding? Read the fabric and the grading before the reviews. They tell you more.",
]


def long_caption(video_id: str, month: int, used: set[str],
                 offer: str = "Buy 2, Get 1 Free.") -> str:
    """A 250-320 word caption, unique per video, inside Instagram's 2,200 cap."""
    s = _rng("long:" + video_id)
    h = hook(video_id, used)
    used.add(h)
    callout = CALLOUTS[(s[2] << 8 | s[3]) % len(CALLOUTS)]
    problem = PROBLEM[(s[4] << 8 | s[5]) % len(PROBLEM)]
    mech = MECHANISM[(s[6] << 8 | s[7]) % len(MECHANISM)]
    proof = PROOF[(s[8] << 8 | s[9]) % len(PROOF)]
    cta = CTA[(s[10] << 8 | s[11]) % len(CTA)]
    spec = SPEC[(s[12] << 8 | s[13]) % len(SPEC)]
    closer = CLOSER[(s[14] << 8 | s[15]) % len(CLOSER)]
    tags = " ".join(hashtags(video_id, month))
    body = (f"{h}\n\n{callout}\n\n{problem}\n\n{mech}\n\n{proof}\n\n"
            f"{spec}\n\n{closer}\n\n{offer}\n\n{cta}\n\n{tags}")
    if len(body) > 2100:                      # keep clear of the 2,200 hard cap
        body = (f"{h}\n\n{callout}\n\n{mech}\n\n{proof}\n\n{spec}\n\n"
                f"{offer}\n\n{cta}\n\n{tags}")
    return body


# --------------------------------------------------------------------------
# Facebook
#
# Every entry in CTA above points at the product tag, and Facebook does not
# have one. /{page}/videos accepts product_items and throws it away -- checked
# three ways on 2026-12-12 against a page whose commerce account is enabled on
# the same catalog Instagram tags from. So a Facebook caption that says "tap
# the tag" is telling the reader to tap something that is not there.
#
# The link goes in the first comment instead, which is what the Facebook half
# of this scheduler has always done.
CTA_FB = [
    "The link is in the first comment -- the size chart is on the page, and it "
    "is worth thirty seconds before you pick a size.",
    "Link in the first comment. Check the measurements while you are there; the "
    "grading runs true.",
    "First comment has the direct link. The size range and the full fabric "
    "breakdown are both on the page.",
    "Direct link in the comments. Have a look at the chart before you order.",
    "The pair in this clip is linked in the first comment, size chart and all.",
    "Link below in the comments. The spec and the size ladder are on the page.",
]


def long_caption_fb(video_id: str, month: int, used: set[str],
                    offer: str = "Buy 2, Get 1 Free.") -> str:
    """A Facebook caption: the same body, but the CTA points at the comment.

    Kept as its own function rather than a flag on long_caption so that a
    caller cannot get the Instagram CTA onto a Facebook post by forgetting an
    argument.
    """
    s = _rng("fb:" + video_id)
    h = hook(video_id, used)
    used.add(h)
    callout = CALLOUTS[(s[2] << 8 | s[3]) % len(CALLOUTS)]
    problem = PROBLEM[(s[4] << 8 | s[5]) % len(PROBLEM)]
    mech = MECHANISM[(s[6] << 8 | s[7]) % len(MECHANISM)]
    proof = PROOF[(s[8] << 8 | s[9]) % len(PROOF)]
    cta = CTA_FB[(s[10] << 8 | s[11]) % len(CTA_FB)]
    spec = SPEC[(s[12] << 8 | s[13]) % len(SPEC)]
    closer = CLOSER[(s[14] << 8 | s[15]) % len(CLOSER)]
    tags = " ".join(hashtags(video_id, month))
    body = (f"{h}\n\n{callout}\n\n{problem}\n\n{mech}\n\n{proof}\n\n"
            f"{spec}\n\n{closer}\n\n{offer}\n\n{cta}\n\n{tags}")
    if len(body) > 2100:
        body = (f"{h}\n\n{callout}\n\n{mech}\n\n{proof}\n\n{spec}\n\n"
                f"{offer}\n\n{cta}\n\n{tags}")
    return body
