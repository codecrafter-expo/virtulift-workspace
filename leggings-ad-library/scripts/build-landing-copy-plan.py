"""Author the review-only Schwartz landing-page copy dossier.

This writes research artifacts. It does not modify Shopify or launch ads.
"""
from pathlib import Path
from datetime import datetime, timezone
import json, shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("C:/Users/keita/.codex/visualizations/2026/10/19/01a15611-a2d8-7491-a783-84dfef4fd3fc/leggings-phase-1-2/landing-page-copy")
OUT.mkdir(parents=True, exist_ok=True)
SNAPSHOT = ROOT / "scripts/landing-copy-snapshot"
if SNAPSHOT.is_dir():
    for asset in SNAPSHOT.iterdir():
        target = OUT / asset.name
        if asset.is_file() and not target.exists():
            shutil.copy2(asset, target)
PAGE = "https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0?variant=45111678894131"
BOOK = {
 "Mass desire": "Ch. 1, printed pp. 3–12 / PDF pp. 19–28",
 "Awareness": "Ch. 2, printed pp. 13–36 / PDF pp. 29–52",
 "Sophistication": "Ch. 3, printed pp. 37–50 / PDF pp. 53–66",
 "Headline expression": "Ch. 4, printed pp. 51–58 / PDF pp. 67–74",
 "Creative planning": "Ch. 5, printed pp. 59–68 / PDF pp. 75–84",
 "Desire, identification, belief": "Ch. 6, printed pp. 71–75 / PDF pp. 86–90",
 "Intensification": "Ch. 7, printed pp. 77–106 / PDF pp. 91–120",
 "Identification": "Ch. 8, printed pp. 107–128 / PDF pp. 121–142",
 "Gradualization": "Ch. 9, printed pp. 129–151 / PDF pp. 143–165",
 "Redefinition": "Ch. 10, printed pp. 153–164 / PDF pp. 166–177",
 "Mechanization": "Ch. 11, printed pp. 165–173 / PDF pp. 178–186",
 "Concentration": "Ch. 12, printed pp. 175–184 / PDF pp. 187–196",
 "Camouflage": "Ch. 13, printed pp. 185–194 / PDF pp. 197–206",
 "Verification": "Ch. 14, printed pp. 195–225 / PDF pp. 207–237",
 "Reinforcement": "Ch. 14, printed pp. 195–225 / PDF pp. 207–237",
 "Interweaving": "Ch. 14, printed pp. 195–225 / PDF pp. 207–237",
 "Sensitivity": "Ch. 14, printed pp. 195–225 / PDF pp. 207–237",
 "Momentum": "Ch. 14, printed pp. 195–225 / PDF pp. 207–237",
 "Mood": "Ch. 14, printed pp. 195–225 / PDF pp. 207–237",
}
def review(rid, note):
    return {"label": rid, "url": "https://www.amazon.com/portal/customer-reviews/srp/-/"+rid, "note": note}
def doc(label, path, note):
    return {"label": label, "url": path, "note": note}
sections=[]
def section(id, title, current, job, copy, rationale, order, techniques, evidence, contradiction, proof, status="Draft ready · proof/implementation conditions below"):
    sections.append(dict(id=id,title=title,current=current,job=job,
      copy=[dict(label=a,text=b) for a,b in copy],
      rationale=[dict(phrase=a,why=b) for a,b in rationale],
      order=order,techniques=[dict(name=a,reference=BOOK[a],application=b) for a,b in techniques],
      evidence=evidence,contradiction=contradiction,proof=proof,status=status))

section("announcement","01 · Announcement bar",
 "Rotating shipping, 30-day return and dispatch messages.",
 "Confirm the ad's offer before asking the visitor to interpret anything else.",
 [("Announcement","Buy 1, get 1 free · Two pairs for $49.95")],
 [("Buy 1, get 1 free","Uses the exact offer language the user chose. Numerals make the two-item relationship easy to scan. 'Free' refers only to the second pair, not shipping."),
  ("· Two pairs for $49.95","Restates the outcome and total so BOGO cannot be mistaken for a second purchase requirement. The separator divides offer and arithmetic without a long sentence.")],
 "At the top because some ad visitors already want the product and need the terms. It supports the main desire; it does not replace the hero with a generic discount pitch.",
 [("Awareness","Offer access for product-aware and most-aware visitors."),("Reinforcement","The offer name and plain two-pair total explain each other.")],
 [doc("Confirmed commercial brief","../decision-dossier/product-facts-and-assumptions.json","User reconfirmed SINOPHANT + $49.95 BOGO on 20 October.")],
 "The currently captured page has a single-product form and no BOGO text. The announcement must not go live before the offer actually works.",
 "Cart must contain both selected pairs for a combined merchandise total of $49.95. Shipping and tax remain separate. Do not add an invented expiry or stock counter.")

section("hero","02 · Hero: the central promise",
 "A technical product-name heading and price; benefit claims sit below the purchase controls.",
 "Let the shopper recognize the outcome from the ad and understand the product in seconds.",
 [("Product label","Celeste L'Amour · UltraSculpt Tummy-Control Leggings"),
  ("Headline","A smoother silhouette.\nComfort you can live in."),
  ("Subheading","Strong tummy shaping, a soft, stretchy feel, and side pockets for everyday essentials. Your flattering fit for walks, errands, and whatever comes next."),
  ("Quick benefits","Tummy shaping · Soft stretch · Opaque coverage · Two side pockets"),
  ("Offer","Buy 1, get 1 free — two pairs for $49.95"),
  ("Price clarification","Shipping and any applicable taxes are calculated at checkout.")],
 [("Celeste L'Amour · UltraSculpt Tummy-Control Leggings","Keeps the selling brand and recognizable category. 'V3.0' is removed from the customer-facing heading because the research provides no customer-understood improvement story."),
  ("A smoother silhouette.","'Smoother' names the desired visual change without inventing inches, pounds or a different body. 'Silhouette' directs attention to the clothing outline. 'A' introduces an attainable result, not a superlative."),
  ("Comfort you can live in.","'Comfort' states the condition that prevents shaping from feeling like a sacrifice. 'You' makes the relevance personal. 'Live in' is everyday-wear language, not a literal round-the-clock or universal comfort guarantee. The period gives each thought room."),
  ("Strong tummy shaping","Uses the user's accepted performance premise directly. It belongs in the explanatory subheading; making 'maximum compression' the headline would confuse pressure with the desired result."),
  ("a soft, stretchy feel","Sensory language reflects recurring supplier-review experience. 'Feel' describes wearer sensation rather than an unverified fabric composition."),
  ("side pockets for everyday essentials","Names a visible feature and its ordinary job without claiming every phone fits securely."),
  ("Your flattering fit","Connects appearance to the wearer's outfit rather than implying their body needs fixing."),
  ("walks, errands, and whatever comes next","Two concrete, supported situations establish relevance; the final phrase opens ordinary use without promising elite-training performance."),
  ("Quick-benefit sequence","Shaping repeats the main result; comfort answers the tradeoff; coverage answers a veto; pockets add practical value. Four short noun phrases support scanning."),
  ("Shipping and any applicable taxes","Makes the $49.95 merchandise total clear without implying it is the delivered total.")],
 "The hero follows the ad, so it continues a recognized desire. It does not restart with an unaware-audience essay. Keep the offer and selectors visible here; deeper proof follows for unconvinced readers.",
 [("Mass desire","Appearance is the lead; comfort is a condition; pockets support the purchase."),("Awareness","Written for a solution-aware shopper who may be new to Celeste."),("Headline expression","Benefit plus removal of a perceived limitation, not an inflated numerical promise."),("Interweaving","Outcome, everyday identity and product category work together.")],
 [review("R19W2X5YSRKFGW","Shaping plus comfort and gym/everyday use."),
  review("R21AIRMYZYMW0X","Everyday versatility, movement and repeat buying."),
  review("RR0ESCQ7B39QF","Softness/fit approval with explicitly absent tummy control: important contradiction.")],
 "Shaping and opacity are accepted user premises. Customer comfort is well supported qualitatively but individual. This is the first message hypothesis, not a proven winning headline.",
 "Lead with the actual selling garment on a real wearer. Front/side views, consistent lighting and relaxed posture. Do not use a different garment's scrunch or panel imagery.")

section("gallery","03 · Product gallery: caption and proof sequence",
 "Color-specific imagery includes labels for slimming, flat tummy/support and 'No roll, no slip'.",
 "Turn the first screen's promise into something the shopper can inspect.",
 [("Image 1","A smoother silhouette, front to side."),
  ("Image 2","See the fit in motion."),
  ("Image 3","A closer look at the high waistband."),
  ("Image 4","Opaque coverage when you bend."),
  ("Image 5","Two side pockets. Everyday usefulness."),
  ("Image 6","See your color. Check your fit."),
  ("Visible model-detail format","Model height · Size worn · Color shown")],
 [("front to side","Requests useful views rather than an edited transformation or a single flattering pose."),
  ("See","Invites inspection. Use it only when the adjacent asset actually shows the named performance."),
  ("in motion","Makes comfortable wear and coverage observable. A still photo alone does not fulfill this caption."),
  ("A closer look","Offers inspection of real construction without naming imaginary technology."),
  ("when you bend","Targets the coverage scenario that can differ from standing. Opacity is an accepted premise; the visual should demonstrate that exact situation."),
  ("Everyday usefulness","Adds a practical benefit without promising drop-proof phone retention."),
  ("your color / your fit","Signals that color and size affect the purchase. The asset must update to the selected color."),
  ("Model-detail format","These are field labels only. Fill them with the actual shoot record; never fabricate height or size.")],
 "Show outline first, then motion, construction, coverage, pockets and selection context. That sequence follows attraction → believability → practical fit. On mobile keep one image at a time; source matching matters more than decorative badges.",
 [("Intensification","Detailed presentation and product in action."),("Verification","Show evidence beside the claim it supports."),("Sensitivity","Answer the shopper's next visual question.")],
 [review("R1SOG49GXD7UDY","Standing and bending coverage were different for this buyer."),
  review("R4VBHCU734HFH","Very high rise led to folding/slippage."),
  doc("Photo findings","../decision-dossier/customer-media-review/visual-findings.md","Images inform proof questions; they are not automatic Celeste assets.")],
 "No-roll/no-slip is not in the user's accepted assumptions. Remove it from proposed gallery wording unless separately demonstrated. Current image alt labels alone do not establish what all rendered pixels show.",
 "Asset P1–P5 below. Captions ship only with matching original footage/photos. Use descriptive alt text for each actual image, not a generic keyword list. Customer media stays research material unless reuse and attribution are resolved.")

section("chooser","04 · Two-pair selector and price block",
 "One color/length/size selector, quantity and a single-item price. Live options: six colors, two lengths, XS–4XL.",
 "Make the $49.95 offer easy to complete without hidden choices or an accidental one-pair order.",
 [("Heading","Choose your two pairs"),
  ("Helper","Pick a color and size for each pair."),
  ("First picker","Pair 1"),
  ("Second picker","Pair 2 · Free"),
  ("Field labels","Color · Size"),
  ("Size-guide link","Find my size"),
  ("Summary","Two pairs · $49.95 total"),
  ("Ready button","Add my two pairs — $49.95"),
  ("Incomplete button","Choose both pairs to continue"),
  ("Missing-selection message","Choose a color and size for each pair."),
  ("Unavailable selection","This combination is unavailable. Choose another color or size."),
  ("Shipping note","Shipping and any applicable taxes are calculated at checkout.")],
 [("Choose your two pairs","An active verb and concrete quantity reduce the mental work of interpreting BOGO."),
  ("for each pair","Makes the second set of selections explicit. Keep both pickers open by default."),
  ("Pair 2 · Free","Explains the second item's offer role without calling it a gift or defaulting it to an arbitrary size."),
  ("Find my size","A task-focused link placed at the point of doubt."),
  ("Two pairs · $49.95 total","The total sits beside the action; shipping/tax are qualified directly below."),
  ("Add my two pairs","Describes the actual result of the button, including quantity. 'My' echoes the selections. This is a writing choice to test, not a claim of a conversion lift."),
  ("Choose both pairs to continue","Explains the missing step before a cart action is possible."),
  ("This combination is unavailable","Reports the actual selection state. Never silently substitute another color, length or size.")],
 "Immediately after the hero's promise and price. A ready shopper can act; an uncertain shopper can keep reading. The repeated final chooser returns here, preserving selections.",
 [("Awareness","Serve ready buyers without forcing the whole argument."),("Redefinition","Simplify BOGO into two explicit selections and one total."),("Momentum","An action label explains what happens next.")],
 [doc("Supplier identity and assortment","../decision-dossier/product-to-desire-decision.md","SINOPHANT uses grouped sizing; live variant names are different."),
  doc("Live page capture","live-page-audit.json","Exact requested variant is Evening Red / 7/8 Length / XS, available in captured JSON.")],
 "This is the recommended offer interface, not a verified description of today's checkout. Mixed colors/sizes are recommended for the stated all-size/all-color launch; the offer engine must support it. Full Length is the supplier anchor; do not copy 7/8/Full Length or convert grouped sizes one-to-one without mapping.",
 "Bind both selectors to real sellable supplier children. Confirm correct price, two line items or bundle allocation, stock behavior, cart persistence and checkout. Do not invent a $99.90 crossed-out reference or use the existing $59.95 compare-at value for a two-pair savings claim.")

section("trust","05 · Compact reassurance strip",
 "Free shipping on US orders $75+, 30-day returns, ships 1–3 business days, secure checkout.",
 "Answer operational questions in accurate, short language without letting them displace the product promise.",
 [("Shipping","Free standard US shipping on orders $75+"),
  ("Processing","Usually processed in 1–3 business days"),
  ("Processing qualifier","Processing can take up to 5 business days during busy periods."),
  ("Help link","Questions about fit? Contact us"),
  ("Policy link","Check return eligibility")],
 [("$75+","Matches the published threshold. A $49.95 bundle does not qualify by itself."),
  ("processed","Distinguishes preparing an order from delivering it. 'Usually' and the adjacent busy-period qualifier retain the policy's stated exception."),
  ("Questions about fit?","Makes help concrete instead of using a vague trust badge."),
  ("Check return eligibility","Avoids presenting the sale offer as automatically covered by a general 30-day message while the policy excludes sale items.")],
 "Directly below the first purchase controls. Service facts answer risk questions close to the commitment; detailed terms stay in the shipping/returns section and FAQ.",
 [("Verification","Use current operational facts instead of invented reassurance."),("Sensitivity","Address purchase friction at the decision point.")],
 [dict(label="Current shipping policy",url="https://celestelamour.com/policies/shipping-policy",note="Read with CelesteQAbot on 20 October 2026."),
  dict(label="Current refund policy",url="https://celestelamour.com/policies/refund-policy",note="Contains a sale-item exclusion.")],
 "Do not say free shipping on this bundle, guaranteed arrival in 4–8 days, free returns, 30-day wear trial or risk-free. The exact return treatment for the planned BOGO needs a decision.",
 "Keep policy link accessible and explain the sale exclusion in the returns block. Service owners must confirm that current published timelines also apply to the SINOPHANT fulfillment arrangement.")

section("desire-bridge","06 · Everyday desire bridge",
 "Missing as a distinct selling section; the existing page moves toward a size chart.",
 "Expand the appearance promise into a recognizable day without creating body shame.",
 [("Heading","Look put-together. Keep your day comfortable."),
  ("Body","The flattering outline you want, with the soft stretch you want to wear. Pull on UltraSculpt for a morning walk, a coffee run, or an easy outfit that takes you through the rest of your plans."),
  ("Small transition","Start with the shape. Stay for the feel.")],
 [("Look put-together","Names an everyday identity rather than a diagnosis of the reader's body."),
  ("Keep your day comfortable","Extends the supporting benefit into a use occasion without prescribing a workout lifestyle."),
  ("you want / you want","Parallel wording gives appearance and sensation equal personal relevance while keeping appearance first."),
  ("Pull on","Suggests a familiar, simple dressing action. No learning curve is invented."),
  ("morning walk / coffee run / easy outfit","Concrete scenes make the benefit imaginable. They do not assert a demographic such as mother, age group or body size."),
  ("Start / Stay","The pair distinguishes the initial attraction from the reason to keep wearing the product. It is an editorial synthesis of the evidence, not a customer quote.")],
 "After the first conversion opportunity, before detailed construction. This gives less-convinced readers a reason to care about the technical explanation that follows.",
 [("Identification","A plausible everyday-wear role."),("Intensification","Different situations develop the same central benefit."),("Mood","Calm, concrete language avoids exaggerated transformation.")],
 [review("R21AIRMYZYMW0X","Versatile everyday wear and additional purchases."),
  review("RVITX32KEFTOJ","Third pair for daily walks.")],
 "Do not turn 'everyday' into a promise of every possible activity or universal all-day comfort. The intended buying situation is ordinary movement rather than intense training.",
 "Use the selling garment in ordinary walking/seated/outfit scenes. Avoid unrelated gym-performance footage that changes the buyer's expectation.")

section("mechanism","07 · Shape: the simple reason why",
 "Current accordions mention contour waistband, nylon/spandex, four-way stretch, scrunch and butt lift.",
 "Connect the shape promise to the construction we can actually describe.",
 [("Heading","A high waist. A smoother line."),
  ("Body","The high waistband provides tummy control for a smoother midsection, while the soft, stretchy fabric moves with you. Tummy shaping. Flexibility for the rest of your day."),
  ("Close-up labels","High waistband · Tummy shaping · Flexible feel")],
 [("A high waist. A smoother line.","Moves from a recognizable physical feature to the wanted performance. The two short statements avoid burying the connection in invented technology."),
  ("provides tummy control","Uses the accepted shaping premise. It does not invent mesh, compression zones, panels or a patented material."),
  ("for a smoother midsection","Translates control into an appearance result rather than pressure for its own sake."),
  ("while","Links shaping and stretch as simultaneous benefits; it does not claim that softness proves shaping."),
  ("moves with you","Describes flexibility in ordinary motion. Keep the motion asset beside it."),
  ("Tummy shaping","Keeps the location general to the accepted premise. It does not imply individualized placement or guaranteed lower-belly targeting."),
  ("Flexibility for the rest of your day","Returns the mechanism explanation to the use occasion, preventing a feature list from becoming the main pitch.")],
 "After the shopper has accepted the desired result and before coverage. The next reasonable question is how the garment contributes to that outline.",
 [("Mechanization","A modest reason-why explanation tied to real waistband and stretch."),("Sophistication","Meet mechanism competition with visible construction, not a fictional proprietary system."),("Gradualization","Feature → function → daily benefit.")],
 [doc("Performance map","../decision-dossier/product-performance-desire-map.md","Separate construction from performance and desire."),
  review("R19W2X5YSRKFGW","Positive shaping experience."),
  review("RR0ESCQ7B39QF","Opposite shaping report retained.")],
 "Waistband height alone does not prove strong shaping. This section relies on the user's explicit shaping premise plus a construction demonstration. Lower-belly-specific targeting, quantified compression and no-pinching absolutes are not established.",
 "Show actual waistband inside/outside, worn front/side and in motion. Do not publish exact fiber percentages until the listing/label discrepancy is resolved.")

section("coverage","08 · Coverage in the movement that matters",
 "No dedicated coverage demonstration section in the captured page.",
 "Answer the transparency concern before it becomes a purchase veto.",
 [("Heading","Bend with confidence."),
  ("Body","Opaque coverage, with the flexibility to move through your day. See the leggings standing, sitting, and bending so you can get a clearer picture of the fit."),
  ("Proof caption","Shown in the stated color and size, in consistent lighting.")],
 [("Bend","Names the exact action that exposes a difference between standing coverage and movement coverage."),
  ("with confidence","States the emotional result of coverage without implying confidence is impossible in the customer's existing body."),
  ("Opaque coverage","Uses the accepted opacity premise in plain language."),
  ("standing, sitting, and bending","Three concrete views make the demonstration inspectable. A montage with only standing poses is insufficient."),
  ("a clearer picture of the fit","Invites judgment rather than claiming a demonstration guarantees every wearer's outcome."),
  ("stated color and size / consistent lighting","Defines what the visible evidence actually represents.")],
 "After shaping and before practical extras. Coverage can veto a flattering product; answering it here prevents the pocket section from feeling like a distraction from the important doubt.",
 [("Intensification","Product in action and an inspectable test."),("Verification","Put the relevant proof beside the coverage promise."),("Sensitivity","Answer a high-consequence objection before adding another benefit.")],
 [review("R39RGLS64E5GW3","Positive bending-coverage account with photos."),
  review("R1SOG49GXD7UDY","Standing opacity did not extend to bending."),
  review("R3VFB6XMMNQJWW","Color-specific coverage concern.")],
 "Opacity is accepted for this strategy. It does not also establish invisible underwear lines, sweat concealment, white-color performance in every light, or a universal 'squat-proof' meaning.",
 "Film each offered color family at a suitable fit under consistent light. Identify color/size in each demonstration; do not present a black-only demonstration as footage of every color.")

section("pockets","09 · Pockets: practical value",
 "Deep side pockets are asserted in the feature list.",
 "Give the shopper a concrete convenience reason to prefer the pair.",
 [("Heading","Room for the little things you take along."),
  ("Body","Two side pockets keep your everyday essentials close on walks and errands. A practical detail that makes the pair you like wearing even more useful."),
  ("Demo caption","See the pocket opening, depth, and fit with the phone shown.")],
 [("Room","Names usable space without promising a dimension we have not measured."),
  ("the little things you take along","Invites a familiar carrying situation without asserting universal phone compatibility."),
  ("Two side pockets","A clear construction fact supported by the supplier listing and customer accounts."),
  ("close","A location benefit; avoids claiming secured, locked or bounce-free retention."),
  ("walks and errands","Keeps the job specific."),
  ("even more useful","Positions pockets as support for the main appearance/comfort appeal rather than abruptly changing the entire argument."),
  ("the phone shown","Limits a demonstration to its actual object instead of implying every device fits.")],
 "After the appearance, feel and coverage case. This gives a tangible additional reason to choose UltraSculpt before resolving the individual fit question.",
 [("Intensification","Add a fresh practical viewpoint to the ownership picture."),("Creative planning","Address a carrying-task segment without assuming all shoppers use pockets."),("Verification","Show capacity and use instead of a generic pocket icon.")],
 [review("R144Y9ZCT5ONNF","Explicit purchase for phone pockets."),
  review("R95WF47N84IE6","Rejected a cheaper pocketless multipack."),
  review("R2HDI850NSX1VV","Phone started falling out while sitting.")],
 "Do not say 'fits any phone', 'deep enough for every essential', 'never falls out' or 'hands-free on every workout'. Phone capacity and retention differ by geometry and fit.",
 "Measure opening and depth; show a named phone entering and sitting in the pocket, then walking and sitting. Until that proof exists, keep the main copy at 'everyday essentials'.")

section("fit","10 · Fit guide and size help",
 "Current chart covers XS–XXL and a 28-inch inseam; selector also offers 3XL/4XL. Supplier uses grouped size bands.",
 "Help the buyer choose the real garment correctly rather than making a flattering promise compensate for wrong sizing.",
 [("Eyebrow","Find your fit"),
  ("Heading","Choose by your measurements."),
  ("Body","Measure your waist and hips, then compare both with the size guide for these leggings. Check the size label and garment length before choosing each pair."),
  ("Waist instruction","Waist: measure around your natural waist, keeping the tape comfortably level."),
  ("Hip instruction","Hips: measure around the fullest part of your hips with your feet together."),
  ("Help","Between sizes or unsure? Contact us before you order."),
  ("Button","Open the size guide")],
 [("by your measurements","Moves the decision away from assumed brand-to-brand size equivalence."),
  ("both","Prevents choosing on waist alone when hip fit changes stretch and appearance."),
  ("for these leggings","Makes clear that a legacy chart from a different garment is not interchangeable."),
  ("size label and garment length","Targets the known grouped-size and length mismatch."),
  ("each pair","Connects sizing back to the BOGO selector."),
  ("comfortably level","A simple measuring instruction rather than a coercive size-down message."),
  ("Contact us before you order","Offers a reversible next step without inventing a sizing rule or guarantee.")],
 "The size-guide link stays beside the first selector; the fuller guide comes after the benefits. This lets ready buyers choose quickly and careful buyers examine fit before the offer close.",
 [("Redefinition","Reduce a vague fit worry to a manageable measurement task."),("Verification","Use actual size information."),("Sensitivity","Resolve the personal applicability of the promise.")],
 [doc("Product facts","../decision-dossier/product-facts-and-assumptions.json","Observed grouped labels: S–M, L–XL, XXL, 3XL, 4XL; availability still requires mapping."),
  review("R4VBHCU734HFH","High rise did not suit this wearer's proportions."),
  review("RYUFL3QE38O6D","High rise helped a long-torso wearer.")],
 "Do not publish invented measurement ranges, keep the legacy 28-inch chart by default, tell everyone to size down, or equate S–M to a newly labeled XS. 'All sizes' is assortment intent, not a universal fit promise.",
 "Replace the numerical chart with confirmed supplier-body ranges and measured garment lengths for the launch SKU family. Keep grouped labels unless a verified mapping supports another presentation. Confirm Full Length/Capri scope separately.")

section("social-proof","11 · Real-wear proof and customer voices",
 "An empty UGC-wall section exists in the captured HTML. No substantive testimonial block appeared in the main-page text capture.",
 "Answer 'what will this be like for someone in my situation?' using attributable evidence.",
 [("Heading","See the fit on real wearers."),
  ("Intro","A closer look at the shape, feel, and everyday details."),
  ("Card labels","Color worn · Size worn · Height"),
  ("Review link label","Read the full review")],
 [("See the fit","Directs attention to a useful observation rather than a generic popularity claim."),
  ("real wearers","Requires actual wearers of the actual selling garment, with permission. It cannot label synthetic people or unrelated product footage."),
  ("shape, feel, and everyday details","Reinforces the page's main argument and gives contributors specific topics."),
  ("Color / Size / Height","Adds context the next buyer can use. Display only known details; do not fill gaps with guesses."),
  ("Read the full review","Allows inspection of the full statement instead of a meaning-changing excerpt.")],
 "After mechanism and fit so social evidence corroborates an argument the reader understands. One attributable proof item may sit near the hero later; avoid a large, unexplained wall of praise.",
 [("Identification","Relevant wearer context lets the shopper judge applicability."),("Verification","Authentic, attributable statements support a specific claim."),("Reinforcement","Selected experiences develop the existing promise.")],
 [doc("Research archive","../review-archive/review-browser.html","725 reviews are research evidence, including 506 supplier-associated reviews."),
  doc("Collection audit","../decision-dossier/collection-audit.md","Archive size is not a Celeste customer or satisfaction count.")],
 "No finished testimonial text, star average, purchase badge or review count is invented here. Supplier/Amazon reviews cannot silently become Celeste customer reviews. Existing review counts are not edited in this task.",
 "Use genuine Celeste product experiences with consent and exact attribution; or label supplier-product reviews plainly with source and relevant variant after deciding reuse. If suitable evidence is unavailable, omit this module at launch and use original product demonstrations.")

section("offer-close","12 · The full two-pair value argument",
 "Single-item sale/compare-at pricing; no explicit two-pair wardrobe explanation.",
 "Make the offer feel useful after the product has earned consideration.",
 [("Heading","One for today. Another for your rotation."),
  ("Body","Choose two pairs for $49.95. Pick the colors and sizes that work for you, so another pair is ready for another day."),
  ("Offer label","Buy 1, get 1 free"),
  ("Value line","Two pairs. One $49.95 merchandise total."),
  ("Button","Choose my two pairs"),
  ("Footnote","Shipping and any applicable taxes are calculated at checkout.")],
 [("One for today. Another for your rotation.","Gives the second pair a practical purpose. It is not an unverified durability or cost-per-wear calculation."),
  ("two pairs for $49.95","The exact quantity and total are more useful than discount theatrics."),
  ("colors and sizes that work for you","Makes choice the value. This requires the recommended independent-pair selection implementation."),
  ("another day","Matches repeated daily use without guaranteeing a wash schedule or how long the garment lasts."),
  ("merchandise total","Clarifies what the number includes."),
  ("Choose","Returns to the selector rather than silently adding default variants.")],
 "After product proof and fit, so price is evaluated against a coherent ownership picture. The offer also remains visible at the top for people who arrived convinced.",
 [("Redefinition","Frame the bundle as useful wardrobe rotation."),("Intensification","Benefits over repeated occasions."),("Awareness","The offer becomes decisive once belief is sufficient.")],
 [review("RVITX32KEFTOJ","Repeat pair for daily walking."),
  review("R1L4OPVE13W240","Low-price tolerance in a review does not establish value at this offer."),
  doc("Competitor offer context","../decision-dossier/product-to-desire-decision.md","A similar competitor BOGO exists; the offer is not inherently unique.")],
 "Do not imply $49.95 is the cheapest market price or that $24.98 is an exact per-pair split. Keep the simpler bundle total. Any reference-price savings need a valid independent basis.",
 "Verify two-pair fulfillment, choice rules, shipping and refund allocation, actual landed cost and margin. The 'free' item still has COGS.")

section("details-accordion","13 · Product details accordion",
 "Current 'Fabric and feel' claims nylon/spandex, breathability/sweat absorption and four-way stretch.",
 "Give the detail-seeking reader specific information without interrupting the main argument.",
 [("Accordion title","The details"),
  ("Body","High-waisted leggings with tummy shaping, a soft, stretchy feel, opaque coverage, and two side pockets. Made for everyday outfits, walks, and errands."),
  ("Fit note","Check the size guide and the length shown for your selected pair.")],
 [("The details","A familiar ecommerce label is easier to scan than another dramatic sales headline."),
  ("High-waisted / tummy shaping / soft / opaque / two side pockets","Retains the supported or expressly assumed attributes without transferring another product's material system."),
  ("everyday outfits, walks, and errands","Defines the principal job this research supports."),
  ("selected pair","Keeps length and fit tied to the actual variant rather than a universal statement.")],
 "Below the main product argument or immediately beneath the selector as a collapsed accordion. Interested shoppers can inspect details without forcing every visitor through specifications.",
 [("Camouflage","Use familiar product-detail form and direct language; no false independent endorsement."),("Mechanization","Keep explanations proportionate to what is known."),("Mood","Understatement supports credibility.")],
 [doc("Claim register","../decision-dossier/claim-proof-register.csv","Basis and limit for each product claim.")],
 "Breathable, sweat-wicking, sweat-absorbing, nylon, scrunch, butt-lifting panels, exact compression grades and patented fabric are not carried forward from the current page.",
 "Add composition and country/care detail only after current-batch confirmation. This copy intentionally avoids an unverified percentage.")

section("care-accordion","14 · Care accordion",
 "Current page prescribes machine wash cold and other instructions; supplier listing and photographed label conflict.",
 "Help the buyer care for the actual garment while the batch-specific instruction remains unresolved.",
 [("Accordion title","Caring for your leggings"),
  ("Body","Follow the care instructions on your garment's label. If you need help reading the label or checking care instructions before ordering, contact us.")],
 [("your garment's label","The instruction travels with the physical product and avoids silently choosing one of two conflicting online sources."),
  ("before ordering","Makes support available while the purchase is still a choice."),
  ("contact us","A truthful path to help, not an invented wash-performance promise.")],
 "In supporting detail, not the headline argument. Care becomes salient after a shopper considers ownership.",
 [("Verification","Do not turn inconsistent sources into a precise product claim."),("Sensitivity","Answer an ownership question where it belongs.")],
 [review("R31XS6CEE96END","Photo label shows 77% polyester / 23% spandex and hand-wash/hang-dry instructions; current listing says 92/8 and machine wash.")],
 "This is conservative interim copy. It does not resolve batch inconsistency. Do not promise no pilling, no fading or shape retention through a set number of washes.",
 "Obtain current shipment labels and supplier instructions; replace with exact confirmed care steps. Retain records by batch.")

section("returns","15 · Returns: resolve the real offer risk",
 "A full '30-day returns / Not the right fit?' section promises eligibility; the linked policy excludes sale items.",
 "Give a clear, consistent answer before payment, without inventing a wear trial.",
 [("Heading","Returns & eligibility"),
  ("Current-policy body","Please review our return policy before ordering. Our current policy excludes sale items. Contact us if you need help confirming whether your order is eligible."),
  ("Link","Read the return policy")],
 [("eligibility","Names the unresolved issue instead of suggesting that every order qualifies."),
  ("current policy excludes sale items","Makes the relevant limitation explicit rather than hiding it behind a generic link."),
  ("whether your order is eligible","Does not decide that every BOGO is or is not a sale under the store's implementation."),
  ("Read the return policy","Provides the governing detail.")],
 "Beside the final offer and in the FAQ, with a short policy link near the first CTA. An unclear return promise weakens the belief built by the preceding sections.",
 [("Verification","Operational truth is part of belief."),("Sensitivity","Resolve perceived purchase risk at commitment."),("Camouflage","Frank language rather than exaggerated reassurance.")],
 [dict(label="Captured refund policy",url="https://celestelamour.com/policies/refund-policy",note="30 days, unworn/tags/original packaging/proof of purchase; sale-item exclusion; approval process.")],
 "Preferred selling experience: establish a clear BOGO return policy, then write the specific promise. That is a policy decision, not something copy may invent. Do not use 'try for 30 days', 'love it or your money back' or 'risk-free' under the current unworn-only terms.",
 "Decide whether the BOGO is return-eligible, whether both pairs must come back, how partial-bundle refunds are allocated, and who pays return shipping. Align PDP, policy, support and checkout. If eligibility is confirmed, use the conditional replacement in release-decisions.md.",
 "Policy decision required · safe current-policy copy supplied")

section("shipping","16 · Shipping accordion",
 "PDP includes 4–8 business-day arrival language; policy separates processing and transit with several methods.",
 "Make timing and delivered cost understandable without an unsupported arrival guarantee.",
 [("Accordion title","Shipping & delivery"),
  ("Body","Orders are usually processed in 1–3 business days. During busy periods, processing may take up to 5 business days. You'll receive tracking when your order ships."),
  ("US shipping","Free standard US shipping applies to orders of $75 or more. Shipping options and charges are shown at checkout. Delivery time depends on the shipping method and destination."),
  ("International","For available international destinations, delivery is typically 7–21 business days. Any applicable duties, taxes, or customs fees are due on delivery."),
  ("Link","Read the shipping policy")],
 [("usually processed","Separates order handling from delivery and retains the published exception."),
  ("tracking when your order ships","Sets an observable communication event."),
  ("orders of $75 or more","States the threshold without implying the $49.95 bundle reaches it."),
  ("depends on the shipping method and destination","Avoids turning one transit option into a promise for everyone."),
  ("available international destinations / typically","Preserves the published scope and uncertainty.")],
 "Accordion after product details and care, linked near the first purchase action. Timing is essential purchase information but does not need to dominate the main benefit narrative.",
 [("Verification","Follow the current policy rather than compressing processing and transit into a new claim."),("Sensitivity","Answer when and how much before checkout.")],
 [dict(label="Shipping policy",url="https://celestelamour.com/policies/shipping-policy",note="Current service wording captured 20 October 2026.")],
 "The policy is an observed store statement, not independent fulfillment validation. Confirm it remains applicable to the new supplier. Do not add a free-shipping or delivery-date promise to the BOGO.",
 "Verify service mapping for SINOPHANT, checkout rates and delivery estimates. No checkout was submitted in this copy task.")

section("faq","17 · FAQ: objections in buying order",
 "Four questions on sizing, care, compression and delivery. No BOGO or coverage explanation; size wording ends at XXL.",
 "Answer remaining questions directly without repeating a second sales page.",
 [("Section heading","A few things worth knowing"),
  ("How does the two-pair offer work?","Choose a color and size for each pair. The merchandise total for both pairs is $49.95. Shipping and any applicable taxes are calculated at checkout."),
  ("Will they shape my tummy?","UltraSculpt provides strong tummy shaping for a smoother silhouette, with a soft, stretchy feel for everyday wear."),
  ("Are they opaque?","Yes. UltraSculpt provides opaque coverage. Use the size guide to choose your fit, and see the standing and bending views shown on this page."),
  ("How do I choose my size?","Measure your waist and hips, then compare both with the size guide for these leggings. Check the size label and length for each pair. If you're unsure, contact us before ordering."),
  ("Can I wear them for workouts?","They're a comfortable option for walks, everyday movement, and casual wear. If you need specific support for high-impact training, contact us before you order so we can help you check suitability."),
  ("Will my phone fit?","Check the pocket demonstration and dimensions for the pair you're considering. Phone size, case thickness, and garment fit can affect how it sits."),
  ("How do I care for them?","Follow the care instructions on the garment label. Contact us if you need help checking them."),
  ("When will they arrive?","Orders are usually processed in 1–3 business days, or up to 5 during busy periods. Shipping options and charges appear at checkout. Read the shipping policy for transit times and destination details."),
  ("Can I return the offer?","Our current return policy excludes sale items. Please review the policy and contact us to confirm eligibility for this offer before ordering."),
  ("Help link","Still unsure? Ask us")],
 [("A few things worth knowing","A calm invitation suited to familiar ecommerce reading. The answers do the convincing."),
  ("How does … work?","Leads with the distinctive purchase mechanic rather than burying the free-pair requirement."),
  ("Will / Are / How / Can","Mirrors the shopper's decision questions and gives the answer in the first sentence."),
  ("strong tummy shaping / opaque","Maintains the user's accepted premises consistently; does not retreat into ambiguous 'may help' wording."),
  ("specific support for high-impact training","Sets a use-case boundary without claiming the product fails every workout."),
  ("phone size, case thickness, and garment fit","Names the variables behind the contradictory pocket accounts."),
  ("current return policy excludes sale items","The material operational caveat remains visible until resolved."),
  ("Ask us","Short next action for a remaining concern, without a fabricated instant-response promise.")],
 "After the product and offer argument. Arrange by offer → shaping/coverage → fit/use/pockets → ownership/service, matching the questions created by the page rather than an arbitrary company list.",
 [("Gradualization","Follow the decisions the reader has just encountered."),("Sensitivity","Clarify suitability and answer the remaining doubt instead of repeating every benefit.")],
 [doc("Contradictions","../contradictions.json","Pressure tolerance, fit, movement, coverage and pocket use vary."),
  doc("Claim register","../decision-dossier/claim-proof-register.csv","Separates accepted premises from unsupported extensions.")],
 "Phone and coverage references require the demonstrations to exist. If not, replace the phone answer with 'Contact us with your phone model and case dimensions before ordering' and remove 'see the views' until footage is present.",
 "Use the real size chart, functional support link and confirmed offer terms. Update the return answer when the policy decision is made.")

section("final-cta","18 · Final purchase invitation",
 "No dedicated benefit-and-BOGO close in the captured page.",
 "Bring the now-supported promise and the next action together.",
 [("Heading","Bring a smoother fit into your everyday rotation."),
  ("Body","Soft stretch. Tummy shaping. Useful pockets. Choose your two pairs for $49.95."),
  ("Button","Choose my two pairs"),
  ("Small text","Buy 1, get 1 free. Shipping and any applicable taxes are calculated at checkout.")],
 [("Bring","An ownership action rather than a command to fix the reader's body."),
  ("smoother fit","Recalls the hero's main result."),
  ("everyday rotation","Connects the identity and the usefulness of a second pair."),
  ("Soft stretch. Tummy shaping. Useful pockets.","A compact summary catalog after each point has been developed, not another unexplained stack of claims."),
  ("Choose my two pairs","Same destination and action as the earlier chooser. Preserve existing selections.")],
 "After FAQ and policy clarity. The final action follows sufficient information; ready buyers already had earlier opportunities.",
 [("Intensification","Summary catalog at the close."),("Reinforcement","Core promise plus ownership use plus exact offer."),("Momentum","A single, clear next step.")],
 [doc("Decision dossier","../decision-dossier/product-to-desire-decision.md","Main desire and offer sequence.")],
 "No fake countdown, scarcity claim or 'last chance' language. A repeated CTA is not a reason to repeat unsupported guarantees.",
 "Scroll/focus the actual two-pair chooser, retain choices, and show selection errors clearly. Do not add defaults silently.")

section("sticky","19 · Sticky purchase bar and selection feedback",
 "Current sticky summary repeats the long product name, single-item price and 'Select a size'.",
 "Keep the offer available as the shopper evaluates proof, with truthful state-dependent actions.",
 [("Sticky label","UltraSculpt · Two pairs for $49.95"),
  ("Before selection","Choose my two pairs"),
  ("After complete selection","Add my two pairs — $49.95"),
  ("Successful add","Your two pairs are in your bag."),
  ("Cart link","View my bag"),
  ("Loading state","Adding your two pairs…"),
  ("No-items-added error","We couldn't add your pairs. Please check your selections and try again."),
  ("Partial-add error","Your two-pair offer wasn't completed. Review your bag before trying again.")],
 [("Two pairs","Prevents the offer quantity from disappearing when the shopper scrolls."),
  ("Before / after selection","The action changes only when both required choices are complete."),
  ("Your two pairs are in your bag.","Use only after both intended variants and pricing are confirmed. A partial add must not show success."),
  ("No-items-added error","Offer a retry only when the system knows neither item was added."),
  ("Your two-pair offer wasn't completed","A partial add needs reconciliation before a retry. Link to the bag and do not imply the intended price or quantity is complete.")],
 "Appears after the original purchase block leaves view; should not cover useful content on mobile. It returns to or acts on the same chooser, not a second inconsistent product form.",
 [("Momentum","Preserve the next step while attention moves through evidence."),("Awareness","Let convinced readers act when ready."),("Verification","Feedback must match actual cart state.")],
 [doc("Offer brief","../decision-dossier/product-facts-and-assumptions.json","Two-pair total is the transaction being promised.")],
 "Do not show an added-to-cart confirmation merely because one request succeeded. This plan specifies feedback; it does not claim the cart has passed QA.",
 "Test both selections, out-of-stock races, partial request failure, duplicate clicks, back navigation and cart totals using CelesteQAbot in a separate authorized implementation task. Reconcile or roll back partial adds before enabling a retry.")

section("secondary","20 · Cross-sell, recently viewed and footer",
 "Completes the set comes before the return/FAQ argument; recently viewed and a practice-themed footer follow.",
 "Keep the primary purchase path focused while making secondary navigation useful.",
 [("Optional post-selection cross-sell heading","Style it your way"),
  ("Cross-sell body","Explore tops to pair with your leggings."),
  ("Recently viewed heading","Recently viewed"),
  ("Product-page footer line","A flattering fit for everyday movement."),
  ("Help labels","Size guide · Shipping · Returns · Contact us"),
  ("Optional newsletter heading","New colors. Fresh outfit ideas."),
  ("Newsletter body","Get product updates and styling inspiration from Celeste L'Amour."),
  ("Newsletter button","Join the list")],
 [("Style it your way","Keeps choice with the wearer instead of suggesting an additional purchase is required."),
  ("tops to pair","A styling relation; does not claim matching fabric, color or a required set."),
  ("Recently viewed","Familiar utility wording requires no persuasion."),
  ("everyday movement","Matches the chosen product identity."),
  ("New colors / product updates","Uses an optional ongoing interest, not an invented discount or reward."),
  ("Join the list","Describes the subscription action. Use only with the actual configured consent and form.")],
 "Move cross-sells below the main product close or into post-selection/cart flow. Keep recently viewed near the footer. On a paid landing page, delay newsletter interruptions until after the main decision.",
 [("Identification","Maintain the everyday-wear identity."),("Sensitivity","Secondary choices should follow the main buying argument. This layout focus is an editorial choice, not Schwartz's technical definition of Concentration.")],
 [doc("Live page map","live-page-audit.json","Captures the current complementary and footer modules.")],
 "This is product-page placement/copy guidance, not authorization to change a global footer or subscription flow across the store.",
 "Use real compatible cross-sell items and an accurate subscription form. Do not imply a top is included in the $49.95 two-pair legging offer.")

plan = {
 "title":"From research to the landing page",
 "subtitle":"Schwartz journey audit + complete SINOPHANT / $49.95 BOGO copy proposal",
 "date":"20 October 2026",
 "summary":"The foundation is sufficiently developed to write the first complete page. This dossier now applies it to the actual linked PDP: a smoother silhouette leads, comfortable everyday wear qualifies it, visible proof builds belief, fit resolves personal relevance, and two pairs for $49.95 closes the argument. Copy is drafted for review; the Shopify page and ads have not been changed. No copy can be certified perfect before response is measured.",
 "hero":{"headline":"A smoother silhouette. Comfort you can live in.","subhead":"Strong tummy shaping, a soft, stretchy feel, and side pockets for everyday essentials. Your flattering fit for walks, errands, and whatever comes next.","offer":"Buy 1, get 1 free — two pairs for $49.95"},
 "metrics":[{"value":"725","label":"Archived Amazon reviews"},{"value":"506","label":"Supplier-associated reviews"},{"value":"4,017","label":"Captured ad records"},{"value":"20","label":"Page modules drafted"}],
 "journey":[
  {"phase":"1 · Product and market","status":"Planning complete; operational match open","done":"Actual SINOPHANT anchor, performance/desire map, offer, assortment intent and user assumptions established.","remaining":"Current landing SKU family still differs. Map exact children, sizes, lengths, colors, labels and fulfillment. Shaping/opacity remain accepted premises, not a reason to stop drafting."},
  {"phase":"2 · Customer evidence","status":"Sufficient for this draft; collection bounded","done":"Traceable reviews, multi-platform ledger, contradictions, original-photo inspection and archive.","remaining":"No all-review census; 15 observed video-review cases have zero saved videos; broad paid-ad comment attribution is unverified. These are documented research gaps, not prerequisites to writing."},
  {"phase":"3 · Main desire","status":"First hypothesis chosen","done":"Seven desires compared for intensity, staying power and scope, with feasibility separate.","remaining":"Market-wide prevalence and relative purchase response unmeasured. Keep comfort and pockets as challengers."},
  {"phase":"4 · Awareness","status":"Opening strategy applied","done":"Five awareness states mapped; main page assumes result/category-aware ad visitors who may not know Celeste.","remaining":"Actual traffic mix unknown. Align the entry headline and first proof to each tested ad route."},
  {"phase":"5 · Sophistication","status":"Competitive context applied","done":"Captured copy groups and imagery audited; repeated shaping/comfort/mechanism/BOGO patterns identified.","remaining":"No spend or conversion data; missing ad text/video/comments remain missing. No universal stage-five verdict."},
  {"phase":"6 · Creative decisions","status":"Drafted here; assets pending","done":"Everyday-wear personality, message hierarchy, proof order, situational segments and channel continuity specified.","remaining":"Produce real garment demonstrations and authentic brand/customer proof. Differentiate carrying and comfort executions without changing the basic offer."},
  {"phase":"7 · Expression, page and test","status":"Full copy proposal complete; execution pending","done":"38 headline treatments considered previously; 20 page modules now written with word/phrase rationale and Part II application.","remaining":"Review, implement in an unpublished theme, correct product/offer/policy conflicts, QA, authorize launch, then measure purchases, contribution and returns."}
 ],
 "liveAudit":[
  {"part":"Exact requested variant","observed":"45111678894131 resolves to Evening Red / 7/8 Length / XS. Public JSON marks it available; SKU begins hl-everyday-leggings. There are 96 listed variants.","decision":"User reconfirmed SINOPHANT + BOGO. Treat this as the target page to adapt, not proof that its current garment equals the supplier family.","priority":"Critical · product mapping"},
  {"part":"Offer and price","observed":"$49.95 sale price, $59.95 compare-at; one product selector and quantity. No BOGO text or two-pair chooser in captured HTML.","decision":"Implement and verify an explicit two-pair total before applying offer copy. No cart/checkout validation was performed in this read-only review.","priority":"Critical · transaction"},
  {"part":"Size, length, color","observed":"Six colors; 7/8 and Full Length; XS–4XL selector. Chart and FAQ stop at XXL with a blanket 28-inch inseam.","decision":"Replace with the confirmed SINOPHANT variant matrix and actual size/length guide. Do not silently translate grouped sizes.","priority":"Critical · fit"},
  {"part":"Material and mechanism","observed":"Page claims spandex/nylon, breathable/sweat-absorbing, four-way stretch, butt-lifting scrunch, no-pinching hold.","decision":"Draft uses shaping and opacity premises plus soft stretch and actual pockets. Composition/care and extra mechanisms need their own factual match.","priority":"High · claim identity"},
  {"part":"Gallery","observed":"Product media metadata includes slimming, flat-tummy/support, and no-roll/no-slip captions across color groups.","decision":"Audit the image pixels and garment identity during asset production. Replace unsupported no-roll wording; do not assume edited copy corrects embedded image claims.","priority":"High · visual promise"},
  {"part":"Returns","observed":"PDP repeats 30-day return reassurance. Published policy excludes sale items and requires unworn/unused, tags, original packaging and proof of purchase.","decision":"Decide BOGO eligibility and partial-return treatment. Use explicit current-policy wording until aligned; a wear trial cannot be inferred.","priority":"Critical · policy conflict"},
  {"part":"Shipping","observed":"PDP says usual arrival 4–8 business days. Policy separately states 1–3 processing (up to 5) and transit by service; free standard US shipping starts at $75.","decision":"Use processing and checkout-specific shipping wording. $49.95 alone does not qualify for free shipping. Confirm service applies to the supplier.","priority":"High · expectation"},
  {"part":"Main argument","observed":"Current sequence: main product → value props → fit chart → empty UGC → complementary products → returns → FAQ → recently viewed.","decision":"Keep useful fit/service modules; add the desired-result, demonstration, reason-why, coverage, pocket and BOGO argument before secondary shopping.","priority":"High · persuasion"},
  {"part":"Social proof","observed":"UGC section is empty in captured main HTML; no substantive review text appeared in that capture.","decision":"Do not invent testimonials or infer no review app could ever render. Add only attributable, product-matched proof. Research counts are not Celeste ratings.","priority":"High · evidence"}
 ],
 "sections":sections,
 "adRoutes":[
  {"route":"Primary: smoother everyday silhouette","adPromise":"A smoother silhouette you can comfortably live in.","hero":"A smoother silhouette. Comfort you can live in.","firstProof":"Actual garment front/side, then sitting/walking; coverage follows. Proposed medium: a Meta feed carousel or short try-on video for feed/Reels showing this sequence.","holdConstant":"Same supplier, offer, assortment, shipping/returns and core page. Keep the visual identity and wording recognizable from the ad. Emphasize two useful everyday pairs after the outline/feel demonstration."},
  {"route":"Challenger: comfort first","adPromise":"The soft, easy-moving pair you keep reaching for.","hero":"Soft stretch for the days you live in leggings.","firstProof":"Ordinary movement and fabric handling; shaping becomes the next benefit. Proposed medium: the same feed/Reels format and comparable production quality, with a day-in-the-life sequence.","holdConstant":"Same offer, emphasizing wardrobe rotation. For an ad-only desire comparison, send all routes to one common page and accept the continuity tradeoff. For matched journeys, vary only hero/first proof and evaluate the entire journey, not a pure ad effect."},
  {"route":"Narrow segment: carrying essentials","adPromise":"Everyday leggings with room for what comes along.","hero":"Your everyday pair, with pockets that come in handy.","firstProof":"Named phone/object, actual pocket dimensions and seated/walking demonstration. Proposed medium: a close-up walk/errand video in the same placement mix; a static frame alone cannot establish retention.","holdConstant":"Keep phone-retention claims out until tested. Same $49.95 BOGO, emphasizing two practical walking/errand pairs; do not add a different discount to make this route win."},
  {"route":"Product-aware / return visitor","adPromise":"Choose your UltraSculpt pair and get a second pair free.","hero":"Your two-pair UltraSculpt offer: $49.95.","firstProof":"Offer selector and relevant fit/proof summary available immediately.","holdConstant":"Retargeting context must come from an authorized campaign setup, not an assumption that all visitors already know the product."}
 ],
 "proofQueue":[
  {"id":"P1","asset":"Silhouette and everyday motion","shows":"Actual garment front/side, relaxed stance, sitting and walking; same wearer and lighting.","status":"Needed for release","acceptance":"No body reshaping, waist pulling, altered posture or different comparison garment presented as the same condition. Record wearer, color, size and product identity."},
  {"id":"P2","asset":"Waistband reason-why close-up","shows":"Actual high waistband inside/outside and worn.","status":"Needed for mechanism section","acceptance":"Only name construction present in the sample. No borrowed Halara mesh, panels, scrunch or patented technology."},
  {"id":"P3","asset":"Coverage in movement","shows":"Standing/seated/bending views by offered color/size context.","status":"Needed to demonstrate the accepted opacity premise","acceptance":"Known fit and consistent lighting; do not stretch black-only evidence into all-color visual proof. Premise remains accepted while footage is made."},
  {"id":"P4","asset":"Pocket usefulness","shows":"Opening/depth, named phone with case, walking and sitting.","status":"Needed before phone-specific copy","acceptance":"Observe retention with load; describe only tested object/use. Existing reports of pocket failures stay in the research."},
  {"id":"P5","asset":"Assortment and fit records","shows":"Exact supplier child mapping, actual garment labels, body/garment measurement distinction, full-length decision.","status":"Operational dependency","acceptance":"Every advertised size/color combination corresponds to a purchasable, fulfillable child. No invented XS or legacy 28-inch chart."},
  {"id":"P6","asset":"Authentic customer/wearer voices","shows":"Product-specific experience with attribution and useful wearer context.","status":"Optional module until authentic evidence available","acceptance":"Permission and actual product match. No copied Amazon review relabeled as Celeste purchase, no synthetic customer quote, no invented average/count."},
  {"id":"P7","asset":"Offer and service QA receipt","shows":"Two correct pairs, $49.95 merchandise total, shipping/tax clarity, return treatment, error states.","status":"Required before live release","acceptance":"Bot-tagged unpublished-theme QA; no charge/order without authorization. Record partial-add behavior and offer allocation. Align PDP/policy/cart."}
 ],
 "nextSteps":[
  {"step":"1 · Review this message system","status":"Ready now","action":"Choose the primary draft or specific edits. Main decision is already made provisionally; do not restart research without a decision-changing question.","owner":"Owner + copy review"},
  {"step":"2 · Resolve release decisions","status":"Open","action":"Confirm exact supplier mapping, length scope, mixed-pair selection, BOGO return rules, batch fabric/care, fulfillment timing and landed economics.","owner":"Owner / supplier / operations"},
  {"step":"3 · Produce proof","status":"Open","action":"Create P1–P5 original product demonstrations and data. Gather P6 only through authorized customer/creator work.","owner":"Creative + product"},
  {"step":"4 · Implement draft PDP","status":"Not started","action":"Build in an unpublished theme using this section map and copy; keep source-matched media, both pickers open, correct sizing, accessible selection feedback and clear price.","owner":"Store implementation"},
  {"step":"5 · Verify the complete journey","status":"Not started","action":"Check ad promise → exact page variant → selected two-pair cart → checkout terms, mobile/desktop, media/color matching, inventory and service text. Preserve unrelated review counts.","owner":"QA using CelesteQAbot"},
  {"step":"6 · Run a defined purchase test","status":"Not started","action":"Once launch is authorized, compare appearance+comfort against comfort first; use multiple executions and a prechosen purchase/contribution threshold. Test pockets after retention proof. No spend level or sample-size certainty is invented here.","owner":"Paid media"},
  {"step":"7 · Learn from actual buyers","status":"Not started","action":"Compare purchase conversion, contribution after free-item COGS/shipping/fees/returns, order quality and return reasons. Use authorized post-purchase research. Revise the desire if comfort or another motive repeatedly drives stronger qualified buying.","owner":"Analysis + operations"}
 ],
 "documents":[
  {"label":"Copy only — all 20 modules","path":"copy-only.md"},
  {"label":"Full copy and wording rationale","path":"copy-and-rationale.md"},
  {"label":"Schwartz journey audit","path":"schwartz-journey-audit.md"},
  {"label":"Evidence-to-copy map","path":"evidence-to-copy-map.md"},
  {"label":"Release decisions and policy alternatives","path":"release-decisions.md"},
  {"label":"Final book-to-copy completion audit","path":"final-completion-audit.md"},
  {"label":"Live page capture and exact variant facts","path":"live-page-audit.json"},
  {"label":"Original decision dossier","path":"../decision-dossier/index.html"},
  {"label":"Book reading notes and coverage limits","path":"../book-foundation/breakthrough-advertising-reading-notes.md"}
 ],
 "limitations":[
  "This is the strongest first draft supported by the brief, not a scientifically perfect or proven winner. Word/phrase explanations describe editorial intent, not measured causal effects.",
  "The user reconfirmed SINOPHANT + $49.95 BOGO on 20 October. Tummy control, strong shaping and opacity remain accepted planning premises throughout. They are not repeatedly reopened as approval gates.",
  "This turn read the live product HTML, public product JSON and policies with CelesteQAbot. It did not test cart, checkout, dynamic-app rendering or actual delivery, and it did not edit the storefront.",
  "Book page references point to printed and PDF chapter ranges in the supplied edition. These are original applications, not claims that Schwartz prescribed this exact landing-page layout or these exact words.",
  "All available 239 PDF pages were covered in the prior reading record. Missing introduction page xiv and index remain missing; some reproduced-ad fine print is degraded. No claim of reading absent pages is made.",
  "Part II's techniques are a toolkit, not seven mandatory blocks. Expert authority, guarantees, customer reactions, numerical claims, dramatic before/after contrasts and comparative attacks are not added merely to tick boxes.",
  "The existing source corpus is bounded and purposive. Repeated complaints, ad counts and review ratings do not establish demand shares, ad effectiveness or population-wide preference.",
  "No full customer video archive or broad verified paid-ad comment linkage exists. These remain on the research backlog, separately from the immediate copy and operational work."
 ]
}
(OUT/"copy-plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

intro = """# UltraSculpt landing-page copy — review draft

20 October 2026. Product: SINOPHANT B0CKZ4ZWYG family. Offer: buy one, get one free; two pairs for $49.95. The user reconfirmed this basis. Tummy control, strong shaping and opacity are accepted planning premises.

This copy has not been installed on Shopify. 'Draft ready' is not a claim that operational conditions or proof assets are complete. Modules referring to footage require that footage; the numerical size chart and testimonials are deliberately not fabricated. The returns block uses the current policy until the BOGO eligibility conflict is resolved.

"""
clean=[intro]
full=[intro,"## Strategic spine\n\n"+plan["summary"]+"\n"]
for s in sections:
    bits=["## "+s["title"]+"\n"]
    for c in s["copy"]:
        bits.append("**"+c["label"]+"**\n\n"+c["text"]+"\n")
    clean.extend(bits)
    full.extend(bits)
    full.append("### Why these words\n")
    for r in s["rationale"]:
        full.append("- **"+r["phrase"]+"** — "+r["why"])
    full.append("\n### Why here\n\n"+s["order"]+"\n")
    full.append("### Schwartz application\n")
    for t in s["techniques"]:
        full.append("- **"+t["name"]+"** ("+t["reference"]+"): "+t["application"])
    full.append("\n### Evidence and contradiction\n")
    for e in s["evidence"]:
        full.append("- ["+e["label"]+"]("+e["url"]+"): "+e["note"])
    full.append("\n**Boundary:** "+s["contradiction"]+"\n\n**Required proof / implementation:** "+s["proof"]+"\n")
(OUT/"copy-only.md").write_text("\n".join(clean),encoding="utf-8")
(OUT/"copy-and-rationale.md").write_text("\n".join(full),encoding="utf-8")

release = """# Release decisions — separate copy decisions from operating decisions

This is a review-only copy build. No Shopify theme, product, policy, discount, campaign, cart or order was changed.

## Confirmed direction

- SINOPHANT B0CKZ4ZWYG supplier family, reconfirmed by the owner on 20 October.
- Two pairs for $49.95, buy one get one free.
- All supplier sizes/colors intended, subject to actual child mapping and availability.
- Tummy control, strong shaping and opacity are true planning premises for this session.
- Main message: a smoother silhouette with comfortable everyday wear.

## Decisions the page cannot silently make

| Decision | Why it matters | Recommendation / usable next action |
|---|---|---|
| Current PDP product versus supplier family | Exact linked variant is Evening Red / 7/8 / XS; supplier anchor is Full Length / L–XL / Black with grouped sizing. | Owner reconfirmed supplier. Remap the page's sellable variants before implementation; do not use the current SKU identity as supplier proof. |
| Length assortment | Supplier selector exposes Full Length and Capri; the live site offers 7/8 and Full Length. | Start with the confirmed Full Length family; obtain a specific decision before adding another length. |
| Mixed colors and sizes in BOGO | Proposed copy says to choose each pair independently. | Implement two independent pickers and verify offer eligibility for both. If restrictions exist, show them before the CTA and revise the copy. |
| Return eligibility | PDP says 30 days; policy excludes sale items. | Define BOGO eligibility explicitly, including both/one-pair returns, refund allocation and shipping charge. Then update all relevant surfaces together. |
| Material and care | Listing 92/8 machine wash conflicts with photographed 77/23 hand-wash label. | Get current batch labels/specs; until then use soft/stretchy feel and follow-label care copy. |
| Fulfillment terms | Public policy is observed, not a test of SINOPHANT fulfillment. | Confirm processing, transit, tracking and stock handling before presenting them for the new SKU family. |
| Economics | Free pair has cost; cheap Amazon review tolerance does not establish this offer's margin or value. | Include both pairs, shipping subsidy, fees, returns/refunds and acquisition cost in the contribution model. Do not invent a target CAC from the research. |

## Conditional stronger return copy

Use the following only if the owner explicitly makes this BOGO eligible and the policy, support process and cart reflect the same terms:

**Heading:** Need a different fit?

**Body:** You have 30 days from delivery to request an eligible return. Keep the items unworn, with tags and in their original packaging, and retain your proof of purchase. Contact us before sending anything back. We'll explain the return steps and how your two-pair offer is handled.

**Link:** Read the BOGO return terms

The final linked terms still need the real full/partial-bundle refund rule, return-shipping charges and approval process. Do not call this a wear trial, free return or guaranteed refund. If the offer is final sale, say that clearly near the CTA and in the FAQ instead of displaying the conditional paragraph.

## Proposed actual page order

Announcement → hero/gallery + two-pair selector → short service facts → everyday outcome → actual waistband explanation → coverage demonstration → pocket demonstration → fit → authentic wearer proof if available → two-pair value → supporting details/care/shipping/return accordions → FAQ → final CTA → optional cross-sell/recently viewed/footer.

This is the long-form reading path. The offer and size guide are available at the top; a sticky CTA lets a convinced shopper act without finishing the page. The seven Schwartz techniques are not seven required page blocks.

## Phase gate after this dossier

The copy and strategy are reviewable now. Store implementation, original proof production, exact supply/offer/service consistency, bot-tagged QA and an authorized live test remain. Missing customer videos and paid-ad comment attribution stay in the research backlog; they do not require delaying all drafting.

## A test that can teach us something

1. Start with appearance-plus-comfort versus comfort first. Keep supplier, price/offer, audience eligibility, placement mix, format and production quality comparable; use multiple executions per route.
2. Decide whether the experiment tests ads alone or matched ad-to-page journeys. Ads alone use a common page; matched journeys may vary hero/first proof but the result is then attributable to the journey package, not solely the ad.
3. Set a purchase/contribution threshold and minimum observation window using actual traffic, baseline conversion and costs before launch. No universal sample size, spend number or early stopping rule is justified by this research alone.
4. Evaluate purchase conversion and contribution after both pairs' cost, shipping, payment fees and expected refunds/returns. CTR and attention diagnose communication; they cannot certify the best selling desire.
5. Use authorized buyer-reason and return-reason collection to see whether the promise caused choice and whether experience matched it. Do not contact customers without authorization.
6. Add the phone/pocket route after capacity and retention footage exist. Test no-roll only after separate evidence; it is not included in the accepted shaping/opacity premise.

## Final editorial checklist

- Desire: one principal outcome leads; features support it.
- Identification: ordinary outfits and motion, without invented age, motherhood or body dissatisfaction.
- Belief: actual construction, honest demonstrations, correct variant and consistent service terms.
- Intensification: each module adds a new viewpoint; it does not repeat 'snatched' in different words.
- Gradualization: outcome → how/why → important objections → personal fit → purchase.
- Redefinition: the second pair is useful rotation; sizing becomes a measurement task.
- Mechanization: real waistband/stretch, no invented proprietary technology or discount backstory.
- Concentration: considered and intentionally not used as a comparative attack. Chapter 12 requires showing an alternative's weakness that this product actually overcomes; current evidence does not justify a generalized competitor-superiority table. Focused navigation alone is not this technique.
- Camouflage: familiar product-page labels and frank language, not fake journalism or independent authority.
- Verification: proof sits next to the claim and its scope is clear.
- Reinforcement/interweaving: shaping and comfort strengthen the same appeal.
- Sensitivity/momentum: the page answers the question it just created and offers the next useful action.
- Mood: confident, warm, concrete; no shame, fake urgency or absolute miracle claims.

The headline wording and section order are reasoned creative choices. Their annotations are explanations, not measured proof that an individual word improves conversion.
"""
(OUT/"release-decisions.md").write_text(release,encoding="utf-8")

audit=ROOT/".audit/landing-copy"
if (audit/"capture-receipt.json").is_file():
    p=json.loads((audit/"product-data.json").read_text(encoding="utf-8"))
    v=next(x for x in p["variants"] if x["id"]==45111678894131)
    live={"scope":"Read-only tagged HTTP capture; not cart/checkout or dynamic app QA.",
      "capture":json.loads((audit/"capture-receipt.json").read_text()),
      "product":{"id":p["id"],"title":p["title"],"price":p["price"],"compareAt":p["compare_at_price"],"variantCount":len(p["variants"]),"options":p["options"]},
      "requestedVariant":{k:v.get(k) for k in ["id","title","sku","available","price","compare_at_price"]},
      "sections":json.loads((audit/"product-sections.json").read_text(encoding="utf-8")),
      "audit":plan["liveAudit"]}
    (OUT/"live-page-audit.json").write_text(json.dumps(live,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"authored","sections":len(sections),"rationaleEntries":sum(len(s["rationale"]) for s in sections),"path":str(OUT)}))
