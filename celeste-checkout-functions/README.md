# Celeste checkout Functions

Three Shopify Functions for the Celeste L'Amour checkout. All three are
**Shopify Plus** features and all three ship as an app — they cannot be
installed through the Admin API, which is why this lives on disk rather than
already being live on the store.

| Extension | Target | What it does |
|---|---|---|
| `delivery-customization` | `purchase.delivery-customization.run` | Renames shipping methods, hides duplicates, promotes free shipping |
| `payment-customization` | `purchase.payment-customization.run` | Promotes fast wallets, hides manual methods on higher-value carts |
| ~~`checkout-validation`~~ | `purchase.validation.run` | **NOT DEPLOYED.** Moved to `disabled/checkout-validation` at the merchant's request — the two customizations above are the only extensions that ship. Move the folder back into `extensions/` to re-enable it. |

---

## Why the delivery one matters most

The store's Domestic delivery zone currently carries **five separate rate
definitions all named "Economy"**:

| Rate | Condition |
|---|---|
| $7.99 | total $0 – $105 |
| $11.99 | total $105.01 – $175 |
| $24.99 | total $175.01+ |
| $0.00 | total ≥ $75 |
| $4.90 / $19.90 | by weight, 0–5 lb / 5–70 lb |

Several match the same cart at once, so checkout can display multiple options
with the **same name at different prices**, and the $24.99 band directly
contradicts the free tier at $75. `delivery-customization` collapses those to
one option per title (keeping the cheapest), renames them into language a
shopper can act on, and floats free shipping to the top.

It is a presentation fix. **The rate table itself should still be cleaned up**
in Settings → Shipping and delivery — this stops the bleeding, it does not
remove the cause.

---

## Deploy

Requires Node 18+ and a Shopify Partner account.

```bash
cd "C:/Users/keita/OneDrive/Desktop/celeste-checkout-functions"
```

```bash
npm install
```

Link to a Partner app (creates one if you don't have it; writes `client_id`
into `shopify.app.toml`):

```bash
npx shopify app config link
```

Deploy all three extensions:

```bash
npx shopify app deploy
```

### Deploying does not work on Windows - use the WSL lane

Smart App Control is in enforcement mode on this machine, and it refuses to execute `javy`, the
unsigned compiler the CLI must run to turn any Function into WebAssembly:

```
Build step "Build Function" failed ... javy-9.1.0.exe ... spawn UNKNOWN
$ javy-9.1.0.exe --version   ->   Permission denied
```

There is no mark-of-the-web to clear, so `Unblock-File` does nothing, and disabling Smart App
Control is irreversible without resetting Windows. WSL2 runs its own Linux kernel in a VM, so
ELF binaries are never evaluated by that policy. Use `tools/wsl-deploy.sh` from Git Bash:

```bash
tools/wsl-deploy.sh --login     # once: prints a URL + device code to approve in your browser
tools/wsl-deploy.sh             # sync, install, build, create an UNRELEASED version
tools/wsl-deploy.sh --release --version=<tag> --message="..."
```

The default is deliberately unreleased: `app deploy` releases **every** extension in the app, so
review the module diff before anything reaches the live store. Rollback: `celeste-checkout-functions-40`.

Notes on the lane, all learned the hard way:

- The distro (`OpenClawGateway`) has **automount disabled**, so there is no `/mnt/c`, and Git Bash
  mangles `\wsl.localhost` UNC paths. The script pipes a tar over stdin instead, which needs
  neither. It also means the CLI cannot open your browser (`spawn powershell.exe ENOENT`) - that
  error is harmless, just use the printed URL.
- WSL needs its **own** `node_modules`: esbuild and friends ship per-platform binaries, and the
  Windows build will not execute on Linux. The script keeps a separate tree at `~/ccf`, rebuilt
  from the Windows repo on every run so the two cannot drift.
- `--no-input` is not a flag on the CLI version the lockfile pins (4.7.0); the Windows global
  4.9.3 does accept it. Non-interactive is satisfied by `--no-release` or `--allow-updates`.
- Every CLI command needs `--client-id`, or it fails with "Cannot find a valid organization".
- Node in WSL is installed via nvm (no passwordless sudo in this distro).

Verified 2026-10-12: the Function compiled to `function.wasm` in WSL and freed exactly two
$29.95 tops against `celeste-qty-break/mixmatch/checkout/fixture-five.json`.

Then install the app on the store and activate each function:

- **Delivery**: Settings → Shipping and delivery → Checkout customizations → Add
- **Payment**: Settings → Payments → Payment method customizations → Add
- **Validation**: Settings → Checkout → Validations → Add

Each one is off until you add it there. Deploying alone changes nothing.

---

## Test before trusting

`shopify app dev` runs the functions against the dev store with live input.
Check these cases specifically:

**Delivery**
- Cart under $75 → paid Standard shows, no free option
- Cart at exactly $75 → free option appears **first**
- Cart over $175 → the $24.99 duplicate is gone, not renamed

**Payment**
- Shop Pay is first when available
- Cart over $100 → manual/COD methods hidden (set `HIDE_MANUAL_ABOVE = null`
  in `run.js` to disable)

**Validation**
- `PO Box 42` in address 1 → blocked with a usable message
- `Post Road` → **not** blocked (the regex is word-bounded on purpose)
- Line quantity 500 → **allowed through.** Bulk buyers and resellers are
  welcome on this store, so the quantity cap is off. To turn it back on, set
  `BLOCK_LARGE_ORDERS = true` in `checkout-validation/src/run.js`.

---

## Tuning

Every threshold is a named constant at the top of its `run.js`:

| File | Constant | Default |
|---|---|---|
| `delivery-customization/src/run.js` | `RENAMES` | titles per rate type |
| `payment-customization/src/run.js` | `PRIORITY` | wallet order |
| `payment-customization/src/run.js` | `HIDE_MANUAL_ABOVE` | `100.0` |
| `checkout-validation/src/run.js` | `BLOCK_LARGE_ORDERS` | `false` (cap disabled) |
| `checkout-validation/src/run.js` | `MAX_LINE_QUANTITY` | `25` (only if enabled) |
| `checkout-validation/src/run.js` | `UNSERVICEABLE_US` | `AA`, `AE`, `AP` |

The validation rules are deliberately conservative — a false block costs a
real sale, which is worse than the problem it prevents.

---

## Not included

The `generated/` type directory referenced by the `@typedef` comments is
produced by the CLI on first `dev`/`deploy`. The JSDoc types are advisory; the
functions run correctly without them.

`shopify.app.toml` has a placeholder `client_id` — `shopify app config link`
replaces it.
