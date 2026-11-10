# V10 checkout app deployment audit

The active release was read on 2026-11-10: `delivery-dates-live-20261024`, version
`gid://shopify/Version/1180194701313`. It contains 18 modules: 14 extensions and
four app configuration modules. No deployment or release was performed by this audit.

Tracked project sources and app configuration match activation commit `2d506cd8`
except the concurrent V10 work in `celeste-b2g1f-per-product`. Retain every existing
extension directory and UID. A Shopify app version snapshots the complete local
extension set and app configuration; a partial project can remove omitted extensions.

Use `--config delivery-dates`. The similarly named
`shopify.app.celeste-checkout-functions.toml` changes app URL, embedding, scopes,
redirect URL and webhook API version relative to the active release. The default
README deployment command does not establish that the preserved config is selected.

After the function tests and compile pass, the root agent can stage an unreleased
version from the complete project directory:

```powershell
npx --no-install shopify app deploy --config delivery-dates --no-release --version v10-cart-20261110 --message 'Isolated V10 bundle discount; preserve existing checkout configuration and extensions'
```

This creates a remote version but does not activate it. Do not use `--allow-deletes`,
an extension-directory filter, or a project containing only the discount extension.

Read-only validation commands, from `celeste-checkout-functions`:

```powershell
npx --no-install shopify app versions list --config delivery-dates --json
node v10-validation/compare-app-versions.mjs --output active-version-baseline.json
node v10-validation/compare-app-versions.mjs --candidate-tag v10-cart-20261110 --output candidate-version-comparison.json
```

The comparison requests only `appVersionByTag` metadata through the installed CLI
client. It does not request app secrets or issue mutations. Saved configurations are
SHA-256 hashes per module and per key. Expected result: no added/removed modules,
no changed app configuration or other extensions, and only
`celeste-b2g1f-per-product` changed. Any other change returns exit code 2 and needs
inspection before release. Generated module IDs and script paths are not ignored.

The helper imports the current installed CLI chunk. If the CLI is upgraded, inspect
its exported client API and update the import before reuse; do not guess an export.
The existing local deploy manifest is not directly comparable to remote configs:
Shopify adds compiled metadata and transforms UI settings and extension-point fields.
Compare the two remote versions instead.

## Staged-version asset review

`v10-cart-20261110` (`gid://shopify/Version/1202916360193`) was subsequently staged
by the root agent. The strict comparison reported all 11 UI extensions because
Shopify placed unchanged assets under the new version's directory. The follow-up
`verify-ui-relocation.mjs` fetched active and candidate JavaScript from Shopify's
extension CDN: all 11 pairs have identical byte counts and SHA-256 hashes.
All UI configurations are identical after normalizing only the exact version-tag
segment in `script_path` and `compressed_script_path`, including their nested
locations in `extension_points`. Identity, targets, settings and bundle sizes
are unchanged. Evidence: `ui-asset-relocation-audit.json` (`passes: true`).

The strict report remains unmodified; its failure is explicitly resolved by this
separate byte comparison for UI assets. No corrective app version is required for
these path-only differences. This finding does not release the staged version or
replace functional validation of the changed B2G1 function.

References:
- https://shopify.dev/docs/apps/launch/deployment/deploy-app-versions
- https://shopify.dev/docs/apps/build/app-extensions/remove-app-extension

The earlier Shopify connector refusal concerned live theme-file writes. This audit
does not attempt those writes or an alternate route around that restriction.

## Staging result and release gate

Staged `v10-cart-20261110`, version `1202916360193`, on 2026-11-10. No modules
were added or removed. App configuration, delivery and payment Functions were
unchanged. The raw comparison reports UI asset-path differences because the
version tag is part of each CDN path. `ui-asset-relocation-audit.json` verifies
all 11 UI extensions by downloading both versions: every JavaScript file is
byte-identical, and configuration differs only by that exact version-directory
segment. The sole functional change is the isolated V10 discount branch.

The first activation request was rejected by automatic approval review because
production checkout pricing required explicit approval. The user subsequently
answered: "Approve V10 pricing activation". The same reviewed version was then
released successfully with `shopify app release --config delivery-dates --version
v10-cart-20261110 --allow-updates`. A separate `app versions list --json` read
confirmed version `1202916360193` ACTIVE and the prior version inactive. No
alternative route or deletion flag was used.

The rollback version is `delivery-dates-live-20261024`. Product V10 remains DRAFT, so a real storefront cart
request returned 422 (`Cannot find variant`). Function/unit/mock-browser checks
do not substitute for actual cart and checkout validation after publication.
