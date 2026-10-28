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

## 25 v4 frame review
All764 exported frame positions reviewed (71 detailed turn frames375-445,693context); 38logo frames393-430 repaired with tight fabric fill, preserving denim threads and garment seams. Export matches720x1280,yuv420p,30fps,764frames, per-frame timestamps and exact audio packets. No remaining identifiable target mark or obvious repair patch found. Continuous playback remains unverified; see25-qa.json. No credits used.


## Next five: final frame-review records

Processed #24-28 sequentially at zero additional credits. #24, #25, #26 and #28 received targeted repairs. #27 had no identified target mark or removal patch across 1,121 frames and was copied without re-encoding.

Final versions: #24 v4; #25 v4; #26 v5; #27 v1; #28 v3. Earlier versions are superseded. All five pass frame count, PTS, stream-property, strict decode and audio packet preservation checks. Each final garment frame was reviewed, including enlarged repair footprints and transition boundaries.

Continuous normal/slow playback remains unverified: available inspection tools supplied still images only. These are frame-reviewed candidates, not full playback acceptance. See per-video QA JSON and verification reports. #26 v3 was metadata-only remux of v2 with all decoded pixels equal; subsequent changed frames were separately checked. #28 protects existing caption pixels where the logo passes behind the text.


## Next two: #31 and #32

Processed sequentially at zero additional credits. #31 v5 repairs 208 frames across four rear-waist windows, with row shading reconstruction on the exposed waistband and pixel-selective inpainting at sleeve occlusion. #32 v1 repairs 28 frames (831-858) in the late rear turn. Originals and earlier candidates retained.

#31: all 1171 frame positions covered using v1 context 0-191 and v2 context 192-1170, with decoded comparison to v5 and all 412 changed frames re-reviewed; all 208 final repair footprints also reviewed. #32: all 1261 exported context frames and all 28 enlarged repair footprints reviewed. Full native frame checks included #31 frame90 and #32 frame845. No remaining identifiable Halara mark or obvious repair patch found in reviewed frames.

Both preserve frame count, exact per-frame timing, dimensions, pixel format, metadata and copied audio packets/timing; strict decode passed. Continuous normal/slow playback is unverified because available inspection tools supplied still images. These remain frame-reviewed candidates, not full playback acceptance. See 31-QA.json, 32-QA.json and the final verification reports.
