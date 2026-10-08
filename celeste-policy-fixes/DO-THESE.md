# Policy fixes - do in this order

You are on Settings > Policies. Three edits. Each one: click the policy, click the
`<>` (Show HTML) button in the editor toolbar, select all, paste, Save.

---

## 1. Return and refund policy   <- MOST URGENT

Paste: refund-policy-CORRECTED.html

Fixes two live defects:

  a) BLANK RETURN ADDRESS. The live text reads "returns will need to be sent to the
     following address:" and then nothing follows. Customers with an approved return
     have nowhere to send it.

     >>> DECIDE THIS: I filled in your registered business address
         (2605 S Indiana Ave, Unit 201, Chicago, IL 60616).
         You run several dropshipping apps (Dear-Lover, DropCommerce, AutoDS, Syncee).
         If returns actually go to a supplier or 3PL, CHANGE IT before saving.
         I used the Chicago address because it is the one on your Contact information
         policy - it is a real address you control, which beats a blank.

  b) BROKEN LINK. The live HTML is:
         <a href="mailto:mory.keita@virtulift.net">c</a>elestelamourvirtue@gmail.com
     Only the letter "c" is a link, and it points at mory.keita@virtulift.net.
     On screen it reads as the gmail address, so nobody notices. Customers clicking
     it email your personal Virtulift inbox instead of store support.
     Now a proper mailto to celestelamourvirtue@gmail.com.

---

## 2. Shipping policy

Paste: shipping-policy-CORRECTED.html

  - $[threshold]      -> $75   (verified: Economy rate is $0.00 when cart >= $75)
  - [support email]   -> celestelamourvirtue@gmail.com
  - "Free standard shipping" -> "Free Economy shipping" (the free tier is on Economy)
  - Option list corrected: was Standard / Expedited / Overnight
                           now Economy / Standard / Express
    "Overnight Shipping (1 business day)" REMOVED - you have no such rate. Leaving it
    was a delivery promise the store cannot fulfil.

---

## 3. Terms of service

Not supplied as a file - edit in place, four small deletions:

  - Four occurrences of the literal "[LINK]":
      * intro, "our Privacy Policy [LINK]"
      * Section 3, "our Refund Policy [LINK]"
      * Section 10, "which can be viewed here [LINK]"
      * Section 10, "Review our privacy policy [LINK] for more details"
    Replace each with a real link, or just delete "[LINK]" so the sentence reads
    normally. Your policy URLs are:
      https://celestelamour.com/policies/privacy-policy
      https://celestelamour.com/policies/refund-policy

  - Section 9 contains this, visible to customers:
      [NOTE TO MERCHANT: This section accurately characterizes Shopify's relationship
       with your store and should not be removed or modified.]
    Delete that bracketed line. Keep the Section 9 text under it - the note means
    don't change the SECTION, and the note itself is editor scaffolding.

---

## 4. Not a paste - a thing to test

"adminstrator@celestelamour.com" (missing the "i" in administrator) appears in FOUR
policies: Contact information, Privacy, Refund, Terms of service.

Send a test email to it. If it bounces, every support address on your store is dead
and editing the text is the easy half of the fix. If the mailbox is genuinely spelled
that way, leave it.
