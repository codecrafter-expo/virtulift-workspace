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
