// @ts-check
/**
 * Celeste payment customization
 * -----------------------------------------------------------------------------
 * Order of payment methods is a conversion lever: the first option carries a
 * large share of clicks. This promotes the wallets that complete fastest
 * (Shop Pay, then the other one-tap wallets), and optionally suppresses
 * high-friction or high-risk methods above a cart threshold.
 *
 * Everything here is presentation only - it cannot create or authorise a
 * payment method, just reorder and hide what the shop already offers.
 */

/**
 * @typedef {import("../generated/api").RunInput} RunInput
 * @typedef {import("../generated/api").FunctionRunResult} FunctionRunResult
 */

const NO_CHANGES = /** @type {FunctionRunResult} */ ({ operations: [] });

/**
 * Lower rank surfaces first. Anything unlisted keeps its existing position
 * behind the ranked methods.
 */
const PRIORITY = [
  { match: /shop\s*pay/i, rank: 0 },
  { match: /apple\s*pay/i, rank: 1 },
  { match: /google\s*pay/i, rank: 2 },
  { match: /paypal/i, rank: 3 },
  { match: /credit card|card/i, rank: 4 },
];

/**
 * Cash on delivery and manual/offline methods carry high non-payment rates.
 * Above this cart value they are hidden. Set to null to disable the rule.
 */
const HIDE_MANUAL_ABOVE = 100.0;
const MANUAL_METHODS = /cash on delivery|cod|bank deposit|money order|manual/i;

/**
 * @param {RunInput} input
 * @returns {FunctionRunResult}
 */
export function run(input) {
  const methods = input?.paymentMethods ?? [];
  if (methods.length <= 1) return NO_CHANGES;

  const cartTotal = Number(input?.cart?.cost?.totalAmount?.amount ?? 0);

  /** @type {Array<object>} */
  const operations = [];

  // ---- hide manual methods on higher-value carts --------------------------
  const visible = [];
  for (const method of methods) {
    const name = method?.name ?? "";
    const shouldHide =
      HIDE_MANUAL_ABOVE !== null &&
      MANUAL_METHODS.test(name) &&
      cartTotal > HIDE_MANUAL_ABOVE;

    if (shouldHide) {
      operations.push({ hide: { paymentMethodId: method.id } });
    } else {
      visible.push(method);
    }
  }

  // ---- promote the fast wallets ------------------------------------------
  const ranked = visible
    .map((method) => {
      const rule = PRIORITY.find((p) => p.match.test(method?.name ?? ""));
      return { id: method.id, name: method.name, rank: rule ? rule.rank : Number.MAX_SAFE_INTEGER };
    })
    .filter((m) => m.rank !== Number.MAX_SAFE_INTEGER)
    .sort((a, b) => a.rank - b.rank);

  ranked.forEach((method, index) => {
    operations.push({ move: { paymentMethodId: method.id, index } });
  });

  return operations.length > 0 ? { operations } : NO_CHANGES;
}
