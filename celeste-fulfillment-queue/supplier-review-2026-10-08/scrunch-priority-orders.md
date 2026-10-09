# Scrunch Pocket priority order checklist

Target ORIGINAL Shopify product7988997128243 (200variants). Products8003770875955 and8003771170867 are different Part1/Part2 storefront products; mapping them does not establish resolution of these existing orders.

Latest cap: $15 per item, ideally below $10. Coordinator owns live changes. No purchases by research agent.

|Order|Original variant|Variant ID|Current source|Required action|
|---|---|---|---|---|
|1208|Black7/8 M|44935878770739|B0F6YJXG1N $16.99|Find <=15 selected black source retaining scrunch and pockets; current source exceeds cap|
|1206|Hot Fudge7/8 S|44935879065651|B0HHH4M6RQ $13.99|Recheck selected brown shade, supplier chart, inseam and stock; price supplied by coordinator|
|1206|Night's Purple7/8 S|44935880376371|B0G8J19NWZ $24.98|Replace with <=15 purple scrunch+pocket source|
|1206|Blackberry Cordial7/8 S|44935882178611|B0FQ4V14KT $13.99|Recheck selected berry shade, supplier chart, inseam and stock; price supplied by coordinator|

Completion requires source association on these original variant IDs, saved monitoring state, and actual order eligibility for Send To Auto Order. A source merely appearing on another product is insufficient. AutoDS100-row display behavior versus200original variants still needs live verification; no supported workaround established in this review.

Web primary requests for B0HHH4M6RQ and B0FQ4V14KT returned cache misses. No inferred child identity from ASIN alone. Existing Heathyoga family has side pockets and scrunch/V-back shaping; original M body hips38–40 maps closer to HeathyogaL38.5–41 than M36.5–38.5. Thus fixing only price on existing M source would not settle fit. HeathyogaBlackL B0F6YJD7NK remains price-unverified against the current cap.

Rejected search distractions: SogetdoBlackM25inch B0F9LNCKMX is indexed24.99 and does not establish pockets; Sogetdo pockets family B0F8R95C2D/B0F8R3GDD8 is indexed about25. These are not budget-compliant substitutes. Walmart WGRFFH20780322000 is purpleL capri/textured at13.99, not a verified originalSmall7/8 match.

## Latest live feedback and remaining evidence

Coordinator live check: HeathyogaBlackL B0F6YJD7NK is $16.99 new; $15.07 used is neither within cap nor an acceptable new-product replacement. Reject both offers for this task. Secondary $13.99 family indexing was stale relative to the live result.

Coordinator live check: DLOODA B0H541WHY4 DeepGreyM is $12.99 in stock; Black color tile shows $14.99. Selected Black child IDs, body chart, rear construction and inseam are not yet extracted. Primary web requests to both /dp/B0H541WHY4 and /gp/product/B0H541WHY4 fail. Indexed family sizes XS/S/M/L/XL only; do not assume XXL exists. Title establishes pockets/no-front-seam/butt-lifting, not scrunch. Other indexed DLOODA charts belong to FLARE B0DDL9BX7B/B0DDL7GQGN and must not be reused for these straight leggings.

Additional targeted purple searches produced no verified Amazon US purple scrunch+side-pocket selected child under$15. RXRXCOCO search results include overbudget UK leggings and two-piece sets, which do not resolve the order. Night'sPurple replacement remains open; no fabricated source or size mapping.

## Original catalog first100 audit

Read autods_catalog_review.json original product7988997128243:200variants, hasNextPage=false. First100 contain Black,Carbon,HotFudge,MoodIndigo,VolcanicAsh,DeepWoodlandGreen,Night'sPurple,AuraOrange,EveningRed each10variants (bothlengths×5sizes); JuneBug7/8 only5; VallartaBlue7/8 only5. Row101 begins VallartaBlueFullLengthXS.

|Order|Variant|1-based catalog row|First100 coverage|
|---|---|---|---|
|1208|Black7/8M|3|Yes|
|1206|HotFudge7/8S|22|Yes|
|1206|Night'sPurple7/8S|62|Yes|
|1170|CarbonFullL|19|Yes|
|1168|BlackFullM|8|Yes|
|1189|PinkPower7/8L|109|No|
|1206|BlackberryCordial7/8S|117|No|

Thus a first100-only mapping potentially covers5of7remaining lines, not all orders. #1206 retains an outside-first100 line. Actual AutoDS display order and successful save/order eligibility require coordinator verification.

Latest coordinator verified DLOODABlackM B0H537LK4N $11.99 in stock. DLOODA chart waist/hips: XS24–26/33–36; S26–28/36–38; M28–30/38–41; L30–33/41–44; XL33–36/44–47; XXL36–40/47–50. All25inch inseam,80poly/20spandex,highwaist,no-frontseam,Vback,2deep sidepockets,actualscrunchunconfirmed. Closest originalXS→XS,S→S,M→M,L→L,XL→XL; minor range gaps: originalMwaist30.5 versus30, Lwaist33.5 versus33, XLwaist36.5 versus36. OriginalXSupperwaist26.5 versus26. FullLength rows mappedto25inch lose3in comparedwith original28inch specification. Original7/8 length25inch aligns. These are approximate-fit substitutions, not exact construction matches.
