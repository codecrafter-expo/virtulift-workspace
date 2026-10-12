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
