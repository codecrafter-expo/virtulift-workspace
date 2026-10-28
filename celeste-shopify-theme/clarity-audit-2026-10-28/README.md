# Clarity installation repair — 2026-10-28

- Store: celestelamour.com / 5k20rb-1r.myshopify.com.
- Published theme: 146022301747.
- Shopify-connected Clarity project: y6f0z6nimn, website https://celestelamour.com.
- Separate standalone project xblzdyhnmc showed Getting Started and disabled Recordings; it is not the Shopify-connected project.
- Existing recording filters were Yesterday + Smart events: Checkout. Cleared through Clarity UI; verified Last 3 days and no Checkout filter, with recording rows present.
- Cookies and Bot detection were both On; left unchanged.
- Published settings_data.json had Microsoft Clarity app embed 2567389343055140935 disabled=true.
- Enabled that existing embed in Shopify's code editor and saved. Admin API readback verified disabled=false and byte-for-byte equality to the original except this single boolean.
- Before/after snapshots included. Rollback only this block's disabled flag to true; do not overwrite unrelated future settings with the whole backup.
- No consent, masking, permissions, other apps, or theme publication changes.
- Runtime verification remains incomplete: CelesteQAbot-tagged HTTP requests failed with host resolution errors; escalated fetch returned local_rate_limited. No new recording was confirmed.
- Microsoft installation guide: https://learn.microsoft.com/en-us/clarity/third-party-integrations/shopify . Requires Clarity JS enabled and saved; allow a few hours for data to populate.

Existing historical recordings can be viewed in the connected project; sessions never captured cannot be restored by enabling the embed.
