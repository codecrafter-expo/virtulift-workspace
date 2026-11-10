import {cartLinesDiscountsGenerateRun as original} from './cart_lines_discounts_generate_run.js';
import {mixmatch} from './mixmatch.mjs';
import {v10Bundles} from './v10-bundles.mjs';
export function cartLinesDiscountsGenerateRun(input) {
  if(!input.discount?.discountClasses?.includes('PRODUCT'))return {operations:[]};
  const v10=v10Bundles(input);
  const {candidates,remainingLines}=mixmatch({...input,cart:{...input.cart,lines:v10.remainingLines}});
  const prior=original({...input,cart:{...input.cart,lines:remainingLines}});
  const all=[...v10.candidates,...candidates,...prior.operations.flatMap(o=>o.productDiscountsAdd?.candidates||[])];
  return {operations:all.length?[{productDiscountsAdd:{candidates:all,selectionStrategy:'ALL'}}]:[]};
}
