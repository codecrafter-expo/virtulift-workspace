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
This permission applies only to that destination and that imported tab; this source
project remains Preview only. Preserve the destination's other tabs and assets.
The owner also requested complete companion copy. Use `copy-policy.json` to fill
missing primary text, headline and description; preserve saved copy, original text,
historical offers, and review flags. Run the copy and sync regression tests.

Use scripts/auto-sync.py for unattended refreshes. The owner requested automatic updates from Codex regeneration sessions. Read sessions and source manifests to discover new saved batches, adding a source adapter when provenance is clear. Never publish raw conversations, alter source media, generate new ads, or message another task. Preserve original-to-regeneration associations, all previous revisions and review flags. Run the sync tests after changing the runner. Unknown or ambiguous associations must stay unpublished until resolved. No-change runs should stay quiet. Only the exact preview alias recorded as owner-authorized in auto-sync.json may be updated, after independent Preview verification; null means no alias permission has been granted.
