# Workspace instructions

## Push finished work to GitHub at the end of each build

When a workflow, script, fix or build-out reaches a working state, commit and push it
without being asked. Do not let finished work sit only on this disk — that is how 40
commits ended up unpushed.

Sequence, every time:

1. `git status --porcelain` to see the real scope. Never `git add -A` blindly in a
   project you have not just inspected.
2. **Secret scan before staging.** Confirm nothing matching `.env`, `*.pem`, `*.key`,
   `*token*.json`, `credentials*.json` is in the staged set. The root `.gitignore` is an
   allowlist and should catch it, but verify rather than trust.
3. Commit with a message that says what changed and why — the project, the surface
   touched, and the outcome. Not "update".
4. Push to the current branch's upstream.
5. State in the response what was pushed and to which repo.

## Pushing is not publishing

Pushing to a private GitHub repo is a backup action and needs no approval.
It is **not** the same as publishing to a live surface. The standing orders still hold in
full: never publish a Celeste theme, Klaviyo flow, Meta campaign or storefront change
live without explicit approval. A commit is safe; a publish is gated.

## Repo layout

This directory is one repo (`main`). Six projects are separate repos with their own
history and remotes:

`BrandSearch-pipeline` · `celeste-capture-suite` · `celeste-pdp-rebuild` ·
`celeste-theme-v1-0-0-2` · `pdp-decision-study` · `ultrasculpt-pdp`

When work lands in one of those, commit and push **inside that folder** — it has its own
remote. Work anywhere else belongs to the root repo. See `README.md` for the full index.

## Adding a project to version control

New top-level folders are ignored by default. To track one, add an `!/folder-name/` line
to the allowlist section of `.gitignore` and add a row to `README.md`. Never weaken the
hard-deny block at the bottom of `.gitignore` to make something track.

## Never relocate a project folder

Scripts, scheduled jobs and memory notes reference absolute Desktop paths. Organization
is logical — the README index and `.gitignore` — never by moving directories.
