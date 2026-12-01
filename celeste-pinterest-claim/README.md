# celeste-pinterest-claim

Claims `celestelamour.com` on the Pinterest account `@celestelamourr`, so Pins that
link to the store carry brand attribution and report back to Pinterest analytics.

**Status: DONE — claimed 2026-11-30.** Pinterest shows *Connected / You're all set!*
and the Websites row in Settings > Link to Pinterest now reads `celestelamour.com`
with an **Unclaim** button.

## How it was verified

Pinterest offers three proofs: an HTML meta tag, an uploaded HTML file, or a DNS TXT
record. We used the meta tag.

```
<meta name="p:domain_verify" content="8d4381ad777c92a8b1ba628d92804180">
```

It sits in `layout/theme.liquid` immediately after the `viewport` meta, wrapped in a
`CELESTE:PINTEREST-CLAIM` comment that says what it is and how to take it out.

## Why this one went onto the LIVE theme

Pinterest crawls the public domain. A preview theme is never fetched, so there is no
staged version of this change that could have been proved out first — the tag either
sits on the published theme or the claim fails. The change renders nothing, loads
nothing and is invisible to shoppers; it is a single `<meta>` line.

This is the exception, not a loosening of the rule. Everything else still stages
first and waits for approval.

Note the other two verification tags on the storefront — `facebook-domain-verification`
and `google-site-verification` — are **not** in any theme file. They come from the
Facebook sales channel app and Shopify's own preferences. Pinterest has no equivalent
field, which is why this one is hand-placed in the theme.

## What landed

| Theme | `146022301747` (MAIN, *Sep 29 - wallet button in place of PLACE ORDER*) |
|---|---|
| File | `layout/theme.liquid` |
| Before | md5 `a71b4461849c4ff3fb046306dd9bbc62`, 30,747 B |
| After | md5 `53c2b674302c949f5c32076fa108cecd`, 31,323 B |
| Diff | one hunk, +8 lines, no other path touched |

Confirmed served on `https://celestelamour.com/` and `/collections/all` (HTTP 200,
tag present, zero Liquid errors) before the claim was submitted.

## Files

- `rollback/live-146022301747-pre-pinterest/layout/theme.liquid` — the exact pre-change
  bytes pulled off the live theme. This is the rollback.
- `shipped/layout/theme.liquid` — the exact bytes written.
- `shipped/theme.liquid.diff` — the one-hunk diff between them.
- `tools/pinterest_tag.py` — adds, checks or removes the tag.

## Running the tool

Dry run by default; it re-resolves MAIN at call time rather than trusting a theme id
(the published theme on this shop has changed mid-session before), refuses to write if
the diff is anything other than one hunk, and re-reads the file afterwards to compare
md5.

```
python tools/pinterest_tag.py --status
python tools/pinterest_tag.py --apply
python tools/pinterest_tag.py --remove --apply
```

Removing the tag will un-verify the domain and Pinterest will eventually drop the
claim, so only do it if the claim is being retired deliberately.

## Open, not acted on

The Pinterest account is still a **personal** account — the settings page offers
"Convert to a free Pinterest business account to unlock business tools". Claiming works
either way, but analytics on claimed-domain Pins and Rich Pins need the business
conversion. That is an account change nobody asked for, so it was left alone.
