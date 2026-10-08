"""Measured TC gallery behaviour + UI spec (evidence = audit/data/gallery/g01..g13 logs and audit/shots/gallery/*.png;
source = audit/behaviour/tc-src/pretty/*.js line numbers). Merged into tc_media.json by build_tc_media.py."""

S = "audit/behaviour/tc-src/pretty/"
PG = S + "asset__product-gallery.pretty.js"
LP = S + "asset__liquid-pdp.pretty.js"
CP = S + "asset__custom-pack.pretty.js"
PC = S + "asset__product-colors.pretty.js"
PF = S + "ctor__product-form.pretty.js"
GL = S + "asset__global.pretty.js"

TEMPLATE = {
    "slot_0_video": "OPTIONAL carousel video (4:5, autoplay muted loop playsinline, 12-13 s). Server-rendered only for products with their own video metafield (packs: the-staple-6-pack, all-white-classic-crews-6-pack, all-black-...-10-pack = 3/19). After an in-page tile/swatch swap EVERY product gets one: its own, else the current page product's video (video_data.family_carousel_video).",
    "slot_1": "pack_hero - ghost-mannequin cascade of exactly the pack's shirts, no model, light-grey ground (2160x2700 4:5; legacy All Black / All White 3- and 6-Packs are 1500x1500 1:1, cropped by object-fit:cover). Always unique to the pack. Same image = the tile thumbnail (?width=150).",
    "slot_2": "first colour of the pack on-model, front knee-up (JUN_2 studio shot). 19/19 packs.",
    "slot_3": "callout infographic (--DETAILS) in 13/19 packs (all core-colour packs except standard-classic-crew-3 and tc-classic-crews-6); seasonal + flash packs have none.",
    "slots_4_to_n-1": "multi-colour packs: one more on-model front shot per remaining colour, in tile-colour order (3-Packs and some 6-Packs give each colour 2 shots: front knee-up + full body or crop). Single-colour packs: the same colour's pose set - back, profile or chest crop, hem crop / fabric pinch, full body.",
    "slot_last": "fabric_card (texture in the shirt colour + 'Ultra Soft Feel / Breathable / Perfect Stretch' icons + composition) in 14/19 packs; Seasonal + Flash packs end on a fabric macro photo or a chest crop, and the Black & White 10-Pack ends on a full-body shot.",
    "length": "6-9 images per pack (+ optional video): 1 pack has 6, 2 have 7, 11 have 8, 5 have 9 -> 6-10 slides. Top Seller 3/6/10 all have 9.",
    "variants": "4 sub-templates: (A) core multi-colour 'one model shot per colour' [hero, c1 front, DETAILS, c2..cN fronts, fabric card] = staple-6, classic-crews-10, staple-classic-crew-10, the-classic-3; (B) core 2-3 colours 'two or three shots per colour' [hero, c1 front, DETAILS, c1 full, c2 front, c2 full, c3 front, c3 crop, fabric card] = standard-tees-3 (Top Seller 3), black-white-6 (3 shots per colour), black-and-white-10 (colours interleaved, no fabric card), tc-classic-crews-6 (no DETAILS), standard-classic-crew-3 (no DETAILS, 3/2/1 shots); (C) single colour [hero, front, DETAILS, back, profile/chest crop, hem crop/pinch, full body, fabric card] = all-black 3/6/10, all-white 3/6/10; (D) new colours (Seasonal, Flash Deal) [hero, c1 front, c1 full, c2 front, c2 full, c3 front, c3 crop/full, c3 crop or fabric macro] - no DETAILS, no fabric card.",
    "reuse": "On-model shots are a shared studio library re-used across packs (often re-uploaded under new file names): e.g. the Black JUN_2 front shot appears in 9 packs, White JUN_2 in 10, black DETAILS in 8; Seasonal 3-Pack and 6-Pack share 7 of 8 images (only the hero differs); All Black 3/6 and All White 3/6 share 7; Flash 3/6 share 5 of 8. Only the pack hero is always unique: 31 of 153 pack media are unique to one pack (19 of them are the heroes).",
    "singles": "Singles template (29 colours): [own video if any] + front knee-up, ghost flat product shot, DETAILS, back, profile, sleeve pose, collar pinch, chest crop, hem crop, full body, (XXL big-and-tall set x5 on core colours), fabric card. Media 1 (front) feeds the bundle gallery; media 2 (ghost flat) feeds the Custom Pack slot thumbnails.",
    "custom_pack": "custom-classic-crew-{3,6,10}-pack: ONE image each - a grey folded stack in a branded bag reading 'TRUE CLASSIC / CUSTOM / Custom Pack' (1264x1568; 10-Pack 1121x1403). Used as the Custom Pack tile (?width=300) and as the sole main-gallery image while the bundle is empty.",
}

BEHAVIOUR = [
    {"state": "first load (direct URL, pack page)",
     "mobile": "Slides = [video if own] + media. The FIRST TWO media are merged into one 'paired' slide (2 columns, 195x244 each, gallery 244px tall, autoHeight) -> the shopper sees [video | pack hero] (staple) or [pack hero | first on-model] (All Black, Seasonal). Swiping to any other slide grows the gallery to 390x488 (autoHeight); back to slide 0 shrinks it to 244.",
     "desktop": "No pairing. Opens on swiper index 1: staple (has video) -> pack hero, video is thumb 1; video-less packs (All Black, Seasonal) -> the first on-model photo, pack hero is thumb 1. Server flag data-use-first-image-on-load='true' only where the product has a video.",
     "source": [PG + ":76 getInitialSlide (pack && !useFirstImageOnLoad -> 1; video at 0 -> 1)", PG + ":93 shouldPairFirstMobileSlides (max-width:500px, >=2 slides)", PG + ":121 pairFirstTwoMobileSlides", PG + ":36 autoHeight: isPairedMobileLayout"],
     "evidence": ["g01/g08 logs", "shots/gallery/g01_the-staple-6-pack_m.png", "g08_m_load_all-black-6-pack_v.png", "g07_d_s00_load.png"]},
    {"state": "switch curated pack tile (same tier)",
     "what": "No network for the gallery: media come from the PDP context JSON (packs_data_json[].media) via updateGalleryMedia(product.media, product.carousel_video, video_data). Video = the pack's own, else the page product's video (on the staple page every pack gets the 2832b8b5 fabric-hand video, SD-480p source). Gallery destroyed + rebuilt; URL -> /products/<pack>?variant=<same size>. Mobile: paired slide 0 ([video | hero]). Desktop: lands on the pack hero (slideTo(hasVideoAtPosition0 ? 1 : 0)) - i.e. after a tile click desktop shows the hero, unlike a direct load of a video-less pack.",
     "source": [LP + ":633 handleProductChange -> :644 updateGallery(productFound), :650 updateProductGalleryPosition({useFirstImageForPacks:true})", LP + ":943 updateProductGalleryPosition", PG + ":229 updateGalleryMedia (video splice at video_position, slideTo :382)"],
     "evidence": ["g04_m t01..t05", "g07_d d05_tile_seasonal", "shots/gallery/g04_m_t01_seasonal.png"]},
    {"state": "re-tap the already-selected tile",
     "what": "goToPosition(0) -> back to slide 0 (mobile: paired slide; desktop: the video if the pack has one, else the hero). Uses pointerdown to remember 'was checked'.",
     "source": [PC + ":44 trackPackTileState, :48 resetSelectedPackTileGallery", PG + ":384 goToPosition"], "evidence": ["g04_m t03_retap", "g07_d d05b_retap"]},
    {"state": "switch tier (10 / 6 / 3 / Singles)",
     "what": "Each tier is a separate product: section HTML for the tier's default pack is fetched and the gallery innerHTML replaced (updateGallery), thumbs rebuilt, then slideTo(0). Desktop therefore shows index 0 = the video when that product has a server-rendered video (6-Pack staple), else the hero (3-Pack, 10-Pack). Mobile: paired slide. Packs without their own video (3-Pack, 10-Pack defaults) show NO video after a tier switch. With the Custom Pack open, a numeric tier switch keeps bundle mode and shows the new tier's bag render.",
     "source": [LP + ":669 handlePackSizeChange (useFirstImageForPacks = size != 'Single')", LP + ":811 prepareFullProductInfoHtml (forces data-use-first-image-on-load / -for-packs)", LP + ":1298 updateProductGalleryFromHtml", PG + ":210 updateGallery (slideTo(0,0) at :227)", LP + ":2119 handlePackSizeChangeWithCustomPack"],
     "evidence": ["g03_m s17-s19", "g07_d d09_tier3 (hero, no video), d10_tier6 (video active)", "g05_m b10_tier3_in_bundle"]},
    {"state": "Customize on a tile (bundle mode)",
     "what": "Main gallery = one image per UNIQUE colour in slot order, each = that single's media[0] (on-model front knee-up), alt = the single's title ('Black Classic Crew Neck'); no video. 6-colour Top Seller -> 6 images (mobile: [Black | Carbon] paired + 4). 2-colour Black & White -> 2 images (one paired slide). 1-colour All Black -> that single's FULL image list (15 images, video dropped). Empty bundle (Custom Pack tile) -> the bundle product's single bag image (fallback custom-pack-shirts-in-bag.jpg).",
     "source": [LP + ":2021 revealTCustomPack -> :2041 preFillBundleFromPack -> enterBundleMode :2219 -> :2410 applyBundleProductPresentation", LP + ":2332 getBundleSelectionGalleryMedia", LP + ":2388 updateBundleGalleryFromSelections", CP + ":365 renderSlots (calls it on every slot change)"],
     "evidence": ["g05_m b01/b02/b03/b08", "g07_d d06/d07", "shots/gallery/g05_m_b02_customize_black.png"]},
    {"state": "edit a slot (popup)",
     "what": "The popup has its OWN product-gallery: the slot single's media + its own video (or the page video) at index 0, opened on index 1 (first image), 2.25 slides per view, 4px gap (8px >=768px), loop, progress bar, no thumbs; picking another swatch in the popup swaps that gallery to the new single's media. Slot thumbnails = the single's media[1] (ghost flat) at ?width=400. 'Update' replaces the slot -> renderSlots -> the MAIN gallery is recomputed (deduped colours in slot order).",
     "source": [CP + ":327 openSheet -> :204 refreshModalGallery", CP + ":76 handleModalSwatchChange", CP + ":417 getSlotImageUrl (media[1] || media[0], width=400)", PG + ":24-37 custom-pack swiper params (2.25, 4/8)"],
     "evidence": ["g05_m b04/b05/b06/b07", "g07_d d06b_popup_navy", "shots/gallery/g05_m_b04_popup.png"]},
    {"state": "change Length (Short/Regular/Tall) or Hem (Straight/Curved)",
     "what": "YES the images change: each option is a different product (e.g. 6-Pack Tall = all-black-tall-straight-hem 6-Pack, Curved = short-sleeve-curved-hem-crew-6-pack, Short = the Short SINGLE black-short-classic-crew-neck on every tier). Section HTML swap of that product's server gallery (its own video if any - the Curved packs have e07910ef), slideTo(0), bundle mode exited, URL changes to the other product.",
     "source": [LP + ":533 handleStyleChange (exitBundleMode, handleDataUpdateBig 'style')", LP + ":763 handleDataUpdateBig -> updateProductGalleryFromHtml"],
     "evidence": ["g07_d d11-d15", "g04_m y01-y03"]},
    {"state": "Singles colour swatch",
     "what": "Same JSON path as a tile: [single's own video, else the page video] + the single's media (9-16 images). Mobile paired [video | front]; desktop lands on index 1 (first image). No size-driven move (variants have no featured image).",
     "source": [LP + ":633 handleProductChange", LP + ":983 updateGallery"], "evidence": ["g03_m s19-s21"]},
    {"state": "select a size",
     "what": "Gallery does not move or change (stays on the current slide). Only the URL ?variant= updates (history.replaceState). Every pack/single variant has featured_image_position = null, so goToPosition never fires.",
     "source": [LP + ":351 handleOptionValueChange -> :434 updateProductGalleryPosition", LP + ":943", LP + ":1325 updateURL"], "evidence": ["g02_m s03->s04 (stayed on real 3)", "g07_d d18 (stayed on 5)"]},
]

UI = {
    "mobile_390": {"main": "full-bleed 390px, no radius (<=500px), slide 390x488 (4:5); paired slide 2x195x244, gallery height 244 then 488 (autoHeight)",
                   "progress_bar": "4px, track #DBDBDB, fill #000, at the bottom edge of the image, fill = (index+1)/N (Swiper progressbar), hidden >=500px",
                   "arrows": "hidden <=500px", "thumbs": "hidden <=500px", "swipe": "Swiper, loop:true, slidesPerView 1, spaceBetween 0 (2 at >=500)", "tap": "no lightbox / no zoom (tap opens nothing)",
                   "pre_init": "before Swiper init only .is-initial-gallery-slide is displayed (grid stack) - no flash of other slides"},
    "desktop_1440": {"layout": "gallery column 608px: vertical thumb rail 69x87 (4:5, radius 5, gap 12, 5.5 visible) + 12px gap + main 527x659 (4:5, radius 5, bg #DBDBDB, object-fit cover); product info column 608px",
                     "active_thumb": "::after inset 0, 2px solid #000, radius 5px", "video_thumb": "poster image + centred 18px play icon (circle rgba(0,0,0,.5) + white triangle, .video-thumb-play-icon)",
                     "arrows": "20x60, bg rgba(255,255,255,.6), 1px #DBDBDB border, radius 6, 11x20 chevron SVG, 8px in from each edge, vertically centred, loop (never disabled)",
                     "progress_bar": "hidden", "zoom": "hover (mouse) zoom x3 at >=768px: .zoomed -> transform: scale(3), transform-origin follows the pointer (--zoom-pos-x/y %), transition transform .1s ease-out, cursor crosshair (>=1200px), container overflow hidden",
                     "wheel": "horizontal trackpad / mouse-wheel moves the gallery at >=769px (forceToAxis, releaseOnEdges)", "src": "images ?width=1420 with srcset 275/550/710/1420; thumbs ?width=100"},
    "overlays": {"MODEL_INFO": "alt text containing 'MODEL_INFO: <text>' renders a caption pill on that image: absolute bottom/left/right 10px, centred, width fit-content, padding 4px 12px, radius 5px, bg rgba(255,255,255,.7), 700 14px (12px <=400px), letter-spacing .36px; alt attribute keeps the full string. Used on the Short single ('Model is 5'8\" wearing size M short'), on NO pack.",
                 "promo": ".gallery-promo-text-overlay (same pill, bottom-left) only on clearance products", "skeleton": "shimmer gradient #E0E0E0/#F5F5F5 1.5s behind every image until load"},
    "custom_pack_popup_gallery": "2.25 slides per view, gap 4 (8 >=768), image radius 8px desktop / 0 mobile (full-bleed in the sheet), thumbs hidden, progress bar under the photos",
    "authored_css_file": "audit/data/gallery/tc_gallery_css_rules.css",
}

AROUND = {
    "cart_and_drawer": "NOT observed (adding to cart on TC is forbidden); from source + product JSON: a curated pack adds ONE line of the pack product (cart/add, product-form :114) - no variant has its own image, so Shopify's line image = the product featured image = gallery slot 1 pack hero. A Custom Pack adds ONE line of the bundle parent variant custom-classic-crew-N-pack with property _bundleInfo = '<variantId>b<qty>g...' (product-form :219-:261) -> the line image is the bag render. The drawer opens with a skeleton line while adding (cart.setLineItemSkeleton). The post-ATC modal/analytics use the FIRST <img> in .liquid-pdp__gallery-main (on the staple page that is the hidden video poster).",
    "url_and_variant": "?variant= only pre-selects the size (selectedSize 'S') - the gallery is identical with or without it (seasonal page loaded both ways). The handle in the URL decides the gallery. Tile / tier / size / length / hem changes rewrite the URL with history.replaceState (/products/<handle>?variant=<id kept for the chosen size>); nothing reads the URL back into the gallery after load.",
    "tiles": "Tile thumbnail = the pack's slot 1 hero (?width=150, alt = pack title); Custom Pack tile = bag render (?width=300, empty alt) placed 2nd; collapsed row shows 3 curated tiles + Custom Pack + a '+' tile. Flash Deal tiles have no Customize bar.",
    "family_cards_above_gallery": "'+ Curved Hem' row = product-family cards (Classic Crew #1 Best Seller, Active Crew #2, Pima Cotton Blend #3, Heavy Crew #4, Pocket Crew #5): 400x500 (4:5) on-model photo per family, rank pill bottom-left (#1 is yellow 'Best Seller'), name + '+ Curved Hem' note (.pfc-hem-note); 120x155 cards on mobile in a horizontal scroller; empty alt. Same images reused in the on-page family comparison grid further down.",
    "compare_links": "'Compare Lengths' / 'Compare Hems' (mobile shows 'Compare') are <open-length-comparison data-comparison-type='length|hem' role=button> custom elements next to the option labels; they do not touch the gallery (their modal could not be captured - a ReCart overlay intercepts clicks).",
    "video_details": "Carousel videos are Shopify-hosted mp4 (HD-720p 1.6 Mbps on server render; JS swaps use sources[0] = SD-480p); <video autoplay loop muted playsinline preload=metadata> + a hidden poster <img>; no code pauses it on slide change (Chrome pauses muted autoplay while off-screen). Desktop thumb uses the poster with a play icon.",
}

ALT = {
    "pattern": "Descriptive sentence per image, written per upload (AI-caption style: 'Man wearing a black t-shirt against a gray background'), often naming a DIFFERENT product (e.g. 'The Variety 8-Pack: Ultra soft...' on the 6-Pack fabric card, 'Core Long Sleeve Crew Neck T-Shirt 3-Pack' on a short-sleeve card, 'Woodland Shades Crew Neck' on a Black shot, 'CombinedListingTest Classic Crew Neck', 'Set of black and white polo shirts' on the B/W tee hero, 'textured purple fabric' on teal Citadel).",
    "empty": "8 images have NO alt: the Flash Deal 3- and 6-Pack heroes, the Seasonal 3-Pack hero, the two Heather Navy shots (Flash 3-Pack) and the three Custom Pack bag renders; the family cards and the Custom Pack tile <img> also render alt=''.",
    "functional_tags": "'MODEL_INFO: ...' suffix becomes a visible caption; 'swap-heather-green' is an internal tag left as alt on a Heather Military Green shot (2 packs).",
    "bundle_mode": "Bundle gallery images get alt = the single's title ('Navy Classic Crew Neck'); slot thumbnails alt = colour name.",
}
