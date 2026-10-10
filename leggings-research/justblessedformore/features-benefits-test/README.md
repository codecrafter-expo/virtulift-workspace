# UltraSculpt features / benefits research

Open **GALLERY.html** for the visual shortlist; **REPORT.md** contains methodology and all 15 source/adaptation records. **FIRST_TEST_BRIEFS.md** contains the three recommended production briefs. CSV and JSON exports are included.

Prepared for the supplied Celeste landing page on 2026-10-10. This folder is nested under the original Just Blessed For More research project; the destination and drafts in this test use Celeste/UltraSculpt.

## Rebuild

`python -X utf8 build_report.py` rebuilds the report from `curation.json` and the preserved `selected-source-data.json`. Python standard library only. The first build can select sources from locally downloaded `foreplay-search-*-media.json` files if `selected-source-data.json` is absent.

`research.py` queries Foreplay's read-only discovery API and captures the landing page using CelesteQAbot. Supply `FOREPLAY_API_KEY` in the process environment or a local ignored `.env`; never commit a key. Dependencies: requests and beautifulsoup4. `inspect_ads.py` downloads returned media and creates contact sheets (requests, Pillow).

Raw batch results, storefront HTML and images are local research artifacts excluded from Git. The selected source metadata, original media URLs and image hashes are preserved. The HTML gallery uses local images first and remote Foreplay image URLs as a fallback; source links require appropriate access and can expire or change. To restore local images, download the 15 `image` URLs in `selected-source-data.json` to their `local_image` paths and verify the recorded SHA-256 hashes.

Foreplay's `description` maps to primary text, not Meta's separate link-description field. Missing fields remain missing. No spend or return data was available; references are candidates based on visible format and reported run duration.
