"""Copy the winning reference clips into the Drive folder, renamed by the angle they teach.

Names are what the brief links against, so they must stay stable once published.
Anything whose script leans on body-change/weight-loss language is tagged
"(energy only)" — the format is worth copying, the words are not.
"""
import pathlib, shutil, sys

VID = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\Making Creatives\Videos")
DST = pathlib.Path(r"H:\My Drive\Celeste L'Amour — Core Creators\03 — Winning Videos (where the quotes come from)")

H = VID / "Halara Kalodata"
B = VID / "BRXL Kalodata"
O = VID / "Other Creatives"

# (source file, destination name)
PLAN = [
    # --- hooks the brief quotes directly -------------------------------------
    (H / "7571281505339706654.mp4", "01 — HOOK, you're doing it wrong — 'your band goes underneath your butt'.mp4"),
    (B / "7552763920138751287.mp4", "02 — HOOK, the price challenge — 'name a brand under a hundred dollars'.mp4"),
    (H / "7593788472960372023.mp4", "03 — HOOK, the street compliment (2 people) — 'I love your leggings'.mp4"),
    (B / "7518097729009093918.mp4", "04 — HOOK, hear the compression — 'do you hear that' + squat and lunge proof.mp4"),
    (H / "7500400789542849838.mp4", "05 — HOOK, the ring-light test — 'two ring lights on me and they are not see-through'.mp4"),
    (B / "7553833759477386526.mp4", "06 — HOOK, the impulse re-order — 'I have to go back and order these in every color'.mp4"),

    # --- structure / angle references ----------------------------------------
    (O / "Testimonal via Oner.mp4", "07 — STRUCTURE, three reasons — the cleanest listicle format here.mp4"),
    (H / "7455499514678381870.mp4", "08 — STRUCTURE, rapid checklist — 'squat proof check, stylish double check'.mp4"),
    (O / "Latina Testimonial via Halara.mp4", "09 — STRUCTURE, full feature walk — pockets, no inseam, not see-through.mp4"),
    (H / "7572072268587715895.mp4", "10 — ANGLE, explain the mechanism — 'it's like a bra for your butt'.mp4"),
    (H / "7584986078252256525.mp4", "11 — ANGLE, feature by feature — waistband, pockets, the band in the back.mp4"),
    (H / "7579050132944014605.mp4", "12 — ANGLE, first try-on reaction — 'ooh, this is passing the test'.mp4"),

    # --- objections handled on camera ----------------------------------------
    (H / "7525637488191229215.mp4", "13 — OBJECTION, price and sizing — 'I'm usually between a 2 and a 4'.mp4"),
    (H / "7592814384154545421.mp4", "14 — OBJECTION, honest flaw — 'I'm 7 months pregnant so this won't do what I need'.mp4"),
    (H / "7574625623411264798.mp4", "15 — OBJECTION, plus size, long form — '5 foot 1, and here is the squat test'.mp4"),
    (H / "7442724689773858078.mp4", "16 — ANGLE, high energy reveal — 'they took my favourite pair and upgraded it'.mp4"),

    # --- Spanish-language ----------------------------------------------------
    (H / "7562650171566247198.mp4", "17 — SPANISH, feature walk — tummy control, una bolsa a cada lado.mp4"),
    (B / "7619090827523935501.mp4", "18 — SPANISH, two-person skit — fighting over the leggings.mp4"),

    # --- no-dialogue formats (watch these on mute) ---------------------------
    (O / "Music.mp4", "19 — NO TALKING, music only — proof it can work with zero voiceover.mp4"),
    (O / "Plus Size Workout.mp4", "20 — NO TALKING, workout b-roll — movement carries it.mp4"),
    (H / "7584612740455583006.mp4", "21 — NO TALKING, music bed — the one with a real beat under it.mp4"),
    (B / "7549418704874851615.mp4", "22 — NO TALKING, short music cut.mp4"),
    (B / "7595379062990851359.mp4", "23 — NO TALKING, sung audio over a walk.mp4"),
    (O / "SaveClip.App_AQOnY8o9JqT6dzd0egahuz7kSNvUAEyP_3qphdiagFhAskpPLbfqY5q7MUZ0p416pNR0Odc4UceazbSuHTu0giy1ahpriyOYEyPSfJw.mp4",
        "24 — NO TALKING, short silent cut.mp4"),

    # --- format is good, language is NOT usable for Celeste ------------------
    (H / "7549769596463582478.mp4", "25 — ENERGY ONLY, do not copy the words — the 'catfish' angle.mp4"),
    (H / "7533800861458320695.mp4", "26 — ENERGY ONLY, do not copy the words — weight-loss and body talk.mp4"),
    (O / "Comedic Angel via Halara.mp4", "27 — ENERGY ONLY, do not copy the words — the comedy BBL bit.mp4"),
    (B / "7618029556586401037.mp4", "28 — ENERGY ONLY, do not copy the words — untranscribed, watch first.mp4"),
    (B / "7635137799536086286.mp4", "29 — SKIP, has TikTok UI burned in — kept only for completeness.mp4"),
]

DST.mkdir(parents=True, exist_ok=True)
missing, copied = [], 0
for src, name in PLAN:
    if not src.exists():
        missing.append(src.name)
        continue
    shutil.copy2(src, DST / name)
    copied += 1
    print(f"  {name}")

print(f"\ncopied {copied} / {len(PLAN)}")
if missing:
    print("MISSING:", *missing, sep="\n  ")
    sys.exit(1)
