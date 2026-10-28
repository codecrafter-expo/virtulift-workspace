# Video logo removal acceptance checks

1. Freeze the input before editing when another renderer is updating the batch folder. Preserve the source and its exact audio/cut.
2. Inventory all visible brand marks, including adjacent clothing and captions. Track every appearance, disappearance, occlusion and cut, with buffer frames.
3. Do not treat sampled overview frames, detector labels or repair previews as final acceptance. Decode the actual exported MP4 sequentially and review every frame in each logo-visible window, including single-frame failures.
4. Inspect garment-context crops at every remaining frame, not only periodic samples, for unlisted appearances; inspect flagged motion and shirt/hand overlaps at native resolution. Record the distinction between full-frame-window inspection and sampling elsewhere.
5. Compare original candidate logo footprints with the export and flag surviving bright components. Manually distinguish real logo remnants from shirt patterns, jewelry, seams and background. A detector's absence of findings is not proof of cleanliness.
6. Reject visible blur discs, dark replacement marks, rectangular patches and deformed shirt/hand edges. Repair only the smallest necessary footprint, with texture and lighting matched to adjacent fabric.
7. Verify frame count, duration, resolution, cut positions and audio hash. Keep unverified or failed variants labelled superseded in the review record.
8. Use a new output filename for corrections so the user cannot confuse a cached older preview with the new result. Do not mark a video complete while a known visible logo remains.

Video 23 regression locations: output frame105 (3.500 seconds), frame771 (25.700 seconds), motion-blurred turn near8-9 seconds, shirt edge near4.1 seconds, and black-top branding during12-23 and30-31 seconds.
