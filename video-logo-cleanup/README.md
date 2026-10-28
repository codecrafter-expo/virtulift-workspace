# Video logo cleanup

Source: C:/Users/keita/Downloads/ssstik.io_1793141423978.mp4
Scope: remove the small rear-waistband logo, retaining original duration, framing and audio.

Higgsfield attempted first at user's request. Uploaded source sections 0-6s and 32-37s. Gemini Omni Flash opening job 85bd0249-4d7a-4723-ae5f-fcc620efeeb2 was quoted at 27 credits and ended with nsfw status, without output. No other generation submitted. Refund not verified; maximum submitted quoted cost 27 credits, below user cap of 100.

Local fallback: detect.py uses color components constrained by manually inspected motion positions. retouch.py repairs only small logo masks, using neighboring fabric under shirt occlusions to avoid white hem bleed. Intermediate media stay local and are ignored by the repository. Original audio is stream-copied during assembly.

Scripts are specific to this source footage and should not be applied to other videos without reviewing coordinates.

## Correction after user review
The first delivery had intermittent logo flashes and pale remnants. It is superseded by leggings-logo-removed-corrected.mp4. The correction caches the affected regions, uses local shading reconstruction for shirt-overlap frames, explicitly repairs missed motion/edge frames, and reviews all 330 affected-section frames in sequential sheets. Run cache_roi.py, retouch_v2.py (tracking audit), fix_flashes.py, refine_edge.py, then export_corrected.py. No further paid generation requests were submitted.
