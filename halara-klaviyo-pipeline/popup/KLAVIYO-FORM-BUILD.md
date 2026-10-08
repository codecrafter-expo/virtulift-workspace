# Rebuild the Alo-style popup as a native Klaviyo form

Klaviyo's Forms API is **read-only** — forms cannot be created programmatically.
This is the exact click-through to rebuild `celeste-signup-popup.html` in the
form builder. The background image is already in your Klaviyo asset library:
**celeste-popup-tennis-pink** (image id 361597426).

> Faster alternative: the pixel-exact version already exists as
> `celeste-signup-popup.liquid` — launching that is just pasting it into the
> theme. Use the Klaviyo-native rebuild if you want Klaviyo to manage
> display/targeting/A-B testing instead.

## 1 · Create

- Klaviyo → **Sign-up forms → Create form → Build your own**
- Name: `Alo-style Signup Popup`
- Type: **Popup** · List: **Email List** (`R7g5UR`)

## 2 · Form styling (applies to the popup container)

| Setting | Value |
|---|---|
| Background image | `celeste-popup-tennis-pink` (library) |
| Image position | Top center, cover |
| Background overlay | Black, ~35% opacity (approximates the scrim) |
| Popup width (desktop) | 420 px |
| Mobile display | **Full screen** (Styles → mobile → full-page takeover) |
| Corner radius | 0 |
| Close button | White X, top right |
| Font | Archivo if available, else Helvetica/Arial |

## 3 · Blocks, top to bottom

Add a **Spacer** first (~55% of height) so content anchors to the bottom like Alo's.

1. **Text** — `STAY IN THE KNOW` — white, bold, uppercase, 26–28px, left-aligned
2. **Text** — `Sign up for emails for early access to new drops, plus 15% off your next order. *Full-Price Items, Online Only` — white, 14px
3. **Email input** — placeholder `Email Address` — white fill, dark text, radius 2, height ~48px
4. **Radio buttons** block:
   - Label: `Which styles are you shopping for?` — white, 14px
   - Save to profile property: `Style Preference`
   - Options: `Leggings` / `Dresses & Sets` / `Everything` (Leggings preselected)
   - Button/label color: white
5. **Submit button** — `CONTINUE` — black fill, white text, uppercase, letter-spacing ~2px, full width, height 50px, radius 2
6. **Text** (legal) — 9px, white ~85% opacity:
   `By submitting your email address, you agree to receive marketing emails from Celeste L'Amour. We may share info with service providers per our Privacy Policy. You can unsubscribe at any time. By submitting your email address, you also agree to our Terms & Privacy Policy.`
   — link `Terms` → `https://celestelamour.com/policies/terms-of-service`
   — link `Privacy Policy` → `https://celestelamour.com/policies/privacy-policy`

## 4 · Success step

Same background. Blocks: `YOU'RE IN` (same headline style) ·
`Check your inbox — your 15% off code is on its way. Welcome to Celeste L'Amour.`
· button `CONTINUE SHOPPING` (black, closes form).

## 5 · Targeting & behavior

| Setting | Value |
|---|---|
| Show on | All pages |
| Trigger | After 5 seconds |
| Frequency | Don't show again for 30 days after close |
| Devices | Mobile **and** desktop (or mobile-only if you prefer) |
| Teaser | Off |

## 6 · Before you hit Publish (your launch step)

1. **Klaviyo onsite JS must be active on the store** — Klaviyo → Integrations →
   Shopify → "Onsite tracking / Klaviyo.js" enabled, otherwise published forms
   never render on celestelamour.com.
2. The welcome flow that sends the promised **15% code does not exist yet** —
   build it first (`build-flows` skill in this repo) or soften the copy.
3. Save keeps the form in **Draft**; **Publish** is the go-live.
4. If you also install `celeste-signup-popup.liquid`, run only ONE of the two —
   never both, or visitors get double popups.
