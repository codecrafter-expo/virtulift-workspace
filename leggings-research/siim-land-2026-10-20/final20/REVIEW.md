# Final render handoff

Delivered: `celeste-superfoods-style-20s.mp4`, exactly 20 seconds, native 720 x 1280 (9:16), 24 fps, H.264/AAC. One new Higgsfield Seedance 2.5 generation. Actual charge: 140 credits against the new 220-credit authorization; 80 unspent. The earlier three-draft batch remains separate at 149.5 credits. No paid repair, upscale, publishing or campaign spend.

## Adaptation
Selected source: [The Best Superfoods](https://www.youtube.com/shorts/I6V-ojxUDg4). Preserve centered eye-level creator framing, light shirt, microphone foreground, home-office setting, direct talking presentation, conditional five-item hook, fast short educational beats, blue uppercase dark-outlined word-group captions, teal hook plaque and product cutaways. This is a 20-second adaptation of the approximately 58-second source, not its exact scene timing. The source is a conditional list, not a question-and-answer interview; concise objection questions are original apparel copy. No creator identity, voice, original footage, illustrations or endorsement is reused.

## Actual production
- Job: `2414c18c-42d1-4f93-8a7a-d71f9b03631c`.
- Native talking presenter and speech, not the previous silent-model/voiceover treatment.
- Observed raw cut points: 6.000, 8.125, 10.375, 15.583333 and 17.166667 seconds, differing from intended prompt timing.
- Generated pocket shape was too angular. Replaced only the 15.583333–17.166667 cutaway with the original `references/product/black-07.png`, retaining the generated audio. This no-credit finishing correction also echoes the source's explanatory inserts.
- ASR-aligned short captions; source-style top plaque at 1.74–3.16 seconds; URL CTA from 17.22 seconds; unobtrusive AI-presenter disclosure throughout.
- Native dialogue measured -19.2 LUFS / -4.0 dBTP before gain. Final finishing adds only +2.5dB, without changing words or timing. Final measured audio: -16.7 LUFS integrated, -1.5 dBTP; no peak clipping detected.

## Independent review
Separate reviewer: `/root/final20_reviewer`, following the supplied workflow. Conditional pass for user review, not an unconditional full-media clearance.

Factual: No fabricated customer experience, body transformation, medical claim, guaranteed no-roll result or unverified squat-proof test. Medium support, four-way stretch, lengths and pockets follow product-page attributes. Rolling and opacity receive shopping checks, not proof that this product resolves them in every case.

Commercial: Covers pressure, movement, fit/rolling, opacity and length, plus pockets and sizing CTA. Does not answer all possible objections: durability, pilling, price/value, returns and shipping need separate substantiation/content. Conversion is untested.

Visual: 40 raw and 40 final half-second samples, selected full-resolution frames, source and product references reviewed. No material sampled-frame blocker; smooth front remains visible, and authentic pocket photograph resolves generated geometry. Top plaque may overlap platform chrome; its message is repeated in main captions. Core captions remain clear of the face. Generated movement is illustrative, not wear-test evidence.

Technical: Full decode, exact duration/dimensions/ratio/frame count, complete automatic speech transcript and export hash checked. All scripted points and complete CTA recognized, ending around 19.84 seconds. Caption timing follows observed automatic word timestamps, not the requested shot timing.

Coverage limit: No continuous normal-speed human audiovisual playback. Precise lip-sync, naturalness and brand pronunciation remain unverified. ASR spelling `Ultrascult` does not establish a pronunciation error. Please watch once with sound before publishing. Nothing was published.

## Recovery and reproducibility
`ledger.json` retains the original provider URL; `request.json`, `captions.json` and `finish.py` reproduce the composition. With the original downloaded to `raw/superfoods-ad.mp4` and the original product photo available in the parent references directory, run `python finish.py render`. Video/reference binaries stay local and ignored by Git; scripts, request, receipts, review and export hashes are backed up to the repository.
