# TikTok Shop — Seller + Creator Automation Architecture

**Goal:** A seller account creates & lists products; a creator account posts *shoppable* videos (product-tagged) that drive sales; orders and commissions are tracked on both sides. This doc maps the actors, authorization, endpoints, and the MCP tool surface that wraps them.

**Status:** design spec (pre-build). Version tags (e.g. `202309`) are TikTok Shop API versions, current as of 2026-07.
**Base URL:** `https://open-api.tiktokglobalshop.com`
**Docs root:** https://partner.tiktokshop.com/docv2

---

## 0. Critical disambiguation — two different "TikTok APIs"

You are already using #1. This project is #2. They do not share auth, tokens, or endpoints.

| | **TikTok for Developers** (what Postiz/Login Kit uses) | **TikTok Shop Partner API** (this project) |
|---|---|---|
| Purpose | Post normal videos to a TikTok account | Commerce: products, orders, affiliate, **shoppable** video |
| Auth | TikTok Login Kit OAuth | TikTok Shop app OAuth (seller/creator/partner) |
| "Post video" | Content Posting API — **no product tags** | Post Shoppable Video — **product anchor required** |
| Host | `open.tiktokapis.com` | `open-api.tiktokglobalshop.com` |

➡️ **Consequence:** Your existing Content Posting API pipeline (RunPod → generated clip → Postiz → TikTok) publishes *non-shoppable* videos. To attach a product anchor, the clip must be posted through the **Shop Partner creator API** instead — a separate authorization and a separate posting path. The video *file* your pipeline produces is reusable; the *publish step* changes.

---

## 1. Actors

| Actor | Who | Auth token | Role in this system |
|---|---|---|---|
| **Seller** | Your merchant account | Seller access token | Create/list products; enroll products into affiliate collaborations; fulfill orders |
| **Creator** | The "sub-account" that posts | **Creator** access token | Discover collaborated products; post shoppable videos; earn commission |
| **Partner (you)** | Your dev app / agency | Partner access token *(optional)* | Only needed if you act as a TAP (matchmaker) running Partner Campaigns |
| **Buyer** | TikTok user | — | Watches video, taps anchor, purchases in-app |

The seller and creator are **two separate authorizations to your app**. There is no "seller sub-account" API — the creator is an independent TikTok Shop Creator Affiliate who authorizes your app with a creator token.

---

## 2. Authorization & token model

### 2.1 Entity tags → token + cipher (the rule that governs every call)

| Entity tag | Token | Extra identifier | Used for |
|---|---|---|---|
| `Seller` | seller token | — | seller-wide / cross-shop (Get Authorized Shops, global products) |
| `Shop` | seller token | **`shop_cipher`** | one shop's products/orders — **Create Product lives here** |
| `Creator` | **creator token** | — | showcase, affiliate orders, **shoppable video** |
| `Account` | partner token | — | partner account-level (TAP) |
| `Asset` | partner token | `category_asset_cipher` | partner campaign assets (TAP) |

> Choose the token by the endpoint's **entity tag**, never by the URL path. A seller token cannot call creator endpoints and vice-versa.

### 2.2 Token lifecycle (per actor)
1. Actor opens your **authorization link** (or installs your public app from Seller Center App Store).
2. Redirect returns `auth_code` → exchange for `access_token` + `refresh_token`.
3. Seller only: call **Get Authorized Shops** → store each `shop_cipher`.
4. Every request is **signed** (`app_key`, `sign` = HMAC-SHA256, `timestamp`) — see *Sign your API request*.
5. Refresh before expiry. Subscribe to **Upcoming authorization expiration** (fires ~30 days out) and **Seller deauthorization** webhooks.

Docs: Seller authorization guide · Creator authorization guide · Authorization overview `202407` · API entity tags · Access scope.

### 2.3 Scopes (minimum set)
- Seller/product: `seller.product.write`, `seller.product.read`, and listing prerequisite/category scopes.
- Affiliate seller: affiliate collaboration + order scopes.
- Creator: `creator.video.write` (**required** to post shoppable video), plus showcase/collaboration/order scopes, and `Read Creator Affiliate Collaborations` (**required** to receive webhook (17) Shoppable content posting).

> Exact scope strings come from *Access scope*; confirm before app submission — scopes are locked at the app level in Partner Center and must be echoed in the token request.

---

## 3. End-to-end flow (the seller↔creator glue)

The non-obvious part: a creator can only tag a product they have an **affiliate relationship** with. So the seller must enroll the product into an **Open** or **Target Collaboration** (with a commission) before the creator's post will succeed.

```mermaid
sequenceDiagram
    participant S as Seller (seller token + shop_cipher)
    participant TT as TikTok Shop
    participant C as Creator (creator token)
    participant B as Buyer

    Note over S,TT: A. List product
    S->>TT: Recommend Category → Get Attributes/Rules
    S->>TT: Upload Product Image
    S->>TT: Check Product Listing (dry run)
    S->>TT: Create Product (draft/live)
    TT-->>S: Product webhook: Pending → Activate
    S->>TT: Activate Product / Update Price / Inventory

    Note over S,TT: B. Make it promotable (the glue)
    S->>TT: Create Open Collaboration (or Target) + commission
    opt Target
        S->>TT: Search Creator on Marketplace → invite (IM)
    end

    Note over C,TT: C. Creator posts shoppable video
    C->>TT: Get Shop Products / Search Open Collaboration Product
    C->>TT: Add Showcase Products
    C->>TT: Upload Shoppable Video File (your RunPod clip)
    C->>TT: Precheck Video Content → Get Precheck Result
    C->>TT: Post Shoppable Video (video_info + product_link_info)
    TT-->>C: Get Shoppable Video Status → live

    Note over B,TT: D. Sale + attribution
    B->>TT: Watch → tap anchor → buy in-app
    S->>TT: Search Seller Affiliate Orders (fulfill)
    C->>TT: Search Creator Affiliate Orders (commission)
```

**Phase gates**
- A→B: product must reach `Activate` before it can be collaborated/tagged.
- B→C: product must be in a collaboration the creator can access, and the commission plan must be approved (else Post Shoppable Video fails `170001010`).
- C: precheck is effectively mandatory — it surfaces the ToS/age/risk gates before you burn a post against the frequency cap.

---

## 3.5 Posting paths — Official Account (self-sell) vs Affiliate Creator (API)

There are two ways a product-tagged video reaches TikTok, with very different requirements. **This is the decision that shapes the whole pipeline.**

| | **Official Account (self-sell)** | **Affiliate Creator (API)** |
|---|---|---|
| Who posts | Your own TikTok account, linked in **Seller Center → Linked TikTok Accounts → "Official Account"** | A TikTok Shop **Creator** (you-enrolled or external) |
| Follower gate | **None** — 0 followers OK (you're selling your *own* inventory, not affiliating) | Affiliate minimums (US 1K / SEA 5K, 18+) |
| Products taggable | Only your own shop's products | Products you hold an affiliate collaboration on |
| How you post | **Seller Center / TikTok app UI** (manual, or TikTok's native scheduler) | **`Post Shoppable Video 202603`** API — automatable |
| Automatable via Partner API? | **Not documented** — no seller/official-account shoppable-video POST endpoint exists in the API | **Yes** — but needs a creator token (`user_type=1`) |

**The catch for automation:** `Post Shoppable Video` is `affiliate_creator`-scoped and needs a **creator token**. The creator-authorization guide states the authorizing account must be *"a real TikTok Shop creator, not just a regular TikTok account"* and that a valid creator token returns `user_type=1`. So the zero-follower Official Account solves **selling** without a gate — but the *automated API post step* still routes through creator enrollment, which is where the follower minimum lives.

**Net:**
- Zero-follower selling, **manual/native-scheduler posting** → **Official Account**. No affiliate, no API for the post step. Simplest; matches the original plan.
- **Automated API posting** → creator token required (clear the US 1K bar on one account, or use external creators).
- **Open question — test empirically** (dev shop + API Testing Tool): whether a shop-linked Official Account can obtain a `user_type=1` token and call `Post Shoppable Video` *without* tripping the affiliate follower gate. Undocumented either way — verify before betting the pipeline on it.

Sub-accounts (**Seller Center → User Management**) are **staff permissions only** — UI, not API, and unrelated to posting.

**Marketing Accounts — the matrix / scale lever.** Beyond the single Official Account, a shop can link **up to 4 Marketing Accounts → 5 linked accounts total per shop** (confirmed: TSP Data Compass Playbook). Same rules as the Official Account: **no follower minimum** to bind or post (confirmed: TikTok Seller Center *Creator Eligibility Policy*), and they post shoppable videos of *your own* products → **Direct GMV** (LIVE + Video + Product Card), not affiliate GMV. This is the bounded "matrix account" play — spread AI-generated clips across 5 zero-follower accounts per shop. To scale past 5, **add more shops** (each gets its own 1 + 4). The Partner API can **read** their performance (`Get Shop Video Performance List / Overview 202409`, filter `LINKED_ACCOUNTS` = official + marketing) but **cannot post** for them — posting stays UI/app-side. A **Multi-login Matrix Console** exists (Partner Center) for managing many linked accounts.

⚠️ **Throughput cap to verify:** accounts under 5K followers appear limited to **~5 shoppable videos/week each** (documented for affiliate creators). If it also applies to Marketing/Official self-sell accounts, one shop's ceiling ≈ 5 accounts × ~5/week ≈ **~25 shoppable videos/week (~100/mo)**. Confirm before sizing the pipeline — this directly bounds the whole operation's output.

## 4. Endpoint inventory (building blocks)

### 4.1 Seller (Seller tag — seller token)
- Get Authorized Shops → `shop_cipher` · Get Active Shops `202309` · Get Seller Permissions `202309` · Get Shop Group `202601`

### 4.2 Products (Shop tag — seller token + `shop_cipher`)
- **Setup/read:** Check Listing Prerequisites `202312` · Get Categories `202309` · Recommend Category `202309` · Get Category Rules `202309` · Get Attributes `202309` · Get Brands `202309` · Create Custom Brands `202309`
- **Assets:** Upload Product Image `202309` · Upload Product File `202309`
- **Write:** Check Product Listing `202309` · Create Product `202309` · Edit Product `202509` · Partial Edit Product `202509`
- **Lifecycle:** Activate `202309` · Deactivate `202309` · Delete/Recover `202309`
- **Read/sales terms:** Get Product `202309` · Search Products `202502` · Update Price `202309` · Update Inventory `202309` · Inventory Search `202309`
- *(Cross-border variants: Create/Publish/Edit Global Product `202309` + Manufacturer/Responsible Person for EU.)*

### 4.3 Affiliate Seller (seller token) — **not available in UK/EU**
- Seller Search Creator on Marketplace `202508` · Get Marketplace Creator Performance `202508`
- Open Collab: Create `202412` · Search `202412` · Remove `202409` · Edit Settings/Sample Rules · Remove Creator From Open Collaboration `202508`
- Target Collab: Create `202508` · Update `202508` · Query Detail `202508` · Remove `202409` · Check/Cancel Conflicts `202605`
- IM: Create Conversation `202508` · Send IM Message `202412` · Get Conversation List / Messages / Unread `202412` · Upload Message Image `202511`
- Samples: Seller Search `202508` · Seller Review `202507` · Fulfillments `202409`
- Links & orders: Generate Affiliate Product Promotion Link `202405` · Generate Target Collaboration Link `202509` · Search Seller Affiliate Orders `202410`
- Reporting: Create Compass Offline Export Task / Get Task List / Download File `202603`

### 4.4 Affiliate Creator (creator token) — **not available in UK/EU**
- Profile: Get Creator Profile `202508`
- Showcase: Get `202405` · Add `202405` · Remove `202409` · Top `202409`
- Discover: Creator Search Open Collaboration Product `202405` · Get Open Collab Products By IDs `202509` · Search Creator Target Collaborations `202405`
- Samples: Search `202412` · Detail `202412` · Fulfillments `202409` · Applicable Sample Label `202412`
- Links & orders: Generate General Link `202505` · Generate Publisher Link `202504` · Search Creator Affiliate Orders `202410` · Search Affiliate Trace Orders `202505`
- **Shoppable video pipeline:**
  1. Upload Shoppable Video File `202505`
  2. Get Shop Products `202509`
  3. Precheck Video Content `202511`
  4. Get Shoppable Video Precheck Result `202601`
  5. **Post Shoppable Video `202603`** — `POST /affiliate_creator/202603/videos`, scope `creator.video.write`; body = `video_info{file_id,title,cover_uri,cover_timestamp_ms,music_id}` + `product_link_info{product_id,title≤30ch}`; returns `video.id`
  6. Get Shoppable Video Status `202509`
  7. Get Toko Product Mappers `202606` *(Indonesia market)*

---

## 5. MCP server design

### 5.1 Shape
- **One MCP server**, tools namespaced by actor: `seller_*`, `product_*`, `affiliate_seller_*`, `creator_*`, `auth_*`.
- **Credential store** keyed by actor+shop: `{app_key, app_secret}` (app-level) + per-actor `{access_token, refresh_token, expires_at}` + per-shop `{shop_cipher}`.
- **Middleware every tool shares:** request signing (HMAC-SHA256), auto token-refresh, region guard (block affiliate tools for UK/EU), typed error mapping (surface `170001xxx` gate reasons as readable errors).
- **Async model:** product create + video precheck are async → prefer webhooks over polling (see §5.4). Precheck results arrive via webhooks (55)/(59); a live product anchor is confirmed by webhook (17); poll `*_status` tools only as fallback.

### 5.2 Tool → endpoint map (MVP set)

| MCP tool | Actor / token | Wraps | Notes |
|---|---|---|---|
| `auth_exchange_token` | any | auth_code → tokens | store refresh_token |
| `auth_refresh_token` | any | refresh flow | called by middleware |
| `seller_get_authorized_shops` | seller | Get Authorized Shops | populates `shop_cipher` |
| `product_prepare` | seller+shop | Recommend Category → Rules → Attributes → Brands | one call, returns the required-field template |
| `product_upload_image` | seller+shop | Upload Product Image | returns CDN `uri` |
| `product_check` | seller+shop | Check Product Listing | dry-run validation |
| `product_create` | seller+shop | Create Product | draft or live |
| `product_activate` | seller+shop | Activate Product | after audit pass |
| `product_update_price` / `product_update_inventory` | seller+shop | Update Price / Inventory | |
| `product_search` / `product_get` | seller+shop | Search / Get Product | |
| `affiliate_seller_create_open_collab` | seller | Create Open Collaboration | sets commission → makes product promotable |
| `affiliate_seller_find_creators` | seller | Search Creator on Marketplace | for Target invites |
| `affiliate_seller_orders` | seller | Search Seller Affiliate Orders | |
| `creator_get_shop_products` | creator | Get Shop Products | products creator may tag |
| `creator_add_showcase` | creator | Add Showcase Products | |
| `creator_upload_video` | creator | Upload Shoppable Video File | feed it the RunPod clip |
| `creator_precheck_video` / `creator_get_precheck` | creator | Precheck + Result | gate check before posting |
| `creator_post_shoppable_video` | creator | Post Shoppable Video `202603` | the payoff call |
| `creator_get_video_status` | creator | Get Shoppable Video Status | |
| `creator_affiliate_orders` | creator | Search Creator Affiliate Orders | commission tracking |

### 5.3 Config sketch
```jsonc
{
  "app": { "app_key": "...", "app_secret": "...", "region": "US" },
  "seller": { "access_token": "...", "refresh_token": "...", "shops": [{ "id": "...", "cipher": "..." }] },
  "creator": { "access_token": "...", "refresh_token": "..." }
}
```

---

### 5.4 Webhooks (event-driven layer)

Wire these instead of polling. Each is an HTTP POST to your configured endpoint; subscribe per topic in Partner Center. Numbers = TikTok webhook `type`.

| # | Webhook | Fires when | Use in this system |
|---|---|---|---|
| 16 | Product creation | a product is created | confirm create accepted |
| 37 | Product audit status change | audit result ready | the `Pending → Activate/Failed` gate |
| 5 | Product status change | product status flips | catch platform deactivation / freeze |
| 55 / 59 | Video Precheck Result / Precheck Tasks Result | precheck completes | gate before Post Shoppable Video |
| **17** | **Shoppable content posting** | creator ADD/UPDATE/REMOVE product link on a video | **confirm anchor is live** (alt to polling status); needs `Read Creator Affiliate Collaborations` scope |
| 1 / 11 | Order status change / Cancellation | order lifecycle | fulfillment + reconciliation |
| 33 / 56 | New message / Sample Application status | affiliate-seller IM + samples | creator comms + sample approvals |
| 6 / 20 | Seller / Creator deauthorization | actor revokes the app | purge stored tokens |
| 7 | Upcoming authorization expiration | ~30 days pre-expiry | trigger token renewal |
| 35 | Tokopedia mirror status change | ID market mirror | only if selling in Indonesia |

Webhook **(17)** payload = `creator_open_id`, `product_id`, `event{type, scene:"VIDEO", content_id}`. The `content_id` is the video ID, so you can attribute a specific posted video to a specific product **without polling** `Get Shoppable Video Status`.

## 6. Constraints & gotchas

- **Region lockout:** all Affiliate APIs (seller *and* creator, incl. shoppable video) are **unavailable in UK & EU**. If your target market is UK/EU, the creator-shoppable-video half of this design does not exist yet.
- **Affiliate-creator eligibility applies to the *API* post path only (§3.5):** to post shoppable video *via the API* you need a creator token (`user_type=1`) from an account **enrolled as a TikTok Shop creator** — that's where the follower minimum sits (US 1K / SEA 5K, 18+, ≤3 violations), and there is **no API to onboard creators**. It does **not** gate selling your own products: a 0-follower **Official Account** can post shoppable videos of your own inventory via Seller Center / the TikTok app.
- **New-shop probation:** 100 product uploads/day; order caps 100 (individual)/200 (corporate)/day. Graduates to 1,000 uploads/day via account manager.
- **Everything is audited:** product create/edit and video post go through async review (`Pending → Activate/Failed`). Design for webhooks, not blocking waits.
- **Post Shoppable Video gates** (`170001xxx`): creator ToS/GKA/EU-data-share unsigned, age unverified, pay account missing, commission plan rejected, category unsupported, spam/risk control, **frequency cap** on EC short videos. Product-anchor `title` ≤30 chars, no emoji/punctuation.
- **Brand auth + category certs** block product listing for many categories.
- **Signing:** every request signed; clock skew breaks `sign` (use server time / the request `timestamp`).

---

## 7. Open decisions (needed before build)

1. **Target market?** (US / SEA vs UK/EU) — decides whether the creator/shoppable half is even available.
2. **Are you the creator, or recruiting external creators?** — decides whether you hold one creator token or need per-creator OAuth at scale.
3. **App type:** custom app (private, authorization-link only) vs public app (App Store listed, required for App Store install flow).
4. **Do you need the Partner/TAP layer** (commission-sharing middleman), or just direct seller↔creator collaborations?
5. **Catalog source of truth:** author products directly, or **sync from Shopify** (Products API is built for external-catalog sync; you have the Shopify MCP connected).

---

## 8. Suggested build phases

1. **Auth core** — app registration, sign util, token exchange/refresh, Get Authorized Shops, dev/test shop. *(Everything depends on this.)*
2. **Seller/product** — `product_prepare` → `product_create` → `product_activate`, driven by webhook status.
3. **Collaboration glue** — Create Open Collaboration + commission so products become promotable.
4. **Creator/shoppable** — creator OAuth, upload → precheck → post → status, fed by the RunPod clip.
5. **Attribution** — seller + creator affiliate order pulls; reconcile to commission.

> The value chain is only unlocked at phase 3–4; phases 1–2 are pure plumbing but gate everything.

## 9. Scaling to multiple shops (multi-tenant)

**The hard rule:** one seller entity = **one shop per market** (Seller API overview). A single local entity cannot open 5 shops in the same market. So "5 seller accounts" resolves to one of three legitimate shapes:

| Model | What it is | Legit? | Notes |
|---|---|---|---|
| **Multi-market, one entity** | 1 LLC, ≤1 shop per country (US, UK, SG, MY…) | ✅ | Affiliate dead in UK/EU; each market = own logistics/payout/KYC |
| **Multiple brands/entities** | N distinct LLCs + brands, each its own shop + 1 Official + 4 Marketing | ✅ *if genuinely separate* | The real multi-brand DTC scale path; 5× KYC/bank/tax overhead |
| **Agency / TSP** | Become a Partner; operate many *real* sellers' shops under authorization | ✅ | API + Multi-login Matrix Console built for this |

⚠️ **The line:** cloning one brand into near-identical shops to farm the per-shop posting cap = **associated-account multi-accounting**. TikTok links shops by shared entity/payout/device signals and bans the cluster. Durable scaling requires *genuine* separation (distinct entities, brands, banking, operations) — not disguises. Same failure mode as follower-buying.

**Throughput at scale** (assuming ~5 shoppable videos/week/account):
- 1 shop = 5 accounts ≈ **~100 videos/mo**
- 5 shops = 25 accounts ≈ **~500 videos/mo** → generation becomes the bottleneck, not posting

**Architecture changes — multi-tenant:**
- Credential store keyed per shop: `{entity, seller_token, refresh_token, shop_cipher, linked_accounts[≤5]}`
- **Per-linked-account posting queue** respecting the weekly cap (round-robin clips across accounts)
- Central **generation pool → router → per-account post → webhook (17) confirm → analytics rollup** (`Get Shop Video Performance 202409` aggregated across all `shop_cipher`s)
- Auth: N seller authorizations; a multi-market entity's shops surface as multiple ciphers from one `Get Authorized Shops`

**Real bottleneck is ops, not code:** 5 entities = 5× business registration, bank accounts, tax forms (1099-K each), phone/email, and logistics. Plan for that before the tech.

## 10. Multi-brand operating model (chosen scale path)

**Target:** 5 genuinely separate brands → 5 shops → **25 posting handles** (5 × [1 Official + 4 Marketing]). Assumed market: US.

### 10.1 Per-brand stack (repeat ×5)

| Layer | What | Notes |
|---|---|---|
| Legal entity | LLC (own EIN, registered agent) | Individual + SSN works for v1, but LLC = liability shield + cleaner separation |
| Banking | Dedicated business checking | Payout target; **separate per entity** — shared bank is an association signal |
| Brand | Distinct name, logo, niche, catalog, voice | **Different products per brand** — not the same SKUs cloned across shops |
| Shop | 1 TikTok Shop registration → 1 `shop_cipher` | One shop per entity per market (hard rule) |
| Posting | 1 Official + ≤4 Marketing binds | 5 zero-follower handles per brand |
| Fulfillment | Dropship / own inventory / FBT | Choose per brand; drives which API modules matter |
| Tax | 1099-K per entity | 5× filings |

### 10.2 "Genuinely separate" = the ban line
TikTok clusters and bans accounts that are one operation in disguise. Separation must be **real**, not masked:
- Distinct entities, EINs, bank accounts, addresses; distinct brands + product niches; brand-appropriate content (don't blast one clip to all 25 handles).
- **Do not** try to defeat account-linking with device/IP/identity tricks. If you need those, the brands aren't genuinely separate — and disguised clusters get actioned. Build 5 real micro-brands, not 5 sockpuppets. Genuine separation is what makes the model durable.

### 10.3 Multi-tenant architecture
- **Tenant = brand.** Registry: `tenants[] = {brand, entity, shop_cipher, seller_token, refresh_token, linked_accounts[≤5], fulfillment_mode}`.
- **Shared services:** generation pool (RunPod/fal), asset store, scheduler, analytics warehouse.
- **Per-tenant:** catalog sync, per-account posting queue (respect weekly cap), order/fulfillment handler, payout reconciliation.
- **Content router:** assigns clips → (brand, account) slots by cap availability + brand fit; round-robin within a brand's 5 handles.
- **Output = a ready-to-post queue** per handle (clip + caption + product link). Publish manually or via TikTok's native scheduler (self-sell has no API post path — unless the token test unlocks it).
- **Analytics rollup:** `Get Shop Video Performance 202409` per `shop_cipher` → one dashboard across all brands.

### 10.4 Phased rollout — do NOT launch 5 at once

| Phase | Scope | Exit gate |
|---|---|---|
| 0 — Validate | 1 entity, 1 shop, 1 Official (+1–2 Marketing) | List works; shoppable post works; 1 video converts; **2 unknowns settled** (API-post token, weekly cap); unit economics ≥ 0 |
| 1 — Saturate | Brand 1 full 5-account matrix | Repeatable content cadence; positive GMV per account |
| 2 — Replicate | Clone the *playbook* to brands 2–5, staggered | Add each new brand only when the prior is cash-flow positive |

**Rule:** add a brand only when the previous one pays for it. 5 unvalidated brands = 5× the burn.

### 10.5 Cost & effort (per brand, US, indicative)
- Entity: ~$50–500 state fee + registered agent ~$100–300/yr
- Bank: $0–15/mo · Generation: ~$100/mo (shared, allocated per brand)
- Fulfillment/inventory: model-dependent
- Onboarding: KYC review days–weeks, then binds + catalog setup
- ×5, **staggered and revenue-funded** — not upfront capital.
