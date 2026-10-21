# $10,000 staged test plan

Planning proposal only. Budget is a ceiling, not an instruction to spend everything. No campaigns or paid generations have been started.

Only A01 has advanced to the detailed [30-second production workflow](a01-production-v2/index.html). The other nine concepts and the staged exploration allocations below remain unchanged; they are not instructions to produce or launch everything now. A01 version 2 replaces the original A01 timing and script.

## Unit economics from the owner's inputs

| Per BOGO order | Amount / basis |
|---|---|
| Merchandise revenue | $49.95 |
| Two garments | $17.98 = 2 × $8.99 |
| Payment fees | $1.74855 = 2.9% × $49.95 + $0.30; calculator assumption, not a newly verified processor contract |
| Returns/refunds allowance | $2.00 per order, provided by owner |
| Shipping/fulfillment | $0, confirmed by owner |
| AutoDS purchase-tax allowance | $2.00 per two-pair order, provisional estimate separate from the $2 returns allowance |
| Contribution before ads | $26.22145, displayed as $26.22 |
| Break-even CPA | $26.22 before fixed overhead, production costs and any other missing costs |
| Break-even merchandise ROAS | About 1.90493, displayed as 1.90 |
| CPA for $10 contribution after ads | At most $16.22145; corresponding ROAS about 3.07926 |
| Proposed initial working target | 3.0 ROAS / $16.65 CPA |
| Contribution after ads at 3.0 | $9.57145 per order after the stated variable costs and allowances; not accounting profit and below a $10 contribution target |

The $30.22 / 1.65 figures in the screenshot predate the $2 returns reserve; the later $28.22 / 1.77 figures still excluded purchase tax. Both are superseded by this provisional tax-inclusive plan. Customer-collected sales tax is not merchandise revenue. Supplier purchase tax is a cost. Include both pairs even though one is free. Separate production costs and fixed overhead when assessing overall profitability.

The read-only [AutoDS audit](a01-production-v2/autods-cost-audit.json) opened one historical two-unit $17.98 purchase with $1.58 labeled Taxes. Seven comparable historical customer single-pair rows at $8.99 displayed Fee/Tax of $0.81–$0.98; these were not all separately itemized. Two rows belonging to the same historical order are not independent customer orders. The owner test order is excluded from the comparable customer summary and performance metrics. These records are not a completed current $49.95 BOGO cohort, and the historical supplier child differs from the current anchor. The rounded $2 allowance is provisional; actual tax varies with purchase/jurisdiction and must be reconciled against launch orders.

With actual supplier purchase tax **T**, contribution before ads is **$28.22145 − T**. Break-even merchandise ROAS is **$49.95 ÷ ($28.22145 − T)**. The AutoDS 3% Fees field is a profit-model field, not evidence of another charge; do not add it to the existing 2.9% + $0.30 payment-fee assumption. Free shipping, free 30-day returns and the 100% money-back guarantee are owner-confirmed customer terms. The $2 return allowance remains a planning estimate, not proof the actual cost of those terms will be $2.

The 3.0 working ROAS target is an economic target, not a forecast. If the required outcome is at least $10 contribution per order after ads, use the stricter $16.22 CPA / approximately 3.08 ROAS threshold under the current allowances.

## Budget releases

| Stage | Maximum allocation | What it answers |
|---|---:|---|
| 1. Screen the first three concepts | $1,800; up to $600 each for A01, A02, A09 | Which execution best communicates this one appeal and produces qualified purchases? Same destination, offer, initial character and garment. |
| 2. Controlled hook comparison | $1,200; up to $600 each for the selected body with its control hook and one new hook | Does the opening improve purchase response with the rest held constant? This is the cleanest causal creative comparison. |
| 3. Challenger bank | $2,100; up to $300 each for A03–A08 and A10 | Explore seven additional executions. A08 runs only if a sufficient warm audience exists, with separate reporting; otherwise defer its $300. |
| 4. Confirmation and cautious expansion | $3,900 held until earlier economics support it | Recheck the strongest execution at more delivery, then change casting/occasion one at a time. Do not spend this by default. |
| 5. Production/retest reserve | $1,000 | Generation/finishing costs or a documented retest. If production is separately funded, retain this as reserve rather than silently increasing spend. |
| Total ceiling | $10,000 | Up to $9,000 paid media plus $1,000 held reserve. |

Do not run all ten equally and immediately. Stage 1 is concept screening with several creative differences; it does not identify which isolated component caused performance. Stage 2 changes only the hook. More than one format within the same angle protects against rejecting the underlying desire because one video was weak. It still does not prove this angle beats an alternative desire.

## Measurement and decision rules to agree before launch

Primary commercial read: purchase CPA and contribution after ads, using reconciled non-test orders and their actual merchandise revenue. Use platform ROAS consistently within one documented attribution window; reconcile against store orders rather than adding or treating platform and Shopify figures as identical. Label retargeting separately. Exclude CelesteQAbot and owner traffic in The Bronx from store session metrics. Keep generated draft views and test orders out of the commercial read.

Secondary diagnostics: first-three-second retention, average watch time, outbound click-through rate, landing-page-view rate, add-to-cart, checkout and purchase conversion. Do not promote an ad on watch time alone. Guardrails: returns/refunds, fit/opacity complaints, cancellations, gross-to-net revenue and option/checkout failures.

Proposed operational rules, requiring no spend now:

1. A broken destination, inaccurate garment, incorrect two-pair total or mismatch with the confirmed free-shipping/returns/guarantee terms stops the affected ad before more traffic. Fix the underlying issue; do not infer creative failure.
2. If a cell spends roughly three target CPAs with no purchases (about $50 at the $16.65 target), pause for a funnel check after the chosen conversion-reporting lag. This is a loss-control trigger, not a statistical loser declaration. Do not keep spending toward $600 simply because it was allocated.
3. Treat fewer than ten purchases as directional. Even ten or thirty purchases is not automatic statistical certainty. A full decision needs a mature measurement window, current attribution data and the uncertainty of the purchase-rate estimate.
4. Spend between the target CPA and break-even CPA can produce some contribution, but does not meet the target. Diagnose before expanding. Above break-even, do not scale on attractive engagement metrics.
5. Release Stage 4 only when the strongest candidate repeats acceptable CPA/contribution across a complete planned observation window and return/fit signals do not reveal a broken promise. Owner remains the business decision maker.

Suggested initial observation window: at least seven calendar days covering normal weekday/weekend behavior, plus the chosen reporting lag, unless a technical or risk stop applies. Do not interpret day-one rankings as winners. Record any interruption or material delivery change.

## Formal inference remains a separate step

For a controlled hook test, predeclare one comparison, fixed creative hashes, a stable destination, attribution window, audience allocation, current purchase-rate baseline and a minimum improvement worth acting on. Proposed statistical defaults are two-sided alpha .05 and 80% power, with a practical lift threshold chosen before viewing results. A 20% relative purchase-rate lift is a planning candidate, not an evidence-based requirement. Calculate required exposures once the baseline and allocation are known; spend alone does not determine statistical power.

The old account snapshot covers different offers/products and an earlier period. It is not a valid current baseline for this exact BOGO creative test. Do not turn an old 1.29% store CVR or a prior ad's ROAS into a prediction. No formal sample-size claim is made here. If the required sample exceeds the budget, call the result exploratory rather than lowering the standard after seeing it.

The ten-concept screen is exploratory and involves multiple comparisons. Any apparent winner needs confirmation, not ten unadjusted significance tests. In the subsequent one-hook A/B test, use randomized platform allocation if available, fixed-horizon analysis and no repeated early significance peeking. Retain control/candidate files and exact landing-page version. If either changes, start a new test record.

## Learn from purchases and returns

For future authorized post-purchase research, collect the main reason chosen (appearance, feel, pockets, offer or another reason), prior concern, fit outcome and return reason. Do not contact buyers from this planning task. Report responses as a biased respondent sample, not population prevalence. If buyers repeatedly choose softness while shaping disappoints, revisit comfort-first rather than producing more aggressive shaping claims.
