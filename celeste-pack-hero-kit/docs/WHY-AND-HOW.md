# Celeste pack hero images - prompt pack (True Classic method)

> **Background reading.** The runnable kit is `celeste-pack-hero-kit.zip`: its `jobs.json`, `prompts/` and `RUNBOOK-FOR-CLAUDE.md` are what to run. They add the True Classic reference photos and send each colour's photos only once per chat. Both use the warm grey **#DEDDDB**, matching True Classic's newer tiles and the reference photos.


Prompts for the pack tiles on the UltraSculpt and Sculpt Scrunch PDPs, built from a study of True Classic's pack photography on 2026-10-06. Every reference photo named below is already saved in `celeste-qty-break/hero-refs/`, ready to drag into ChatGPT.

---

## 1. What True Classic does

Measured from 11 pack tiles, the Custom Pack tile and 5 bottoms/activewear packs.

- **Every curated pack is its own product, with one hero photo.** That photo is the pack tile *and* the first image in the pack's gallery; photos 2-3 are on-model shots of single colours.
- **Invisible-mannequin garments.** Each garment is a ghost-mannequin front view - 3D, as if worn, nobody visible. The same garment is repeated in each colour; only the colour changes.
- **A diagonal cascade, in listing order.** Colour 1 sits at the back-left and highest; each next colour steps right and down in front of the previous one; the last colour is front-right and fully visible. "Black, Navy, Carbon" means black at the back, carbon at the front.
- **Pants are spread wider than shirts.** In TC's chino-pants 3-pack, the closest thing they sell to leggings, each pant is ~27% of the frame wide and ~58% tall, steps ~21% right and ~4% down, and covers only about a quarter of the pant behind it. Shirts overlap far more heavily.
- **Six-packs keep the same footprint as three-packs.** The garments just get smaller and the steps tighter.
- **Background:** seamless flat light grey - **#E8E8E8** on most tiles, a warmer **#DEDDDB** on the newest ones. No gradient, no floor, no props.
- **Light:** soft and even, with faint shadows only where garments overlap.
- **Framing:** portrait **4:5, 2160 x 2700** (that's True Classic's size - your own photos are 2414 x 2800, and the images are made to match yours; see section 8). Garments fill ~84% of the width (shirts) or ~70% (pants) and ~63-67% of the height, with ~17-21% empty space above and ~16-20% below. The bottom margin matters: the tile's "Customize" bar covers the bottom of the image.
- **No text, logos, badges or props** on curated pack images.
- **Their colour line-ups are neutrals-led.** 3-packs: Top Seller (Black/Navy/Carbon), All White, Black/Navy/White, Stealth (Black/Navy/Military Green), All Black, Core (Black/White/Carbon). 6-packs: The Staple (six different, dark to light), Black x3 + White x3, All Black, Black x2/Navy x2/White x2, All White.
- **The Custom Pack tile is a different, generic image:** a folded stack in a clear poly bag, "CUSTOM" faint on the top garment, the brand wordmark above and "Custom Pack" below. **TC does not make an image for each custom colour combination.** When a shopper builds their own pack, the slots show single-colour photos, so the only image custom combinations need is that one tile.

## 2. What your PDPs do today

- **Tiles are composed in code** from each colour's own model photo, sliced into columns. It works, but it reads as "three photos", not a pack.
- **Presets are auto-generated from colour order**, because no `custom.pack_config` is set. UltraSculpt's "Top Seller" tile is currently Black / Dawn Brown / Tibetan Red, which isn't what sells.
- **The Custom Pack tile is drawn in CSS.**
- **You already own the building block.** UltraSculpt **Black (photo 11)** and **Deep Woodland Green, Night's Purple and Grass Grey Green (photo 8)** are product-only ghost shots of the legging on light grey - exactly the single garment a TC-style cascade repeats. They're saved in `hero-refs/_style-anchors/` and used as the style anchors below.
- **Real sales by colour** (orders since 2025-10-01): UltraSculpt **Black 9, Mood Indigo 3, Hot Fudge 2**, Volcanic Ash 1, Majolica Blue 1 (16 units). Sculpt Scrunch has 3 units in total, too few to name its own top seller, so its "Top Seller" pack uses the line-wide sellers.

## 3. Recommended line-up (TC's logic, your colours)

Order = back-left to front-right, exactly as it should appear in the photo.

### UltraSculpt High-Rise Pocket Legging

| pack | colours (back to front) | mirrors |
|---|---|---|
| **3-Pack Top Seller** | Black, Mood Indigo, Hot Fudge | TC 'Top Seller' (Black/Navy/Carbon) -> your three best sellers by units |
| **3-Pack All Black** | Black, Black, Black | TC 'All Black' |
| **3-Pack Core** | Black, Volcanic Ash, Almond Milk | TC 'Core' (Black/Carbon/White): dark, mid, light neutral |
| **3-Pack Stealth** | Black, Carbon, Deep Woodland Green | TC 'Stealth' (Black/Navy/Military Green); your Carbon photographs as deep navy |
| **3-Pack Classic** | Black, Carbon, Almond Milk | TC 'Classic' (Black/Navy/White) |
| **3-Pack Earth** | Hot Fudge, Dawn Brown, Almond Milk | Celeste-only: earth tones (TC's 'All White' slot) |
| **6-Pack The Staple** | Black, Carbon, Mood Indigo, Hot Fudge, Volcanic Ash, Almond Milk | TC 'The Staple' 6-Pack: six different, dark to light |
| **6-Pack Black + Almond** | Black, Black, Black, Almond Milk, Almond Milk, Almond Milk | TC Black x3 + White x3 |
| **6-Pack All Black** | Black, Black, Black, Black, Black, Black | TC 'All Black' 6-Pack |
| **6-Pack Classic** | Black, Black, Carbon, Carbon, Almond Milk, Almond Milk | TC Black x2 / Navy x2 / White x2 |
| **6-Pack Earth** | Chocolate Torte, Hot Fudge, Thick Earthy Brown, Dawn Brown, Buckskin, Almond Milk | Celeste-only: six earth tones, dark to light |

### Sculpt Scrunch Pocket Legging

| pack | colours (back to front) | mirrors |
|---|---|---|
| **3-Pack Top Seller** | Black, Mood Indigo, Hot Fudge | line-wide best sellers (Scrunch alone has only 3 units sold) |
| **3-Pack All Black** | Black, Black, Black | TC 'All Black' |
| **3-Pack Core** | Black, Volcanic Ash, Blue Flower Gray | TC 'Core'; Scrunch has no Almond Milk, Blue Flower Gray is its light neutral |
| **3-Pack Stealth** | Black, Carbon, Deep Woodland Green | TC 'Stealth' |
| **3-Pack Classic** | Black, Carbon, Blue Flower Gray | TC 'Classic' |
| **3-Pack Earth** | Hot Fudge, Dawn Brown, Thick Earthy Brown | Celeste-only: earth tones |
| **6-Pack The Staple** | Black, Carbon, Mood Indigo, Hot Fudge, Volcanic Ash, Blue Flower Gray | TC 'The Staple': six different, dark to light |
| **6-Pack Black + Blue Flower Gray** | Black, Black, Black, Blue Flower Gray, Blue Flower Gray, Blue Flower Gray | TC Black x3 + White x3 |
| **6-Pack All Black** | Black, Black, Black, Black, Black, Black | TC 'All Black' 6-Pack |
| **6-Pack Classic** | Black, Black, Carbon, Carbon, Volcanic Ash, Volcanic Ash | TC Black x2 / Navy x2 / White x2 |
| **6-Pack Earth** | Hot Fudge, Hot Fudge, Thick Earthy Brown, Thick Earthy Brown, Dawn Brown, Dawn Brown | Celeste-only: earth tones |

Celeste's **Carbon** photographs as a deep navy, so it plays TC's Navy role. **Almond Milk** (UltraSculpt) and **Blue Flower Gray** (Sculpt Scrunch, which has no Almond Milk) play TC's White role. Swap any colour you like; the prompts are written so a colour change is the only edit.

---

## 4. Two ways to make them

**Path A - True Classic's own method (recommended).** TC's packs are composites: one ghost garment per colour, arranged in the cascade. Generate **one ghost legging per colourway** (section 5): 11 for UltraSculpt and 9 for Sculpt Scrunch, and you already own UltraSculpt Black and Deep Woodland Green. A small script then places them in the exact cascade on exact #DEDDDB, at the shape of your own product photos (2414 x 2800). Every tile matches, any future colour combination costs nothing, and the same single-colour shots can also serve as the bundle-slot photos. The script is mine to write on request.

**Path B - one generation per pack (no code).** Use the session setup plus one short prompt per pack (section 6): 22 images, plus the Custom Pack tile. It's the fastest route, but each image is generated independently, so check that the background and the garment match across tiles.

---

## 5. Path A - single ghost legging, one per colourway

Start a new ChatGPT chat, attach the two style anchors (`hero-refs/_style-anchors/ultrasculpt-black-ghost.png` and `hero-refs/_style-anchors/ultrasculpt-deep-woodland-green-ghost.jpg`), and paste the session setup from section 6 for the product. Then, for each colour, attach its reference photos and send:

```text
ONE legging only, centred, in the style of the attached style anchors, same canvas and margins as the session rules.
Colour: {COLOUR} ({HEX}) - match the attached reference photo(s) for this colour exactly.
```

### UltraSculpt High-Rise Pocket Legging

| colour | hex | attach |
|---|---|---|
| Almond Milk | `#D6D0BD` | `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png` |
| Black | `#000000` | `hero-refs/ultrasculpt/black__ghost.png` |
| Buckskin | `#D89F6D` | `hero-refs/ultrasculpt/buckskin__front.png` + `hero-refs/ultrasculpt/buckskin__swatch.png` |
| Carbon | `#263640` | `hero-refs/ultrasculpt/carbon__front.png` + `hero-refs/ultrasculpt/carbon__swatch.png` |
| Chocolate Torte | `#392D2F` | `hero-refs/ultrasculpt/chocolate-torte__front.png` + `hero-refs/ultrasculpt/chocolate-torte__swatch.png` |
| Dawn Brown | `#726458` | `hero-refs/ultrasculpt/dawn-brown__front.png` |
| Deep Woodland Green | `#334531` | `hero-refs/ultrasculpt/deep-woodland-green__ghost.jpg` + `hero-refs/ultrasculpt/deep-woodland-green__front.jpg` |
| Hot Fudge | `#3A2B28` | `hero-refs/ultrasculpt/hot-fudge__front.png` + `hero-refs/ultrasculpt/hot-fudge__swatch.png` |
| Mood Indigo | `#3F4356` | `hero-refs/ultrasculpt/mood-indigo__front.png` + `hero-refs/ultrasculpt/mood-indigo__swatch.png` |
| Thick Earthy Brown | `#725743` | `hero-refs/ultrasculpt/thick-earthy-brown__front.png` + `hero-refs/ultrasculpt/thick-earthy-brown__swatch.png` |
| Volcanic Ash | `#49494D` | `hero-refs/ultrasculpt/volcanic-ash__front.png` + `hero-refs/ultrasculpt/volcanic-ash__swatch.png` |

### Sculpt Scrunch Pocket Legging

| colour | hex | attach |
|---|---|---|
| Black | `#000000` | `hero-refs/scrunch/black__front.png` |
| Blue Flower Gray | `#8A95A5` | `hero-refs/scrunch/blue-flower-gray__front.png` + `hero-refs/scrunch/blue-flower-gray__swatch.png` |
| Carbon | `#263640` | `hero-refs/scrunch/carbon__front.png` |
| Dawn Brown | `#706357` | `hero-refs/scrunch/dawn-brown__front.png` + `hero-refs/scrunch/dawn-brown__swatch.png` |
| Deep Woodland Green | `#334531` | `hero-refs/scrunch/deep-woodland-green__front.jpg` + `hero-refs/scrunch/deep-woodland-green__swatch.png` |
| Hot Fudge | `#483B35` | `hero-refs/scrunch/hot-fudge__front.png` + `hero-refs/scrunch/hot-fudge__swatch.png` |
| Mood Indigo | `#383D50` | `hero-refs/scrunch/mood-indigo__front.png` + `hero-refs/scrunch/mood-indigo__swatch.png` |
| Thick Earthy Brown | `#6A503F` | `hero-refs/scrunch/thick-earthy-brown__front.png` + `hero-refs/scrunch/thick-earthy-brown__swatch.png` |
| Volcanic Ash | `#454547` | `hero-refs/scrunch/volcanic-ash__front.png` + `hero-refs/scrunch/volcanic-ash__swatch.png` |

---

## 6. Path B - whole packs

### UltraSculpt High-Rise Pocket Legging

**Session setup.** New chat, attach `hero-refs/_style-anchors/ultrasculpt-black-ghost.png` and `hero-refs/_style-anchors/ultrasculpt-deep-woodland-green-ghost.jpg`, then paste:

```text
Remember these rules for EVERY image I ask for in this chat. They define one consistent product-photo style.

STYLE ANCHORS (attached): these show exactly how a single legging must look - an invisible-mannequin ("ghost mannequin") product shot, front view, upright, full length, on plain light grey. Copy that presentation, lighting and fabric rendering. Do not copy their colour unless I ask for it.

PRODUCT: Celeste L'Amour UltraSculpt High-Rise Pocket Legging - women's high-rise training leggings: a wide, smooth, high-rise waistband sitting at the natural waist; one side pocket on the outer thigh of each leg (two pockets, both visible from the front); no front seam - the front is smooth; a skinny fit that tapers to the ankle; full length. Fabric is smooth, opaque nylon/elastane with a soft matte-to-satin sheen and gentle compression contours.

PRESENTATION: every legging is shown front-on, upright and three-dimensional as if worn by an invisible body - waistband at the top, both legs straight down and slightly apart, the whole garment visible from waistband to ankle cuff. No person, no skin, no visible mannequin, no hanger, no feet, no shoes. Every legging in an image is the SAME size, shape and pose - only the colour changes.

BACKGROUND: seamless, perfectly flat warm light grey #DEDDDB (True Classic's newer tone) from edge to edge. No gradient, no vignette, no floor line, no props.

LIGHT: soft, even, diffused studio light with a gentle key from the upper right, so each legging casts a faint, soft shadow onto the legging behind it. Clean fabric: no wrinkles, lint or stray threads.

CANVAS: portrait 2:3 (1024 x 1536). Keep the group centred: leave about 24% empty background above it and about 24% below it, and keep it within the central 85% of the width. The image will be cropped to the shape of my other product photos (2414 x 2800) and shown in 4:5 frames, so nothing may sit near any edge.

COLOUR: match every colour to the reference photo I attach for it. The hex code is a guide; the photo is the truth. Colours must not drift toward each other.

NEVER add text, logos, labels, size tags, price tags, watermarks, badges, borders, people, or extra garments. Reply "Ready" and wait for my first pack.
```

#### 3-Pack Top Seller - save as `celeste-ultrasculpt-3pack-top-seller.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`; Mood Indigo: `hero-refs/ultrasculpt/mood-indigo__front.png` + `hero-refs/ultrasculpt/mood-indigo__swatch.png`; Hot Fudge: `hero-refs/ultrasculpt/hot-fudge__front.png` + `hero-refs/ultrasculpt/hot-fudge__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Mood Indigo (#3F4356)
3. Hot Fudge (#3A2B28)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack All Black - save as `celeste-ultrasculpt-3pack-all-black.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Black (#000000)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Core - save as `celeste-ultrasculpt-3pack-core.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`; Volcanic Ash: `hero-refs/ultrasculpt/volcanic-ash__front.png` + `hero-refs/ultrasculpt/volcanic-ash__swatch.png`; Almond Milk: `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Volcanic Ash (#49494D)
3. Almond Milk (#D6D0BD)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Stealth - save as `celeste-ultrasculpt-3pack-stealth.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`; Carbon: `hero-refs/ultrasculpt/carbon__front.png` + `hero-refs/ultrasculpt/carbon__swatch.png`; Deep Woodland Green: `hero-refs/ultrasculpt/deep-woodland-green__ghost.jpg` + `hero-refs/ultrasculpt/deep-woodland-green__front.jpg`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Carbon (#263640)
3. Deep Woodland Green (#334531)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Classic - save as `celeste-ultrasculpt-3pack-classic.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`; Carbon: `hero-refs/ultrasculpt/carbon__front.png` + `hero-refs/ultrasculpt/carbon__swatch.png`; Almond Milk: `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Carbon (#263640)
3. Almond Milk (#D6D0BD)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Earth - save as `celeste-ultrasculpt-3pack-earth.png`

Attach: Hot Fudge: `hero-refs/ultrasculpt/hot-fudge__front.png` + `hero-refs/ultrasculpt/hot-fudge__swatch.png`; Dawn Brown: `hero-refs/ultrasculpt/dawn-brown__front.png`; Almond Milk: `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Hot Fudge (#3A2B28)
2. Dawn Brown (#726458)
3. Almond Milk (#D6D0BD)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 6-Pack The Staple - save as `celeste-ultrasculpt-6pack-staple.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`; Carbon: `hero-refs/ultrasculpt/carbon__front.png` + `hero-refs/ultrasculpt/carbon__swatch.png`; Mood Indigo: `hero-refs/ultrasculpt/mood-indigo__front.png` + `hero-refs/ultrasculpt/mood-indigo__swatch.png`; Hot Fudge: `hero-refs/ultrasculpt/hot-fudge__front.png` + `hero-refs/ultrasculpt/hot-fudge__swatch.png`; Volcanic Ash: `hero-refs/ultrasculpt/volcanic-ash__front.png` + `hero-refs/ultrasculpt/volcanic-ash__swatch.png`; Almond Milk: `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Carbon (#263640)
3. Mood Indigo (#3F4356)
4. Hot Fudge (#3A2B28)
5. Volcanic Ash (#49494D)
6. Almond Milk (#D6D0BD)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack Black + Almond - save as `celeste-ultrasculpt-6pack-black-light.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`; Almond Milk: `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Black (#000000)
4. Almond Milk (#D6D0BD)
5. Almond Milk (#D6D0BD)
6. Almond Milk (#D6D0BD)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack All Black - save as `celeste-ultrasculpt-6pack-all-black.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Black (#000000)
4. Black (#000000)
5. Black (#000000)
6. Black (#000000)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack Classic - save as `celeste-ultrasculpt-6pack-classic.png`

Attach: Black: `hero-refs/ultrasculpt/black__ghost.png`; Carbon: `hero-refs/ultrasculpt/carbon__front.png` + `hero-refs/ultrasculpt/carbon__swatch.png`; Almond Milk: `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Carbon (#263640)
4. Carbon (#263640)
5. Almond Milk (#D6D0BD)
6. Almond Milk (#D6D0BD)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack Earth - save as `celeste-ultrasculpt-6pack-earth.png`

Attach: Chocolate Torte: `hero-refs/ultrasculpt/chocolate-torte__front.png` + `hero-refs/ultrasculpt/chocolate-torte__swatch.png`; Hot Fudge: `hero-refs/ultrasculpt/hot-fudge__front.png` + `hero-refs/ultrasculpt/hot-fudge__swatch.png`; Thick Earthy Brown: `hero-refs/ultrasculpt/thick-earthy-brown__front.png` + `hero-refs/ultrasculpt/thick-earthy-brown__swatch.png`; Dawn Brown: `hero-refs/ultrasculpt/dawn-brown__front.png`; Buckskin: `hero-refs/ultrasculpt/buckskin__front.png` + `hero-refs/ultrasculpt/buckskin__swatch.png`; Almond Milk: `hero-refs/ultrasculpt/almond-milk__front.png` + `hero-refs/ultrasculpt/almond-milk__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Chocolate Torte (#392D2F)
2. Hot Fudge (#3A2B28)
3. Thick Earthy Brown (#725743)
4. Dawn Brown (#726458)
5. Buckskin (#D89F6D)
6. Almond Milk (#D6D0BD)
Follow every session rule. Exactly six leggings, nothing else.
```

### Sculpt Scrunch Pocket Legging

**Session setup.** New chat, attach `hero-refs/_style-anchors/ultrasculpt-black-ghost.png` and `hero-refs/_style-anchors/ultrasculpt-deep-woodland-green-ghost.jpg` and `hero-refs/scrunch/black__front.png` (so the model sees the V-shaped waistband; the anchors are UltraSculpt shots and are there for style only), then paste:

```text
Remember these rules for EVERY image I ask for in this chat. They define one consistent product-photo style.

STYLE ANCHORS (attached): these show exactly how a single legging must look - an invisible-mannequin ("ghost mannequin") product shot, front view, upright, full length, on plain light grey. Copy that presentation, lighting and fabric rendering. Do not copy their colour unless I ask for it.

PRODUCT: Celeste L'Amour Sculpt Scrunch Pocket Legging - women's high-waisted sculpting leggings: a high waistband that dips into a shallow V at the centre front; one side pocket on the outer thigh of each leg (two pockets, both visible from the front); no front seam; subtle curve-enhancing seams; a skinny fit that tapers to the ankle; full length. The booty-lift scrunch is on the BACK seat and must not appear on the front. Fabric is smooth, opaque nylon/elastane with a soft matte-to-satin sheen and gentle compression contours.

PRESENTATION: every legging is shown front-on, upright and three-dimensional as if worn by an invisible body - waistband at the top, both legs straight down and slightly apart, the whole garment visible from waistband to ankle cuff. No person, no skin, no visible mannequin, no hanger, no feet, no shoes. Every legging in an image is the SAME size, shape and pose - only the colour changes.

BACKGROUND: seamless, perfectly flat warm light grey #DEDDDB (True Classic's newer tone) from edge to edge. No gradient, no vignette, no floor line, no props.

LIGHT: soft, even, diffused studio light with a gentle key from the upper right, so each legging casts a faint, soft shadow onto the legging behind it. Clean fabric: no wrinkles, lint or stray threads.

CANVAS: portrait 2:3 (1024 x 1536). Keep the group centred: leave about 24% empty background above it and about 24% below it, and keep it within the central 85% of the width. The image will be cropped to the shape of my other product photos (2414 x 2800) and shown in 4:5 frames, so nothing may sit near any edge.

COLOUR: match every colour to the reference photo I attach for it. The hex code is a guide; the photo is the truth. Colours must not drift toward each other.

NEVER add text, logos, labels, size tags, price tags, watermarks, badges, borders, people, or extra garments. Reply "Ready" and wait for my first pack.
```

#### 3-Pack Top Seller - save as `celeste-scrunch-3pack-top-seller.png`

Attach: Black: `hero-refs/scrunch/black__front.png`; Mood Indigo: `hero-refs/scrunch/mood-indigo__front.png` + `hero-refs/scrunch/mood-indigo__swatch.png`; Hot Fudge: `hero-refs/scrunch/hot-fudge__front.png` + `hero-refs/scrunch/hot-fudge__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Mood Indigo (#383D50)
3. Hot Fudge (#483B35)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack All Black - save as `celeste-scrunch-3pack-all-black.png`

Attach: Black: `hero-refs/scrunch/black__front.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Black (#000000)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Core - save as `celeste-scrunch-3pack-core.png`

Attach: Black: `hero-refs/scrunch/black__front.png`; Volcanic Ash: `hero-refs/scrunch/volcanic-ash__front.png` + `hero-refs/scrunch/volcanic-ash__swatch.png`; Blue Flower Gray: `hero-refs/scrunch/blue-flower-gray__front.png` + `hero-refs/scrunch/blue-flower-gray__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Volcanic Ash (#454547)
3. Blue Flower Gray (#8A95A5)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Stealth - save as `celeste-scrunch-3pack-stealth.png`

Attach: Black: `hero-refs/scrunch/black__front.png`; Carbon: `hero-refs/scrunch/carbon__front.png`; Deep Woodland Green: `hero-refs/scrunch/deep-woodland-green__front.jpg` + `hero-refs/scrunch/deep-woodland-green__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Carbon (#263640)
3. Deep Woodland Green (#334531)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Classic - save as `celeste-scrunch-3pack-classic.png`

Attach: Black: `hero-refs/scrunch/black__front.png`; Carbon: `hero-refs/scrunch/carbon__front.png`; Blue Flower Gray: `hero-refs/scrunch/blue-flower-gray__front.png` + `hero-refs/scrunch/blue-flower-gray__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Carbon (#263640)
3. Blue Flower Gray (#8A95A5)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 3-Pack Earth - save as `celeste-scrunch-3pack-earth.png`

Attach: Hot Fudge: `hero-refs/scrunch/hot-fudge__front.png` + `hero-refs/scrunch/hot-fudge__swatch.png`; Dawn Brown: `hero-refs/scrunch/dawn-brown__front.png` + `hero-refs/scrunch/dawn-brown__swatch.png`; Thick Earthy Brown: `hero-refs/scrunch/thick-earthy-brown__front.png` + `hero-refs/scrunch/thick-earthy-brown__swatch.png`

```text
3-Pack hero image. Exactly THREE leggings in a staggered diagonal row: legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width further right and about 4% of the image height lower; legging 3 at the front, shifted right and down by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Hot Fudge (#483B35)
2. Dawn Brown (#706357)
3. Thick Earthy Brown (#6A503F)
Follow every session rule. Exactly three leggings, nothing else.
```

#### 6-Pack The Staple - save as `celeste-scrunch-6pack-staple.png`

Attach: Black: `hero-refs/scrunch/black__front.png`; Carbon: `hero-refs/scrunch/carbon__front.png`; Mood Indigo: `hero-refs/scrunch/mood-indigo__front.png` + `hero-refs/scrunch/mood-indigo__swatch.png`; Hot Fudge: `hero-refs/scrunch/hot-fudge__front.png` + `hero-refs/scrunch/hot-fudge__swatch.png`; Volcanic Ash: `hero-refs/scrunch/volcanic-ash__front.png` + `hero-refs/scrunch/volcanic-ash__swatch.png`; Blue Flower Gray: `hero-refs/scrunch/blue-flower-gray__front.png` + `hero-refs/scrunch/blue-flower-gray__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Carbon (#263640)
3. Mood Indigo (#383D50)
4. Hot Fudge (#483B35)
5. Volcanic Ash (#454547)
6. Blue Flower Gray (#8A95A5)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack Black + Blue Flower Gray - save as `celeste-scrunch-6pack-black-light.png`

Attach: Black: `hero-refs/scrunch/black__front.png`; Blue Flower Gray: `hero-refs/scrunch/blue-flower-gray__front.png` + `hero-refs/scrunch/blue-flower-gray__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Black (#000000)
4. Blue Flower Gray (#8A95A5)
5. Blue Flower Gray (#8A95A5)
6. Blue Flower Gray (#8A95A5)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack All Black - save as `celeste-scrunch-6pack-all-black.png`

Attach: Black: `hero-refs/scrunch/black__front.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Black (#000000)
4. Black (#000000)
5. Black (#000000)
6. Black (#000000)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack Classic - save as `celeste-scrunch-6pack-classic.png`

Attach: Black: `hero-refs/scrunch/black__front.png`; Carbon: `hero-refs/scrunch/carbon__front.png`; Volcanic Ash: `hero-refs/scrunch/volcanic-ash__front.png` + `hero-refs/scrunch/volcanic-ash__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Black (#000000)
2. Black (#000000)
3. Carbon (#263640)
4. Carbon (#263640)
5. Volcanic Ash (#454547)
6. Volcanic Ash (#454547)
Follow every session rule. Exactly six leggings, nothing else.
```

#### 6-Pack Earth - save as `celeste-scrunch-6pack-earth.png`

Attach: Hot Fudge: `hero-refs/scrunch/hot-fudge__front.png` + `hero-refs/scrunch/hot-fudge__swatch.png`; Thick Earthy Brown: `hero-refs/scrunch/thick-earthy-brown__front.png` + `hero-refs/scrunch/thick-earthy-brown__swatch.png`; Dawn Brown: `hero-refs/scrunch/dawn-brown__front.png` + `hero-refs/scrunch/dawn-brown__swatch.png`

```text
6-Pack hero image. Exactly SIX leggings in a staggered diagonal row, tighter than a 3-pack: legging 1 at the back, furthest left and highest; each next legging sits in front of the previous one, about 12% of the image width further right and about 3% of the image height lower. Each legging is about 22% of the image width wide, so each covers roughly half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans about 82% of the image width.
Colours from back (left) to front (right):
1. Hot Fudge (#483B35)
2. Hot Fudge (#483B35)
3. Thick Earthy Brown (#6A503F)
4. Thick Earthy Brown (#6A503F)
5. Dawn Brown (#706357)
6. Dawn Brown (#706357)
Follow every session rule. Exactly six leggings, nothing else.
```

---

## 7. The Custom Pack tile

TC's version is a folded stack in a clear poly bag, with the wordmark above and "Custom Pack" below. **Generate the image with no text**, then add your real Celeste L'Amour logo and the words "Custom Pack" in Canva or Figma. Image models still misspell words, and this keeps your real logo.

**Variant 1 - True Classic-faithful (neutral):**

```text
Studio product photo, portrait 2:3 (1024 x 1536), seamless flat light grey background #DEDDDB. A neat stack of three folded women's leggings in a soft heather light grey, folded into crisp rectangles and stacked squarely, inside a clear, slightly glossy resealable poly bag with soft natural reflections on the plastic. The top legging has the single word CUSTOM printed faintly in a slightly darker grey across its centre. The stack fills about 70% of the image width, centred, sitting slightly below the middle; leave about 28% empty background above it for a logo and about 27% below it for a caption, and keep it within the central 80% of the width. Soft even studio light with a gentle shadow under the bag. No other text, logos, labels or props.
```

**Variant 2 - Celeste colours (recommended).** The stack shows the shopper what "build your own" means, using real colourways.

```text
Studio product photo, portrait 2:3 (1024 x 1536), seamless flat light grey background #DEDDDB. A neat stack of four folded women's leggings, folded into crisp rectangles and stacked squarely, in these colours from bottom to top: Almond Milk (#D6D0BD), Hot Fudge (#483B35), Mood Indigo (#383D50), Black (#000000) - match the attached colour photos. The stack sits inside a clear, slightly glossy resealable poly bag with soft natural reflections. The stack fills about 70% of the image width, centred, slightly below the middle; leave about 28% empty background above it and about 27% below it, and keep it within the central 80% of the width. Soft even studio light with a gentle shadow under the bag. No text, logos, labels or props.
```

Attach for Variant 2: `hero-refs/ultrasculpt/almond-milk__swatch.png`, `hero-refs/ultrasculpt/hot-fudge__swatch.png`, `hero-refs/ultrasculpt/mood-indigo__swatch.png`, `hero-refs/ultrasculpt/black__ghost.png`. For Sculpt Scrunch, swap Almond Milk for Blue Flower Gray (#8A95A5, `hero-refs/scrunch/blue-flower-gray__swatch.png`).

Then add your logo in the top margin and **"Custom Pack"** in the bottom margin: bold sans, black, centred, about 7% of the image height.

---

## 8. Before you upload - checklist

1. **Count.** Exactly 3 or 6 leggings, and nothing else: no text, logo, person, hanger or prop.
2. **Order.** The colours run back-left to front-right in the listed order.
3. **Colour.** Hold each legging next to its swatch photo. Watch Carbon (navy, not grey), the three close browns (Hot Fudge, Thick Earthy Brown, Chocolate Torte), and Volcanic Ash (a mid grey).
4. **Garment.** Two side pockets visible, smooth front with no centre seam, high waistband (Sculpt Scrunch: a V at the centre front and no scrunch on the front), full length to the ankle, every legging identical.
5. **Background.** Flat light grey, the same tone on every tile. Tiles sit side by side, so a warmer or darker one shows. Regenerate any that drift; Path A avoids this entirely.
6. **Fit to your photos' shape, not True Classic's.** Your product photos are 2414 x 2800 (ratio 0.862), and your site displays every photo in a 4:5 frame (gallery, cards, pack tiles) that trims ~3.6% off each side. Crop each render to 2414:2800 by trimming plain background top and bottom (1024 x 1536 becomes 1024 x 1188), keeping the leggings inside the central 4:5 window. `tools/fit_to_site.py` in the kit does this and flags anything that would be cut. Don't upscale or "enhance" the renders; that has looked worse live before.
7. **Safe area.** After cropping, the bottom ~15% must be empty background, because the pack tile's Customize bar covers it.
8. **File names** as given above: `celeste-{product}-{3pack|6pack}-{pack}.png`.

## 9. Wiring them in (my side, once the images exist)

The widget currently builds tile art from the colour photos. When these are ready, I'll add a per-preset image to `custom.pack_config` - separate 3-pack and 6-pack images, since TC's tiles differ by size - switch the tiles to them, and set the section 3 line-up as the product presets.
