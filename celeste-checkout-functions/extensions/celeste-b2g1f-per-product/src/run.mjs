import {cartLinesDiscountsGenerateRun as original} from './cart_lines_discounts_generate_run.js';
import {mixmatch} from './mixmatch.mjs';
export function cartLinesDiscountsGenerateRun(input) {
  if(!input.discount?.discountClasses?.includes('PRODUCT'))return {operations:[]};
  const {candidates,remainingLines}=mixmatch(input);
  const prior=original({...input,cart:{...input.cart,lines:remainingLines}});
  const all=[...candidates,...prior.operations.flatMap(o=>o.productDiscountsAdd?.candidates||[])];
  return {operations:all.length?[{productDiscountsAdd:{candidates:all,selectionStrategy:'ALL'}}]:[]};
}
