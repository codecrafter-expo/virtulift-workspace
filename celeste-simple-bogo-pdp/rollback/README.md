# Rolling the Simple BOGO PDP back off the live store

Went live 2026-10-14 ~16:51 ET on theme **146022301747** (the published one), on
the owner's explicit instruction. Two things changed on the store, and undoing
either one is enough to take the page back:

1. **The product points at the template.**
   `ultrasculpt-everyday-legging-b2g1f-49-95` had `templateSuffix` =
   **`buy-2-get-1-free`**; it is now `simple-bogo`. Setting it back restores the
   old page immediately and is the faster of the two.

2. **`layout/theme.liquid` gained six gated edits.**
   `live-layout-before-go-live-20261014.liquid` in this folder is the exact file
   that was on the live theme beforehand - restore it to undo them.

The 22 `sb-*` files (assets, sections, snippets, the template) were all NEW to
the live theme, so nothing of its own was overwritten by them and there is
nothing to restore. Left in place they render nowhere: every one of them is
reached only through `templates/product.simple-bogo.json`, which is reached only
by a product whose suffix is `simple-bogo`.

The six layout edits are each wrapped in `unless sb_page`, where `sb_page` is
true only for `template.suffix == 'simple-bogo'`. Verified after go-live that
another PDP and the home page still render the header group, the footer group
and the Halara bag router, and that no Simple BOGO markup leaks onto them.
