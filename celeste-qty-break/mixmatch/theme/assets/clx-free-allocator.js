/* GENERATED from checkout/free_allocator.mjs - do not edit by hand.
   Regenerate: node tools/build_allocator_asset.mjs
   This is the same arithmetic the discount Function runs, so the price the shopper is shown on
   the PDP is the price Shopify will charge. */
(function (root) {
  // The free-item rule, in one place.
  //
  // This module is the ONLY definition of "which units in a bundle are free". Two things import
  // it: the discount Function (checkout/mixmatch.mjs, compiled to Wasm) and the PDP widget (via
  // the generated asset clx-free-allocator.js). A shopper's previewed price and the price Shopify
  // charges therefore come from the same arithmetic - the alternative is two implementations that
  // agree until the day they don't, which is how a PDP starts lying about a total.
  //
  // The rule, as Bronny described it: buy 3 items get 2 free, buy 2 get 1 free, and the free
  // items are the cheapest in the bundle.
  //
  // Behaviour preserved exactly from the shipped Function, including two deliberate choices:
  //   * Complete five-item offers resolve first, then a three-item offer from the remainder, so
  //     tiers never stack into a better rate than either one alone.
  //   * A $0 unit still consumes a free slot but grants nothing. That stops an existing free gift
  //     from being laundered into a free legging, and is covered by the "zero-priced units count
  //     toward cheapest, not paid units" test.

  /** How many units of a bundle of `quantity` items are free. */
  function freeUnitCount(quantity) {
    return Math.floor(quantity / 5) * 2 + Math.floor((quantity % 5) / 3);
  }

  /** The offer a bundle of `quantity` items has earned, for display. */
  function offerLabel(quantity) {
    return quantity >= 5 ? 'Buy 3, Get 2 Free' : 'Buy 2, Get 1 Free';
  }

  /**
   * Decide which units are free.
   *
   * @param {{id:string, qty:number, cents:number}[]} lines one bundle group, already filtered to
   *        eligible lines with integer qty > 0 and finite cents >= 0.
   * @returns {{quantity:number, freeUnits:{id:string,qty:number,cents:number}[], freeCents:number}}
   *        freeUnits carries only units worth money; freeCents is the total discount in cents.
   */
  function allocateFree(lines) {
    const quantity = lines.reduce((sum, l) => sum + l.qty, 0);
    let free = freeUnitCount(quantity);

    // Cheapest first; id breaks ties so the result is stable across the Function and the browser.
    const order = [...lines].sort(
      (a, b) => a.cents - b.cents || String(a.id).localeCompare(String(b.id)));

    const freeUnits = [];
    for (const line of order) {
      if (!free) break;
      const take = Math.min(free, line.qty);
      free -= take;
      if (line.cents === 0) continue;
      freeUnits.push({ id: line.id, qty: take, cents: line.cents });
    }
    return {
      quantity,
      freeUnits,
      freeCents: freeUnits.reduce((sum, l) => sum + l.cents * l.qty, 0),
    };
  }

  root.ClxFreeAllocator = { freeUnitCount: freeUnitCount, offerLabel: offerLabel, allocateFree: allocateFree };
})(typeof window !== 'undefined' ? window : globalThis);
