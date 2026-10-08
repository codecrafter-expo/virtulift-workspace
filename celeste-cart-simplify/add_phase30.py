import io, ast
P='C:/Users/keita/OneDrive/Desktop/celeste-cart-simplify/patch_cart.py'
s=io.open(P,encoding='utf-8').read()
NL=chr(10)

phase = '''
# ---------------------------------------------------------------------------
# PHASE 30 - the store-credit line, rebuilt from True Classic's cart.
#
# Measured on their live cart 2026-10-06 (2 packs, total $209.98):
#     Total  Show Details              $314.91  $209.98
#     [truck] Expected delivery 10/08 - 10/13          FREE
#     Store credit earned for future purchases          $21
#     Package Protection & Sustainability (i)         $5.97
#
# Three things that screenshot settles:
#   1. The credit line is VISIBLE while the toggle still reads "Show Details",
#      so it is NOT one of the collapsible rows - no data-hl-sum-row on it.
#   2. It sits between the delivery row and package protection.
#   3. Label AND amount are green, the same rgb(69,133,30) the delivery row
#      already uses, which was measured off their .expected-shipping__text.
#
# THE FIGURE MATCHES CHECKOUT, which is the owner's explicit requirement.
# extensions/celeste-checkout-store-credit/src/Checkout.jsx computes:
#     subtotal = sum(line.cost.totalAmount) - sum(discountAllocations.discountedAmount)
#     credit   = Math.floor(subtotal * percent) / 100
# That subtotal is line totals after every discount, excluding shipping and tax,
# which is exactly cart.total_price - i.e. payable_total. And Math.floor means the
# cart must FLOOR too: Liquid's divided_by on integers is integer division, so
# cents*percent/100 floors for free. Rounding instead would print a cent more than
# checkout on most carts ($209.98 at 20% is 4199.6 cents -> 41.99, never 42.00).
#
# Both surfaces are paid by Flow 01a1112e-c0e7-7618-addd-166f8831b3f8,
# "Issue 20% store credit 40 days after payment" (ACTIVE). It only pays in USD, so
# the row carries the same currency gate the checkout block has. Its other
# conditions - not cancelled, not refunded, 40-day wait - cannot be known in the
# cart, which is what credit_note is for. Keep credit_percent equal to the Flow's
# rate and to the checkout block's setting, or the three will drift.
# ---------------------------------------------------------------------------
_p30 = "sections/hl-bag.liquid"
_t30 = read(_p30)

_old30 = """                  <td>{%- if remaining <= 0 -%}{{ s.delivery_free | default: 'FREE' }}{%- endif -%}</td>
                </tr>
              {%- endif -%}
            </tbody>"""

_new30 = """                  <td>{%- if remaining <= 0 -%}{{ s.delivery_free | default: 'FREE' }}{%- endif -%}</td>
                </tr>
              {%- endif -%}
              {%- if s.credit_percent > 0 and cart.currency.iso_code == 'USD' -%}
                {%- assign credit_cents = payable_total | times: s.credit_percent | divided_by: 100 -%}
                {%- if credit_cents > 0 -%}
                  <tr>
                    <th><span class="hl-sum__credit">{{ s.credit_label | default: 'Store credit earned for future purchases' }}</span></th>
                    <td><span class="hl-sum__credit">{{ credit_cents | money_without_trailing_zeros }}</span></td>
                  </tr>
                  {%- if s.credit_note != blank -%}
                    <tr>
                      <th colspan="2"><span class="hl-sum__credit-note">{{ s.credit_note }}</span></th>
                    </tr>
                  {%- endif -%}
                {%- endif -%}
              {%- endif -%}
            </tbody>"""

_t30 = sub(_t30, nl(_old30, _t30), nl(_new30, _t30), 1,
           "PHASE 30: store-credit line in the summary (TC pattern, checkout-matched figure)")

_oldsch = """    {
      "type": "text",
      "id": "details_show","""
_newsch = """    {
      "type": "number",
      "id": "credit_percent",
      "label": "Store credit back (%)",
      "info": "Must equal the Flow workflow AND the checkout block. 0 hides the line.",
      "default": 20
    },
    {
      "type": "text",
      "id": "credit_label",
      "label": "Store credit line",
      "default": "Store credit earned for future purchases"
    },
    {
      "type": "text",
      "id": "credit_note",
      "label": "Store credit note",
      "info": "Blank hides it. True Classic shows no note; Celeste's credit is delayed, so it says so.",
      "default": "Added to your account 40 days after your order."
    },
    {
      "type": "text",
      "id": "details_show","""
_t30 = sub(_t30, nl(_oldsch, _t30), nl(_newsch, _t30), 1,
           "PHASE 30: schema for credit_percent / credit_label / credit_note")
write(_p30, _t30)

_p30c = "assets/hl-bag.css"
_t30c = read(_p30c)
_oldcss = ".hl-sum__ship-date { font-weight: 700; }"
_newcss = """.hl-sum__ship-date { font-weight: 700; }
/* Store credit. Their line is the same green as the delivery row above it, on BOTH
   the label and the amount, and it wraps to two lines at phone width rather than
   shrinking - so no nowrap here. */
.hl-sum__credit { color: rgb(69, 133, 30); font-weight: 700; }
.hl-sum__credit-note { display: block; margin-top: 2px; color: #707070;
                       font-weight: 400; font-size: 11px; line-height: 1.35; }"""
_t30c = sub(_t30c, nl(_oldcss, _t30c), nl(_newcss, _t30c), 1,
            "PHASE 30: store-credit row styling")
write(_p30c, _t30c)

setting("credit_percent", 20, "equals the Flow rate and the checkout block")
setting("credit_label", "Store credit earned for future purchases", "")
setting("credit_note", "Added to your account 40 days after your order.", "")


'''
anchor = '# ---------------------------------------------------------------------------'+NL+'import re as _re'
assert s.count(anchor)==1, s.count(anchor)
s = s.replace(anchor, phase.lstrip(NL) + anchor)
io.open(P,'w',encoding='utf-8',newline='').write(s)
ast.parse(s); print('PHASE 30 added, parses OK')
