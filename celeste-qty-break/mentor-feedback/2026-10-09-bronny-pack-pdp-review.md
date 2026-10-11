# Bronny's review of the UltraSculpt Pack PDP — full map

**Call:** Friday 2026-10-09 (group coaching, ~25 min). Audio: `Hone Ave 34.m4a`.
**Landing-page segment:** `16:30 – 25:11`. Full transcript: `2026-10-09-call-transcript.txt`.
**Page reviewed:** <https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs> — **on mobile**, at Mory's request.
**Page state when mapped (2026-10-11):** live theme `146022301747`, template `tc-pack`, widget `clx-pk`.

> Everything quoted below is Bronny's, verbatim from the transcript, except lines marked **[Mory]**.
> Timestamps are into the recording.

---

## 0. How the segment opens

Mory had already asked the broader question at `13:48` — *"when you were trying to find your winning landing page, how long did it take you…"* — and Bronny's answer frames everything that follows:

> `[14:07]` "my first website was terrible… and I still scaled that website to over 100k a month, **so the offer was fine**"
> `[14:21]` "if I would have known what I know now — it's just a copy of someone else's website that's already good… **someone else is doing five million dollars a month, obviously they've already tested every physical change**, so I would kind of remove that as a main factor"
> `[14:43]` "**just replicate what's working for a very similar brand and then try and make it slightly better with your offer**"
> `[15:01]` "once you get substantial scale, a couple million dollars a month — okay, yeah, you're gonna split test little changes… but at low scale, **copy what's working, try to make your offer better, and just let it rip**"

Then at `15:55` Mory asks to send two landing pages, "one is copying True Classic," and at `16:30`:

> **[Mory]** `[16:30]` "Hey, Bronny, quick question. Can you take a look at this landing page on mobile? Just let me know what you think."
> `[16:35]` "Uh, yeah sure." — *(~30 seconds of silence while he looks)*

**Why this matters:** his landing-page philosophy is *don't redesign, re-offer*. The whole review that follows is consistent with it, and it directly supports keeping the True Classic framework.

---

## 1. The verdict: the page is fine, the offer is wrong

> `[17:05]` "**I think this is really good** but you gotta change — this is yours right now? … yeah, it's good but **you gotta change your offer**"
> `[24:26]` "I think those changes alone will — **the page itself is fine, it's just about purchase options**, making it seamless, making it actually make sense"

No layout, copy, imagery, speed, review-block or trust-badge note anywhere in the 9 minutes. Every single instruction is about **what the three buttons sell**.

---

## 2. What he explicitly liked — the keep list

| `ts` | Quote | On the page today |
|---|---|---|
| `17:19` | "the **length** is good" | `Length: 7/8 Length / Full Length` toggle above size |
| `17:22` | "**size picking super easy**" | XS–XL + 1X–4X grid, "Fits true to size — size down for more compression" |
| `17:24` | "I like how it says like **per legging** — that's that's good" | `$26.65/legging` in green, left of the price block |
| `17:30` | "**the sale** everything looks fine" | `$299.70` struck → `$159.95`; `$127.96 20% OFF with FALLSALE` + Apply Code |
| `24:13` | "I'm scrolling down, I see the previews for other clothes, it says Buy 2 Get 1 Free. **I like that**" | *More To Love* cross-sell rail |

**Do not touch these in the rebuild.** The per-unit price line and the size/length pickers are the parts he singled out as already working.

---

## 3. The diagnosis: a 6-pack is a menswear offer

> `[17:32]` "you should **change your options**, right? You have a six pack — **who's gonna buy six?**"
> `[18:03]` "**six pack is a lot**" … "it's like **if I was better known**"
> `[20:16]` "let's just be real — how many… maybe some girls want six leggings that are exactly the same and all the colors, fine, but…"

Mory names the root cause himself and Bronny confirms it:

> **[Mory]** `[24:38]` "the six pack — I got it from True Classic, which is a t-shirt brand, so you're gonna most likely buy a six pack, versus leggings you're not buying the six pack"
> `[24:46]` "yeah, and **guys are much more of 'oh I like a t-shirt, boom let me get six, I'm done, I'm gonna wear the same shit.' Girls are more like 'oh I want red leggings and I want a gray top and I want this underwear'**"

**The structural insight:** True Classic's ladder works because men *replenish one SKU*. Women *build an outfit*. Porting the ladder shape was right; porting the ladder's **contents** (6× the same garment) was not. Two separate problems come out of this — the 6-pack also asks for brand trust Celeste hasn't earned yet (`18:03`).

---

## 4. Rename the tiers: quantity language → offer language

> `[17:51]` "**the three pack needs to be rephrased as buy two get one free, for sure**"
> `[19:00]` "just like how you're phrasing it — so three pack goes to **buy two get one free. Free offer, people like it**"
> `[23:33]` "you're just gonna **rename these** from like three pack to buy two items get one free, buy three items get two free"

**Verified on the live page — this rename costs nothing:**

| Tier | Compare-at | Price now | Per legging | Is it already B2G1F? |
|---|---|---|---|---|
| Singles | — | **$49.95** | $49.95 | baseline |
| 3-Pack | $149.85 | **$99.90** | $33.30 | **yes — $99.90 is exactly 2 × $49.95** |
| 6-Pack | $299.70 | **$159.95** | $26.65 | 3.2 × single |

The 3-pack is *already* buy-2-get-1-free to the cent. It is simply labelled with the wrong noun. This is the cheapest change on the list.

> ⚠️ **Defect found while verifying:** the tier chips show **"3-Pack · Save $69"** and **"6-Pack · Save $171"**, but the price block computes $149.85 → $99.90 (**save $49.95**) and $299.70 → $159.95 (**save $139.75**). The chip figures match neither baseline and don't agree with each other. Two numbers for the same saving sit ~200px apart on mobile. Resolve before any rename ships.

---

## 5. Reshape the top tier — still three tiers, different top

> `[18:09]` "even the six pack, you could **shrink that down to a buy three get two free for a five pack**"
> `[18:19]` "what I would actually do: probably **have a single, have a buy two get one free, and then have your six pack or whatever**"
> `[18:41]` "then you can have your bundle — like **your big offer of what's a six pack right now, be like buy three get two items free**"

He keeps the three-rung ladder. Bottom stays Single. Middle becomes B2G1F (3 items). Top drops from 6 → **5 items (pay 3, get 2)** *and* changes what can fill the slots — which is §6.

---

## 6. The big idea: make the top tier mix-and-match across the catalog

> `[18:30]` "maybe — **if you could figure out how to incorporate different items**, so like an item that goes really well would maybe be like **the matching top** or whatever, right?"
> `[18:49]` "get two items free — 'oh I want two sweatshirts to match it' or something like that. **That's probably what I would do**"
> `[19:19]` "you could do singles, and then you could do buy two get one free, and then **you could also do like a mix and match**"
> `[19:35]` "maybe they don't want five items… so instead of a buy two get one free, it's a **buy two *items* get one free**, or **buy three *items* get two *items* free**"
> `[19:50]` "that's a lot more practical for a girl, to like — '**oh shit, if I just buy three items, they don't all have to be leggings** — I just buy three, then I get two free'"
> `[20:21]` "pushing an offer on social media — buy two items get one free, buy three items get two free — **they get a hold of your whole wardrobe**"
> `[20:27]` "**and it's free, too** — like technically it's free, they get two free tops"

**The single word that changes everything: "items", not "leggings".** Same ladder, same discount shape, but the slots become catalog-wide. This is the "slightly evolved" move — it keeps True Classic's mechanic and swaps the contents for something a womenswear shopper actually wants.

---

## 7. Protect the margin: free items = cheapest in cart

> `[20:44]` "and maybe you **cap it** with like, okay, **they only get the two cheapest products in their cart for free**"
> `[20:51]` "so if they did 'I'm gonna buy three leggings and I want two free sweatshirts that are 100 bucks each' — **it wouldn't work like that**"
> `[21:02]` "**most brands give the free items as the cheapest items in the cart**"
> `[21:08]` "**it's still an AOV play and it still works out** — they're buying more, and they're still paying for the most expensive items, giving them the free ones for the cheaper ones they put in there"

This is the guardrail that makes §6 safe. Without it, a mix-and-match "get 2 free" is an open invitation to take the two most expensive SKUs.

---

## 8. Cart-side reinforcement

> `[20:01]` "and then like **in your cart, once they add three, you can have a pop-up that says 'oh, you unlocked two free items'**, and then they could easily just select the two items they want"

The offer shouldn't live only on the PDP — the cart should announce the unlock and let them claim it.

---

## 9. Fix the Customize flow: mini catalog FIRST, size/colour SECOND

Mory asks the design question directly:

> **[Mory]** `[21:19]` "for the mix and match, do you think it makes sense to — you see how if you click on Customize it already has it pre-selected for you? Like maybe matching the top and the thing, or just having them select themselves, because they probably would know better, right?"

> `[21:40]` "so if your three pack goes to buy two items get one item free, you'd have… basically **it's a leggings page, so you have leggings pre-selected for probably all three**"
> `[21:59]` "**but then when they click edit, it goes to like a mini pop-up of — not like their size and stuff first — but of like a mini product catalog of what their options are**"
> `[22:09]` "and then they can select it, **then** it takes them to this pop-up where they customize it, and they add it, go to the next one, select item, customize it"
> `[22:26]` "so they already know what the options are that they're being given, and it's **giving them more control over the selecting process, but also guiding them along the journey**"
> `[22:42]` "your singles — obviously they're on a leggings page, they're gonna select leggings. But for your buy-two-items-get-one-free, buy-three-items-get-two-free, **it's not necessarily just leggings**… they can quickly get a sneak peek of maybe tops, bottoms, leggings, shorts"
> `[23:01]` "get their item, customize it, add it, and then do that three times, and it's a really snap-easy way to be like '**okay, now I got the buy three get two free — I've got two shorts, two leggings and a sweatshirt**', add to cart, have the discounts apply"

**The required sequence, per slot:**

```
pick tier  →  slot N  →  mini product catalog (what can fill this slot)
                           →  size + colour sheet  →  add  →  slot N+1  →  …  →  ATC, discount applies
```

Today's flow inverts this: `Customize` opens straight into size/colour for a legging, because a legging is the only thing a slot can hold. His point is that the catalog step is what *creates* the optionality — and that leggings stay pre-selected, so the default path is unchanged for someone who just wants leggings.

---

## 10. One URL — don't scatter them

> **[Mory]** `[23:20]` "that's really smart, because now I don't have to take them to different landing pages — everything can be done from this one singular place, and it gives me more range to actually acquire a customer"
> `[23:28]` "yeah, **you don't want them jumping around and going to different URLs**. You want them — yes, this is a leggings page, yes, leggings will be auto-selected for like singles, but then yeah…"

The mini catalog must render **inside** the pack sheet. No navigation away from this PDP.

---

## 11. Push the new offer language everywhere

> `[23:45]` "and then you can change like your **store branding** — where it says maybe your offer now is buy three leggings get three free, just be like **main banner**: buy three items get two items free"
> `[23:56]` "and then you can put that as like your — **for example where it says 'Bundle & Save'. That's what I have my own offer thing** — when you go all the way up to the top it says Bundle & Save… **yeah, you can put it there**"
> `[24:13]` "and like, I'm scrolling down, I see the previews for other clothes, it says Buy 2 Get 1 Free — I like that. **You can even test making that say buy three get two free, because technically that's a better offer**"
> `[20:38]` "or it could be, you know, **just in general store-wide**: buy two items get one item free, buy three items get two items free"

Four surfaces named: **announcement/main banner**, the **`Bundle & Save` pill** next to the price, the **cross-sell card labels**, and **store-wide / social**.

---

## Target architecture, consolidated

| | Today | Bronny's target |
|---|---|---|
| **Tier 1** | `Singles — 29 colors`, $49.95, qty stepper 1–15 | unchanged — leggings auto-selected |
| **Tier 2** | `3-Pack — Save $69`, $99.90 ( = 2 × single) | **`Buy 2 Items, Get 1 Free`** — same price, catalog-wide slots |
| **Tier 3** | `6-Pack — BEST DEAL — Save $171`, $159.95, 6 identical-category leggings | **`Buy 3 Items, Get 2 Free`** — 5 slots, catalog-wide |
| **Slot contents** | legging only | any item; **leggings pre-selected** |
| **Customize opens** | size + colour sheet | **mini product catalog → then** size + colour |
| **Free-item rule** | n/a (fixed pack price) | **two cheapest items in cart are the free ones** |
| **Cart** | no unlock messaging | pop-up: "you unlocked 2 free items" + picker |
| **Offer copy** | `Bundle & Save` pill, `Buy 2, Get 1 Free` on cross-sell cards | offer string in banner + pill + cards + social, consistent |
| **URLs** | one PDP | stays one PDP — no jumping |

---

## Open questions to resolve in the planning step

These are gaps in his advice, not disagreements with it — flagged so the next step doesn't trip over them.

1. **The "Save $69 / Save $171" chips don't match the price block.** Fix or remove before relabelling (§4).
2. **Discount collision.** A per-product Buy-2-Get-1-Free Function is already live, and Celeste's automatics are PRODUCT-scope while codes are ORDER-scope — they can't coexist, so `FALLSALE` already reads $0 on multi-buy carts. A catalog-wide "buy 3 items get 2 free" has to be rebuilt as one combining Function, not stacked on the existing one.
3. **"Cheapest two in cart" is a discount-function behaviour**, not a PDP behaviour. The PDP preview price and the Function's real arithmetic must be computed from the same rule or the price block will lie at checkout.
4. **Top tier maths.** `Buy 3 Get 2 Free` at leggings prices = $149.85 for 5 items vs today's $159.95 for 6. Mixed-category carts move it further. Per-unit economics need a pass against the known $6.99 flat supplier cost before the tier is priced.
5. **He named one top tier two ways** — "buy three get two items free" (`18:44`, 5 items) and, loosely, "your six pack or whatever" (`18:19`). The 5-item version is the one he developed; treat 6 as superseded.
6. **Catalog scope for slots** is undefined — all products, or a curated mix-and-match collection? `22:42` implies "tops, bottoms, leggings, shorts", i.e. curated.
7. **Size/colour per slot across categories** — a top and a legging don't share a size ladder. The per-slot sheet has to switch its option set per product.

---

## Not about the landing page

The first ~16 minutes are a different conversation; nothing in it touches this page. Summarised so it isn't lost:

- `00:00–03:14` **Static vs video top-of-funnel ads.** Supplements/skincare need the pain-point explained, so statics go bullet-point + transformation visual ("day 1 / day 60 / day 90"); the "WARNING" headline format worked well. Video still wins for his brand. Attribution: Meta's 7-day click window; most buyers take a couple of touches, a banger ad converts on first view.
- `03:18–04:32` **Scraping and CPMs.** Bar-for-bar scrapes get punished hardest; the more you splice, cut and add your own product, the more Meta treats it as new creative. Truly original (creator or AI) content gets the lowest CPMs.
- `05:02–13:30` **Bid-cap scaling experiment.** Consolidate winners in a CBO and *inflate* the bid cap to outbid everyone, rather than using it as a breakeven safety net. His live run: $3,000/day budget, bid $75 → spent $60; $80 → $82, 1 sale; $90 → $160, 7 purchases, 4.3 ROAS; $95 → $150 by midday. Goal is ~80% of daily budget spent, then raise the budget. Caveat: "I wouldn't recommend this if you don't have winning ads yet."

---

*Transcribed locally (faster-whisper large-v3). Page facts read from the live storefront on 2026-10-11 with the CelesteQAbot UA via `celeste-qty-break/audit/harness.py` (`pk_live`), so the visit is excluded from Shopify analytics.*
