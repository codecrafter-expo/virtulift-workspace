"""Build phase5_jobs.json + its prompt files: the 7/8 vs Full comparison picture (Compare pop-up) and the 6-Pack Earth
pack photo with Woodsmoke in place of Buckskin. Run from the kit root: python tools/build_phase5.py"""
import json, copy, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
p3 = json.load(open('phase3_jobs.json', encoding='utf-8'))
j1 = json.load(open('jobs.json', encoding='utf-8'))
setup6 = [c for c in j1['chats'] if c['chat'] == 'US-6PACK'][0]

P = {k: copy.deepcopy(p3[k]) for k in ('kit', 'background', 'max_files_per_message', 'product', 'site_spec', 'claims', 'qc')}
P['colour_hex'] = copy.deepcopy(p3['colour_hex'])
P['colour_hex']['Woodsmoke'] = {"hex": "#A27962", "source": "photo #2 front (celeste_media.json per_colour); the store swatch map's #2C2D30 is wrong"}
P.update(phase=5, built='2026-10-06',
         purpose=("Everything still to generate (owner, 2026-10-06): the 7/8 vs Full Length comparison picture for the pack page's new "
                  "'Compare' pop-up (True Classic's 'Compare Lengths'), and the 6-Pack Earth pack photo remade with Woodsmoke in place of "
                  "Buckskin (Buckskin only comes in 7/8, so a Full Length Earth pack could not ship as pictured). Optional: the 10-Pack set "
                  "(phase4_jobs.json, only with a 10-Pack tier). Words on the comparison picture are added on the computer afterwards, never by ChatGPT."),
         schedule={"day_1": {"chats": ["P5-COMPARE", "P5-EARTH6"], "messages": 4, "messages_with_attachments": 2,
                             "retry_reserve": "up to 16 more attachment messages (stop at 18); text-only retries are free",
                             "time": "about 15-25 min plus QC",
                             "then_optional": "phase4_jobs.json (10-Pack, 8 messages / 4 with attachments) only if a 10-Pack tier is being added"}},
         totals={"core_images": 2, "core_jobs": ["P5-LEN-02", "P5-6P-05"], "optional": "phase4_jobs.json: P4-10P-01..05 + P4-CUS-10"},
         runbook_delta=[
             "Run like RUNBOOK-FOR-CLAUDE.md, but from phase5_jobs.json, chats in the order listed (then phase4_jobs.json only if asked).",
             "Progress goes in a NEW tracker-p5.csv (chat, job, status, attempts, note). Never edit any other tracker or jobs file.",
             "Save with __CL.arm(0, '<basename of output>'), then move the file from Downloads to outputs/p5/raw/ (phase 4 files to outputs/p4/raw/).",
             "Each chat is FRESH. P5-EARTH6 uses the same setup message as the phase-1 6-Pack chat (prompts/P5-EARTH6__00-setup.txt).",
             "Check each image against its job's qc block before saving; retry with the job's retry lines; at most 2 retries, then mark failed.",
             "Stop after saving the raw images: no finishing, no text. Never upload, publish or change anything on the store.",
             "Attachment quota about 18 messages a day; text-only messages and text-only retries are free.",
         ])

COMPARE_SETUP = (
    "Follow these rules for every image I ask for in this chat only (do not save them to memory). I will ask for one image per message.\n\n"
    "CELESTE STYLE ANCHORS (attached): invisible-mannequin (\"ghost mannequin\") product shots of the Celeste L'Amour UltraSculpt High-Rise "
    "Pocket Legging - front view, upright, full length, on plain light grey. Copy that presentation and the fabric rendering exactly: the wide "
    "high-rise waistband with the V-shaped seam under it, one side pocket on each outer thigh, no front seam, a skinny fit that tapers to the "
    "ankle cuff, smooth opaque nylon/elastane with a soft matte-to-satin sheen. No person, no skin, no visible mannequin, no hanger, no feet, "
    "no shoes.\n\n"
    "LAYOUT REFERENCE (attached, True Classic): a length-comparison picture for T-shirts. Use it ONLY for the layout and the look: two garments "
    "side by side, the same size and pose, centred, generous margins, soft even studio light, a flat light grey background, and empty space "
    "above (for a headline) and below (for labels). NEVER copy its garments (they are T-shirts), its words, its dashed lines, its logo or "
    "branding: my picture has no text and no lines at all - I add them myself afterwards.\n\n"
    "BACKGROUND: seamless, perfectly flat warm light grey #DEDDDB from edge to edge. No gradient, no vignette, no floor line, no props.\n\n"
    "CANVAS: square 1:1 (1024 x 1024).\n\n"
    "NEVER add text, letters, numbers, logos, labels, lines, arrows, measuring tapes, props or people. ONE single image per reply - never a "
    "collage, a grid or several options. Reply \"Ready\" and wait.")

COMPARE_PROMPT = (
    "[P5-LEN-02] Length comparison - make ONE single image (not a collage, not several options).\n"
    "TWO leggings side by side, invisible mannequin, front view, upright. They are the SAME legging in the SAME size, shape, pose, waistband and "
    "pockets - only the colour and the length differ:\n"
    "LEFT = 7/8 LENGTH in Carbon (#303A46): a dark navy-slate, never charcoal grey, never black - match the Carbon photo attached in THIS "
    "message. Its legs end a little ABOVE the ankle.\n"
    "RIGHT = FULL LENGTH in Black (#252525): jet black, as the style anchor. Its legs end AT the ankle.\n"
    "Both waistbands sit at exactly the same height. The right (Full Length) legging's hems sit LOWER than the left (7/8) legging's by about 6% "
    "of a legging's height (in real life 2 inches on a 36-inch legging): a small, clearly visible step - not a capri, not a short.\n"
    "Place the pair in the middle of the square: both waistbands at about 26% of the image height, the right legging's hems at about 76%; each "
    "legging about 24% of the image width wide; the left one centred at about 36% and the right one at about 64% of the image width, with a "
    "clear gap between them. Keep the top 22% and the bottom 20% of the square completely empty background.\n"
    "Background #DEDDDB, flat. Follow every rule from the start of this chat. Two leggings, nothing else, no text, no lines.")

EARTH_PROMPT = (
    "[P5-6P-05] 6-Pack Earth - make ONE single image (not a collage, not a grid, not several options).\n"
    "Exactly SIX leggings in a staggered diagonal row, like the True Classic 6-pack reference but spaced for leggings: legging 1 at the back, "
    "furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% "
    "of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the "
    "6th legging (front) is fully visible. The whole group spans about 82% of the image width.\n"
    "Colours from back (left) to front (right) - each matches its Celeste photo attached in THIS message:\n"
    "1. Chocolate Torte (#403730) - a deep cool brown\n"
    "2. Hot Fudge (#3A2B28) - very dark chocolate, never red or rust\n"
    "3. Thick Earthy Brown (#725743) - a medium earthy brown\n"
    "4. Dawn Brown (#726458) - a soft greyish taupe, greyer than every brown\n"
    "5. Woodsmoke (#A27962) - a warm light caramel brown: lighter than Thick Earthy Brown, darker and browner than Almond Milk, never orange\n"
    "6. Almond Milk (#DFDACA) - cream, not white, not beige\n"
    "Background #DEDDDB, flat. Follow every rule from the start of this chat. Exactly six leggings, nothing else, no text.")

P['chats'] = [
    {"chat": "P5-COMPARE", "product": "ultrasculpt", "title": "7/8 vs Full Length comparison (the Compare pop-up picture)", "phase": 5,
     "day": 1, "optional": False, "setup_prompt_file": "prompts/P5-COMPARE__00-setup.txt", "setup_prompt": COMPARE_SETUP,
     "setup_attach": ["refs/celeste/_style-anchors/ultrasculpt-black-ghost.png", "refs/celeste/_style-anchors/ultrasculpt-deep-woodland-green-ghost.jpg",
                      "refs/true-classic/tc-compare-lengths.jpg"]},
    {"chat": "P5-EARTH6", "product": "ultrasculpt", "title": "6-Pack Earth pack photo with Woodsmoke (replaces Buckskin)", "phase": 5,
     "day": 1, "optional": False, "setup_prompt_file": "prompts/P5-EARTH6__00-setup.txt", "setup_prompt": setup6['setup_prompt'],
     "setup_attach": setup6['setup_attach'], "note": "same setup as the phase-1 6-Pack chat, in a FRESH chat"},
]
P['jobs'] = [
    {"job": "P5-LEN-02", "chat": "P5-COMPARE", "phase": 5, "product": "ultrasculpt", "pack": "Compare Lengths pop-up (7/8 vs Full)",
     "colours_back_to_front": ["Carbon", "Black"],
     "attach": ["refs/celeste/ultrasculpt/carbon__front.png", "refs/celeste/ultrasculpt/carbon__swatch.png"],
     "prompt_file": "prompts/P5-LEN-02.txt", "prompt": COMPARE_PROMPT,
     "output": "outputs/p5/raw/celeste-ultrasculpt-compare-lengths-carbon-black.png", "expect_leggings": 2,
     "mirrors": "True Classic's 'Your Tee. Your Length.' picture in its Compare pop-up (navy Regular + black Tall)",
     "kind": "length comparison base",
     "fills": "the pack page's Length 'Compare' pop-up; the headline, labels and dashed hem lines are added on the computer",
     "finish": {"mode": "compare_overlay", "how": "square -> 1200x1222 (True Classic's shape) on flat #DEDDDB, then the headline, the two labels (7/8 Length / 25\" Inseam - Full Length / 2\" Longer) and dashed lines at the MEASURED hems"},
     "qc": {"count": 2, "colour": "left legging Carbon vs #303A46 (hue/chroma dE00 < 6, C* at least half the photo's), right legging Black vs #252525",
            "geometry": ["waistband tops level within 1% of the image height",
                         "the right legging's hems 4-8% of a legging's height below the left's",
                         "both leggings the same width within 5%", "top 20% and bottom 18% empty background"],
            "visual": ["same pose and size, only colour + length differ", "no text, lines, logos or marks", "background flat #DEDDDB (dE00 <= 2.5)"]},
     "retry": ["The two leggings must be identical except for colour and length - make them the same size, pose and waistband height.",
               "The length step is too [big / small]: the right (Full Length) legging's hems sit about 6% of a legging's height lower than the left (7/8) legging's - a small step.",
               "The left legging must be Carbon, a dark navy-slate (#303A46) like the attached photo - yours is too [grey / blue / black]. Keep everything else the same."],
     "optional": False},
    {"job": "P5-6P-05", "chat": "P5-EARTH6", "phase": 5, "product": "ultrasculpt", "pack": "6-Pack Earth (Woodsmoke replaces Buckskin)",
     "colours_back_to_front": ["Chocolate Torte", "Hot Fudge", "Thick Earthy Brown", "Dawn Brown", "Woodsmoke", "Almond Milk"],
     "attach": ["refs/celeste/ultrasculpt/chocolate-torte__front.png", "refs/celeste/p3/hot-fudge__onmodel-front.jpg",
                "refs/celeste/ultrasculpt/thick-earthy-brown__front.png", "refs/celeste/ultrasculpt/dawn-brown__front.png",
                "refs/celeste/ultrasculpt/woodsmoke__front.png", "refs/celeste/p3/almond-milk__onmodel-front.jpg"],
     "prompt_file": "prompts/P5-6P-05.txt", "prompt": EARTH_PROMPT,
     "output": "outputs/p5/raw/celeste-ultrasculpt-6pack-earth-woodsmoke.png", "expect_leggings": 6,
     "mirrors": "the 6-Pack Earth tile + gallery photo; Woodsmoke comes in 7/8 AND Full Length (Buckskin only in 7/8)",
     "kind": "pack hero",
     "fills": "6-Pack Earth tile (clx-pack-us-6pack-earth.jpg) and its gallery photo (clx-pack-us-hero-6pack-earth.jpg)",
     "finish": {"mode": "fit_to_site", "how": "as every phase-1 pack photo: fit_to_site -> 1024x1188 final, make_tiles -> 600x696 tile"},
     "qc": {"count": 6, "colour": "heroqc rule per legging vs its photo; Woodsmoke sits between Thick Earthy Brown and Almond Milk in lightness and reads caramel, not orange",
            "order": "dark to light, back to front, as listed", "visual": ["same cascade as the other 6-Pack photos", "no text, no marks"]},
     "retry": ["Legging [k] must be [Colour] ([hex]) like its attached photo - yours is too [red / orange / grey / dark / light]. Keep everything else exactly the same.",
               "That image has [X] leggings. Make it again with exactly six, same cascade, same light."],
     "optional": False},
]
json.dump(P, open('phase5_jobs.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
os.makedirs('outputs/p5/raw', exist_ok=True)
open('outputs/p5/raw/_README.txt', 'w', encoding='utf-8').write("Phase 5 raw renders land here, under the exact output names in phase5_jobs.json.\n")
for c in P['chats']:
    open(c['setup_prompt_file'], 'w', encoding='utf-8').write(c['setup_prompt'])
for j in P['jobs']:
    open(j['prompt_file'], 'w', encoding='utf-8').write(j['prompt'])
need = set()
for c in P['chats']:
    need |= set(c['setup_attach'])
for j in P['jobs']:
    need |= set(j['attach'])
print('attachments missing:', [a for a in sorted(need) if not os.path.exists(a)])
print('max attachments in one message:', max(len(j['attach']) for j in P['jobs']), '/', P['max_files_per_message'])
