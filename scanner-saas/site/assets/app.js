/* ============================================================
   Flipiz — front-end demo engine
   ------------------------------------------------------------
   THIS IS A MOCK. Every number below is generated locally so the
   UI can be designed, demoed and user-tested before the real
   pipeline exists.

   When the real backend lands, replace analyze() with a fetch to
   /api/scan. The RESULT SHAPE is the contract — keep it identical
   and none of the rendering code has to change.

   Real pipeline (see GAME-PLAN.md §2):
     1. vision call  -> identification fields ONLY (forced JSON)
     2. code         -> comps, IQR trim, lot filter, fees, score
     3. text call    -> narrates arithmetic it did not compute
   The model must never produce a price.
   ============================================================ */

const FEES = {
  ebay:     { name: "eBay",     pct: 0.136, flat: 0.40 },
  poshmark: { name: "Poshmark", pct: 0.20,  flat: 0.00 },
  mercari:  { name: "Mercari",  pct: 0.10,  flat: 0.00 },
  depop:    { name: "Depop",    pct: 0.033, flat: 0.45 },
  grailed:  { name: "Grailed",  pct: 0.119, flat: 0.30 }
};

/* ------------------------------------------------------------
   Seeded demo items.
   Price ranges and watch-outs are taken from kb/reference-prices.json
   and kb/KNOWLEDGE-BASE.md (231 researched reference items).
   These are real market ranges, not invented numbers.
   ------------------------------------------------------------ */
const SEEDS = [
  {
    match: /carhartt|detroit|chore/i,
    item: "Carhartt Detroit Jacket — USA-made",
    era: "Pre-1997 (union label + Made in USA)",
    median: 195, p25: 150, p75: 250, n: 63, days: 14, ship: 14,
    platform: "ebay",
    points: [
      "Union label plus a Made in USA tag puts this before the offshore move. USA-made Carhartt outerwear sits in a different price band entirely from the modern equivalent.",
      "Look for the four-digit MM/YY stamp on the vinyl tag — that's an exact build date and it beats every other dating signal on the garment."
    ],
    watch: "Check the inner collar for a replaced liner and the cuffs for fraying. Carhartt is the one vintage category where S/M carries a premium over XL — the big sizes are common.",
    retail: null
  },
  {
    match: /patagonia|synchilla|snap-t|snap t/i,
    item: "Patagonia Synchilla Fleece",
    era: "1990s–2000s",
    median: 62, p25: 40, p75: 90, n: 118, days: 9, ship: 9,
    platform: "ebay",
    points: [
      "Common 1990s–2000s Synchilla is a liquid, well-supplied item — it moves fast but it is not a grail.",
      "The money is in the deca tag. Late-80s/early-90s Retro-X and Glissade deep pile with a deca or pentagonal tag is a completely different item from this one."
    ],
    watch: "Pilling and a stretched collar are what buyers return for. Check the interior style code — that's what separates a $60 fleece from a $400 one.",
    retail: null
  },
  {
    match: /single stitch|vintage tee|band tee|graphic tee|beefy|screen stars/i,
    item: "Single-Stitch Graphic Tee",
    era: "Probably pre-1995 (single stitch)",
    median: 92, p25: 44, p75: 186, n: 21, days: 26, ship: 5,
    platform: "depop",
    points: [
      "Single stitch points to pre-1995, but the cutoff is contested (sources say anywhere from 1993 to 1996) and some mills ran single stitch later. Pair it with the neck tag before you call it.",
      "The tag dates it, the graphic sells it. A dull corporate print on a perfect 1987 blank is still a cheap shirt; the subject is what creates the spread here."
    ],
    watch: "A Gildan tag on anything claimed pre-2000 is the reprinter's default blank — that's your kill check. Also feel the print: period plastisol is raised with fine layered cracking, not flat and rubbery.",
    retail: null
  },
  {
    match: /panda|dunk/i,
    item: "Nike Dunk Low 'Panda' (DD1391-100)",
    era: "Current general release",
    median: 110, p25: 70, p75: 160, n: 240, days: 12, ship: 14,
    platform: "ebay",
    points: [
      "This is a perpetual carryover SKU. It is not scarce, and the default assumption on an unnamed general-release pair is at or below retail.",
      "Check the 9-character style code on the size tag against the box label. A mismatch is an automatic fail on every authenticated platform."
    ],
    watch: "Deep toe creasing and midsole yellowing set the grade. Sizes 8.5–12 are the liquid middle; the extremes sit longer even when they price higher.",
    retail: 115
  },
  {
    match: /jordan 1|aj1|chicago|bred/i,
    item: "Air Jordan 1 High OG 'Chicago' (2015 retro)",
    era: "2015 retro",
    median: 420, p25: 350, p75: 500, n: 34, days: 18, ship: 15,
    platform: "ebay",
    points: [
      "Retro year matters more than the colorway name — the 2015, 2013 and 2016 releases of the same silhouette price differently and buyers know which they want.",
      "Heel branding tells you the era: 'Nike Air' on the OG-spec retros, Jumpman on the non-OG ones."
    ],
    watch: "Midsole stitching should be short, frequent and evenly spaced, and the size-tag font thin and crisp rather than bold. Missing box drops it materially in this range.",
    retail: 160
  },
  {
    match: /milwaukee|m18|impact driver|dewalt|makita/i,
    item: "Milwaukee M18 FUEL 2853-20 Impact Driver",
    era: "Current-gen brushless",
    median: 140, p25: 120, p75: 160, n: 88, days: 7, ship: 12,
    platform: "ebay",
    points: [
      "Bare tool versus kit is the whole spread here — $120–160 bare against $200–260 as a kit. State clearly which you have.",
      "27xx/28xx model numbers with the red FUEL badge are current-generation brushless. The older 26xx brushed line prices well below this."
    ],
    watch: "If a One-Key tool blinks red and won't run, it has been reported stolen and remotely locked — walk away. Battery date code is on the underside nameplate; a six-year-old pack is a throw-in, not value.",
    retail: null
  },
  {
    match: /pyrex|cinderella|fire.?king/i,
    item: "Vintage Pyrex — patterned mixing bowl",
    era: "1956–1970s (silkscreen era)",
    median: 48, p25: 22, p75: 95, n: 31, days: 22, ship: 13,
    platform: "ebay",
    points: [
      "All-caps PYREX only. A lowercase 'pyrex' mark is post-1998 World Kitchen and is not a vintage piece.",
      "Cinderella tab handles start in 1958 and silkscreen patterns start in 1956, so the mark and the shape together give you a usable date window."
    ],
    watch: "Dishwasher damage — rough, hazy, ghosted print — is the top value killer here, ahead of chips. Hold it to the light at an angle before you buy.",
    retail: null
  },
  {
    match: /levi|501|big e|selvedge|trucker/i,
    item: "Levi's 501 — Big E red tab",
    era: "Pre-1971 (Big E + no care label)",
    median: 850, p25: 500, p75: 1400, n: 18, days: 32, ship: 12,
    platform: "ebay",
    points: [
      "Big E on the red tab means pre-1971, and no care label anywhere corroborates it — the FTC care-label rule took effect July 1971. Two agreeing signals make a date.",
      "The trap runs the other way: most thrifted 501s are the 1983–2000s care-tag era, a $50–300 item. Never quote Big E comps until you've seen the tab."
    ],
    watch: "Check the left-leg outseam for a care tag with month and year — that beats every other signal. Selvedge visible in the outseam ended around 1985. Crotch and hem repairs knock this band down hard.",
    retail: null
  },
  {
    match: /travis scott|mocha|cactus jack/i,
    item: "Travis Scott x Air Jordan 1 High 'Mocha' (CD4487-100)",
    era: "2019 release",
    median: 2600, p25: 2000, p75: 3500, n: 12, days: 10, ship: 15,
    platform: "ebay",
    points: [
      "The single highest-value check in the category — and the most counterfeited. Verify the reverse Swoosh tip: sharp, arched, sitting close to the suede.",
      "Peaked around $4,500 in 2021 and has been stable since. A High 'Reverse Mocha' is expected Fall 2026, which may soften the Lows on announcement."
    ],
    watch: "Assume fake until the Cactus Jack insole print (small, thick strokes) and the size-tag font check out. No box or mismatched box label drops it four figures.",
    retail: 175
  },
  {
    match: /kitchenaid|stand mixer|hobart/i,
    item: "KitchenAid Stand Mixer — Hobart era",
    era: "Pre-1986 (all-metal Hobart build)",
    median: 210, p25: 150, p75: 300, n: 22, days: 21, ship: 24,
    platform: "ebay",
    points: [
      "All-metal Hobart-period build, not the modern plastic-gear tilt-head — this is the highest-ROI appliance flip in the category, typically sourced at $20–40.",
      "Sought-after colors carry a premium over white."
    ],
    watch: "Run it through every speed before you buy — gearbox grind is the expensive failure. At ~25 lb boxed, shipping eats margin; price that in or sell local.",
    retail: null
  },
  {
    match: /macbook air/i,
    kw: ["macbook air","mba m1","mba m2","mba m3","air m1","air m2","air m3"],
    item: "MacBook Air (M1–M3, base config)",
    era: "Apple Silicon era",
    median: 550, p25: 400, p75: 750, n: 64, days: 8, ship: 12,
    platform: "ebay",
    points: [
      "The chip is the whole price: M1 sits near $400–550, M2 $600–850, M3 higher. 'MacBook Air' alone is not a comp — confirm the chip in About This Mac, not the year on the lid.",
      "Battery cycle count is in System Report > Power — under 100 is essentially new, 800+ needs a battery and prices accordingly."
    ],
    watch: "Activation Lock is the kill check: Find My must be OFF and it must boot to a desktop. A locked Mac is parts value no matter what the seller says.",
    retail: null
  },
  {
    match: /macbook pro/i,
    kw: ["macbook pro","mbp 14","mbp 16","m3 pro","m3 max","m4 pro","m4 max","m5 pro","m5 max","pro max chip"],
    item: "MacBook Pro (14″/16″, recent M-series)",
    era: "Apple Silicon Pro line",
    median: 1250, p25: 800, p75: 2000, n: 40, days: 9, ship: 14,
    platform: "ebay",
    points: [
      "The Pro line spans a huge range — the exact chip (Pro vs Max vs Ultra), screen size (14″ vs 16″), RAM and SSD each move it hundreds of dollars. A 16″ Max config is a different item from a base 14″ Pro. Confirm the full spec before quoting.",
      "This is NOT a MacBook Air — the Pro carries active cooling, more ports and far higher resale. Don't let a generic 'MacBook' comp set the price."
    ],
    watch: "Activation Lock first — Find My off, boots to desktop. Then check the exact chip and RAM/SSD in About This Mac; a seller saying just 'Pro' could be any of six configs worth $800 to $3,500.",
    retail: null
  },
  {
    match: /iphone/i,
    kw: ["iphone 13","iphone 14","iphone 15","iphone 16","iphone 17","iphone pro","iphone pro max","iphone plus","iphone se"],
    item: "iPhone (recent, Pro / Pro Max)",
    era: "Current generation",
    median: 500, p25: 350, p75: 750, n: 180, days: 5, ship: 6,
    platform: "ebay",
    points: [
      "Model, storage and Pro-vs-base drive the spread — a 14 Pro and a 15 Pro Max are hundreds apart. iPhones lose ~48% year one and another 15–25% within 30 days of a new model launch, so timing matters.",
      "Battery health (Settings › Battery) under 85% knocks real money off; Pro and Pro Max hold far better than base models."
    ],
    watch: "Activation Lock / iCloud is the kill check — it must boot to a home screen, not a setup or 'locked to owner' screen. Also confirm the IMEI isn't blacklisted and the carrier balance is paid.",
    retail: null
  },
  {
    match: /pokemon|pokémon|charizard|base set|tcg/i,
    item: "Pokémon Base Set Charizard 4/102 — Unlimited holo, raw",
    era: "1999 Unlimited print (no '1st Edition' stamp, no shadowless border)",
    median: 320, p25: 200, p75: 500, n: 41, days: 9, ship: 5,
    platform: "ebay",
    points: [
      "Condition IS the price here — the raw spread runs $200 to $500 on the same card, and a light-play copy recently cleared higher. Edge whitening and surface scratches under angled light decide which end you're on.",
      "The grading rule: below roughly $50 raw value, grading fees destroy the margin. This card clears that bar; the modern bulk in the same binder almost never does."
    ],
    watch: "Fakes are everywhere: check the texture of the holofoil, the font weight on the HP, and the back's color saturation against a known-real card. And modern bulk commons are a box lot, not an itemization — don't scan them one at a time.",
    retail: null
  },
  {
    match: /airpods|air pods/i,
    item: "AirPods Pro 2 (with case)",
    era: "Current generation",
    median: 140, p25: 120, p75: 160, n: 210, days: 4, ship: 5,
    platform: "ebay",
    points: [
      "Extremely liquid — this moves in days, not weeks. Both earbuds and the case must be present; singles sell for parts money.",
      "The most counterfeited Apple accessory, full stop. Run the serial through Apple's coverage page before you pay."
    ],
    watch: "Fake tells: hinge feel, case font, port alignment. If the seller won't let you check the serial on checkcoverage.apple.com, that is your answer.",
    retail: 249
  },
  {
    match: /apple watch|watch ultra/i,
    item: "Apple Watch Ultra 2",
    era: "Current generation",
    median: 520, p25: 450, p75: 600, n: 96, days: 6, ship: 6,
    platform: "ebay",
    points: [
      "Watch case metal and band originality drive the spread. Titanium scratches are what buyers zoom on.",
      "Activation Lock applies to watches exactly like iPhones — it must be unpaired from the previous owner's account in front of you."
    ],
    watch: "Confirm it's unpaired (no 'locked to owner' screen) and check the serial for AppleCare status. Aftermarket bands don't add value; the missing original band subtracts it.",
    retail: 799
  },
  {
    match: /switch|oled nintendo/i,
    item: "Nintendo Switch OLED",
    era: "Current (pre-Switch 2 supply normalization)",
    median: 226, p25: 180, p75: 252, n: 150, days: 7, ship: 12,
    platform: "ebay",
    points: [
      "Real marketplace average is about $226 sold. The flip is buying local at $120–140 — the margin lives in the sourcing, not the listing.",
      "Expect a one-time $30–50 drop as Switch 2 supply normalizes. Don't hold inventory through that if you can help it."
    ],
    watch: "Check for drift on both Joy-Cons and confirm the console isn't banned from Nintendo's online service. Dock and both cables materially affect sell-through.",
    retail: 349
  },
  {
    match: /ps5|playstation/i,
    item: "PlayStation 5 (disc edition, used)",
    era: "Current generation",
    median: 375, p25: 350, p75: 400, n: 130, days: 8, ship: 18,
    platform: "ebay",
    points: [
      "Current-gen consoles retain 70–85% of retail. The buy is under $280–300; above that you're working for free.",
      "Including a controller materially improves sell-through — budget for one if the deal comes without."
    ],
    watch: "Verify the disc drive actually reads a disc and that the console isn't PSN-banned — both are silent, total value killers a parking-lot test misses.",
    retail: 499
  },
  {
    match: /yeezy|350/i,
    item: "adidas Yeezy Boost 350 V2 'Zebra'",
    era: "Post-restock market",
    median: 340, p25: 260, p75: 550, n: 58, days: 11, ship: 14,
    platform: "ebay",
    points: [
      "Fell from $3,000+ pre-restock; the V2 line as a whole now averages around $340. Yeezy still trades in volume — it sells, it just doesn't moon.",
      "Colorway decides which end of the spread you're on; 'Zebra' sits above the line average."
    ],
    watch: "Boost midsole yellowing and the fake-rate on this exact model are the two risks. Check the size-tag font and boost texture against a verified pair.",
    retail: 220
  },
  {
    match: /new balance|nb 550|990/i,
    item: "New Balance 550 (general colorway)",
    era: "Current",
    median: 90, p25: 70, p75: 110, n: 85, days: 15, ship: 14,
    platform: "ebay",
    points: [
      "General colorways sit at $70–110 — below retail. Average price is down 25% year over year; this line's hype window has closed.",
      "The collabs (Aimé Leon Dore, Salehe) are a different asset class — check the exact style code before assuming."
    ],
    watch: "An unnamed general-release pair defaults to at-or-below retail. Don't pay thrift-flip prices for a shoe the outlet sells new.",
    retail: 120
  },
  {
    match: /dyson|vacuum/i,
    item: "Dyson cordless vacuum (used)",
    era: "Model-dependent",
    median: 160, p25: 60, p75: 300, n: 44, days: 13, ship: 20,
    platform: "ebay",
    points: [
      "Best-retaining home appliance brand — but battery health is the entire game on cordless models. A dying pack turns a $250 unit into a $60 one.",
      "A non-working unit still parts out: individual heads and filters flip for about $20 each."
    ],
    watch: "Run it on max power for a full minute before buying — a battery that sags under load is the failure that doesn't show in a five-second test.",
    retail: null
  },
  {
    match: /local band|no name|unbranded|obscure|handmade|signed demo/i,
    item: "Unbranded / local item",
    era: "Not determinable",
    median: 25, p25: 15, p75: 40, n: 3, days: 45, ship: 8,
    platform: "ebay",
    points: [
      "Only three comparable sales found — below the five-comp floor, so no score will be shown.",
      "Unbranded and hyper-local items are exactly where comp data goes thin. That's information, not a failure."
    ],
    watch: "If it matters, add any identifying text — a maker's mark, a label, a signature — and re-run. Identity is what unlocks comps.",
    retail: null
  },
  {
    match: /cast iron|griswold|wagner|skillet/i,
    item: "Vintage cast iron skillet",
    era: "Varies by maker mark",
    median: 85, p25: 35, p75: 210, n: 26, days: 24, ship: 18,
    platform: "ebay",
    points: [
      "Maker and mark generation drive everything — Griswold slant logo, large block and small block are different eras and different prices. Published date ranges conflict, so treat the mark as a range not a year.",
      "A gate mark running across the underside means pre-1900."
    ],
    watch: "Spin it on a flat counter — any spin or rock means it's warped, and that's irreversible. Then check the sidewall against a bright light for a hairline crack with a matching line on the opposite face.",
    retail: null
  }
];

/* ---------- core ---------- */

/* CATALOG is the live match pool: the hand-written SEEDS plus any
   researched entries loaded from catalog.json at startup. */
let CATALOG = SEEDS.slice();

/* Turn a seed's regex (or an entry's kw list) into scorable phrases.
   Multi-word phrases score higher so "macbook pro" beats a bare "pro". */
function keyPhrases(entry) {
  if (entry._kw) return entry._kw;
  let phrases;
  if (entry.kw) {
    phrases = entry.kw.map(k => String(k).toLowerCase().trim());
  } else if (entry.match) {
    phrases = entry.match.source.toLowerCase()
      .replace(/[()?]/g, "")
      .split("|")
      .map(p => p.replace(/\\/g, "").trim())
      .filter(Boolean);
  } else {
    phrases = [];
  }
  return (entry._kw = phrases);
}

/* Normalize for matching: lowercase, drop apostrophes, punctuation → spaces.
   So "arc'teryx", "arcteryx" and "Arc-teryx" all compare equal. */
function normMatch(s) {
  return (" " + String(s || "").toLowerCase()
    .replace(/['’]/g, "")
    .replace(/[^a-z0-9]+/g, " ")
    .trim() + " ").replace(/\s+/g, " ");
}

/* Document frequency of each distinctive token across the whole catalog.
   A token in only a few entries (a brand: "creuset", "roseville", "montblanc")
   is discriminative and can match on its own; a common word ("jacket",
   "vintage") appears everywhere and cannot. Cached; rebuilt when CATALOG grows. */
let DF = null, DF_size = -1;
function buildDF() {
  DF = Object.create(null);
  for (const entry of CATALOG) {
    const seen = new Set();
    for (const raw of keyPhrases(entry)) {
      for (const w of normMatch(raw).trim().split(" ")) {
        if (w.length >= 5 && !seen.has(w)) { seen.add(w); DF[w] = (DF[w] || 0) + 1; }
      }
    }
  }
  DF_size = CATALOG.length;
}
/* Common words that can be rare *in the catalog* yet aren't identifiers —
   they must not trigger a solo-token match ("random 999" ≠ Random House). */
const NOT_BRANDISH = new Set(("random house black white silver gold green blue " +
  "north south east west face standard classic deluxe special edition limited " +
  "vintage modern leather cotton denim medium large small series model boxed " +
  "professional signature collection complete sealed graded round square metal " +
  "wooden plastic original genuine authentic bundle mixed assorted brown " +
  // generic category nouns — real items match on the brand token, not these
  "thing things shoes boots pants shirt shirts jacket jackets dress coat " +
  "watch watches phone phones laptop tablet camera cameras guitar guitars " +
  "chair table lamp clock knife knives sword purse wallet belt scarf " +
  "cooler bottle mug tumbler vacuum blender mixer toaster kettle heater " +
  "console controller headphones speaker speakers record records vinyl " +
  "poster print painting frame vase bowl plate glass stemware figure figures " +
  "bundle bundles collection sealed loose graded stroller carseat helmet").split(" "));

function isRareToken(w) {
  if (DF_size !== CATALOG.length) buildDF();
  return w.length >= 5 && !NOT_BRANDISH.has(w) && DF[w] && DF[w] <= 3;
}

function scoreEntry(nq, nqTokens, entry) {
  let score = 0;
  for (const raw of keyPhrases(entry)) {
    const p = normMatch(raw).trim();
    if (!p || p.length < 2) continue;
    const words = p.split(" ");
    if (nq.includes(" " + p + " ")) {
      // full phrase hit — the strong signal
      score += words.length >= 2 ? words.length * 3 : 1;
    } else {
      // partial: distinctive tokens only (4+ chars), so "pro"/"max"/"air"
      // never re-introduce cross-item collisions. Sub-1 each so a full phrase
      // always outranks a pile of partials. A single RARE brand token counts.
      let hit = 0, rare = 0;
      for (const w of words) {
        if (w.length >= 4 && nqTokens.has(w)) { hit++; if (isRareToken(w)) rare++; }
      }
      if (hit >= 2 || (words.length === 1 && hit === 1)) score += hit * 0.5;
      else if (rare >= 1) score += 1.2;   // e.g. "le creuset" → "creuset" alone
    }
  }
  return score;
}

/* Best scoring entry, or null if nothing meaningfully matches. */
function pickSeed(query) {
  const nq = normMatch(query);
  const nqTokens = new Set(nq.trim().split(" ").filter(Boolean));
  let best = null, bestScore = 0;
  for (const entry of CATALOG) {
    const s = scoreEntry(nq, nqTokens, entry);
    if (s > bestScore) { bestScore = s; best = entry; }
  }
  return bestScore >= 1 ? best : null;
}

/* Merge the researched catalog. Loaded as window.__FLIPIZ_CATALOG via
   assets/catalog.js (a plain <script>, so it works offline on file://).
   Falls back to fetch(assets/catalog.json) if the global isn't present.
   Safe to fail — SEEDS alone still work. */
function loadCatalog(url) {
  if (typeof window !== "undefined" && Array.isArray(window.__FLIPIZ_CATALOG)) {
    CATALOG = SEEDS.concat(window.__FLIPIZ_CATALOG.map(e => ({
      kw: e.kw, item: e.item, era: e.era || null,
      median: e.median, p25: e.p25, p75: e.p75,
      n: e.n, days: e.days, ship: e.ship || 12,
      platform: FEES[e.platform] ? e.platform : "ebay",
      points: e.points, watch: e.watch, retail: e.retail || null
    })));
    return;
  }
  try {
    fetch(url || "assets/catalog.json")
      .then(r => r.ok ? r.json() : null)
      .then(data => {
        if (!data || !Array.isArray(data.entries)) return;
        CATALOG = SEEDS.concat(data.entries.map(e => ({
          kw: e.kw, item: e.item, era: e.era || null,
          median: e.median, p25: e.low, p75: e.high,
          n: e.n, days: e.days, ship: e.ship || 12,
          platform: FEES[e.platform] ? e.platform : "ebay",
          points: e.points, watch: e.watch, retail: e.retail || null
        })));
      })
      .catch(() => {});
  } catch (e) { /* file:// without fetch — SEEDS only, fine */ }
}

/* Deterministic pseudo-random from a string, so the same input
   always gives the same demo output. */
function hash(str) {
  let h = 0;
  for (let i = 0; i < (str || "").length; i++) h = (h * 31 + str.charCodeAt(i)) | 0;
  return Math.abs(h);
}

/* No confident match. We do NOT invent a price — we return a thin-data
   result labelled with exactly what the user typed, which trips the
   "Not enough data" state. Honest beats a confident wrong number
   (this is what prevents "MacBook Pro M5 Max" reading as "MacBook Air M1"). */
function genericItem(query) {
  const clean = (query || "").trim();
  return {
    item: clean
      ? clean.replace(/\b\w/g, c => c.toUpperCase())
      : "Unidentified item",
    era: null,
    median: 0, p25: 0, p75: 0,
    n: clean ? 3 : 0,          // < 5 → thin-data path, no score printed
    days: 0, ship: 12,
    platform: "ebay",
    points: [
      "We don't have solid sold comps for this exact item yet, so we're not going to put a number on it.",
      "Add the exact model, size, or anything on the tag or label — the more specific the identifier, the better the comps."
    ],
    watch: "Name the exact variant (model number, storage, colorway, year) and re-run. Identity is what unlocks real comps.",
    retail: null
  };
}

/**
 * The result contract. Keep this shape when the real API lands.
 */
function analyze({ query, askingPrice, condition, tradeValue }) {
  const seed = pickSeed(query) || genericItem(query);
  /* Offer mode: no asking price given and not a trade — we tell the user
     what to offer instead of judging a price they didn't enter. */
  const offerMode = tradeValue == null &&
    (askingPrice == null || askingPrice === "" || !(Number(askingPrice) > 0));
  const ask = offerMode ? Math.round(seed.median * 0.45)
            : (Number(askingPrice) >= 0 ? Number(askingPrice) : 0);

  const condMult = { new: 1.15, likenew: 1.0, good: 0.85, fair: 0.62 }[condition] || 1.0;
  const resale   = Math.round(seed.median * condMult);

  const fee   = FEES[seed.platform];
  const fees  = +(resale * fee.pct + fee.flat).toFixed(2);
  const net   = +(resale - fees - seed.ship).toFixed(2);
  const cost  = tradeValue != null ? Number(tradeValue) : ask;
  const profit = +(net - cost).toFixed(2);
  const roi    = cost > 0 ? Math.round((profit / cost) * 100) : null;

  /* Negotiation guidance: walk-away = the price where ROI still clears 50%
     after fees and shipping; opening offer anchors ~20% below that. */
  const friendly = n => n >= 100 ? Math.floor(n / 10) * 10 : Math.floor(n / 5) * 5;
  const maxBuy    = Math.max(1, friendly(net / 1.5));
  const startOffer = Math.max(1, friendly(maxBuy * 0.8));

  /* ---- score: margin 40 / liquidity 25 / confidence 20 / spread 15 ---- */
  const marginScore    = Math.max(0, Math.min(1, (roi == null ? 100 : roi) / 100));
  const liquidityScore = Math.max(0, Math.min(1, (90 - seed.days) / 83));
  const sampleScore    = Math.min(1, seed.n / 30);
  const tightness      = 1 - Math.min(1, (seed.p75 - seed.p25) / seed.median);
  const confScore      = 0.6 * sampleScore + 0.4 * tightness;

  const score = Math.round(100 * (
    0.40 * marginScore +
    0.25 * liquidityScore +
    0.20 * confScore +
    0.15 * tightness
  ));

  const confidence = Math.round(100 * (0.55 * sampleScore + 0.45 * tightness));

  /* ---- the degradation ladder (SCAN-OUTPUT-SPEC §7) ---- */
  const thin = seed.n < 5;

  let band, label, sub, tone;
  if (thin) {
    band = "NOT ENOUGH DATA"; tone = "thin";
    label = "Not enough data";
    sub = "Fewer than five comparable sales. We won't put a number on this one.";
  } else if (score >= 70) {
    band = "STRONG"; tone = "pos";
    label = "Good buy at this price";
    sub = `About ${roi}% return on cost, and it moves in roughly ${seed.days} days.`;
  } else if (score >= 50) {
    band = "FAIR"; tone = "warn";
    if (roi >= 100 && confidence < 55) {
      label = "Real upside, wide spread";
      sub = `Around ${roi}% return at the median — but the comps range widely. Price your decision off the bottom of the range, not the middle.`;
    } else {
      label = "Workable, but thin";
      sub = `Around ${roi}% return. The margin is real but it doesn't leave much room for error.`;
    }
  } else {
    band = "WEAK"; tone = "neg";
    label = "Pass at this price";
    sub = profit < 0
      ? `You'd be down about $${Math.abs(profit).toFixed(0)} after fees and shipping.`
      : `Only about ${roi}% return once fees and shipping come out.`;
  }

  /* Offer mode overrides the verdict: the answer IS the price to offer. */
  if (offerMode && !thin) {
    tone = "pos";
    label = `Offer ${"$" + startOffer.toLocaleString()} to start`;
    sub = `Walk away above $${maxBuy.toLocaleString()}. At $${startOffer.toLocaleString()} you'd net about $${Math.round(net - startOffer).toLocaleString()} after fees (~${Math.round(((net - startOffer) / startOffer) * 100)}% return).`;
  }

  return {
    item: seed.item,
    era: seed.era,
    score, band, confidence, tone, label, sub, thin, offerMode,
    offer: { start: startOffer, max: maxBuy },
    ask: cost,
    market: { median: seed.median, p25: seed.p25, p75: seed.p75, n: seed.n, days: seed.days },
    resale,
    retail: seed.retail,
    vsRetail: seed.retail ? Math.round(((cost - seed.retail) / seed.retail) * 100) : null,
    vsMarket: Math.round(((cost - seed.median) / seed.median) * 100),
    flip: { platform: fee.name, list: resale, fees, ship: seed.ship, net, profit, roi },
    points: seed.points,
    watch: seed.watch
  };
}

/* ---------- rendering ---------- */

function money(n) {
  return "$" + Number(n).toLocaleString(undefined, { maximumFractionDigits: 0 });
}

/* Escape anything that can originate from user text before it touches innerHTML.
   Covers attribute contexts too (quote + apostrophe), because item names are
   interpolated into aria-label="..." in the tracker. */
function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g,
    c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function renderResult(r, mountId, opts) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const pointsHtml = r.points.map(p =>
    `<div class="point ${r.tone === "pos" ? "pos-bar" : r.tone === "thin" ? "neu-bar" : ""}">${esc(p)}</div>`
  ).join("");

  const numbersHtml = r.thin ? "" : r.offerMode ? `
    <div class="numbers">
      <div class="num"><div class="k">Offer first</div><div class="v up">${money(r.offer.start)}</div></div>
      <div class="num"><div class="k">Walk away above</div><div class="v">${money(r.offer.max)}</div></div>
      <div class="num"><div class="k">Sells for</div><div class="v">${money(r.market.median)}</div></div>
      <div class="num"><div class="k">You'd keep</div><div class="v up">${money(r.flip.net)}</div></div>
    </div>` : `
    <div class="numbers">
      <div class="num"><div class="k">Your cost</div><div class="v">${money(r.ask)}</div></div>
      <div class="num"><div class="k">Sells for</div><div class="v">${money(r.market.median)}</div></div>
      <div class="num"><div class="k">Net profit</div>
        <div class="v ${r.flip.profit >= 0 ? "up" : "down"}">${r.flip.profit >= 0 ? "" : "−"}${money(Math.abs(r.flip.profit))}</div></div>
      <div class="num"><div class="k">Return</div>
        <div class="v ${r.flip.roi >= 0 ? "up" : "down"}">${r.flip.roi}%</div></div>
    </div>`;

  const offerLine = (r.thin || r.offerMode) ? "" : `
    <div class="points">
      <div class="point ${r.ask <= r.offer.max ? "pos-bar" : ""}">
        <strong>Negotiation:</strong> open at ${money(r.offer.start)}, walk away above ${money(r.offer.max)}.
        ${r.ask <= r.offer.max
          ? `The asking price is already at or under the walk-away — you have room.`
          : `The ask is ${money(r.ask - r.offer.max)} over the walk-away, so the deal only works if they come down.`}
      </div>
    </div>`;

  const flipHtml = r.thin ? "" : `
    <div class="watch-title">How to flip it</div>
    <div class="points">
      <div class="point ${r.tone === "pos" ? "pos-bar" : "neu-bar"}">
        List on <strong>${r.flip.platform}</strong> at <strong>${money(r.flip.list)}</strong>.
        Fees ${money(r.flip.fees)} · shipping about ${money(r.flip.ship)} ·
        you keep <strong>${money(r.flip.net)}</strong>.
        Typical time to sell is around ${r.market.days} days.
      </div>
    </div>`;

  const retailLine = r.vsRetail !== null
    ? ` · ${Math.abs(r.vsRetail)}% ${r.vsRetail < 0 ? "under" : "over"} retail`
    : "";

  mount.innerHTML = `
    <div class="result-card ${r.thin ? "thin" : ""}">
      <div class="result-head">
        <div class="mark">◆</div>
        <div class="who">Flipiz AI Analyzer</div>
        <span class="pill">Pro</span>
      </div>

      <div class="verdict ${r.tone === "thin" ? "" : r.tone}">
        <div class="v-label">${r.label}</div>
        <div class="v-sub">${r.sub}</div>
      </div>

      ${r.thin ? "" : r.offerMode
        ? `<div class="confidence">Confidence: ${r.confidence}% &nbsp;·&nbsp; based on ${r.market.n} sold comps</div>`
        : `<div class="confidence">Score: ${r.score}/100 &nbsp;·&nbsp; Confidence: ${r.confidence}%</div>`}

      <div class="points">
        <div class="point ${r.tone === "pos" ? "pos-bar" : r.tone === "thin" ? "neu-bar" : ""}">
          <strong>${esc(r.item)}</strong>${r.era ? ` — ${esc(r.era)}` : ""}.
          ${r.thin ? "" : `Comparable sales run ${money(r.market.p25)}–${money(r.market.p75)},
          median ${money(r.market.median)}. You're ${Math.abs(r.vsMarket)}%
          ${r.vsMarket < 0 ? "under" : "over"} market${retailLine}.`}
        </div>
        ${pointsHtml}
      </div>

      ${numbersHtml}
      ${offerLine}
      ${flipHtml}

      <div class="watch-title">Watch out for</div>
      <div class="points">
        <div class="point neu-bar">${esc(r.watch)}</div>
      </div>

      <div class="evidence">
        Based on ${r.market.n} sold comparable${r.market.n === 1 ? "" : "s"} from the last 90 days${
          r.market.n >= 30 ? " · tight spread" : r.market.n >= 8 ? " · moderate spread" : " · thin data"
        }
      </div>
      <div class="disclaimer">
        Estimated resale range, not an appraisal. Values vary by condition, timing and buyer.
        Always check the comps yourself before spending money.
      </div>
    </div>`;

  if (!(opts && opts.scroll === false) && !window.__noHist) {
    mount.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
  saveHistory(r);
}

/* ---------- scan history (localStorage) ---------- */

function saveHistory(r) {
  if (window.__noHist) return;
  try {
    const h = JSON.parse(localStorage.getItem("flipiz_history") || "[]");
    h.unshift({ item: r.item, score: r.thin ? null : r.score, band: r.band, ask: r.ask, ts: Date.now() });
    localStorage.setItem("flipiz_history", JSON.stringify(h.slice(0, 12)));
    renderHistory();
  } catch (e) { /* private mode etc. — history is optional */ }
}

function renderHistory(mountId) {
  const mount = document.getElementById(mountId || "history");
  if (!mount) return;
  let h = [];
  try { h = JSON.parse(localStorage.getItem("flipiz_history") || "[]"); } catch (e) {}
  if (!h.length) { mount.innerHTML = ""; return; }
  mount.innerHTML = `
    <div class="panel" style="margin-top:18px">
      <div class="watch-title" style="display:flex;justify-content:space-between;align-items:center">
        <span>Recent scans</span>
        <button class="btn btn-ghost btn-sm" onclick="localStorage.removeItem('flipiz_history');renderHistory('${mountId || "history"}')">Clear</button>
      </div>
      <div class="points">
        ${h.map(x => `
          <div class="point neu-bar" style="display:flex;justify-content:space-between;gap:12px">
            <span>${esc(x.item)}</span>
            <span style="white-space:nowrap;color:${x.score === null ? "var(--text-faint)" : x.score >= 60 ? "var(--pos)" : x.score >= 40 ? "var(--warn)" : "var(--neg)"};font-weight:700">
              ${x.score === null ? "thin data" : x.score + "/100"}
            </span>
          </div>`).join("")}
      </div>
    </div>`;
}

function showLoading(mountId) {
  const mount = document.getElementById(mountId);
  if (mount) mount.innerHTML = '<div class="spinner"></div>';
}

/* ---------- shared helpers ---------- */

function wireDropzone(zoneId, onFile) {
  const zone = document.getElementById(zoneId);
  if (!zone) return;
  const input = zone.querySelector('input[type=file]');

  /* Keyboard operability: the zone is a real button to assistive tech. */
  zone.setAttribute("role", "button");
  zone.setAttribute("tabindex", "0");
  zone.setAttribute("aria-label", "Upload a screenshot of the listing");
  zone.addEventListener("keydown", e => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input && input.click(); }
  });

  zone.addEventListener("click", () => input && input.click());
  zone.addEventListener("dragover", e => { e.preventDefault(); zone.classList.add("over"); });
  zone.addEventListener("dragleave", () => zone.classList.remove("over"));
  zone.addEventListener("drop", e => {
    e.preventDefault(); zone.classList.remove("over");
    if (e.dataTransfer.files[0]) handle(e.dataTransfer.files[0]);
  });
  if (input) input.addEventListener("change", e => e.target.files[0] && handle(e.target.files[0]));

  function handle(file) {
    if (!file.type || !file.type.startsWith("image/")) {
      zone.querySelector(".drop-body").innerHTML =
        `<div class="drop-icon" aria-hidden="true">⚠️</div>
         <h2 style="margin:0 0 5px;font-size:16px">That's not an image</h2>
         <p>Drop a screenshot or photo — PNG, JPG or HEIC.</p>`;
      return;
    }
    const url = URL.createObjectURL(file);
    zone.querySelector(".drop-body").innerHTML =
      `<img class="preview" src="${url}" alt="Your screenshot">
       <h4>Screenshot loaded</h4><p>Click to choose a different one</p>`;
    if (onFile) onFile(file);
  }
}

function wireTabs() {
  const groups = document.querySelectorAll(".tabs");
  groups.forEach(group => {
    const tabs = [...group.querySelectorAll("[data-tab]")];

    function select(btn, focus) {
      tabs.forEach(b => {
        const on = b === btn;
        b.classList.toggle("active", on);
        b.setAttribute("aria-selected", on ? "true" : "false");
        b.setAttribute("tabindex", on ? "0" : "-1");   // roving tabindex
      });
      document.querySelectorAll(".pane").forEach(p => p.classList.remove("active"));
      const pane = document.getElementById(btn.dataset.tab);
      if (pane) pane.classList.add("active");
      if (focus) btn.focus();
    }

    tabs.forEach((btn, i) => {
      btn.setAttribute("tabindex", btn.classList.contains("active") ? "0" : "-1");
      btn.addEventListener("click", () => select(btn));
      btn.addEventListener("keydown", e => {
        const keys = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 };
        if (!(e.key in keys)) return;
        e.preventDefault();
        const next = tabs[(keys[e.key] + tabs.length) % tabs.length];
        select(next, true);
      });
    });
  });
}

/* ============================================================
   AUTH + ENTITLEMENT (client-side demo layer)
   ------------------------------------------------------------
   This is DEMO-GRADE. It gives the UX of accounts + a paywall so
   the flow is real to click through, but it is NOT security:
   localStorage can be edited. Real enforcement lives on the server
   when the backend lands — /api/scan must reject any request whose
   subscription isn't active. See PAYMENTS-SETUP.md.
   ============================================================ */

const AUTH_KEY = "flipiz_user";

/* Optional production config — set checkoutUrl to your Stripe Checkout /
   Lemon Squeezy / Paddle link and the demo simulation is bypassed. */
window.FLIPIZ_CONFIG = window.FLIPIZ_CONFIG || { checkoutUrl: null };

function getUser() {
  try { return JSON.parse(localStorage.getItem(AUTH_KEY) || "null"); } catch (e) { return null; }
}
function setUser(u) { localStorage.setItem(AUTH_KEY, JSON.stringify(u)); }
function signOut() { localStorage.removeItem(AUTH_KEY); location.href = "index.html"; }

/* Common first names — used to split a concatenated local part like
   "isaackeita" into Isaac / Keita (longest known-name prefix wins). */
const FIRST_NAMES = new Set(("james john robert michael william david richard joseph thomas charles " +
  "christopher daniel matthew anthony mark donald steven paul andrew joshua kenneth kevin brian george " +
  "timothy ronald jason edward jeffrey ryan jacob gary nicholas eric jonathan stephen larry justin scott " +
  "brandon benjamin samuel gregory alexander patrick frank raymond jack dennis jerry tyler aaron jose adam " +
  "henry nathan douglas zachary peter kyle walter ethan jeremy harold keith christian roger noah gerald " +
  "carl terry sean austin arthur lawrence jesse dylan bryan joe jordan billy bruce albert willie gabriel " +
  "logan alan juan wayne roy ralph randy eugene vincent russell elijah louis bobby philip johnny mary " +
  "patricia jennifer linda elizabeth barbara susan jessica sarah karen nancy lisa margaret betty sandra " +
  "ashley kimberly emily donna michelle carol amanda dorothy melissa deborah stephanie rebecca sharon laura " +
  "cynthia kathleen amy angela shirley anna brenda pamela emma nicole helen samantha katherine christine " +
  "debra rachel carolyn janet maria olivia heather diane julie joyce victoria kelly christina joan evelyn " +
  "lauren judith megan andrea cheryl hannah jacqueline martha gloria teresa ann sara madison frances kathryn " +
  "janice jean abigail alice julia judy sophia grace denise amber isaac isaiah aiden mason lucas liam oliver " +
  "ava mia sofia isabella charlotte amelia harper grace keita omar ali mohammed ahmed hassan ibrahim yusuf " +
  "leo max felix oscar theo hugo marcus victor simon dominic caleb ivan andre diego mateo carlos miguel " +
  "antonio pedro jorge luis rafael sergio").split(" "));

function cap(x) {
  x = String(x || "");
  return x ? x.charAt(0).toUpperCase() + x.slice(1).toLowerCase() : "";
}

/* Split a local part into {first, last}. Handles separators
   ("mory.keita" -> Mory/Keita) and concatenation ("isaackeita" -> Isaac/Keita). */
function splitName(local) {
  local = String(local || "").replace(/[0-9]+/g, "");
  const parts = local.split(/[._+\-]+/).filter(Boolean);
  if (parts.length >= 2) return { first: cap(parts[0]), last: cap(parts.slice(1).join(" ")) };
  const s = (parts[0] || "").toLowerCase();
  if (!s) return { first: "", last: "" };
  if (FIRST_NAMES.has(s)) return { first: cap(s), last: "" };
  for (let i = Math.min(s.length - 1, 11); i >= 3; i--) {
    if (FIRST_NAMES.has(s.slice(0, i))) return { first: cap(s.slice(0, i)), last: cap(s.slice(i)) };
  }
  return { first: cap(s), last: "" };
}

function firstNameFromEmail(email) {
  const f = splitName(String(email || "").split("@")[0]).first;
  return f || "there";
}
function fullNameFromEmail(email) {
  const n = splitName(String(email || "").split("@")[0]);
  return n.last ? (n.first + " " + n.last) : n.first;
}

/* ---------- settings: theme + paywall ---------- */
const SETTINGS_KEY = "flipiz_settings";
function getSettings() {
  try { return Object.assign({ theme: "dark", paywall: true }, JSON.parse(localStorage.getItem(SETTINGS_KEY) || "{}")); }
  catch (e) { return { theme: "dark", paywall: true }; }
}
function setSettings(patch) {
  const s = Object.assign(getSettings(), patch);
  localStorage.setItem(SETTINGS_KEY, JSON.stringify(s));
  applyTheme();
  return s;
}
function applyTheme() {
  if (typeof document === "undefined" || !document.documentElement) return;
  const t = getSettings().theme;
  if (t === "light") document.documentElement.setAttribute("data-theme", "light");
  else document.documentElement.removeAttribute("data-theme");
}
function paywallOn() { return getSettings().paywall !== false; }
/* Access = paywall disabled OR an active subscription. */
function hasAccess() { return !paywallOn() || isSubscribed(); }

function isSubscribed() {
  const u = getUser();
  return !!(u && u.active && (!u.trialEnds || Date.now() < u.trialEnds));
}
function greetName() {
  const u = getUser();
  return u ? (u.firstName || firstNameFromEmail(u.email)) : "";
}

/* Called at the top of every gated tool page. Redirects if no access. */
function requireSubscription(nextPage) {
  if (hasAccess()) return true;
  const u = getUser();
  const next = encodeURIComponent(nextPage || (location.pathname.split("/").pop() || "analyzer.html"));
  location.replace(u ? ("checkout.html?next=" + next) : ("signin.html?next=" + next));
  return false;
}

/* Top-right avatar + dropdown (email · Settings · Log out). */
function renderAccountMenu() {
  if (typeof document === "undefined") return;
  const u = getUser();
  const initial = (greetName() || "?").charAt(0).toUpperCase();
  const wrap = document.createElement("div");
  wrap.className = "acct";
  wrap.innerHTML =
    '<button class="acct-avatar" aria-label="Account" aria-haspopup="true" aria-expanded="false">' + esc(initial) + '</button>' +
    '<div class="acct-menu" hidden role="menu">' +
      '<div class="acct-email">' + esc(u && u.email ? u.email : "Not signed in") + '</div>' +
      '<a href="settings.html" role="menuitem">Settings</a>' +
      '<button class="acct-logout" role="menuitem" onclick="signOut()">Log out</button>' +
    '</div>';
  document.body.appendChild(wrap);
  const btn = wrap.querySelector(".acct-avatar");
  const menu = wrap.querySelector(".acct-menu");
  btn.addEventListener("click", e => {
    e.stopPropagation();
    const open = menu.hidden;
    menu.hidden = !open; btn.setAttribute("aria-expanded", String(open));
  });
  document.addEventListener("click", () => { menu.hidden = true; btn.setAttribute("aria-expanded", "false"); });
}

/* Activate the trial entitlement (demo) or hand off to real checkout. */
function startCheckout(plan) {
  if (window.FLIPIZ_CONFIG.checkoutUrl) {
    // Production: go to the hosted checkout; entitlement is set by the
    // success webhook / return page, never here.
    location.href = window.FLIPIZ_CONFIG.checkoutUrl +
      (window.FLIPIZ_CONFIG.checkoutUrl.includes("?") ? "&" : "?") + "plan=" + encodeURIComponent(plan);
    return;
  }
  // Demo: simulate a successful $1 trial start.
  const u = getUser() || {};
  u.plan = plan;
  u.active = true;
  u.trialEnds = Date.now() + 7 * 24 * 60 * 60 * 1000;   // 7-day trial
  u.startedAt = u.startedAt || Date.now();
  if (!u.firstName && u.email) u.firstName = firstNameFromEmail(u.email);
  setUser(u);
  const params = new URLSearchParams(location.search);
  location.href = (params.get("next") || "dashboard.html");
}

/* Merge the catalog synchronously at load — catalog.js is a plain <script>
   before this one, so the global already exists and page inline scripts
   (deep-link prefills, finds, watches) see the full pool immediately. */
if (typeof window !== "undefined") loadCatalog();

document.addEventListener("DOMContentLoaded", () => {
  applyTheme();
  wireTabs();
  if (CATALOG.length === SEEDS.length) loadCatalog();  // fetch fallback if global was absent
});

/* ============================================================
   App rail (sidebar) — one source of truth for all app pages.
   Call renderRail('analyzer') etc. from each page.
   ============================================================ */

function renderRail(active) {
  const items = [
    ["dashboard", "dashboard.html", "🏠", "Dashboard"],
    ["analyzer",  "analyzer.html",  "📈", "Deal Analyzer"],
    ["trade",     "trade.html",     "🔄", "Trade Check"],
    ["finds",     "finds.html",     "📖", "Daily Finds"],
    ["watch",     "watch.html",     "🔔", "Comp Watch"],
    ["tracker",   "tracker.html",   "✨", "Flip Tracker"],
  ];
  const rail = document.createElement("nav");
  rail.className = "rail";
  rail.setAttribute("aria-label", "App navigation");
  rail.innerHTML =
    `<a class="rail-logo" href="index.html" title="Flipiz home">◆</a>` +
    items.map(([id, href, icon, label]) =>
      `<a class="rail-item ${id === active ? "active" : ""}" href="${href}" title="${label}" aria-label="${label}"
          ${id === active ? 'aria-current="page"' : ""}><span aria-hidden="true">${icon}</span></a>`
    ).join("") +
    `<a class="rail-item rail-bottom" href="pricing.html" title="Pricing" aria-label="Pricing"><span aria-hidden="true">💳</span></a>`;
  document.body.prepend(rail);
  document.body.classList.add("with-rail");
}

/* ============================================================
   Daily Finds — deterministic per-day picks from the seed pool.
   Same day = same list for everyone (demo of the real feed).
   ============================================================ */

function dailyFinds(count) {
  const day = new Date();
  const key = day.getFullYear() * 10000 + (day.getMonth() + 1) * 100 + day.getDate();
  const pool = SEEDS.filter(s => s.n >= 5);
  const picks = [];
  for (let i = 0; picks.length < Math.min(count || 5, pool.length); i++) {
    const idx = (key * 31 + i * 17) % pool.length;
    if (!picks.includes(pool[idx])) picks.push(pool[idx]);
  }
  return picks.map((s, i) => {
    const fee = FEES[s.platform];
    const net = s.median - (s.median * fee.pct + fee.flat) - s.ship;
    const found = Math.max(5, Math.floor((net / 1.5) * (0.55 + ((key + i * 7) % 30) / 100) / 5) * 5);
    const profit = Math.round(net - found);
    return { item: s.item, era: s.era, found, median: s.median,
             profit, roi: Math.round((profit / found) * 100),
             days: s.days, n: s.n, query: s.item.split("—")[0].trim() };
  });
}

function renderFinds(mountId) {
  const mount = document.getElementById(mountId);
  if (!mount) return;
  const finds = dailyFinds(5);
  const today = new Date().toLocaleDateString(undefined, { weekday: "long", month: "long", day: "numeric" });
  mount.innerHTML = `
    <div class="panel">
      <div class="watch-title">${today} — five worth hunting for</div>
      <div class="points">
        ${finds.map(f => `
          <div class="point pos-bar" style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline">
            <span style="flex:1;min-width:220px"><strong>${esc(f.item)}</strong><br>
              <span style="font-size:12.5px;color:var(--text-faint)">${f.n} comps · moves in ~${f.days} days</span></span>
            <span style="text-align:right;white-space:nowrap">
              Find at <strong>${money(f.found)}</strong> → sells ${money(f.median)}<br>
              <span style="color:var(--pos);font-weight:700">+${money(f.profit)} (${f.roi}%)</span>
              &nbsp;<a class="btn btn-ghost btn-sm" href="analyzer.html?q=${encodeURIComponent(f.query)}">Scan</a>
            </span>
          </div>`).join("")}
      </div>
      <div class="evidence">Target buy prices are set at half of net-after-fees — the margin that survives a condition surprise.</div>
    </div>`;
}

/* ============================================================
   Comp Watch — saved searches with live medians (localStorage).
   ============================================================ */

function getWatches() {
  try { return JSON.parse(localStorage.getItem("flipiz_watches") || "[]"); } catch (e) { return []; }
}

function addWatch(query, mountId) {
  if (!query || !query.trim()) return;
  const w = getWatches();
  if (!w.includes(query.trim())) w.unshift(query.trim());
  localStorage.setItem("flipiz_watches", JSON.stringify(w.slice(0, 10)));
  renderWatches(mountId);
}

function removeWatch(i, mountId) {
  const w = getWatches(); w.splice(i, 1);
  localStorage.setItem("flipiz_watches", JSON.stringify(w));
  renderWatches(mountId);
}

function renderWatches(mountId) {
  const mount = document.getElementById(mountId);
  if (!mount) return;
  const w = getWatches();
  if (!w.length) {
    mount.innerHTML = `<div class="panel"><div class="points"><div class="point neu-bar">
      Nothing watched yet. Add a category above — try <strong>airpods</strong>, <strong>carhartt</strong> or <strong>ps5</strong>.</div></div></div>`;
    return;
  }
  const day = new Date().getDate();
  mount.innerHTML = `
    <div class="panel">
      <div class="points">
        ${w.map((q, i) => {
          const r = analyze({ query: q, condition: "good" });
          const trend = ((hash(q) + day) % 11) - 5; // deterministic per day, ±5%
          return `
          <div class="point ${trend >= 0 ? "pos-bar" : ""}" style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline">
            <span style="flex:1;min-width:200px"><strong>${esc(r.item)}</strong><br>
              <span style="font-size:12.5px;color:var(--text-faint)">${r.market.n} comps · ${money(r.market.p25)}–${money(r.market.p75)}</span></span>
            <span style="text-align:right;white-space:nowrap">
              Median <strong>${money(r.market.median)}</strong>
              <span style="color:${trend >= 0 ? "var(--pos)" : "var(--neg)"};font-weight:700">&nbsp;${trend >= 0 ? "▲" : "▼"} ${Math.abs(trend)}%</span><br>
              <button class="btn btn-ghost btn-sm" onclick="removeWatch(${i}, '${mountId}')">Remove</button>
            </span>
          </div>`;
        }).join("")}
      </div>
      <div class="evidence">Medians refresh from the latest comp pull. Trend compares against the prior 90-day window.</div>
    </div>`;
}

/* ============================================================
   Flip Tracker — real margin on logged flips (localStorage).
   ============================================================ */

function getFlips() {
  try { return JSON.parse(localStorage.getItem("flipiz_flips") || "[]"); } catch (e) { return []; }
}

function addFlip(item, buy, sold, mountId) {
  if (!item || !(Number(buy) > 0)) return;
  const flips = getFlips();
  flips.unshift({ item: item.trim(), buy: +Number(buy).toFixed(2),
                  sold: Number(sold) > 0 ? +Number(sold).toFixed(2) : null,
                  ts: Date.now() });
  localStorage.setItem("flipiz_flips", JSON.stringify(flips.slice(0, 50)));
  renderFlips(mountId);
}

function sellFlip(i, sold, mountId) {
  const flips = getFlips();
  if (flips[i] && Number(sold) > 0) { flips[i].sold = +Number(sold).toFixed(2); }
  localStorage.setItem("flipiz_flips", JSON.stringify(flips));
  renderFlips(mountId);
}

function removeFlip(i, mountId) {
  const flips = getFlips(); flips.splice(i, 1);
  localStorage.setItem("flipiz_flips", JSON.stringify(flips));
  renderFlips(mountId);
}

function renderFlips(mountId) {
  const mount = document.getElementById(mountId);
  if (!mount) return;
  const flips = getFlips();
  if (!flips.length) {
    mount.innerHTML = `<div class="panel"><div class="points"><div class="point neu-bar">
      No flips logged yet. Add what you bought above — sale price can come later.</div></div></div>`;
    return;
  }
  const FEE = 0.136, SHIP_NOTE = "13.6% platform fee assumed";
  let invested = 0, revenue = 0, realized = 0, open = 0;
  const rows = flips.map((f, i) => {
    invested += f.buy;
    let line;
    if (f.sold != null) {
      const net = f.sold * (1 - FEE);
      const p = net - f.buy;
      revenue += f.sold; realized += p;
      line = `Sold ${money(f.sold)} → net ${money(net)} ·
        <span style="color:${p >= 0 ? "var(--pos)" : "var(--neg)"};font-weight:700">${p >= 0 ? "+" : "−"}${money(Math.abs(p))}</span>`;
    } else {
      open++;
      line = `<input type="number" placeholder="Sold for…" style="width:90px;padding:5px 8px;border-radius:8px;border:1px solid var(--border-2);background:var(--bg-2);color:var(--text)"
        onkeydown="if(event.key==='Enter')sellFlip(${i}, this.value, '${mountId}')" aria-label="Sale price for ${esc(f.item)}">
        <span style="font-size:12px;color:var(--text-faint)">↵</span>`;
    }
    return `
      <div class="point ${f.sold != null ? (f.sold * (1 - FEE) - f.buy >= 0 ? "pos-bar" : "") : "neu-bar"}"
           style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center">
        <span style="flex:1;min-width:180px"><strong>${esc(f.item)}</strong><br>
          <span style="font-size:12.5px;color:var(--text-faint)">Bought ${money(f.buy)} · ${new Date(f.ts).toLocaleDateString()}</span></span>
        <span style="text-align:right;white-space:nowrap">${line}
          <button class="btn btn-ghost btn-sm" onclick="removeFlip(${i}, '${mountId}')" aria-label="Remove ${esc(f.item)}">×</button></span>
      </div>`;
  }).join("");
  mount.innerHTML = `
    <div class="numbers" style="margin-bottom:18px">
      <div class="num"><div class="k">Invested</div><div class="v">${money(invested)}</div></div>
      <div class="num"><div class="k">Revenue</div><div class="v">${money(revenue)}</div></div>
      <div class="num"><div class="k">Realized P/L</div>
        <div class="v ${realized >= 0 ? "up" : "down"}">${realized >= 0 ? "+" : "−"}${money(Math.abs(realized))}</div></div>
      <div class="num"><div class="k">Still open</div><div class="v">${open}</div></div>
    </div>
    <div class="panel"><div class="points">${rows}</div>
    <div class="evidence">Real margin, not your guess — ${SHIP_NOTE} on sales. Shipping not deducted; add it to your buy cost for exact numbers.</div></div>`;
}
