# Kalodata de-brand — delivery status

Updated 2026-12-12. Delivered files: `C:\\Users\\keita\\kalodata-pulls\\1730356078947897636\\debrand\\clean\\`

**40 delivered.** 14 carry the Halara garment glyph and were edited; 26 ship byte-identical
to their source files (no re-encode, no quality loss).

| # | video | batch | glyph | status |
|---|---|---|---|---|
| 1 | `7625474586288721182` | 1 | yes (2 tracks) | edited, verified |
| 2 | `7706927397483875597` | 1 | yes (7 tracks) | edited, verified |
| 3 | `7605793583781645582` | 1 | yes (2 tracks) | edited, verified |
| 4 | `7602741107897666829` | 1 | no | untouched original |
| 5 | `7650787103307042062` | 1 | no | untouched original |
| 6 | `7583181102764936478` | 1 | yes (1 tracks) | edited, verified |
| 7 | `7695552246242626830` | 1 | yes (1 tracks) | edited, verified |
| 8 | `7654479565712051470` | 1 | no | untouched original |
| 9 | `7618000832306351391` | 1 | yes (1 tracks) | edited, verified |
| 10 | `7597454418631544095` | 1 | no | untouched original |
| 11 | `7687333507936324878` | 1 | no | untouched original |
| 12 | `7633257764269067551` | 1 | no | untouched original |
| 13 | `7580813939202739487` | 1 | no | untouched original |
| 14 | `7599122928306785566` | 1 | no | untouched original |
| 15 | `7612453352068222221` | 1 | no | untouched original |
| 16 | `7625125956386049311` | 1 | no | untouched original |
| 17 | `7615753576995949837` | 1 | no | untouched original |
| 18 | `7699121166341934350` | 1 | no | untouched original |
| 19 | `7644325713151135006` | 1 | no | untouched original |
| 20 | `7693333478502321439` | 1 | no | untouched original |
| 21 | `7705915796551126302` | 2 | no | untouched original |
| 22 | `7677833817477958926` | 2 | yes (1 tracks) | edited, verified |
| 23 | `7623501133884984590` | 2 | no | untouched original |
| 24 | `7655586639829273870` | 2 | yes (2 tracks) | edited, verified |
| 25 | `7625102384427011358` | 2 | no | untouched original |
| 26 | `7686320431908883743` | 2 | no | untouched original |
| 27 | `7673145275740900638` | 2 | no | untouched original |
| 28 | `7624239282571480334` | 2 | no | untouched original |
| 29 | `7711363062434909454` | 2 | yes (1 tracks) | edited, verified |
| 30 | `7680888085269286175` | 2 | no | untouched original |
| 31 | `7700669894278352142` | 2 | yes (8 tracks) | edited, verified |
| 32 | `7608308635650886926` | 2 | no | untouched original |
| 33 | `7596863653081550093` | 2 | yes (3 tracks) | edited, verified |
| 34 | `7588344037350935839` | 2 | no | untouched original |
| 35 | `7602778787457158430` | 2 | no | untouched original |
| 36 | `7623074617455807757` | 2 | yes (3 tracks) | edited, verified |
| 37 | `7607790807348825374` | 2 | no | untouched original |
| 38 | `7664509981424667917` | 2 | yes (2 tracks) | edited, verified |
| 39 | `7695488249761942797` | 2 | yes (2 tracks) | edited, verified |
| 40 | `7675834576794586381` | 2 | no | untouched original |

## Verification run on the delivered files

| check | result |
|---|---|
| glyph match at every former mark position (tight window, sequential decode) | **0 of 14 flagged**, peak 0.444 |
| gate-free rescan of all 40 renders, top-3 reviewed by eye | no garment mark found |
| spoken Halara (ASR + fuzzy) | 40/40 clean |
| on-screen Halara (OCR @ 4 fps) | 40/40 clean |
| audio vs source (14 edited) | byte-identical |
| file vs source (26 untouched) | byte-identical |

## What the detector still surfaces, and why it is not a logo

Locker latches and screws, a coffee machine, a ceiling fan, drawer handles, hanger hooks,
a chair wheel, a cross necklace, a clover pendant, a star-print blanket, a hoodie
drawstring, a wall fixture, lens bloom on teal fabric, bokeh through trees, shoes, a hair
clip, pavement specks. All reviewed by eye and left alone.

## Next

- 207 videos remain in the easy (tier-0) pool; 1,225 of the 1,265 corpus unexamined.
- Rate so far: **14 of 40 carry the mark (~35%)**.
- Tiers 2/3 still need re-detection under `scan_ocr`; 418 tier-1 videos were classified
  by the old exact-match OCR and should be re-run.
- The tag detector still reports 0 everywhere and has never been validated against a
  known-positive — it should not be trusted until it is.
