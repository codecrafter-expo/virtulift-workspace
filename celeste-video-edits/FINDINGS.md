# What five reviewers found, and what was done about it

Five agents reviewed all 85 finished clips against their sources, frame by frame.
This is the consolidated list: what was wrong, what changed because of it, and what
is still open. It is the checklist the final build is verified against.

## Fixed, and confirmed fixed by a second reviewer

| what was wrong | clips | the fix |
|---|---|---|
| a creator's eye blurred out | `7559434713111252255` | garment mask - the detector can only see the leggings now |
| a hard rectangular patch in a creator's hair | `7685606862103776526` | garment mask |
| a ceiling smoke alarm erased for 31% of a clip | `7557513310476848415` | garment mask |
| a wall fixture on a door frame smudged out | `7685974928016919822` | garment mask |
| a jacket zipper erased down a chest | `7602455790925925662` | garment mask |
| a snap button erased off a pullover | `7562552259821833503` | garment mask |
| a sofa smudge | `7687023053926092046` | garment mask |
| a gold ornament erased off a framed picture | `7623515837378465037` | garment mask |
| the creator's own sparkle emoji erased from her caption | `7625049757303524622` | garment mask |
| the wordmark stranded a quarter down the frame, on a chest | `7568645609587002655`, `7600634545246850317`, and 3 more | wordmark band capped at y 0.105 |
| brand marks never removed at all | 11 clips, incl. `7560818402932165918`, `7532608110419086623` | garment mask plus looser thresholds inside it |

## Fixed in the current build, pending re-review

| what was wrong | clips | the fix |
|---|---|---|
| a creator's fingernails erased off her hand | `7640303320548134158` | hands cut from the mask by landmark |
| a finger and thumb erased at the waistband | `7589847049848294711` | hands cut from the mask |
| heel labels erased off a pair of boots | `7671068991749770509` | feet cut, and the mask stops at the ankle |
| a bare foot erased | `7623614171501923597` | feet cut |
| a letter erased out of a "COLORADO" t-shirt print | `7631245770020195597` | mask trimmed to the leggings' own colour |
| a patch erased off a leather jacket | `7632576782926892301` | colour trim |
| the three-stripe detail erased off trainers | `7546297385450753311` | colour trim and foot cuts |
| a monogram smudged off a belt bag | `7539633380837559607` | colour trim |
| cat fur flattened | `7550412285655764279` | colour trim |
| the word "to" erased from a creator's caption | `7685860551385255199` | caption boxes subtracted from the detector |
| "3X" erased from a creator's caption | `7623522893221121294` | caption boxes subtracted |
| a waistband tag blinking on and off four times | `7560818402932165918` | dropout fill widened from 2 frames to 7 |
| a mark visible for 0.3s between detections | `7601616411261275447` | dropout fill |
| the offer gradient washing a creator's caption | `7674812663687400718`, `7572937163847765303` | the scrim's reach is costed in placement |
| the brand title unreadable, cream on a cream ceiling | `7408683462753930526`, `7473368713111112990` | a third shadow pass where the background is bright |

## Known residuals

- **`7427557519146437931`** - the offer block cannot clear the creator's burned-in
  "ON SALE FOR $25 for 3 more days". That caption sits at y 0.68, which is where the
  block has to be; every position either puts type or scrim over it. That caption is
  also a competing offer contradicting Buy 1 Get 1 Free, so the clip is questionable
  for this campaign regardless of the edit.
- **`7602455790925925662`** - a ~25x35px patch at the jacket's zipper slider, where
  the jacket meets the waistband. Sweeping the waistband geometry showed it is
  detected at every setting, so it sits on the garment boundary rather than being a
  consequence of any one parameter.
- **Marks on matching tops are not removed.** Two clips wear a two-piece set whose
  top carries the same four-point mark (`7639797987304099085`, `7639633815681469710`).
  The brief was the leggings, and the mask is built to be the leggings, so the mark
  above the waist survives. Extending to the top is a decision, not an oversight.

## Not caused by the edit - the source carries them

These are in the footage as shot. None of them was touched, because the brief was
Halara, and they are listed so the call is yours.

| clip | what is in the source |
|---|---|
| `7522141663263804686` | lululemon logo on the waistband, and a "lulu who?" caption |
| `7590085201158622478` | GAP hoodie, wordmark across the chest throughout |
| `7539633380837559607` | Gucci-monogram belt bag and a Chanel perfume wall print |
| `7593907960024272158` | "Darkhorse" hoodie wordmark across the chest |
| `7627567488825314591` | Nirvana band tee, plus Nike sneakers |
| `7505513571854355755`, `7671068991749770509` | collegiate trademarks across the sweatshirt |
| `7546297385450753311` | Adidas three-stripe trainers |
| `7548932292631153934`, `7596867533731335479`, `7639853162182003981` | Nike swoosh on trainers |
| `7415035478912617759` | Louis Vuitton monogram bag |
| `7632576782926892301` | filmed inside a Costco aisle - shelves of branded product |
| `7410863155699649822` | a "ROOKIE Shops" wall decal |

### Worth a human decision before spending on these

| clip | why |
|---|---|
| `7427557519146437931` | burned-in "ON SALE FOR $25 for 3 more days" contradicts the offer |
| `7473368713111112990` | burned-in "NO SEAM NO CAMEL TOE" |
| `7586122149065166093` | "if you want your tummy to disappear in less than 5 seconds" - body-image claim |
| `7623522893221121294` | burned-in "300lbs+ / Wearing size 3X" - personal attributes |
| `7539633380837559607` | near-nude close-up framing for most of the runtime |
| `7410863155699649822` | the waistband is pulled down and exposes underwear at ~28.7s |
| `7672929075606113549`, `7685974928016919822`, `7548654914998652191` | a TikTok "Reply to <handle>" sticker is baked in, naming a third party |
| `7540832884614090014` | the source is mirrored, so the shirt graphic reads backwards |

## Two things the review got wrong, worth recording

- **"CELESTE L'AMOUR missing entirely"** was reported on several clips by three
  reviewers. It was present and legible every time. `tools/sheet.py` was drawing its
  label bar over the top 22px of each cell - exactly where the wordmark sits. The
  label now goes below the frame.
- **"The creator's eye is blurred"** survived into a second round as a false alarm,
  because output and source differ by one frame and a timestamp-based grab compares
  two different moments. Frame-exact extraction showed them identical. Comparisons
  need `-i` before `-ss`, and ideally `select=eq(n,N)`.
