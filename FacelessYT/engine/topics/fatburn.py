"""Topic 1 — where body fat actually goes. 118 words."""

SLUG = "fatburn"
TITLE = "Where your body fat actually goes"
VOICE = "en-US-AndrewNeural"
# -8%: +4% landed 118 words in 39.2s (180 wpm) — too hurried for the mechanism
# section. This puts it near the reference's ~150 wpm.
RATE = "-8%"

BEATS = [
    # The hook is listed twice so it *holds* for two slots before the first cut,
    # matching the reference's 2.4s opening shot.
    ("Do you know where your body fat actually goes when you lose it?",
                                                            ["hook", "hook", "anterior"]),
    ("Watch to the end — almost everyone gets this wrong.",  ["hook", "fatcells"]),
    ("Most people believe fat turns into energy, or that you sweat it out.",
                                                            ["runner", "sweat", "artery"]),
    ("But sweat is water.",                                 ["sweat"]),
    ("It moves the number on your scale, not your fat.",    ["scale", "anterior"]),
    ("Here is what really happens.",                        ["anterior", "fatcells"]),
    ("Fat is stored as triglycerides — carbon, hydrogen and oxygen, locked together.",
                                                            ["fatcells", "mol_fat", "artery"]),
    ("To release that energy, your cells break those bonds apart using oxygen.",
                                                            ["mol_fat", "alveoli", "fatcells_lo"]),
    ("What is left is carbon dioxide and water.",           ["mol_out", "alveoli"]),
    ("The water leaves in sweat and urine.",                ["sweat", "ladder"]),
    ("But the carbon leaves through your lungs.",           ["lungs", "alveoli", "lungs_calm"]),
    # Setup shot first, payoff card second — the number must be on screen when
    # the words "eighty-four percent" are actually spoken, not before them.
    ("Researchers traced it precisely: about eighty-four percent of the fat you lose is exhaled.",
                                                            ["lungs", "stat84", "stat84"]),
    ("You breathe your fat out.",                           ["torso"]),
]

FILLER = ["alveoli", "artery", "fatcells", "lungs_calm", "mol_out", "ladder"]
