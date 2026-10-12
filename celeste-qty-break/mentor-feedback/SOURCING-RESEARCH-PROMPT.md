# Sourcing research prompt — 5-item mix-and-match bundle

**Purpose:** find the cheapest landed cost to assemble a 5-piece set, so the retail price of each
category can be set to hold a real margin under a **Buy 3, Get 2 Free** offer.
**Paste everything below the line into Codex / ChatGPT.** It is self-contained.

---

## Two things to know before you run it

**1. Amazon is retail, not supply.** You asked for Amazon. It's in the brief — it's a good read on
what a shopper thinks each piece is worth, and a usable fast-ship fallback. But buying inventory at
Amazon retail would put COGS 3–6× above your real floor. Your actual supply path is **DSers →
AliExpress/Alibaba**, and your known anchor is the **$6.99 flat supplier price** on the UltraSculpt
legging. So the prompt asks for both, kept in separate columns, with Alibaba/AliExpress/1688 as the
cost basis and Amazon as the retail benchmark. If a returned legging cost is wildly off $6.99, the
answer is wrong.

**2. Two of the five categories barely exist in your catalogue.** Read live from the store today:

| Category | Products live | Price (min / median / max) |
|---|---|---|
| Legging | 205 | $24.95 / **$53.99** / $149.95 |
| Short | 33 | $22.95 / **$29.95** / $39.95 |
| Top / Tank | 28 | $19.95 / **$27.95** / $49.95 |
| **Sports Bra** | **1** | $29.95 |
| **Jacket / outerwear** | **0** | — |

So this set can't be assembled from what you sell now. The research is really a **range-extension
brief**: one bra and zero jackets means both are new SKUs, new photography and new size ladders.
Worth knowing before pricing work starts, not after.

---

## THE PROMPT — copy from here

You are a sourcing analyst. Find the **cheapest reliable landed cost** to assemble a five-piece
women's activewear set, then recommend the retail price for each piece.

### The set

One of each: **sports bra · shorts · leggings · top/tank · jacket**. They do **not** need to come
from one supplier — mix suppliers freely. They **do** need to look like they belong to one brand:
compatible fabric weight, finish and a neutral colour family (black, grey, almond/sand, navy).

### The offer this has to survive — read carefully, it drives everything

The store runs **Buy 3, Get 2 Free**. The mechanic is not "pick 5, pay 60%". It is:

> The shopper picks 5 items. The **two lowest-priced** items in the bundle become free. They pay
> the sum of the **three highest-priced** items.

Which means, per bundle sold:

```
revenue = price(1st) + price(2nd) + price(3rd)      # the three dearest
COGS    = landed(all five items)                     # you still buy all five
margin  = revenue − COGS − payment fees − outbound shipping − returns provision
```

**The consequence you must optimise for:** the two *cheapest-priced* categories are given away on
**every single bundle**. Their landed cost is pure giveaway. So the sourcing priority is inverted
from instinct — getting the **cheap items cheap matters more than getting the expensive items
cheap**, because the cheap ones are never paid for.

Treat that as the core constraint. Flag any item whose landed cost is high relative to its likely
retail position, because that item will sit in a free slot and bleed margin.

### What to return

A table, one row per **candidate** (give 3 candidates per category, 15 rows total):

| category | platform | supplier / store name | product URL | MOQ | unit cost | ship/unit to US | **landed cost** | lead time | size range (does it reach 4X?) | colourways | notes on quality signals |

Rules for the data:
- **Cost basis: Alibaba, AliExpress, 1688.** These are the real supply options.
- **Amazon: a separate benchmark column or rows, clearly labelled.** Use it for (a) what comparable
  pieces retail at, and (b) a fast-ship fallback. Never present an Amazon retail price as COGS.
- Landed cost = unit cost + per-unit shipping to the US. State currency and the FX rate used.
- Prefer suppliers with trade assurance / verified status, >95% positive, and reviews mentioning
  real fabric weight. Say when a listing looks like a dropship reseller rather than a factory.
- **Size range matters: this brand sells XS–4X.** A supplier that stops at XL is a partial answer —
  say so rather than omitting it.
- If a category has no good option under a sensible cost, say so plainly. Do not pad the table.

### Then compute, and show your working

1. **Cheapest full-set landed cost** — the sum of the best candidate in each category.
2. A **realistic** set cost too, picking for quality and size range rather than pure price. Explain
   the difference between the two numbers.
3. Using the offer maths above, a **recommended retail price per category** that holds a gross
   margin of **at least 65% on the bundle** (state the margin you achieve). Respect the existing
   price architecture — leggings sit highest, tops/shorts lowest — and the store's price-ending
   convention: **sale prices end .95, non-sale end .99**.
4. The **worst-case bundle**: which five-item combination a shopper could pick that gives the
   thinnest margin, and what that margin is. This is the number that sets the floor.
5. A sanity check against the known anchor: the current legging lands at about **$6.99**. If your
   leggings figure is far from that, explain why before trusting it.

### Costs to include, and where to be honest about uncertainty

- Payment processing — **do not invent a rate.** Leave it as a named input for the merchant to fill
  from their own transaction records, and show the margin as a formula with that input exposed.
- **Outbound shipping is a real cost here**: the store ships free over $75, and every 5-item bundle
  clears $75. So the brand absorbs it on every bundle. Include it as a line.
- Returns: assume a 30-day return window, return-and-rebuy (no free exchanges). State the return
  rate you assumed; don't bury it.
- Duties/tariffs on apparel imports to the US — flag the exposure and that it's an estimate.

### How to present it

Lead with the three numbers that decide this: **cheapest set cost**, **realistic set cost**,
**recommended retail per category with the resulting bundle margin**. Table and workings below.
Mark every figure as *verified from a live listing* or *estimated* — an estimate presented as a
quote is worse than no number. Include the URL for anything you quote.

### END OF PROMPT

---

## What to do with the answer

It feeds exactly two open decisions on the build:

1. **The margin floor** that `tools/bundle_margin.py` will enforce per bundle — item 3 in the
   execution plan's decision list.
2. **The preset line-up** — whether a five-piece outfit bundle is viable at all, or whether the
   presets should stay within the categories that already have depth (leggings, shorts, tops) until
   bras and jackets exist as real SKUs.

Worth saying plainly: the worst-case number from item 4 is the one that matters. A bundle offer is
priced off its weakest combination, not its average — because shoppers find the weakest one.
