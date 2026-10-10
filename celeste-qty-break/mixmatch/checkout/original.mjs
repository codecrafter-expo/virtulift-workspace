// @ts-check

/**
 * Celeste "Buy 2, Get 1 Free" - PER PRODUCT
 * -----------------------------------------------------------------------------
 * WHY THIS EXISTS
 *
 * Shopify's native Buy X Get Y is scoped to a COLLECTION, and it pools every
 * eligible unit in the cart. Observed on the live store, 3 leggings + 3 jeans:
 *
 *   Washed Wide-Leg Jean        x3   $179.85   "Buy 2, Get 1 Free"  -$0.00
 *   Sculpt Scrunch Legging      x1    $39.95   "Buy 2, Get 1 Free"  -$0.00
 *   Sculpt Scrunch Legging      x2     $0.00   "Buy 2, Get 1 Free"  -$79.90
 *
 * Six units earned two free ones and Shopify gave both to the cheapest product,
 * so a shopper could earn a free legging by buying jeans. The owner's rule is
 * that the offer is per product and cannot be mixed and matched across them.
 *
 * Native discounts cannot express that: it would need one Buy X Get Y per
 * product - 102 of them - against a cap of 25 active automatic discounts.
 * Hence this Function.
 *
 * THE RULE
 *
 *   For each PRODUCT in the cart that is in the offer collection:
 *     free units = floor(total quantity of that product / 3)
 *   Each free unit is discounted by its own full price, so it costs nothing.
 *   Nothing is ever pooled between different products.
 *
 *   3 leggings + 3 jeans  ->  1 free legging AND 1 free jean   (was: 2 leggings)
 *   2 leggings + 1 jean   ->  nothing free                     (was: 1 free legging)
 *
 * WHICH UNIT IS FREE
 *
 * Within a single product the cheapest units are the free ones, which is what
 * Shopify's own Buy X Get Y does and what a shopper expects. It only matters
 * when one product's variants differ in price.
 *
 * WHAT THIS DOES NOT DO
 *
 * It does not touch any other offer. The volume ladders, the 2-for-$59/$69
 * offers and FALLSALE are separate discounts and keep their own behaviour;
 * whether they stack is governed by each discount's combinesWith settings, not
 * by this file.
 */

/**
 * @typedef {import("../generated/api").CartLinesDiscountsGenerateRunInput} CartLinesDiscountsGenerateRunInput
 * @typedef {import("../generated/api").CartLinesDiscountsGenerateRunResult} CartLinesDiscountsGenerateRunResult
 */

/** @type {CartLinesDiscountsGenerateRunResult} */
const NO_CHANGES = { operations: [] };

/**
 * Buy this many to get one free. 3 means "buy 2, get the 3rd free".
 * Changing it changes the offer, so it must stay in step with the copy the cart
 * and the PDP show ("Buy 2, Get 1 Free").
 */
const GROUP_SIZE = 3;

/** Shown against the discounted line in cart and checkout. */
const MESSAGE = "Buy 2, Get 1 Free";

/**
 * @param {CartLinesDiscountsGenerateRunInput} input
 * @returns {CartLinesDiscountsGenerateRunResult}
 */
export function cartLinesDiscountsGenerateRun(input) {
  const classes = input?.discount?.discountClasses ?? [];
  // Registered as a product discount; if it is ever invoked for another class
  // it must be inert rather than guess.
  if (!classes.includes("PRODUCT")) return NO_CHANGES;

  const lines = input?.cart?.lines ?? [];

  /**
   * Eligible lines bucketed by PRODUCT id. Shopify splits one variant across
   * several cart lines whenever a discount covers part of the quantity, so a
   * single product routinely arrives as more than one line and the quantities
   * have to be summed before the rule is applied.
   * @type {Map<string, Array<{id: string, quantity: number, unit: number}>>}
   */
  const byProduct = new Map();

  for (const line of lines) {
    const merchandise = line?.merchandise;
    if (!merchandise || merchandise.__typename !== "ProductVariant") continue;

    const product = merchandise.product;
    if (!product?.inOfferCollection) continue;

    const quantity = Number(line.quantity);
    const unit = Number(line?.cost?.amountPerQuantity?.amount);
    // A zero or unparseable unit price has nothing to give away, and would make
    // the fixedAmount below meaningless.
    if (!Number.isFinite(quantity) || quantity <= 0) continue;
    if (!Number.isFinite(unit) || unit <= 0) continue;

    const bucket = byProduct.get(product.id) ?? [];
    bucket.push({ id: line.id, quantity, unit });
    byProduct.set(product.id, bucket);
  }

  const candidates = [];

  for (const bucket of byProduct.values()) {
    const total = bucket.reduce((sum, l) => sum + l.quantity, 0);
    let free = Math.floor(total / GROUP_SIZE);
    if (free <= 0) continue;

    // Cheapest units first, as Shopify's own Buy X Get Y does.
    bucket.sort((a, b) => a.unit - b.unit);

    for (const line of bucket) {
      if (free <= 0) break;
      const take = Math.min(free, line.quantity);
      free -= take;

      candidates.push({
        message: MESSAGE,
        // `quantity` limits the discount to just the free units of this line;
        // the rest of the line stays at full price.
        targets: [{ cartLine: { id: line.id, quantity: take } }],
        value: {
          fixedAmount: {
            // Discount each targeted unit by its own full price -> free.
            amount: line.unit.toFixed(2),
            appliesToEachItem: true,
          },
        },
      });
    }
  }

  if (candidates.length === 0) return NO_CHANGES;

  /* ALL, and it must be ALL.
     Each PRODUCT contributes its own candidate, and every one of them has to apply - that is
     the whole point of a per-product offer. FIRST means what the schema says it means:
     "Apply the first discount candidate to cart lines that satisfies conditions". Shipped
     with FIRST once, and a 3-leggings + 3-jeans cart freed one jean and nothing else, because
     the legging's candidate was simply never applied. Shopify's own docs show multi-candidate
     examples using FIRST, which is what misled it; the enum definition is the authority. */
  return {
    operations: [
      {
        productDiscountsAdd: {
          candidates,
          selectionStrategy: "ALL",
        },
      },
    ],
  };
}
