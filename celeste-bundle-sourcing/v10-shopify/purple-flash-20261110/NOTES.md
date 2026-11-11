# The V10 PDP flashed the purple store shell on every load - fixed 2026-11-10

## Cause

`layout/theme.liquid` suppresses the base theme's header group and lavender body BEFORE
first paint, with `<style id="hl-first-paint">`. It only does that when `hl_shell` is true,
and `hl_shell` was driven by a hardcoded list of template SUFFIXES on line 73:

    hl_templates = '...,square-hero,square-hero-v2,square-hero-v3'

`square-hero-v10` was never added. So on the V10 PDP the guard was never emitted, and the
purple announcement bar, the Celeste script-logo header and the #F4F1F8 lavender body
painted until the browser had parsed **1.75 MB** of HTML and reached the in-section CSS that
hides them. On a phone that is seconds.

Proven, not reasoned. Same page type, same markup, one difference:

    V3  PDP raw HTML : <style id="hl-first-paint">  PRESENT
    V10 PDP raw HTML : <style id="hl-first-paint">  ABSENT

## Fix

1. `square-hero-v10` added to the named list - fixes the reported page.
2. Any suffix CONTAINING `square-hero` now sets `hl_shell` as well, so a future v11 or v12
   is covered the day its template is created instead of flashing until someone notices.

The second part is the point. The file's own comment already records this list going stale
as what broke six page types in September 2026 - the home page, search results, /pages/*,
/policies/*, the blog and the 404 all rendered the lavender shell. A list only ever covers
what someone remembered to add. Matching the family by shape does not rot.

## Verified at first paint, on a throttled connection

Network throttled to 300-400 kbps / 150-200ms to widen the flash window:

                   guard   header-group   height   body
    V10  at body    True    display:none     0      #FFFFFF
    V3   at body    True    display:none     0      #FFFFFF   (control)

V10 is now identical to V3. `after-throttled-load.png` is the first ~3s of a throttled V10
load: white throughout, never purple.

Hash: layout/theme.liquid 11b46f02 -> a71b4461. Read-back matched.

## Three siblings have the SAME gap - deliberately not changed

A sweep of every product template found four uncovered templates that render Halara chrome.
V10 is fixed; these three are not:

    best-seller-clone
    tc-pack
    tc-pack-working-copy

They were left alone on purpose. Being in `hl_templates` ALSO applies the `hl-no-klaviyo`
block, which hides Klaviyo forms on mobile - so adding them would quietly change a marketing
surface that was not asked about. Ask before adding them.
