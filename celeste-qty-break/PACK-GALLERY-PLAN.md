# Pack page galleries: how True Classic does it, and the plan for Celeste

Built 2026-10-06 from three audits:
- every True Classic Classic Crew pack (19 curated packs, 3 Custom Packs, Singles, plus the Length and Hem swaps);
- every one of Celeste's 235 photos on the pack page;
- the theme's gallery code.

The raw data is in `audit/data/gallery/` and the contact sheets are in `audit/gallery/` (start with
`tc__overview_by_tier.png`).

Pack page: https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs. It is the only page with the
True Classic pack widget; every other page keeps its original version.

> **Status, 2026-10-06 (latest), all approved by you ("okay on everything", "use 159.95"):**
> - **Live:**
>   - The gallery follows the pack, with Black's original studio front and side.
>   - Dawn Brown's front, full body and side are in.
>   - Each pack has a DETAILS callout (third photo) and a fabric card (last photo).
>   - The 3- and 6-legging Custom Pack bags are live.
>   - True Classic's **Compare** link and picture next to Length are live.
>   - The **Size Guide** is rebuilt for leggings from your size chart.
>   - The fit tip is corrected to "size down for more compression".
>   - The 6-Pack is **$159.95** (with FALLSALE, $127.96). All 16 real-cart checks pass.
> - **Also live:** the pack page opens on the 6-Pack (as True Classic's pack pages do), the price under the title follows
>   the selected pack, and True Classic's gallery look. That's a thumbnail rail, one big photo, arrows and hover zoom on
>   desktop, and paired first photos with a progress bar on the phone.
> - **Waiting on your ChatGPT run** (`celeste-pack-hero-kit-phase5.zip`): the Carbon + Black 7/8 vs Full picture, and
>   the 6-Pack Earth photo with Woodsmoke. Woodsmoke replaces Buckskin, which only comes in 7/8.

---

## 1. How True Classic ties images to bundles

**Every pack is its own product, and it has its own gallery.** The tile image *is* that gallery's first photo, so tapping
a tile swaps the whole gallery to that pack.

### The slot template: 6 to 9 images, in this order

| slot | what | how often |
|---|---|---|
| 0 | fabric video: a hand on the fabric, autoplay, muted (optional) | 3 of 19 packs. It is not product media; it comes from a video setting |
| 1 | **pack photo**: every shirt in the pack, fanned out, no model, light grey. The same image as the tile | always |
| 2 | **first colour, model front**, head to mid-thigh | always |
| 3 | **DETAILS callout**: an on-model crop with leader-line labels ("No-Itch Label / Hugs Arms & Shoulders / Ultra Soft / Roomy In The Torso") | 13 of 19 (not on Seasonal or Flash Deal packs) |
| 4…N-1 | **the remaining colours**: one model front per colour (multi-colour packs), 2-3 shots per colour (2-3 colour packs), or that colour's pose set (single-colour packs: back, side profile, close crop, full body) | always |
| last | **fabric card**: fabric texture in the pack's colour, plus 3 feature icons and the fabric composition | 14 of 19 |

There are four variants of the template:
- **one front per colour** (4+ colours): Staple 6 and 10, The Classic 3;
- **two or three shots per colour** (2-3 colours): Top Seller 3, Black & White;
- **single colour:** All Black, All White;
- **new colours:** Seasonal and Flash Deal, which have no DETAILS and no fabric card.

**Never in a pack gallery:** lifestyle shots, size charts, length or fit comparisons, or plain product shots with no model.
Those live behind the "Compare Lengths" and "Compare Hems" links instead.

**Images are reused heavily.** Of 153 pack images, only 31 are unique to one pack, and 19 of those 31 are the pack photos.
For example, the Black model front appears in 9 packs and the DETAILS file in 8. **So you don't need a photo shoot per pack:
you need one pack photo per pack, plus a shared library.**

### What the gallery does in each case

| when the shopper… | True Classic shows |
|---|---|
| opens a pack page | mobile: the first two images *side by side* in one slide, then full-size slides. Desktop: a vertical thumbnail rail plus the main image, opening on the pack photo (or on the video, if the pack has one) |
| taps another tile | that pack's gallery, from slide 0 |
| switches tier (3/6/10) | the new tier's default pack, from slide 0 |
| taps Customize / Custom Pack | **one model front per colour in the bundle, in slot order**. One colour: that colour's full gallery. Empty bundle: the bag image |
| edits a slot | the gallery rebuilds from the new colours |
| changes Length or Hem | a different product's gallery (they're separate products on True Classic) |
| picks a size | **nothing changes** in the gallery |
| goes back to Singles | that colour's own gallery |

**Controls:**
- **Mobile:** a 4px progress bar; no arrows or thumbnails; a tap does nothing.
- **Desktop:** a 69×87 thumbnail rail, 20×60 arrows, and 3x hover zoom.
- **Everywhere:** 4:5 images on #DBDBDB, with a shimmer while loading.

**The cart line image is the pack photo.** For a Custom Pack it is the bag image.

---

## 2. Celeste: every bundle, slot by slot

Celeste uses True Classic's template exactly, picking the layout by how many colours the pack holds. This is what
the dev build shows today:

- **pack photo** first, then the **first colour's model front**;
- *DETAILS* goes third and the *fabric card* last, once the phase-3 images exist (in italics below);
- 1 colour: back, side, pocket close-up, full body;
- 2 colours: the first colour's full body and back, then the second colour's front, full body and close-up;
- 3 colours: the first colour's full body, the second colour's front and full body, the third colour's front and close-up;
- 4 or more colours: one front per colour.

Desktop is a two-column grid, so an odd count borrows one more photo of the first colour; the phone strip shows the
list as is. The "front" photos are the straight front shots that every colour except Black and Dawn Brown has.

Key: ⬆️ Black's straight front exists offline and needs uploading (decision 1); the ¾ hand-in-pocket front stands in
until then. 🟡 Dawn Brown's straight front is a phase-3 image; its ¾ front stands in.

### 3-Pack

| pack | colours | phone, in order | desktop adds |
|---|---|---|---|
| Top Seller 🔥 | Black, Mood Indigo, Hot Fudge | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black full body · Mood Indigo front · Mood Indigo full body · Hot Fudge front · Hot Fudge pocket close-up · *fabric card* | Black back |
| All Black | Black | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black back · Black pocket close-up · Black full body · *fabric card* | – |
| Core | Black, Volcanic Ash, Almond Milk | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black full body · Volcanic Ash front · Volcanic Ash full body · Almond Milk front · Almond Milk pocket close-up · *fabric card* | Black back |
| Stealth | Black, Carbon, Deep Woodland Green | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black full body · Carbon front · Carbon full body · Deep Woodland Green front · Deep Woodland Green pocket close-up · *fabric card* | Black back |
| Classic | Black, Carbon, Almond Milk | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black full body · Carbon front · Carbon full body · Almond Milk front · Almond Milk pocket close-up · *fabric card* | Black back |
| Earth | Hot Fudge, Dawn Brown, Almond Milk | pack photo · Hot Fudge front · *DETAILS* · Hot Fudge full body · Dawn Brown front ¾ 🟡 · Dawn Brown back · Almond Milk front · Almond Milk pocket close-up · *fabric card* | Hot Fudge back |

### 6-Pack

| pack | colours | phone, in order | desktop adds |
|---|---|---|---|
| Staple 🔥 | Black, Carbon, Mood Indigo, Hot Fudge, Volcanic Ash, Almond Milk | pack photo · Black front ¾ ⬆️ · *DETAILS* · Carbon front · Mood Indigo front · Hot Fudge front · Volcanic Ash front · Almond Milk front · *fabric card* | Black full body |
| Black + Almond | 3x Black, 3x Almond Milk | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black full body · Black back · Almond Milk front · Almond Milk full body · Almond Milk pocket close-up · *fabric card* | Black pocket close-up |
| All Black | Black | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black back · Black pocket close-up · Black full body · *fabric card* | – |
| Classic | 2x Black, 2x Carbon, 2x Almond Milk | pack photo · Black front ¾ ⬆️ · *DETAILS* · Black full body · Carbon front · Carbon full body · Almond Milk front · Almond Milk pocket close-up · *fabric card* | Black back |
| Earth | Chocolate Torte, Hot Fudge, Thick Earthy Brown, Dawn Brown, Buckskin, Almond Milk | pack photo · Chocolate Torte front · *DETAILS* · Hot Fudge front · Thick Earthy Brown front · Dawn Brown front ¾ 🟡 · Buckskin front · Almond Milk front · *fabric card* | Chocolate Torte full body |

**Custom Pack:** empty, the bag photo; one colour, that colour's own photos; two or more, one front per colour, in
slot order. Today's bag photo shows 4 leggings (the phase-3 kit makes the 3- and 6-legging versions).

**What's missing overall:**
- 8 new images: all in the phase-3 zip you have.
- 1 upload: Black's original front, `Desktop/celeste-black-recreate/current-black/02_Black.png`. Black's current photos 2-5 are callouts.
- Labels added afterwards on the DETAILS and fabric-card images, using only true product claims.
- The 7/8 vs Full image from the kit goes in a **Compare Lengths** modal, not the gallery, as on True Classic.

---

## 3. Image game plan (ChatGPT + Claude in Chrome)

| phase | what | status |
|---|---|---|
| 1 | 22 pack photos + 2 Custom Pack bags | ✅ done, QC'd, live on the pack page tiles |
| retry | 5 colour-drift redos | ✅ done, passed QC |
| **3** | **8 core images:** fabric ×2, DETAILS front/back bases, 7/8 vs Full, Dawn Brown front, Custom bags ×6 and ×3 | 🟡 `celeste-pack-hero-kit-phase3.zip`, 1 day (6 of ~18 attachment messages) |
| 3 (optional) | 10-Pack: 5 pack photos + a 10-legging bag | only if you add a 10-Pack tier |
| later (optional) | fabric hand video (True Classic has it on 3 of 19 packs) | needs a paid image-to-video tool, not ChatGPT |

**Rules the kit enforces:**
- one fresh chat per group;
- one image per message;
- colour codes taken from your product photos (the corrected values are in `phase3_jobs.json`);
- no text, logos, reviews or numbers in any image;
- never upscaled;
- checked with the same colour test as the pack photos before anything goes live.

---

## 4. Integration plan: linking it all like True Classic

**The approach:** the theme already loads all 235 photos and only shows or hides them by colour. A pack gallery is
therefore just a different selection and order of photos that are already on the page, so nothing has to be rebuilt. The
pack photos get uploaded to the pack product as media with colour-free alt tags such as `[pack:6:staple]`.

> **Watch out:** the theme matches colour words inside alt text. An alt like "All Black" would leak into Black's own
> gallery.

### Build phases (dev theme first; every live step waits for your OK)

| # | phase | what | done when |
|---|---|---|---|
| 0 | prep ✅ dev | price checks re-pointed at the pack page; baselines of all 29 colour galleries; dev's original product page synced back to live's | price guard 16/16; baselines saved |
| 1 | images in | **changed:** the pack photos are theme files (`assets/clx-pack-us-hero-*.jpg`, 1024 px), not product media, so the product's photos, the 250-media cap and the colour-alt risk are untouched. Still to add: phase-3 images and Black's front (decision 1) | ✅ 12 pack photos on dev |
| 2 | **gallery switching** ✅ dev | the widget announces every change (tier, pack, customize, slots). The gallery shows the pack's list in True Classic's order, and Singles get their own gallery back. Custom Pack gets per-colour fronts or the bag image. A watcher re-applies the pack gallery whenever the theme re-filters it, so it never flickers. `?pack=` links paint the pack before the page finishes loading | ✅ 54/54: every pack exact, tiers 1→3→6→3→1 restore the original, 0 bad frames over 40 random clicks, deep links never show single-colour photos |
| 3 | True Classic gallery feel | mobile: the first two images side by side, plus the progress bar. Desktop (pack page only): a thumbnail rail with arrows and 3x hover zoom, instead of today's 2-column grid | measured against True Classic at 390 and 1440 |
| 4 | top of page follows the tier | title suffix ("– 6-Pack"), the top price and the pay-in-4 match the buy box and the real cart | top price = buy box = cart, for every tier and pack |
| 5 | **cart linking** | each pack's lines carry `Bundle: 6-Pack · The Staple` and a hidden pack id. The bag groups them as one pack card with the pack photo; checkout shows "Bundle:" under each line | prices unchanged (price guard); bags without packs unchanged |
| 6 | deep links + tracking | `?pack=6&preset=staple` opens that pack; view, select, customize and add events per pack, for ads and Klaviyo | links open the right pack; events fire |
| 7 | extras (ranked below) | | |

### Already wrong on the pack page (quick fixes, pack page only)

- **Correction:** the "$9.99" text is a theme setting that never shows. What shows is Shop Pay's own line, "Pay in 2
  interest-free installments of $24.98", which is right for one legging and stays at $24.98 when a 3- or 6-Pack is
  selected. It should follow the pack total or hide in pack mode (phase 4).
- ✅ dev: in the Customize popup, the last photo for 24 colours was a blown-up 80×80 colour chip. Chips are now skipped.
- ✅ dev: "Capri ›" in the Length row sent shoppers off the pack page. Hidden on the pack page only (True Classic's
  pack pages never link to a single).
- ✅ dev: the "Model is 5'9" wearing size S" pill is not on pack photos, nor in their zoom.
- Product copy to review:
  - "1.5x Stretchier", "over 50 tests" and specific customer counts have nothing behind them;
  - the description promises petite, long and tall sizes that don't exist;
  - the highlight cards load images from Halara's CDN (`mpir.halaracdn.com`).

---

## 5. What else you might be missing (ranked)

| # | item | impact | effort | note |
|---|---|---|---|---|
| 1 | Pack gallery switching (section 4, phase 2) | high | M | ✅ built and verified on dev; live on your OK |
| 2 | Top title, price and pay-in-4 follow the tier | high | S | True Classic's whole page changes per pack |
| 3 | Truthful-copy fixes (above) | high | XS | |
| 4 | Pack deep links + per-pack analytics | high | S | lets ads point at one pack |
| 5 | Cart pack card with the pack photo | high | S-M | True Classic's cart shows one pack line with the pack photo |
| 6 | Compare Lengths modal (7/8 vs Full) | med | M | uses the phase-3 length image |
| 7 | Badges: Top Seller, Seasonal (Earth fits) | med | XS | "Flash Deal" only with a real end date. True Classic's Flash Deal tiles have no Customize |
| 8 | Default tier on the pack page | med | XS | True Classic's pack URLs open on the pack tier. Should the pack page open on 6-Pack? |
| 9 | Family row above the gallery (True Classic's "+ Curved Hem" cards: other styles with #1/#2/#3 pills) | med | M | the ranks must come from real sales |
| 10 | Meta catalog pack items + ad deep links | med | M | a supplemental feed |
| 11 | Klaviyo pack fields (abandoned-cart images per pack) | med | M | |
| 12 | Share preview image = Top Seller pack photo | low-med | S | |
| 13 | 10-Pack tier | high, risky | – | 10 leggings would cost **more per legging than the 6-Pack** under today's discounts ($30.98 vs $26.67 at $49.95). Needs pricing first |
| 14 | Six-Pack price for every 6 in a cart (two 6-Packs = $319.98) | med | needs the Buy 2 Get 1 function changed + redeployed (your Shopify login) | two 6-Packs in one cart = $359.79 at $49.95 (once the bundle is resized) |
| 15 | Fabric video | low-med | paid tool | 3 of 19 True Classic packs have one |

---

## 6. Your decisions (with my recommendation)

0. ~~Push the pack gallery to the live pack page.~~ **Done** (you approved; live and checked).
1. ~~Add Black's original front.~~ **Done** (you approved; live).
2. ~~Remove the 24 tiny colour chips from the pack product.~~ **No longer needed:** the pack photos are theme files (no
   media cap), and the popup now skips the chips.
3. **DETAILS and fabric-card label lines:** I'll draft them only from claims on your product page. True Classic-style
   claims like "tummy control" or "slimming" go in only if you want them. Drop "1.5x Stretchier"? **Yes.**
4. **10-Pack tier?** Not until the pricing works (see 13 above).
5. **Default tier for the pack page:** Singles (today) or 6-Pack (True Classic's pack URLs open on the pack)?
6. **Desktop gallery:** switch the pack page to True Classic's thumbnail rail + main image? **Yes**, for a true mirror;
   it only affects the pack page.
7. **6-Pack Earth includes Buckskin, which only comes in 7/8.** A Full Length Earth pack can't ship as pictured. Swap
   Buckskin for another brown? **Yes.**
8. **6-Pack price:** resize the 6-Pack Bundle to -$39.81 so the cart charges the $159.99 the page shows? **Yes**
   (or say if the new .95 rule should make it $159.95 instead).
9. **Push the v6 photos to live** (Dawn Brown x3, Black side, fabric, the 3- and 6-legging bags) after you've seen the
   dev preview? **Yes.**
