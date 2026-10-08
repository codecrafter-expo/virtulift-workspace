// @ts-check
/**
 * Celeste delivery customization
 * -----------------------------------------------------------------------------
 * Fixes a live defect on this store: the Domestic zone carries five separate
 * rate definitions all named "Economy" ($7.99 / $11.99 / $24.99 by price band,
 * $0.00 at >= $75, plus $4.90 and $19.90 weight bands). Several match at once,
 * so checkout can show multiple identically-named options at different prices,
 * and the $24.99 band contradicts the free tier.
 *
 * This function does three things, in order:
 *   1. Renames each option to language a shopper can act on.
 *   2. Hides duplicates - when two options share a title, keeps the cheapest.
 *   3. Moves the free option to the top of the list.
 *
 * It is a presentation fix. The underlying rate table should still be cleaned
 * up in Settings > Shipping; this stops the bleeding in the meantime.
 */

/**
 * @typedef {import("../generated/api").RunInput} RunInput
 * @typedef {import("../generated/api").FunctionRunResult} FunctionRunResult
 */

const NO_CHANGES = /** @type {FunctionRunResult} */ ({ operations: [] });

/** Titles a shopper understands, keyed by what the rate is actually called. */
const RENAMES = [
  { match: /economy/i, free: "Complimentary Standard Shipping (3-5 business days)", paid: "Standard Shipping (3-5 business days)" },
  { match: /standard/i, free: "Complimentary Standard Shipping (3-5 business days)", paid: "Standard Shipping (3-5 business days)" },
  { match: /express/i, free: "Complimentary Express Shipping (2 business days)", paid: "Express Shipping (2 business days)" },
  { match: /expedited/i, free: "Complimentary Expedited Shipping (1 business day)", paid: "Expedited Shipping (1 business day)" },
];

/**
 * @param {RunInput} input
 * @returns {FunctionRunResult}
 */
export function run(input) {
  const groups = input?.cart?.deliveryGroups ?? [];
  if (groups.length === 0) return NO_CHANGES;

  /** @type {Array<object>} */
  const operations = [];

  for (const group of groups) {
    const options = group?.deliveryOptions ?? [];
    if (options.length === 0) continue;

    // ---- 1. work out the display title for each option -------------------
    const decorated = options.map((option) => {
      const amount = Number(option?.cost?.amount ?? 0);
      const original = option?.title ?? "";
      const rule = RENAMES.find((r) => r.match.test(original));

      let title = original;
      if (rule) {
        title = amount === 0 ? rule.free : rule.paid;
      } else if (amount === 0 && original) {
        title = `Complimentary ${original}`;
      }

      return { handle: option.handle, title, amount, original };
    });

    // ---- 2. collapse duplicates, keeping the cheapest of each title -------
    /** @type {Map<string, {handle: string, title: string, amount: number}>} */
    const cheapestByTitle = new Map();
    for (const option of decorated) {
      const existing = cheapestByTitle.get(option.title);
      if (!existing || option.amount < existing.amount) {
        cheapestByTitle.set(option.title, option);
      }
    }

    const survivors = new Set([...cheapestByTitle.values()].map((o) => o.handle));

    for (const option of decorated) {
      if (!survivors.has(option.handle)) {
        // A second option with the same name at a higher price reads as a bug
        // to the shopper. Remove it rather than renaming it into a near-clone.
        operations.push({ hide: { deliveryOptionHandle: option.handle } });
        continue;
      }

      if (option.title !== option.original) {
        operations.push({
          rename: { deliveryOptionHandle: option.handle, title: option.title },
        });
      }
    }

    // ---- 3. surface free shipping first ----------------------------------
    const free = [...cheapestByTitle.values()]
      .filter((o) => o.amount === 0)
      .sort((a, b) => a.title.localeCompare(b.title));

    free.forEach((option, index) => {
      operations.push({
        move: { deliveryOptionHandle: option.handle, index },
      });
    });
  }

  return operations.length > 0 ? { operations } : NO_CHANGES;
}
