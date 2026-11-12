import {cartLinesDiscountsGenerateRun as original} from './cart_lines_discounts_generate_run.js';
import {mixmatch} from './mixmatch.mjs';
import {v10Bundles} from './v10-bundles.mjs';
import {tankTrio} from './tank-trio.mjs';
import {TANK_TRIO_CONFIG} from './tank-trio-config.mjs';

// The optional second argument is only for local tests; Shopify invokes with input alone.
export function cartLinesDiscountsGenerateRun(input, config = TANK_TRIO_CONFIG) {
  if (!input.discount?.discountClasses?.includes('PRODUCT')) return {operations: []};
  const tanks = tankTrio(input, config);
  const v10 = v10Bundles({...input, cart: {...input.cart, lines: tanks.remainingLines}});
  const {candidates, remainingLines} = mixmatch({...input, cart: {...input.cart, lines: v10.remainingLines}});
  const prior = original({...input, cart: {...input.cart, lines: remainingLines}});
  const all = [...tanks.candidates, ...v10.candidates, ...candidates,
    ...prior.operations.flatMap(o => o.productDiscountsAdd?.candidates || [])];
  return {operations: all.length ? [{productDiscountsAdd: {candidates: all, selectionStrategy: 'ALL'}}] : []};
}
