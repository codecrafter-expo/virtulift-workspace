# Bootcut mapping review

Read-only Shopify Admin audit: product7844806590515, Sculpt Pocket Bootcut Legging,100variants:20colors Ã— XS/S/M/L/XL. Current cap $15 per item, ideally below $10. This is a color-direction plan, not a completed or approved supplier mapping.

## Orders to prioritize

| Order | Variant | Shopify variant ID |
|---|---|---|
|1191|Black M|44369665359923|
|1191 and1159|Hazelnut Black M|44369666342963|
|1159|Carbon M|44369665196083|

Previously observed supplier leads requiring refreshed selected offer: SINOPHANT Black M B0F294YKFY $9.99; Brown M B0F296982S $11.99; previously linked Carbon source B0F29446QQ $11.99. Do not infer supplier color from the original mapped color; inspect each selected source. Web fetch of Black child currently returns cache miss.

## All color directions

Confidence refers to interpreting original Shopify swatch metadata, not supplier visual equivalence. Each row applies to all five original sizes. Supplier exact shade availability and images remain pending.

| Original | Shopify swatch | Closest supplier color direction | Confidence / issue |
|---|---|---|---|
|Carbon|#292E37|Dark grey with blue cast|High original hue; navy may be too blue|
|Black|#000000|Black|High|
|Volcanic Ash|#484848|Dark grey|High|
|Deep Woodland Green|#49523B|Army/olive green|High|
|Mood Indigo|#343A4E|Dark navy|High|
|Night's Purple|#55434F|Muted dark purple|Medium; bright purple differs|
|Dawn Brown|#78695A|Taupe/khaki brown|Medium; dark brown differs|
|Hazelnut Black|#3B3632|Very dark brown|High; ordinary medium brown may be too light|
|Navy Peony|#223A5B|Navy blue|High|
|Thick Earthy Brown|#59493A|Dark brown|High|
|Evening Red|#5C363E|Burgundy/wine|High|
|June Bug|#254B45|Dark green with teal cast|Medium; army green is yellower|
|Aura Orange|#B4262D|Deep red|Swatch contradicts orange name; inspect original image before mapping|
|Silent Blue|#4D535E|Dark blue-grey|Medium; navy/darkgrey compare visually|
|Pink Power|#D36893|Medium pink|High; pale pink differs|
|Blue Flower Gray|#8C9AA3|Light blue-grey|Medium; darkgrey is substantial brightness change|
|Fusion Coral|#FF8477|Coral/salmon|High original hue; unresolved if supplier lacks coral|
|Baby Lavender|#A3A8D1|Pale lavender/periwinkle|High original hue; dark purple is substantial change|
|Iceberg Green|#8E9B90|Muted pale sage|High original hue; dark/army green is substantial change|
|Grass Grey Green|#5A5843|Muted olive/army green|High|

Do not choose a dark same-hue item solely to populate a missing pale-color mapping. Closest substitutions still need a defensible visual comparison.

## Fit and construction

Original description: V-shaped waistband, long bootcut, pockets,68%nylon/32%elastane. Original current body chart waist/hip inches: XS25.5â€“26.5/35â€“36; S27â€“28/36.5â€“37.5; M28.5â€“30.5/38â€“40; L31â€“33.5/40.5â€“43; XL34â€“36.5/43.5â€“46.

The detailed chart contains generic Full28inch and7/8 25inch lengths although product only offers Color and Size. Another chart field says27inch for XS/S. Thus exact original inseam is internally inconsistent; do not claim exact28inch match. Compare supplier published chart before choosing size; do not reuse SM/LXL straight-leg mapping automatically for single-letter bootcut sizes.

Original priority images: Carbon https://cdn.shopify.com/s/files/1/0670/5181/4963/files/083479510917.jpg?v=1780181466 ; Black https://cdn.shopify.com/s/files/1/0670/5181/4963/files/636124637176.jpg?v=1780181466 ; HazelnutBlack https://cdn.shopify.com/s/files/1/0670/5181/4963/files/721378858600.png?v=1780181469 . AuraOrange https://cdn.shopify.com/s/files/1/0670/5181/4963/files/010492345191.png?v=1780181470 .


## Fresh October9 verification and broader family

Shopify Admin reconfirmed100 originalvariants,20colors x5sizes; all IDs/images saved in bootcut-original-catalog-fresh.json. Original orderedM chart is waist28.5â€“30.5in,hip38â€“40in,US8â€“10. Size labels must follow supplierchart comparison, not automaticM=M.

Boerfmian B0DRCQCL64 is a coordinator-supplied13.97 lead with15colors andXSâ€“XXL. PrimaryAmazonweb fetch failed; secondaryindex suggests NavyBlue,Black,Brown,DustyPink,Grey,Khaki,LightBlue,Lilac,OliveGreen,Pink,MossGreen,Fuchsia,Caramel,Indigo,CoffeeBrown. Parent must verify actualselectedprice andavailablelabels. This palette improveslightblue/lilac/pink/olive coverage overSINOPHANT but doesnotestablishWine,Red,Coral ormuteddarkPurple. Never use secondaryindex as proof ofliveprice/stock.

All100 originalrows now have cautious color directions in bootcut-100-color-directions.json, no inventedASINs/sizes. Highest-risk gaps are Night'sPurple,EveningRed,AuraOrange(deepredspecificallyforBootcut),FusionCoral; JuneBug andIcebergGreen requirevisuals tojudgeMossGreen. EarlierBlackM SINOPHANT B0F294YKFY9.99, BrownM B0F296982S11.99 andNavyM B0F29446QQ11.99 remainhistoricalcandidateobservations, notfreshvalidatedoffers. No new mapping orordereligibilityconfirmed.


## Coordinator live visual corrections

Boerfmian Pink B0DRCQXXBN is visually salmon/coral, close to FusionCoral#FF8477; selectedXL13.97stock. Fuchsia appears darkpurple/wine, not brightmagenta; DustyPink is mauve. These live observations supersede prior color-name guesses. ChildIDs/prices for eachsize still needchecking. IcebergGreen remainsunresolved: familyOliveGreen/MossGreen look too dark. Targetedwebsearch foundnoverifiedAmazonUSsagebootcutpocketsunder15; useparentAmazonUI.

Coordinator SINOPHANTbodychart: Swaist24â€“27/hip34â€“37,M27â€“30/37â€“40,L30â€“33/40â€“43,XL33â€“36/43â€“46,XXL36â€“39/46â€“49. OriginalXS bestfitsS; originalS alsoS with waist27â€“28 partially aboveSrange, M bestM withwaist30.5 above30, L bestL withwaist33.5 above33, XL bestXL withwaist36.5 above36. Fullrangeexactfit remainsimperfect; don'tblindlyupsizeentirecatalog.
