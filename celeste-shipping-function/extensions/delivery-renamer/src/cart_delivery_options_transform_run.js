// @ts-check

/**
 * Celeste L'Amour - checkout delivery option cleanup.
 *
 * WHY THIS EXISTS
 * The International zone uses carrier-calculated rates from USPS and DHL Express.
 * Shopify derives those delivery option titles from the carrier service, so checkout
 * renders raw codes ("usps", "dhl_express"). The Admin API cannot fix it:
 * deliveryProfileUpdate accepts a `name` for a carrier participant and silently
 * discards it - verified, the mutation returns userErrors: [] and changes nothing.
 * The rename has to happen here, in checkout.
 *
 * CARRIER NAME IS PREPENDED AND CANNOT BE REMOVED
 * Per the Delivery Customization API reference, the carrier name is automatically
 * prepended to whatever title you set and "can't be altered or omitted through the
 * API". So:
 *   carrier "USPS"        + "International Standard" -> "USPS International Standard"
 *   carrier "DHL Express" + "International Priority" -> "DHL Express International Priority"
 * The titles below are written to read correctly WITH that prefix in front. A bare
 * "International Standard" is not achievable.
 *
 * @typedef {import("../generated/api").CartDeliveryOptionsTransformRunInput} CartDeliveryOptionsTransformRunInput
 * @typedef {import("../generated/api").CartDeliveryOptionsTransformRunResult} CartDeliveryOptionsTransformRunResult
 */

/** @type {CartDeliveryOptionsTransformRunResult} */
const NO_CHANGES = { operations: [] };

/**
 * Substring matched case-insensitively against the delivery option title.
 * First match wins, so more specific patterns go first.
 */
const RENAME_RULES = [];

/**
 * Options whose title matches any of these get hidden. Empty by default - add a
 * pattern only when you are sure the option is redundant, because hiding the last
 * available rate blocks checkout entirely.
 * @type {string[]}
 */
const HIDE_RULES = ["priority mail"];

/** @param {string | null | undefined} title */
function renameFor(title) {
  if (!title) return null;
  const haystack = title.toLowerCase();
  return RENAME_RULES.find((rule) => haystack.includes(rule.match)) ?? null;
}

/** @param {string | null | undefined} title */
function shouldHide(title) {
  if (!title) return false;
  const haystack = title.toLowerCase();
  return HIDE_RULES.some((pattern) => haystack.includes(pattern));
}

/**
 * @param {CartDeliveryOptionsTransformRunInput} input
 * @returns {CartDeliveryOptionsTransformRunResult}
 */
export function cartDeliveryOptionsTransformRun(input) {
  const operations = [];

  for (const group of input?.cart?.deliveryGroups ?? []) {
    const options = group?.deliveryOptions ?? [];

    // Never hide every option in a group - that leaves the buyer unable to check out.
    const canHide = options.some((o) => !shouldHide(o?.title));

    for (const option of options) {
      if (!option?.handle) continue;

      if (canHide && shouldHide(option.title)) {
        operations.push({
          deliveryOptionHide: { deliveryOptionHandle: option.handle },
        });
        continue;
      }

      const rule = renameFor(option.title);
      if (rule && rule.title !== option.title) {
        operations.push({
          deliveryOptionRename: {
            deliveryOptionHandle: option.handle,
            title: rule.title,
          },
        });
      }
    }
  }

  return operations.length ? { operations } : NO_CHANGES;
}
