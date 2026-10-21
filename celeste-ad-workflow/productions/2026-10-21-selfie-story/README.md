# Celeste L'Amour — completed 30-second selfie story

Deliverable: `outputs/celeste-selfie-story-final-30s.mp4`.

Full 30.000-second vertical H.264 export, native 1080x1920 at 30 fps, AAC 48 kHz, with timed yellow subtitles, full Celeste L'Amour branding and persistent "AI actor | Scripted portrayal" disclosure. Fictional scripted story, not a verified customer's experience. No ad was published.

The original uncaptioned source is `outputs/higgsfield-original.mp4`, generated through Higgsfield Wan 3.0. The story follows repeated frustration with leggings, clothing confidence, supportive waist/stretch/pockets, ordinary daily routines and an affirming ending. Full brand and product name are included in the generated script and subtitles. Native narration is preserved without dialogue cuts; final audio is normalized for delivery.

## Final correction

The attempted four-second phone-placement bridge was rejected after the user observed the leggings passing through the table. It is **not in the final video**. The final preserves the original clean hard cut at approximately 9.1 seconds from selfie to fixed table view. Consequently, it does not show continuous physical phone placement or box-to-hand unboxing. Do not reuse `repair/transition.mp4`, `outputs/assembled-source.mp4`, or the earlier `outputs/celeste-selfie-story-30s.mp4` candidate. See `repair/REJECTED.md`.

## Verification

- `qa-summary.json`: exact duration/resolution/fps/codecs, complete decode without errors, subtitle timing/text assertions and file SHA-256.
- `review/bridge-exclusion-check.json`: final pictures at 6, 7 and 8 seconds directly match original clean footage (excluding overlays); rejected bridge excluded.
- `reviewer-final.md`: separate reviewer inspected all 60 sampled final frames plus full-size details. Captions and persistent portrayal disclosure passed sampled review.
- `review/audio-spot-check.json`: focused machine transcription recognizes the proper brand with spelling context and finds no repeated "fixing" in the ending without a prompt.

Limits: these checks do not certify spoken pronunciation by listening, exact facial reproduction, frame-accurate lip sync or every intermediate motion frame. Browser playback could not be completed because the local preview connection timed out; full file decoding passed. Performance is warm and presentational; the written story carries the emotional depth.

## Credits

Exact Higgsfield quotes: 105 for the full render + 14 for the rejected bridge = **119 credits for this version**, including the unused attempt. Together with the earlier related 40-credit allowance: **159**, below the user's 200-credit maximum. The user confirmed other generations were running, so shared account balance changes cannot be fully attributed to this video. See `cost-reconciliation.json`. No further paid generation was made to remove the defective bridge.

## Reproduce the final export

With Python/Pillow, ffmpeg and ffprobe available and the original source downloaded:

```
python finish.py
python qa.py
python inspect_media.py outputs/celeste-selfie-story-final-30s.mp4
```

`finish.py` only uses the original source. `build-rejected-candidate.py` is retained solely as audit history and must not be used for delivery. `preview-template.txt` recreates the ignored local `review.html`. MP4/image assets remain local and generated source URLs are preserved in completion receipts; generation prompts, scripts and review/cost records are backed up in Git.

Research: https://leggings-ad-library.vercel.app/#/research and Selfie Unboxing at https://leggings-ad-library.vercel.app/#/workflow. See BRIEF.md for claim boundaries and model comparison.
