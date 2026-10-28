export const meta = {
  name: 'finish-video',
  description: 'Take one video all the way to clean: garment logo, TikTok watermark, Halara text and caption-blur artefacts, fixed and verified by looking',
  phases: [
    { title: 'Finish', detail: 'one agent owns a video end to end - audit, fix, re-render, confirm' },
  ],
}

const KALO = args.kalo
const PY = 'C:/Users/keita/.venvs/video-edit/Scripts/python.exe'
const RENDERS = args.renders

const RESULT = {
  type: 'object',
  properties: {
    rank: { type: 'integer' },
    clean: { type: 'boolean', description: 'true ONLY if you looked and all four classes are clear' },
    garment_fixed: { type: 'integer', description: 'how many real garment marks you located and painted' },
    garment_remaining: { type: 'string', description: 'any garment mark you could see and could NOT fix; empty if none' },
    watermark: { type: 'string', description: 'gone | swapped-to-clean-source | STILL PRESENT' },
    brand_text: { type: 'string', description: 'any burned-in Halara text still visible, with frames; empty if none' },
    blur_artefact: { type: 'string', description: 'any caption patch that is still readable or reads as a smear; empty if none' },
    rerendered: { type: 'boolean' },
    note: { type: 'string', description: 'what limits this verdict' },
  },
  required: ['rank', 'clean', 'watermark', 'note'],
}

const brief = (v) => [
  'Take video rank ' + v.r + ' (' + v.v + ') all the way to clean, and verify it by LOOKING.',
  '',
  'Four things must all be gone. A video signed off on one and shipped dirty on',
  'another is the failure this exists to stop:',
  '  1 the printed Halara logo on the clothing',
  '  2 the floating TikTok wordmark and @handle',
  '  3 the word Halara burned into the picture',
  '  4 a caption mask that left the word readable, or left a smeared patch',
  '',
  'Work in: cd "' + KALO + '"',
  'Renders are in: ' + RENDERS,
  '',
  'STEP 1 - audit.',
  '  "' + PY + '" -I audit_video.py ' + v.r + ' --step=8',
  '',
  'It reports candidates, not findings. This detector has called a specular',
  'highlight and the TikTok logo itself a garment mark, so LOOK at every hit',
  'before acting on it. Crop the frame at the reported x,y and enlarge it with',
  'INTER_NEAREST. The real mark is a small white printed glyph - a butterfly',
  'over a bar, or a plain oval disc badge - and it holds its position ON the',
  'fabric while the body moves. A highlight slides, a seam is long and thin,',
  'and the TikTok logo is large and lives near the frame edge.',
  '',
  'STEP 2 - the watermark, if the audit found one.',
  '  Check whether a clean source already exists:  ls videos_nw/' + v.v + '.mp4',
  '  If it does, confirm it frame-aligns with the current source before using it:',
  '    ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 videos/' + v.v + '.mp4',
  '    ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 videos_nw/' + v.v + '.mp4',
  '  They MUST match exactly. Every cut, mask and paint track is keyed to the',
  '  current frame numbering, and a source that differs silently paints the',
  '  wrong frames while the render still reports success. If they match, copy',
  '  the clean file over videos/' + v.v + '.mp4 and say so in note. If they do',
  '  not match, DO NOT swap it - report that instead.',
  '  If no clean source exists, report watermark as STILL PRESENT. Do not try',
  '  to paint it out.',
  '',
  'STEP 3 - locate any real garment mark you confirmed in step 1.',
  '  "' + PY + '" -I cellzoom.py ' + v.v + ' <FRAME>',
  '  Read the lattice, find the glyph, name its cell. Then:',
  '  "' + PY + '" -I cellzoom.py ' + v.v + ' <FRAME> --cell=<CELL1>',
  '  Name the sub-cell. Then:',
  '  "' + PY + '" -I locate.py ' + v.v + ' <FRAME> <CELL1> <CELL2> <LO> <HI>',
  '',
  '  DO NOT report pixel coordinates as a finding - measuring boxes read off a',
  '  grid showed about half were wrong. You name cells; the tools compute pixels.',
  '',
  '  locate.py prints every page of a check sheet and a row/page count. READ',
  '  EVERY PAGE. The glyph must be inside the box and roughly centred in every',
  '  row. If rows sit on a seam, an edge, a highlight or bare fabric, that track',
  '  is wrong - do not paint from it, and say so.',
  '',
  '  If the audit frames come from the RENDER and the video has cuts, the render',
  '  frame is NOT the source frame. Check the plan: cuts are listed per video in',
  '  plan2_final.json. Add back the frames removed before that point.',
  '',
  'STEP 4 - add the checked track to the paint list.',
  '  Append discs to work/paint_b2/' + v.v + '.json from the track keyframes,',
  '  using paintlist.boxes_from and paintlist.GROW so the radius matches the',
  '  rest of the batch. Never widen a box to cover frames the track did not',
  '  hold - an uncovered frame is a question, and a wrong box paints a hole in',
  '  clean fabric, which is worse than the mark.',
  '',
  'STEP 5 - re-render just this video.',
  '  rm -f "' + RENDERS + '"/' + String(v.r).padStart(2, '0') + '_*.mp4',
  '  "' + PY + '" -I render_b2.py "' + RENDERS + '" plan2_final.json --skip-existing',
  '',
  'STEP 6 - verify by looking, not by re-running the audit alone.',
  '  Re-run the audit. Then crop the finished render at every frame where you',
  '  fixed something and confirm with your eyes that it is gone and that the',
  '  repair does not read as damage. Write the crops somewhere under work/ and',
  '  say where.',
  '',
  'Set clean=true only if you looked and all four classes are clear. If you',
  'could not fix something, say exactly what and where - an honest remaining',
  'defect is worth more than a clean claim nobody checked.',
].join('\n')

// Four at a time, not the slot cap.
//
// Six of these saturated a 12-core box so completely that tasklist itself
// timed out, which read from outside as the agents being stalled when they
// were starving. Each one decodes video, runs pose detection and OCR, and
// shells out to a renderer. The agent-slot cap was never the limit here; the
// machine is. Four is what this box actually sustains.
const CONC = args.concurrency || 4
const out = []
for (let i = 0; i < args.videos.length; i += CONC) {
  const chunk = args.videos.slice(i, i + CONC)
  log('starting ' + chunk.map((v) => '#' + v.r).join(', ') +
      '  (' + (i + chunk.length) + ' of ' + args.videos.length + ')')
  const got = await parallel(chunk.map((v) => () =>
    agent(brief(v), { label: 'finish:#' + v.r, phase: 'Finish', schema: RESULT })
      .then((r) => ({ rank: v.r, vid: v.v, result: r }))))
  out.push(...got.filter(Boolean))
}

const done = out.filter((o) => o.result && o.result.clean)
const open_ = out.filter((o) => o.result && !o.result.clean)
log(done.length + ' video(s) finished clean; ' + open_.length + ' still carry something')
return { clean: done, unresolved: open_ }
