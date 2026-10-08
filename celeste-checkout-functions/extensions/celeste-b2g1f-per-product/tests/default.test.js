import { describe, it, expect } from "vitest";
import { cartLinesDiscountsGenerateRun } from "../src/cart_lines_discounts_generate_run";

const LEGGING = "gid://shopify/Product/legging";
const JEAN = "gid://shopify/Product/jean";
const NOT_IN_OFFER = "gid://shopify/Product/sock";

/** One cart line. `eligible` controls membership of the offer collection. */
function line(id, productId, quantity, unit, eligible = true) {
  return {
    id: `gid://shopify/CartLine/${id}`,
    quantity,
    cost: { amountPerQuantity: { amount: String(unit) } },
    merchandise: {
      __typename: "ProductVariant",
      product: { id: productId, inOfferCollection: eligible },
    },
  };
}

function run(lines, discountClasses = ["PRODUCT"]) {
  return cartLinesDiscountsGenerateRun({
    discount: { discountClasses },
    cart: { lines },
  });
}

/** Total units given away, and how many of each line. */
function freed(result) {
  const out = {};
  for (const op of result.operations) {
    for (const c of op.productDiscountsAdd.candidates) {
      for (const t of c.targets) {
        out[t.cartLine.id] = (out[t.cartLine.id] ?? 0) + t.cartLine.quantity;
      }
    }
  }
  return out;
}

describe("Buy 2 Get 1 Free, per product", () => {
  it("THE REPORTED CART: 3 leggings + 3 jeans frees one of EACH, not two leggings", () => {
    const result = run([
      line("legging", LEGGING, 3, 39.95),
      line("jean", JEAN, 3, 59.95),
    ]);

    // Native Shopify gave both free units to the cheapest product. The owner's
    // rule is one free unit per product, independently.
    expect(freed(result)).toEqual({
      "gid://shopify/CartLine/legging": 1,
      "gid://shopify/CartLine/jean": 1,
    });
  });

  it("does NOT let one product's units earn another product a free unit", () => {
    // 2 leggings + 1 jean is 3 eligible units in total, which native Shopify
    // would have treated as a qualifying group. Per product, neither reaches 3.
    const result = run([
      line("legging", LEGGING, 2, 39.95),
      line("jean", JEAN, 1, 59.95),
    ]);
    expect(result.operations).toEqual([]);
  });

  it("sums a product that Shopify split across several cart lines", () => {
    // Shopify splits a variant into separate lines once a discount covers part
    // of the quantity; 1 + 2 of the same product is still 3.
    const result = run([
      line("a", LEGGING, 1, 39.95),
      line("b", LEGGING, 2, 39.95),
    ]);
    const f = freed(result);
    expect(Object.values(f).reduce((n, v) => n + v, 0)).toBe(1);
  });

  it("gives one free unit per complete group of three", () => {
    const result = run([line("legging", LEGGING, 7, 39.95)]);
    // 7 units -> 2 complete groups -> 2 free, 5 paid.
    expect(freed(result)).toEqual({ "gid://shopify/CartLine/legging": 2 });
  });

  it("frees the CHEAPEST units when one product's variants differ in price", () => {
    const result = run([
      line("cheap", LEGGING, 1, 29.95),
      line("dear", LEGGING, 2, 49.95),
    ]);
    expect(freed(result)).toEqual({ "gid://shopify/CartLine/cheap": 1 });
  });

  it("discounts each free unit by its own full price, so it costs nothing", () => {
    const result = run([line("legging", LEGGING, 3, 39.95)]);
    const candidate = result.operations[0].productDiscountsAdd.candidates[0];
    expect(candidate.value.fixedAmount).toEqual({
      amount: "39.95",
      appliesToEachItem: true,
    });
  });

  it("ignores products that are not in the offer collection", () => {
    const result = run([line("sock", NOT_IN_OFFER, 6, 9.95, false)]);
    expect(result.operations).toEqual([]);
  });

  it("does not let an ineligible product top up an eligible one", () => {
    const result = run([
      line("legging", LEGGING, 2, 39.95),
      line("sock", NOT_IN_OFFER, 4, 9.95, false),
    ]);
    expect(result.operations).toEqual([]);
  });

  it("is inert when not invoked as a product discount", () => {
    const result = run([line("legging", LEGGING, 3, 39.95)], ["ORDER"]);
    expect(result.operations).toEqual([]);
  });

  it("survives an empty cart and a missing discount object", () => {
    expect(run([])).toEqual({ operations: [] });
    expect(cartLinesDiscountsGenerateRun({})).toEqual({ operations: [] });
  });

  it("skips a line whose price is zero - it is already free", () => {
    // A unit Shopify has already zeroed must not be 'freed' a second time.
    const result = run([
      line("already-free", LEGGING, 2, 0),
      line("paid", LEGGING, 1, 39.95),
    ]);
    expect(result.operations).toEqual([]);
  });

  it("never targets more units than the line actually holds", () => {
    const result = run([
      line("a", LEGGING, 1, 39.95),
      line("b", LEGGING, 8, 39.95),
    ]);
    for (const op of result.operations) {
      for (const c of op.productDiscountsAdd.candidates) {
        for (const t of c.targets) {
          const source = t.cartLine.id.endsWith("/a") ? 1 : 8;
          expect(t.cartLine.quantity).toBeLessThanOrEqual(source);
          expect(t.cartLine.quantity).toBeGreaterThan(0);
        }
      }
    }
  });

  it("uses selectionStrategy ALL so EVERY product's candidate applies", () => {
    // Shipped once with FIRST. The schema is explicit: FIRST applies only "the first
    // discount candidate", so a 3-leggings + 3-jeans cart freed one jean and nothing
    // else. Each product contributes its own candidate; all of them must apply.
    const result = run([
      line("legging", LEGGING, 3, 39.95),
      line("jean", JEAN, 3, 59.95),
    ]);
    expect(result.operations[0].productDiscountsAdd.selectionStrategy).toBe("ALL");
    expect(result.operations[0].productDiscountsAdd.candidates).toHaveLength(2);
  });
});
