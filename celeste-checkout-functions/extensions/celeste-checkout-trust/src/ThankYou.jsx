import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {Extension} from './Checkout.jsx';

/**
 * Same trust + reviews block, rendered on the Thank-you page.
 *
 * WHY: on non-Plus plans app blocks cannot render on the checkout page, but
 * they CAN render on Thank-you / Order status. Post-purchase social proof
 * lowers buyer's-remorse cancellations, so the block is offered here too.
 */
export default async () => {
  render(<Extension />, document.body);
};
