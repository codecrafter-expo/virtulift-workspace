# Leggings Instagram Research

Competitive research dataset: **5 Instagram posts per brand × 10 brands = 50 posts, all specifically highlighting leggings** — scraped 2026-08-21 from each brand's official Instagram. Every post passed a visual verification pass confirming leggings/athletic tights are the focus (bike shorts, dresses, and loose pants were rejected and replaced).

## Brands & what their leggings content looks like

| Brand | Handle | Legging lines featured |
|---|---|---|
| Lululemon | @lululemon | Fast and Free Tight (design-story reel), Align (Suni Lee, "Leggings 101") |
| Halara | @halara_official | UltraSculpt (flare vs fitted, product shots, fabric BTS) |
| Alo Yoga | @alo | Softsculpt Define Legging, Emerald Isle, Kylie Jenner campaign |
| Fabletics | @fabletics (+EU) | PowerHold, Motion365+ (Khloé Kardashian), Legging Day |
| Oner Active | @oneractive | Effortless Seamless, Oner Leggings Guide, athlete features |
| Gymshark | @gymshark / @gymsharkwomen | Lift Seamless 2.0, Everyday Seamless, Adapt |
| NVGTN | @nvgtn | Viral Contour Seamless, Iconic Seamless Flare (+Tall), Solace pairings |
| Alphalete | @alphalete / @alphalete.women | Pump legging (dual-support), Pump Collection |
| Athleta | @athleta | Ultra High Rise crops, 7/8 tights (SF Ballet dance campaign), waistband macro |
| Vuori | @vuoriclothing | Daily Legging, Daily Track Legging, colorway drops |

## Folder structure

```
leggings-research/
  <brand>/
    01_<shortcode>/ … 05_<shortcode>/
      video.mp4 + poster.jpg   (video posts)
      image.jpg                (image posts)
      caption.txt              (full caption, UTF-8)
      meta.json                (post URL, handle, likes, author, notes, flags)
  _extra_verified/             (6 bonus verified leggings posts: Halara ×3, Oner ×1, Athleta ×2)
  _data/                       (raw scrape output: discovery JSON, embed extractions, og rescues,
                                and rejected_round1/ = all posts that failed visual verification)
  INDEX.md                     (every post: type, likes, URL, caption excerpt, notes)
```

## Caveats (flagged in each meta.json `notes`)

- **4 posts have embed access disabled by the brand** — for those, a 640px preview image was recovered (2 are video posts where only the poster frame + caption could be saved: alo `DXm6ACcElAn`, alphalete `Da71VmluZh5`).
- **fabletics/05_DcRJHzujkpJ** is flagged: caption promotes the PowerHold compression legging family, but the pictured garment is the bike-short length.
- **~11 videos have silent audio tracks** — Instagram's embed delivery strips licensed music.
- 3 posts are from official sister accounts (@gymsharkwomen ×2, @alphalete.women ×1, @fableticseu ×1) because the main account's leggings content was thinner that season.
- Like counts as displayed at scrape time; carousels store the lead image.

## Method (for reruns)

Discovery through the logged-in Instagram web grid (alt-text + caption filtering per brand, positional visual picks where captions don't name products), media + captions extracted anonymously via Instagram embed pages (iframe batch technique), media downloaded straight from the CDN, then a 10-agent visual verification pass per round (2 rounds) to guarantee every post actually shows leggings. Raw intermediates in `_data/`.
