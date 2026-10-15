# Celeste ad library

Next.js App Router, TypeScript, Tailwind. No database. Source records are imported from the existing local creative sessions by scripts/sync-library.py. Never edit the original research or generated assets through this app.

Match the user's recreation-v2/GALLERY.html layout: warm background, white rounded articles, original and regeneration side by side, original and adapted copy below, prompt disclosure, source and observed runtime. Keep historical offers, missing outputs and review status explicit.

## Vercel

The user explicitly requested a NEW Vercel project and a PREVIEW only. This project is now linked; do not relink. Build locally first, then use vercel deploy --yes --target=preview and verify the returned target. The first deployment of an empty Vercel project can be automatically classified as production despite the preview flag; do not assume the flag alone guarantees preview. The CLI does not support --skip-domain for previews. Never deploy production, promote or alias without explicit user approval. Do not change credentials, teams or environment variables. Never delete projects or unrelated deployments. Never print or persist tokens.

Disable Git-triggered deployment in vercel.json so the required GitHub backup cannot publish a production deployment. Verify deployment target after deployment.

Commit and push finished code in the parent workspace repo. Stage only inspected task files; preserve all other workspace changes. Media stays ignored under the workspace rules and is included directly in preview uploads. JSON records and the importer preserve reproducibility from source assets.

## Scheduled refresh

On October 14, 2026 the owner additionally authorized automatic publication of the
Foreplay Static Winners tab to the existing `leggings-ad-library` production site.
`scripts/auto-sync.py` invokes that sibling's guarded `scripts/auto-sync-foreplay.py`
after a successful source refresh, and retries it even when the source is unchanged.
The owner subsequently authorized individually matched copy variations in both
Foreplay Static Winners and the Workflow tab. The exact additional deployment
scope is `workflow.js`, `workflow.css` and `data/workflow-copy-variations.json`.
This source project remains Preview only. Preserve every other destination file,
including `data/workflow.json`, workflow media, app.js and index.html.
The owner revised the companion-copy rules on October 14, 2026. Use the reviewed
per-ad `copy-policy.json` for every current adaptation, revision and carousel card.
Preserve original wording, emojis, line breaks, spacing and Unicode emphasis as
closely as possible; translate non-English copy into English. Contextually adapt
incompatible products, patterns, audiences and offer mechanics to UltraSculpt;
replace competitor brands with Celeste L’Amour and competitor URLs with the verified
UltraSculpt product URL in dedicated shopping CTAs; remove raw links embedded
in hooks or prose where they disrupt reading. Every current headline MUST be offer-focused; default to: `Buy 1, Get 1 Free · 2 pairs $49.95 · Free shipping`.
Never prefix it with the product, brand, unrelated benefit or testimonial. Preserve
offer emojis and Unicode bold styling. The owner specifically approved keeping
`BESTSELLER IS BACK IN STOCK ✨` before the offer for hero-07, and the styled
`💥 Buy 1, Get 1 Free` approach for fb-09 and similar offer-led headlines.
These later owner instructions supersede blanket source-headline preservation.
Descriptions are ONLY credibility or social proof, NEVER offers, prices or shipping.
Use the owner-supplied product credibility: `4.6★ · 10,837 reviews · 30-day returns`.
Keep the checkout rating of 4.8 / 22,104 reviews / 500K+ purchases separate from
the product-specific rating; never blend these counts.
At the owner's request retain existing source testimonials/proof without adding
flags. Do not invent new proof. When source primary text is absent, retain the reviewed companion draft and its
explicit provenance; do not call it source copy. All current descriptions use the
owner-supplied product credibility above. Original research,
archived offers, media and existing review flags remain unchanged. New images inherit
reviewed copy. New or changed source copy requires review and a policy entry before
publication; do not fall back to old session copy. Run copy and sync regression tests.

## Cross-ad copy variations

Use `copy-variations-policy.json` for individually reviewed source-ad selections.
Each Foreplay ad and carousel card has its existing adaptation plus four OTHER
ads' primary texts. Each workflow render has five individually matched options.
Reuse current reviewed Foreplay primary text verbatim (emojis and spacing included).
Offer-only headlines may vary wording, including short BOGO or two-pair-price
headlines; descriptions vary presentation of the same owner-supplied product proof.
Do not invent discount percentages. Keep existing main adaptations unchanged.
Both sections use default-closed native details titled `Ad Copy Variation`:
above Edit prompt in Foreplay, below Reference assets used in Workflow.
New ads/cards and changed workflow renders require individual matching, not a
generic fallback. Existing source-copy updates flow into selected variations on
sync. Run `scripts/test-copy-variations.py` and rebuild workflow copy before deploy.

Use scripts/auto-sync.py for unattended refreshes. The owner requested automatic updates from Codex regeneration sessions. Read sessions and source manifests to discover new saved batches, adding a source adapter when provenance is clear. Never publish raw conversations, alter source media, generate new ads, or message another task. Preserve original-to-regeneration associations, all previous revisions and review flags. Run the sync tests after changing the runner. Unknown or ambiguous associations must stay unpublished until resolved. No-change runs should stay quiet. Only the exact preview alias recorded as owner-authorized in auto-sync.json may be updated, after independent Preview verification; null means no alias permission has been granted.
