# Batch 2 sequential quality review

44 input videos; processed in filename/rank order. Existing renders are preserved. Reviewed exports go to the sibling `renders/batch2_quality_v1` folder. No paid generation requests are authorized by this workflow.

## 21 - 7542540834751794462 - completed

- Existing render: 576 x 1024, 1,282 frames, 42.733 seconds.
- Matching high-resolution original: 1080 x 1920, 1,301 frames before the existing 19-frame editorial cut.
- Preserve the existing cut of source frames 79-97 inclusive and stream-copy the batch render's audio.
- Repair areas on the CURRENT BATCH TIMELINE: 0.000-5.367s and 31.367-36.367s (rear waistband).
- Pay special attention to 1.833-1.967s (edge-on sliver), 3.233-3.700s (shirt-hem overlap), 3.800s (shirt re-occlusion), 4.800s (hand reappearance), and 32.733-33.633s (second shirt-hem overlap).
- Existing project paint coordinates cover only selected frames and use a broad disc; do not mistake these records for a complete clean result.
- Source-based rebuild restores original garment detail instead of further smoothing an already-painted region.

## Remaining queue

Ranks 23-65 except absent rank 33: not yet reviewed in this pass. Existing project notes and detector flags are candidates, not verified findings.

## 21 verification

Corrected export: `renders/batch2_quality_v1/21_7542540834751794462_quality.mp4`. 1080x1920, 30fps, 1282 frames, 42.733333 seconds. Existing batch edit retained. Audio SHA256 matches the existing batch file exactly: f8a2bd1ba8ab6d20edcb3b005d4cd42249cb2f87afc3911259e01a50630bb713. Shirt-hem check at output 3.5 seconds was visually inspected after export. Detailed every-frame review of both source repair windows is retained in the parent directory.

## 22 completed review

User approved L'AMOUR panel. Checked all 466 post-caption garment frames (118-583); no visible garment logo identified. Export boundary frames 117/118 inspected, panel ends cleanly. 720x1280, 584 frames. Audio bitstream SHA256 matches baseline: ecf3deb1d285f67596fe29defce76d9935551d91829d86fb173172fbb9822235. Earlier pending decision text above is superseded.

## Input availability change

On continuation, batch2 contains only 27 entries rather than the initial 44; rank21 baseline is zero bytes, rank23 is absent. Improved rank21 and22 are separate. Investigating before changing other inputs.

Rank23 original source remains available at 720x1280, 981 frames. Source overview inspected. Original caption says Halara leggings without the scrunch & band; garment logo confirmed at source frame93 near the rear waistband edge. Source inspection is preliminary, not a repaired export. Awaiting clarification about externally changed input folder before rebuilding a removed edit.

## User rendering exclusions

Defer 29,30,37,41,44,45,52,55 while Claude renders. Rank55 listed as both returned and skipped; keep skipped for later follow-up. Returned 23,28,64 can be reviewed in sequence. Missing entries also remain deferred.

## 23 corrected

720x1280, 30fps, 967 frames, 32.233333 seconds. Three rear-waistband repair windows: output frames76-124,240-274,727-819. 177 window frames visually reviewed in before/after crops; 156 frames touched. Tight bright-mark masks and manually adjusted motion/occlusion frames reconstruct adjacent fabric rows without a large blur disc. Caption panel uses L'Amour, 48px Arial, matching original sans-serif scale and two-line layout. Exact audio hash unchanged: fa8fa52658da3a62eb1109d90139585767333ec1889131cea50859d75aa77ac8. Full-clip overview also reviewed; detailed per-frame coverage is limited to stated repair windows.

## 23 reopened - export failed quality check

User reported flashes at3-4 seconds and around25-26 seconds. Sequential decoding confirmed original logo persists at frame105 (3.5s). Prior before/after crop review was insufficient and its clean status is withdrawn. The horizontal candidate gate was20pixels while the actual logo atframe105 was approximately22pixels from the estimate. Rebuild widens search and uses a frozen copy of the input, with a new quality_v2 filename. Must inspect decoded export, not only generated QA previews.


## 23 final correction - v8

Deliverable: `renders/batch2_quality_v1/23_7636036148225264910_quality_v8.mp4`. Earlier quality/v2-v7 variants are superseded. User-reported rear waistband flashes at3-4s and25-26s corrected, including output105 and771. Also repaired top branding and replaced the inherited dark patch at28-30s using aligned original footage (source offset+14, original cut retained).

Actual exports were decoded sequentially. All625 detailed repair-window frames reviewed in v8; remaining342 garment-context frames reviewed in v7, with changed tail frames939-966 rechecked in v8. Pixel comparison confirms v7/v8 identical through923; changed tail was reviewed in v8 detail/context sheets. Total967 frame positions covered across garment crops. Residual detector flagged29 shirt-pattern/edge candidates, manually reviewed; no remaining identifiable logo found. This is visual review, not a guarantee of mathematical invisibility at arbitrary magnification.

Verified720x1280,30fps,967frames,32.233333s; audio bitstream identical to frozen input. See23-verification.json. No paid generation used. Added QA_PROTOCOL.md for all subsequent videos: exported-frame review, full garment timeline, occlusions, residual detection and artifact rejection. Video24 remains next; batch is not complete.


## 24 v4 frame review
Rebuilt from original with source cut28-44 retained; 133 garment repair frames, including later logo772-788. Original fabric restored, L'Amour caption panel0-72. All1149 exported frame positions reviewed across garment detail/context crops; v3/v4 decoded comparison proves unchanged0-766 and1000-1148, changed767-999 rechecked in v4. No identified remaining target mark or obvious patch. Mechanical verification passed with exact audio payload/timing. Continuous playback is unverified because available visual tools supply still images; do not describe full acceptance as complete. See24-qa.json. No credits used.
