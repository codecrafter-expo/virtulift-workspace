# Celeste L'Amour — policy fixes (2026-08-30)

## shipping-policy-CORRECTED.html
Paste into: Shopify admin > Settings > Policies > Shipping policy
Use the `<>` (Show HTML) button in the editor, replace everything, Save.

Changes from live version:
1. `$[threshold]`  ->  `$75`   (verified: Economy rate = $0.00 when TOTAL_PRICE >= $75)
2. `[support email]`  ->  celestelamourvirtue@gmail.com
3. "Free standard shipping"  ->  "Free Economy shipping"
   (free tier is configured on Economy, not Standard)
4. Domestic option list corrected to match live rates:
      was: Standard / Expedited / Overnight
      now: Economy / Standard / Express
   "Overnight Shipping (1 business day)" was REMOVED - no such rate exists.
   Leaving it in was a customer-facing promise the store cannot fulfil.

## Still to fix manually (not in this file)
- Refund policy: return address is BLANK
    "returns will need to be sent to the following address:" -> nothing follows
- Refund policy: broken mailto - the letter "c" is hyperlinked to
    mory.keita@virtulift.net while the visible text reads celestelamourvirtue@gmail.com
- Terms of service: contains `[LINK]` placeholders (Privacy Policy, Refund Policy)
- Terms of service: visible `[NOTE TO MERCHANT: ...]` editorial block in Section 9
- `adminstrator@celestelamour.com` is misspelled (missing the "i") in 4 policies
    - confirm that mailbox actually receives mail
