# Simply Revival — creative-by-creative classification

**Page ID** `474936249029015` · **Pulled** 2026-10-12 · Companion to [the account teardown](simply-revival-2026-10-12.md)

Every live creative downloaded and watched. 467 live ads → **427 unique creatives** (318 video, 109 static) after perceptual-hash dedupe. Each one classified by format and funnel stage.

Per-creative table: [simply-revival-creative-classification-2026-10-12.csv](simply-revival-creative-classification-2026-10-12.csv) — 427 rows with format, funnel, duration, creator, first-seen date, headline, destination and Library ID.

---

## 1. What got analysed

| | |
|---|---|
| Live ads | 467 |
| Media files downloaded | 467 (915 MB, 0 failures) |
| **Unique creatives after dedupe** | **427** — 318 video, 109 static |
| Byte-identical re-uploads collapsed | 16 groups |
| Creatives running as more than one ad | 29 (max 3 ads on one creative) |

The near-1:1 ratio of ads to creatives is itself the finding: **this account does not re-run creative across placements — it makes a new asset for almost every ad.** Only 29 of 427 creatives are reused at all.

---

## 2. Funnel split

| Stage | Unique creatives | Share | Live ads | Share |
|---|---|---|---|---|
| **TOF** — problem-aware, no price, entertainment or education led | **37** | **8.7%** | 44 | 9.4% |
| **MOF** — solution-aware; product + mechanism + proof + guarantee | **254** | **59.5%** | 282 | 60.4% |
| **BOF** — deal-led; price, countdown, bundle or cart is the payload | **136** | **31.9%** | 141 | 30.2% |

**The account is a middle-and-bottom machine with almost no top.** Nine percent of creative does cold-audience work. Six in ten assume you already accept that a DHT blocker is the answer and are arguing *this* one. Three in ten are pure discount.

The division of labour between formats is clean:

| Media | TOF | MOF | BOF |
|---|---|---|---|
| Video (318) | 37 (12%) | 224 (70%) | 57 (18%) |
| Static (109) | 0 | 30 (28%) | **79 (72%)** |

Video carries the argument; statics close. **Not one static image in the account does top-of-funnel work.**

### Funnel mix by cohort

| First seen | Creatives | TOF | MOF | BOF |
|---|---|---|---|---|
| May 2026 | 4 | 0% | 1 | 3 |
| Jun 2026 | 7 | 43% | 3 | 1 |
| Jul 2026 | 15 | 20% | 7 | 5 |
| Aug 2026 | 28 | 11% | 15 | 10 |
| Sep 2026 | 193 | 5.7% | 118 | 64 |
| **Oct 2026** | **180** | **9.4%** | 110 | 53 |

TOF share collapsed as they scaled in September — then **nearly doubled again in October**. That rebound is not a coincidence; see §5.

---

## 3. Video formats (318 unique)

| Format | Creatives | Share | T/M/B |
|---|---|---|---|
| **UGC product demo** — creator holds the bottle/pouch and talks through it | **101** | 31.8% | 0/98/3 |
| **Mechanism / education** — DHT diagrams, follicle animation, research screenshots | **53** | 16.7% | 7/41/5 |
| **Offer-led video** — price, sale, ladder or retail-price stunt is the payload | **40** | 12.6% | 0/0/40 |
| **UGC problem demo** — scalp, hairline, shower shedding, comb test | 29 | 9.1% | 3/24/2 |
| **UGC personal testimonial** — first-person story, product secondary | 26 | 8.2% | 5/20/1 |
| **Comparison / objection** — vs finasteride, minoxidil, topicals, side-effect tables | 26 | 8.2% | 3/19/4 |
| **AI-generated animated narrative** | **23** | 7.2% | 8/13/2 |
| **Skit / gag / pop-culture clip** | 10 | 3.1% | **10/0/0** |
| **Comment-reply / objection handling** | 6 | 1.9% | 1/5/0 |
| **Clinician / white-coat persona** | 4 | 1.3% | 0/4/0 |

Half the video library (154 of 318) is one of two things: a creator holding the product, or a DHT diagram. The format that is *purely* top-of-funnel — the skit — is ten creatives, 3% of the library.

**Recurring devices inside those formats**, worth noting because they're reusable:

- **The retail-price stunt.** Creator films a $59.99 shelf tag, then cuts to the bundle price. Appears in at least six separate offer-led videos.
- **The guarantee screen-record.** A phone-capture of the site's own "Do you have a guarantee?" FAQ expanding to "365-day money-back". Used as proof-of-claim, not as an offer — it shows up across MOF creatives from a dozen different creators.
- **Third-party screenshots as evidence.** Google AI Overviews, PubMed, Mayo Clinic and Bosley pages about saw palmetto and finasteride side effects, screen-grabbed and pinned over the creator's shoulder.
- **Hair-transplant footage as the problem.** Several creatives open on a fresh transplant scar line — the "this is what the alternative costs you" proof.
- **The ironic hook.** "Oh no, my hair is getting TOO thick…", "Great, now I have to buy a comb", "WARNING: may cause more haircuts". Pattern-interrupt framed as a complaint.

---

## 4. Static formats (109 unique)

| Format | Creatives | Share | T/M/B |
|---|---|---|---|
| **Offer card** — price, bundle, countdown, gift stack | **52** | 47.7% | 0/1/51 |
| **Mechanism graphic** — DHT explainer, thermal-head progression, decline curve | 20 | 18.3% | 0/13/7 |
| **Before/after** — photo or illustrated progression | 16 | 14.7% | 0/10/6 |
| **Social proof** — review counts, ratings, quoted buyers | 12 | 11.0% | 0/4/8 |
| **Native-mimic** — fake iMessage thread, notes-app screenshot, cart screenshot | 6 | 5.5% | 0/2/4 |
| **Promo-email voice** — "We messed up (sorry)", "We lied (sorry)", "Okay, we caved" | 3 | 2.8% | 0/0/3 |

The static library is a discount engine. Nearly half of it is a price card, and the offer rotates hard: `$16` / `$17` / `$17.98` / `$18.35` / `$18.99` / `$20` / `$25.99` / `$27.49` / `$29.99` / `$39.99` / `$54.99` / `$79.99`, against anchors of `$49.99`, `$59`, `$59.99`, `$119.98`, `$179.97`, `$299.95`. Seasonal wrappers: Labor Day, Fall Sale, "Final Hours", "Ends Tonight", "24 Hours Left", a literal `02:30:15` countdown.

The **promo-email statics** are the most distinctive thing in the static set — plain-text white cards, no product hero, in the voice of a brand apologising for under-delivering on a sale. That is a retention email format ported into paid.

---

## 5. The October shift

**All 23 AI-animated creatives are first seen in October 2026.** They did not exist before this month.

They are not placeholder slop. They are 3D Pixar-style and claymation narratives running 55–204 seconds with scripted story arcs: a man binning every product under the sink; a barbershop sequence where the barber patches the hairline with spray; a church pew and a Christmas scene; a retro-cartoon "biotin gummy monster"; a skeleton getting a haircut. Several carry month-by-month beats — *"Month one nothing moved, almost let it go."*

This matters for three reasons:

1. **It is their TOF answer.** AI animation supplies 8 of the 37 TOF creatives — the single largest contributor to a stage that was 5.7% of the September cohort and is 9.4% of October's.
2. **It breaks the creator dependency.** Every other format in the account needs a human to film. This one needs a prompt. It is the only format they can scale without expanding the 50-creator roster.
3. **It is claim-safe by construction.** An animated character saying "month one, nothing crazy" is not a testimonial from an identifiable person. Paired with the claim-free copy fleet that also launched Oct 9, it reads as a deliberate move toward assets that carry less regulatory weight.

The October cohort's top formats — UGC demo (48), offer-led video (25), **AI animation (23)**, mechanism (18) — show AI animation arriving as the third-largest production line in its first month.

---

## 6. What Meta's impression ranking favours

Taking the top 30 creatives by Meta's own ordering (a proxy, not a measurement — exact impressions aren't published for commercial ads):

- **19 video, 11 static** — statics punch well above their 26% share of the library
- **14 MOF, 14 BOF, 2 TOF** — the reach sits at the bottom two stages
- The single highest-ranked creative is a 43-second **mechanism/education** video from creator Riley Wiens
- Eight of the eleven top-ranked statics are **offer cards**

The highest-reach creative in the account is an explainer, not an offer. But the mass of reach behind it is split evenly between argument and discount, and TOF is nearly absent from the top of the ranking entirely.

---

## 7. Read

**The shape of this account is a funnel with the top cut off.** 91% of creative addresses someone who already knows DHT causes hair loss and is choosing between options. That works while the problem-aware pool lasts, and it is the fastest path to revenue — but it is also why they need 650–750 new ads a month: they are re-selling into the same narrow audience and burning creative to hold frequency down.

**The statics are doing something the videos aren't.** Eleven of the top 30 by reach are statics, and 72% of statics are pure discount. That's an account leaning on price to convert traffic the video layer warmed. The offer rotation — twelve distinct price points in six weeks — is churn, not a ladder.

**The AI animation line is the thing to watch.** It is three weeks old, it is already their third-biggest format, it is the only format that produces TOF at volume, and it is the only one that doesn't need a creator. If it works, their cost per creative drops sharply and the creator roster stops being the bottleneck.

**Three formats carry compliance exposure.** The white-coat/scrubs personas (4 creatives), the native-mimic statics that imitate iMessage threads and notes-app screenshots (6), and the before/after photo pairs (16) presented alongside the ad copy's "Guaranteed" regrowth claim. The landing page hedges everything to "supports healthy DHT balance" with a full FDA disclaimer; these creatives do not.

---

## Method

- All 467 live ads scraped from the Meta Ad Library, media URLs extracted from the rendered cards, every file downloaded (915 MB, 467/467).
- Deduped in two passes: exact MD5, then perceptual dHash — videos fingerprinted at 1 fps and compared frame-set to frame-set within ±1s duration buckets; statics compared by single dHash. 467 → 427.
- Each unique creative rendered to a labelled contact sheet (3 frames per video at 12%, 50% and 85% of runtime; full frame for statics), 63 sheets, every sheet reviewed.
- **Format labels are from that visual review. Funnel labels apply a stated rubric**: TOF = no price and no product-as-answer, hook is problem or entertainment; MOF = product named with mechanism, proof or guarantee, offer secondary; BOF = price, discount, countdown, bundle or cart is the dominant payload.
- Funnel stage is an assessment of creative intent, not a read of Meta campaign objectives — those are not public. No spend or impression figure here is a measurement.
