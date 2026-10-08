"""Creator sample outreach message — six structural variants + a per-person opening line.

Why variants: 94 byte-identical DMs read as a bot blast and get ignored (or reported).
Each creator gets one of six wordings, chosen deterministically from their name so
re-running is stable, plus a `hook` line written from what they actually said in their
Trybe application.

"Amount: 1 Legging" is load-bearing: the Shopify discount is -$29.95 applied ONCE PER
ORDER, not per item. A second pair is full price. Say so or creators will assume $10 each.

Edit here, then re-run the three generators:
    python creator_sample_codes.py     -> creator_outreach_messages.md    (14 roster creators)
    python applicant_sample_codes.py   -> applicant_outreach_messages.md  (40 applicants, batch 1)
    python applicant_batch2_codes.py   -> applicant_outreach_batch2.md    (40 applicants, batch 2)
"""
import json
import os
import re
import zlib

PRODUCT_URL = ("https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-"
               "scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings")
CREATOR_PRICE = "$10"
AMOUNT = "1 Legging"
# 2026-08-31: every code had expired at 1am and creators were being sent dead codes.
# Codes now have NO end date - they cannot die mid-campaign again. Urgency comes from
# things that are actually TRUE: one use only, held under their name, limited creator
# slots, and colourways that really are selling out (Mood Indigo and Hot Fudge are at 0).
# Never reinstate a written deadline unless the code's endsAt is set to match it.
EXPIRES_HUMAN = None
EXPIRES_EXACT = "no expiry"

_HOOKS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hooks.json")

VARIANTS = [
    ("Perfect! Here's your exclusive creator sample code:",
     "It's one use only and tied to your name, so nobody else can take it - but sizes move fast and two colourways are already sold out. Grab yours while your size is up. Excited to have you create with us!"),
    ("Great to hear from you — here's your creator sample code:",
     "Single use, tied to your name. I'd claim it sooner rather than later - the popular sizes are the first to go. Excited to see what you make."),
    ("Love it. Here's the creator sample code we set aside for you:",
     "One use, yours only. Worth grabbing today while your size is still in stock. Looking forward to your first video."),
    ("Thanks for reaching out — your creator sample code is below:",
     "The code is held under your name for one order. Stock is the only thing working against you here, so don't sit on it. Can't wait to see your take."),
    ("Here's your personal creator sample code:",
     "Single use, reserved under your name. We only hold so many creator slots and sizes sell through quickly - claim yours while it's there. Excited to get you creating."),
    ("Welcome in — here's the sample code with your name on it:",
     "It works once and it's yours alone. Two colourways are already gone, so grab your size while you can. Looking forward to what you put together."),
]


# Openers for people who have NOT messaged us. They applied to a program in the Trybe
# Inbox and said nothing, so we are the ones opening the conversation - "thanks for
# reaching out" / "great to hear from you" would be plainly wrong. These name the person
# and say why they are hearing from us. {n} is the creator's first name.
COLD_VARIANTS = [
    ("Hi {n} — Celeste L'Amour here. You applied to our creator program, so we've set a sample code aside for you:",
     "The code is reserved under your name and works once. Sizes move quickly and two colourways are already sold out, so grab yours while it is there. Would love to see what you make with it."),
    ("{n} — welcome to Celeste L'Amour. We saw your application come through, and here's the creator sample code we've held for you:",
     "One use, yours alone. Worth claiming today while your size is still in stock. Excited to have you create with us."),
    ("Hi {n}, this is the Celeste L'Amour team. Thanks for applying to the program — your creator sample code is below:",
     "It is a single-use code tied to your name, so nobody else can take it - but stock is the one thing working against you. Looking forward to your first video."),
    ("Hey {n} — Celeste L'Amour. Your application came through, so we've put a creator sample code aside for you:",
     "The code is held under your name for one order. Stock is the only thing working against you here, so don't sit on it. Can't wait to see your take."),
    ("Hi {n} — you're on our creator list at Celeste L'Amour, and this sample code is yours:",
     "Single use, reserved under your name. We hold a limited number of creator slots and the popular sizes go first. Excited to get you creating."),
    ("{n}, welcome in at Celeste L'Amour. Here's the sample code with your name on it:",
     "It works once and it's yours alone. Two colourways are already gone, so grab your size while you can. Looking forward to what you put together."),
]


# Openers for creators who REQUESTED A SAMPLE and are waiting on it. They are expecting a
# free unit to arrive, so a plain "here's your code" leaves them still waiting. These say
# the policy out loud - the same one already given to Yanepsy in chat: discounted product
# now, free samples once a creator has proven out. {n} is the creator's first name.
SAMPLE_VARIANTS = [
    ("Thanks for requesting your sample, {n}! Quick note on how it works here: new creators get the leggings at creator price rather than a free unit, so this code is yours:",
     "Single use, reserved under your name. Two colourways are already gone, so claim your size while it is up. Excited to see what you make."),
    ("{n} — got your sample request. We hold free samples for creators who already have a video live with us. Until then it's creator price, and here's your code:",
     "One use, yours alone. I would grab it today - the popular sizes sell through first. Looking forward to your first video."),
    ("Hi {n} — saw your sample request come through. Rather than a free unit, new creators start at creator price, so here's the code with your name on it:",
     "It works once and it is yours alone. Stock is the only thing working against you here."),
    ("Thanks for putting in for a sample, {n}. Here's how we run it: creator price first, free samples once you've posted with us. Your code:",
     "Reserved under your name, single use. Sizes move fast and two colourways are already sold out. Excited to have you create with us."),
    ("Hi {n}, your sample request is in. New creators get the leggings at creator price instead of a free sample, so this one's yours:",
     "The code is held under your name for one order. Worth using while your size is in stock. Can't wait to see your take."),
    ("{n} — thanks for requesting a sample. We don't ship free units to new creators, but you do get creator price. Code below:",
     "Single use, tied to your name. Grab it while your size is still available. Looking forward to what you put together."),
]

BODY = """Promo Code: {code}
Creator Price: {price} (normally $39.95)
Amount: 1 Legging

Grab your L'Amour UltraSculpt Leggings here:
{url}"""


def load_hooks():
    if os.path.exists(_HOOKS_PATH):
        with open(_HOOKS_PATH, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def variant_for(name):
    """Deterministic per-person variant, so re-runs don't reshuffle everyone."""
    return zlib.crc32(name.encode("utf-8")) % len(VARIANTS)


TITLES = {"ms", "mrs", "mr", "dr", "miss"}


def first_name(name):
    """'ANN MARY PAUL' -> 'Ann', 'Ms LJ Hall' -> 'LJ'. Single-word names stay whole."""
    words = [w for w in name.split() if w]
    w = words[0]
    if w.rstrip(".").casefold() in TITLES and len(words) > 1:
        w = words[1]
    return w if any(c.islower() for c in w) else (w if len(w) <= 2 else w.capitalize())


def render(code, name, hooks=None, cold=False, sample=False):
    """cold=True: they never messaged us. sample=True: they are waiting on a free sample."""
    hooks = load_hooks() if hooks is None else hooks
    table = SAMPLE_VARIANTS if sample else (COLD_VARIANTS if cold else VARIANTS)
    opener, closer = table[variant_for(name)]
    opener = opener.format(n=first_name(name))
    hook = (hooks.get(name) or "").strip()
    body = BODY.format(code=code, price=CREATOR_PRICE, amount=AMOUNT,
                       expires=EXPIRES_HUMAN, url=PRODUCT_URL)
    # A hook that opens with an apology has to LEAD - stacking a breezy "Perfect!" on top of
    # "sorry you were removed" reads as tone-deaf. Those hooks replace the opener entirely.
    if hook.startswith("Sorry"):
        parts = [hook]
    else:
        parts = [opener]
        if hook:
            parts.append(hook)
    parts.append(body)
    parts.append(closer)
    return "\n\n".join(parts)


def to_code(name):
    """Display name -> Shopify code. CamelCase, keeps internal caps (LaBauve, McCormick,
    VanDeVelde, OConnell) and short all-caps initials (MJ, LJ) intact."""
    out = []
    for w in re.split(r"[^A-Za-z0-9]+", name):
        if not w:
            continue
        if w.isupper():
            out.append(w if len(w) <= 2 else w.capitalize())
        elif any(ch.isupper() for ch in w[1:]):
            out.append(w[0].upper() + w[1:])
        else:
            out.append(w.capitalize())
    return "".join(out)
