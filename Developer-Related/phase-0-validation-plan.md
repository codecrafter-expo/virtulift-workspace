# Phase 0 — Single-Brand Validation Plan (Dropship)

**Companion to:** [tiktok-shop-mcp-architecture.md](tiktok-shop-mcp-architecture.md) (§10 chose the multi-brand path). This is the cheap experiment that de-risks it before you spend on 5 entities.
**Model:** dropship fulfillment · **Market:** US · **Date:** 2026-07

---

## Objective

Stand up **ONE brand** end-to-end for minimal cost/time and exit with a **go / iterate / no-go** decision backed by three proofs:
1. **Mechanics work** — register → list → post shoppable video → it goes live.
2. **Two technical unknowns settled** — (U1) can a 0-follower bound account post via API? (U2) real shoppable-videos/week cap?
3. **Dropship unit economics ≥ 0** — margin survives higher COGS + fulfillment SLAs.

**Guiding principle:** spend the minimum to learn the maximum. Do **not** form 5 LLCs, build multi-tenant software, or bind all 4 marketing accounts yet. Prove the *unit*.

---

## 1. Minimal setup

| Item | Phase-0 choice | Why |
|---|---|---|
| Entity | Individual seller (SSN) **or** one LLC | Individual is fine to validate; formalize to LLC before replicating |
| Bank | 1 checking account | Payout target |
| Supplier | 1 dropship supplier, **US fulfillment**, 1–3 SKUs | Must meet SLAs below — this is the dropship linchpin |
| Shop | 1 TikTok Shop US registration → `shop_cipher` | KYC review is the long pole (days–~2 wks) |
| Posting | 1 TikTok account bound as **Official** (0 followers); optionally +1 Marketing | Test single, then multi-account |
| Dev | 1 custom app + a **development shop** | For the API experiments without risking the live shop |

---

## 2. Dropship compliance gate (verified, TikTok Shop US)

**Good news: TikTok grades the *order*, not the inventory source.** Supplier-held / 3PL / self-held all pass — *if fulfillment performs*.

**Hard requirements:**
- Ship from the **US** (declared origin). **Overseas direct shipping is not permitted** for a US-positioned seller.
- Mark **"In Transit" within 2 business days**; **"Delivered" within 6 business days** (regular). Express = 3 business days, 95% on-time.
- **Valid tracking from TikTok-approved carriers** on every order.
- Handle returns inside the return window.

**Prohibited:** retail/marketplace arbitrage — e.g., buying from AliExpress/Amazon and shipping in their packaging. That's the one model that gets shut down.

➡️ **Phase-0 action:** confirm in writing that your supplier ships domestically within these SLAs with real tracking. If they can't, the brand fails before it starts — find a different supplier.

---

## 3. Experiment 1 — Can a 0-follower bound account post shoppable video via API?

*This is the single most valuable question in the whole project — it decides whether the pipeline is fully automated or ends in a manual post step.*

**Setup:** dev shop + bind the test account as Official (and/or Marketing).
**Test:** run the account through creator authorization (`shop.tiktok.com/alliance/creator/auth?app_key=…&state=…`) and check the token response.
**Then attempt:** `Upload Shoppable Video File` → `Precheck Video Content` → `Post Shoppable Video 202603`, tagging your own product.

| Outcome | Meaning |
|---|---|
| ✅ Token returns `user_type=1` **and** post succeeds | **API automation viable at 0 followers** — the whole pipeline can be hands-off. Best case. |
| ❌ No creator token, or post rejected (e.g. `170001002` permission, eligibility) | Self-sell posting is **manual / native scheduler**; API auto-post needs a creator account that cleared 1K |

**Record:** exact `user_type`, `granted_scopes`, and any `170001xxx` error codes.

---

## 4. Experiment 2 — Real shoppable-videos/week cap

**Test:** from ONE 0-follower Official account, post shoppable videos repeatedly (via whichever method worked in Exp 1) until blocked.
**Record:** how many succeeded within a rolling 7-day window before a cap/error, and the exact error message.
**Output:** the true per-account weekly ceiling → plug into throughput math (`accounts × cap × brands`). Confirms or replaces the "~5/week" assumption in the architecture doc.

---

## 5. Conversion proof

- List 1–3 dropship products (Activated).
- Post **5–15** shoppable videos (your RunPod/fal clips) from the Official (+ maybe 1 Marketing) account over ~2 weeks.
- Track the funnel: impressions → product clicks (**CTR**) → orders (**C_O**) → GMV, via `Get Shop Video Performance 202409` (`LINKED_ACCOUNTS`) + the Orders API.
- **Bar:** even 1–3 organic sales attributed to a video proves the loop closes. You're testing *whether it converts at all*, not scale.

---

## 6. Unit economics (dropship) — the go/no-go math

Dropship's risk is **margin**, not eligibility (COGS is higher than wholesale). Compute per order:

```
Sell price
  − supplier product cost (COGS)
  − supplier/US shipping (if not free)
  − TikTok Shop referral/commission fee (%)      [verify current US rate]
  − payment processing
  − est. return/refund rate
  − content cost per order  (videos-per-sale × ~$1.33/clip)
  − ad spend (organic = $0)
= contribution margin  → must be > 0
```

Also derive **videos-per-sale** from §5's funnel → tells you the content cost to acquire one order, and whether your ~$1.33/clip pipeline is cheap enough at the observed conversion rate.

---

## 7. Exit criteria → decision

- [ ] Supplier confirmed: US fulfillment, ships in-transit ≤2 biz days, valid tracking
- [ ] Seller registered; product listed & **Activated**
- [ ] Shoppable video posted & **live** (method documented: API or manual)
- [ ] **Exp 1 answered** — API post viable? (yes/no + evidence)
- [ ] **Exp 2 answered** — weekly cap number recorded
- [ ] ≥1 conversion attributed to a video
- [ ] Contribution margin ≥ 0 (or a clear path to it)

**Decision:** **GO** → replicate the proven playbook to LLC-based brands 2–5 (staggered, revenue-funded) · **ITERATE** → fix the failing input · **NO-GO** → the unit doesn't pay; don't multiply it.

---

## 8. Timeline (indicative)

| When | Work |
|---|---|
| Week 0 | Entity + bank + supplier vetting + TikTok Shop registration (KYC = long pole) |
| Week 1 | App + dev shop + **Experiment 1**; list products; start posting |
| Week 2 | **Experiment 2** (cap) + conversion data + unit economics → **decision** |

## 9. Cost to run Phase 0

Individual seller ~$0 (or 1 LLC ~$50–500) · bank $0 · test clips ~$50–100 · sample/test orders (small) → **low three figures total.** Cheap insurance before 5× spend.

## 10. Scope discipline — what Phase 0 is NOT

Not forming 5 LLCs. Not building the multi-tenant system. Not binding all 4 marketing accounts. Not optimizing content. **Prove one unit converts and settle the two unknowns — nothing more.**

---

### Sources (dropship policy)
- [TikTok Shop US — Fulfillment Policy](https://seller-us.tiktok.com/university/essay?knowledge_id=3995852763301633&lang=en)
- [TikTok Shop US — Customer Order Shipping Requirements](https://seller-us.tiktok.com/university/essay?knowledge_id=6837879804970754&lang=en)
- [TikTok Shop US — Seller Shipping: Overview and Services](https://seller-us.tiktok.com/university/essay?knowledge_id=8308896260065025&lang=en)
