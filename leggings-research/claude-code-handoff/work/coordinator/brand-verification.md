# Coordinator — advertiser page → actual product brand verification

Method: for every advertiser string in the cache, the destination `link_url` host was compared with
the page name. The alias is a **hypothesis**; per the package rules each ad still needs its own
check, because one affiliate page can promote several brands. Rows below are the ones where the
page name is *not* the product brand, or where two page names are one entity.

## Confirmed consolidations (reduce the unique-brand count)

| Advertiser page | Destination host | Actual entity | Effect |
|---|---|---|---|
| `Joan` | `fanka.com` | **Fanka** | Not a separate brand. Merge into Fanka. |
| `22 Words Presents` | `twentytwowords.com` | 22 Words (publisher) | Same entity as below; not a product brand. |
| `22 Things You Need To Own` | `twentytwowords.com` | 22 Words (publisher) | Affiliate listicle page. Promoted product must be read per ad. |
| `Best Probiotics For Menopause` | `thebbco.com` | BB Company | Same entity; supplements, not leggings. |
| `The Breeze` | `earthbreeze.com` | Earth Breeze | Same entity as the `Earth Breeze` page; laundry, not leggings. |
| `Newsbreak.com` / `News Break` | app stores | NewsBreak | Same entity; broad-search noise. |
| `Cellumove Fitwear` | `cellumove-us.com` | **Cellumove** | Regional/sub-page of one brand. Counts once. |
| `Women's Health Insider` | Cellumove destinations | **Cellumove** | Already in `brand-aliases.json`; re-confirmed. |
| `yeoreo-us` / `yeoreo-de` | Yeoreo | **Yeoreo** | Regional pages, count once (already aliased). |

## Page name is not the brand (promoted brand taken from the destination)

| Advertiser page | Destination host | Promoted brand |
|---|---|---|
| `Instagram User 3717223559` | `gymdeity.com` | **Gym Deity** — activewear, genuinely relevant |
| `Sweet & Fitness` | `elastura.com` | **Elastura** |
| `LITB Her Lifestyle` | `lightinthebox.com` | **LightInTheBox** (marketplace, not a leggings brand) |
| `Mlewstyling` | `temu.com` | **Temu** (marketplace affiliate) |
| `Oratory06` | `appetiteh.com` | unbranded dropship storefront |
| `The Fashion Ball` | `blog.productplusreview.com` | affiliate blog, product varies per ad |
| `Aging Queens Magazine` | `smooche.com` | Smooche |
| `Sarah Reph` | `news.leanerlivingtips.com` | advertorial funnel, not a product brand |
| `Julie Anderson` | `alevia.com` | Alevia |
| `Wellness Guru` | `spoiledchild.com` | SpoiledChild |
| `Try Primals` | `try.primals.shop` | Primals |
| `reMarkable` (the `toptenreviews.com` record) | `toptenreviews.com` | affiliate review page, not the reMarkable tablet brand |
| `ourpnw_home`, `Johnston Designs` | `amzlink.to` | Amazon affiliate links, product varies |

## Pages whose destination is a social profile (brand = page name, unverified destination)

`Contur`, `Intwine Fashion`, `Emmer`, `NoMiNoU Designs`, `Supply Showroom`, `FPWA`,
`The Amani Experience` → `instagram.com`; `OYSHO`, `VERO MODA`, `Dancing Queens…`,
`Makingmovesworldwide`, `Merino Country` → `fb.com` / `fb.me` / `facebook.com`.
For these the destination carries no brand evidence, so the page name stands as the brand but is
marked **destination-unverified**.

## Consequence

`Joan`, `Cellumove Fitwear`, `22 Things You Need To Own`, `Best Probiotics For Menopause`,
`The Breeze` and `News Break` must not be counted as distinct brands. Conversely
`Instagram User 3717223559` resolves to a real activewear brand (**Gym Deity**) that the raw
advertiser list hides.

---

# Wave-2 additions (2026-10-12)

## The copy-says-leggings / pixels-say-otherwise pattern, now in both directions

Wave 1 found creatives whose copy promised social proof the image never delivered. Wave 2 found the
mirror image: **two near-perfect format-13 lockups that fail on the garment.**

| Unit | Advertiser | The social-proof device | Why it is still rejected |
|---|---|---|---|
| W0357 / W0358 / W0362 | Cellumove | `Trustpilot score: 4.8 \| 5000+ reviews` — the cleanest standalone trust lockup found anywhere in the project | opened at full size: the garment is **bike shorts** |
| W0543 | Girlfriend Collective | `4,000 ★★★★★ REVIEWS` + `SOLD OUT 4X`, genuinely rendered on the image | the garment is a **sport skort** (`/products/black-sport-skort`) |

Both would have entered the strict 15 on format grounds alone. Neither is a leggings ad. This is the
strongest argument in the project for judging eligibility and format **separately**, and for judging
both from the pixels.

## Third instance of the copy-only aggregate claim

- **GORNATION** headlines claim `Over 150.000 Happy Customers` / `200.000 Happy Customers`.
  **No such number appears on any pixel**, and the 23 units are men's calisthenics equipment and
  shorts — zero leggings. Same failure mode as AYBL (`5,000+ 5 star reviews` over a bare mirror
  selfie) and FIERCEPULSE (`2200+ 5-star reviews` absent from the image).

## Wrong-entity matches from the brand-name lookup (reject, do not count)

| Resolved page | Reality |
|---|---|
| **Yvette St.Amant Fine Art** (33 units) | abstract-painting courses, `letsgetartsy.com`. Not the *Yvette* activewear brand. |
| **Sweet & Fitness → elastura.com** | elastin peptide supplement, not apparel. |
| **Talabat**, **Decathlon Travel** | food delivery / travel, matched on a name fragment. |

## Real advertisers that simply have no leggings in the cached window

- **Halara Mexico** (30 units) — correct entity (`thehalara.com.mx`), but every unit is wide-leg
  pleated trousers, flared denim, lounge sweats or a dress. Crossover-waist rear crops read
  legging-like as thumbnails; three were opened at full size and confirmed wide-leg.
- **OYSHO** (12 units) — a genuine activewear advertiser, but the window holds bikinis, bike shorts,
  linen wide-leg, a reformer bodysuit and a wrap skirt. Record as `not found in reviewed sample`.

## Unresolved brand conflict — needs a human call

- **"Instagram User 3717223559"**: destination is `gymdeity.com`, but the on-image legging print
  reads **MARENNE**. The page name, the destination and the pixels disagree. Do not count it as a
  distinct brand until someone resolves which entity is advertising.

## Cellumove correction to the wave-1 note

The wave-1 finding that Cellumove's creative "never shows the leggings" was true of the specific unit
examined but is **not representative**: 26 of 38 wave-2 Cellumove units show the garment plainly.
The poly-bag/no-garment problem does recur (W0364, W0378, W0379, W0384) and those are rejected on
that basis, but the brand as a whole is a legitimate leggings advertiser.

---

# Coordinator resolutions of worker-flagged conflicts (2026-10-12)

## Frilla — apparent contradiction between waves, resolved

Wave-1 worker B classified `U0299` as a 05 leggings hero (434 recorded days). Wave-2 worker B
reported that all 31 Frilla units are a Croatian general-merchandise dropshipper (`frilla.hr` —
welding guns, drones, bedding, nail lamps) with **zero leggings**. Same `brand_id`.

**Both are correct about different units.** `U0299` opened at full size is unmistakably cargo-pocket
leggings on two models, and its destination is
`frilla.hr/proizvod/cargo-leggings-with-pockets-cargofit/`. The advertiser is a general dropshipper
that happens to sell leggings among many categories.

**Ruling:** Frilla counts as a brand with an eligible leggings creative, flagged
`general-merchandise dropshipper, not a dedicated leggings label`. No data change.

## Nimble `W0832` — rejection upheld

Worker B rejected this as unverifiable and asked for a second look because it is Nimble's
longest-running live creative (206 days). Opened at native resolution: the high-waist grey bottom
runs off the frame edge at mid-thigh with no hem visible, so legging versus bike short cannot be
settled. **Rejection upheld.** Rejecting rather than guessing is the correct call and the recorded
reason stands.

## Calzedonia hosiery — boundary ruling

Worker B rejected all 20 Calzedonia units as sheer patterned pantyhose, swim and a tote, and asked
whether decorative hosiery is in scope. **It is not.** Eligibility covers leggings, athletic tights,
compression tights, yoga pants and leggings-cut base layers; sheer decorative hosiery is a different
garment class. The rejection stands. Note that Calzedonia still enters the library through `C0022`,
a genuine opaque legging studio hero reviewed in the coordinator lane.

## Creator and affiliate pages resolved to the promoted brand

| Advertiser page | Actually promoting | Evidence |
|---|---|---|
| `Mirva Korhonen` (3 units) | **ICANIWILL** | `Mainos*` disclosure, ICIW marks on bra/thigh/waistband, destination `icaniwill.fi` |
| `Moa_mat` (`W0802`) | **ICANIWILL** | `icaniwill.se`, ICIW waistband mark |
| `Madeline Vivienne` (`W0788`) | **ICANIWILL** | `icaniwill.de` (rejected on garment — knit shorts) |
| `Kate Bartlett` (`W0671`) | **Athleta** | `athleta.gap.com` influencer page |
| `Sophia Vantuno` (`W1149`) | **SKIMS** | on-image SKIMS logo, `skims.com` |
| `Jeanette Jenkins` (`W0660`) | **Athleta** | `athleta.gap.com`; no garment logo legible, medium confidence |
| `Sofia Travaglini / Creator` (`W1148`) | **Alphalete** | `@alphalete` and `Code SOFS` on the image |

None of these count as additional brands.

## Further wrong-entity name-lookup matches (rejected after looking)

`Frilla` is **not** wrong-entity (see above), but these are: Hylo Athletics (running shoes),
Bueno Qualitas (sneakers), BB Company (Provitalize supplements), The Customer Digest (prenatal
vitamin advertorials), plus ~38 single-unit collisions across both waves (Atlassian, Axios, MSF,
Donald J. Trump, Brattle Theatre, Uncommon Goods, Paleovalley, and similar).

Also: **Nike's 9 units in wave 2 are entirely footwear** — no Nike leggings creative reached the
sample. Record as `not found in reviewed sample`.

## More copy-only aggregate claims (the pattern now has six brands)

Verified at full size, none of these numbers appear on the pixels:

| Brand | Claim in copy only |
|---|---|
| AYBL | `5,000+ 5 star reviews` |
| FIERCEPULSE | `2200+ 5-star reviews`, `Over 100,000 Leggings Sold!!` |
| GORNATION | `Over 150.000 / 200.000 Happy Customers` |
| Luveon | `+40 000 femmes`, `+25 000 femmes`, `+20 000` |
| Athleta | `18k+ five-star reviews` |
| SilkSilky | `20K+ Five-Star Reviews – Trusted by thousands` |

## One more perfect-format / wrong-product case

**Aerie `W0018`** is a textbook format-13 composition — `Since 2006 / 200+ MILLION HAPPY BOOBS` set
large over the model — but the product is a bra with no legwear. Rejected. This now joins Cellumove
(bike shorts), Girlfriend Collective (sport skort) and Life Cykel (mushroom tinctures) as creatives
that would have entered the strict 15 on format grounds and fail only on the garment.
