export const meta = {
  name: 'bands-review',
  description: 'Review the torso and wide bands of batch 2 and the re-swept batch 1 renders, verify every sighting, and re-check the sightings the first review silently dropped',
  phases: [
    { title: 'Dropped', detail: 'the garment sightings the first run trimmed past its cap' },
    { title: 'Look', detail: 'one agent per 25-page chunk of torso, wide and re-swept batch 1' },
    { title: 'Verify', detail: 'each sighting re-checked at full resolution in its own band' },
  ],
}

const KALO = args.kalo
const RENDERS = args.renders
const PY = 'C:/Users/keita/.venvs/video-edit/Scripts/python.exe'
const CARD = { torso: args.card_torso, wide: args.card_wide, garment: args.card_garment }

// One record per page set - video, band, rank, page count - and the chunks are
// cut here. Everything else about a chunk is derivable, and 239 chunk records
// carrying the same two directory paths was most of the payload.
const PER = 25
const pad2 = (n) => String(n).padStart(2, '0')
const chunksOf = (t) => {
  // batch 1 was swept from the DELIVERED renders; its stem and its video differ
  // from a batch-2 chunk, and its verify step has to open the render, not the
  // source, or it checks a file nobody shipped.
  const b1 = !!t.w
  const stem = b1 ? 'b1_' + pad2(t.r) + '_' + t.v + '_clean' : t.v + '_' + t.b
  const dir = b1 ? KALO + '/work/gsweep2' : KALO + '/work/bands'
  const vp = b1 ? RENDERS + '/' + pad2(t.r) + '_' + t.v + '_clean.mp4' : null
  const nparts = Math.ceil(t.p / PER)
  const out = []
  for (let i = 0; i < nparts; i++) {
    out.push({ rank: t.r, vid: t.v, band: t.b, stem, dir, video_path: vp,
               p0: i * PER, p1: Math.min(t.p - 1, (i + 1) * PER - 1),
               part: i, nparts })
  }
  return out
}

const pad = (n) => String(n).padStart(2, '0')
const pagesOf = (c) => {
  const out = []
  for (let i = c.p0; i <= c.p1; i++) out.push(c.dir + '/' + c.stem + '_p' + pad(i) + '.png')
  return out
}
const zoomBand = (band) => (band === 'wide' ? 'full' : band === 'torso' ? 'torso' : 'garment')
// zoomfr.py VID LO HI [outdir] [video_path] - a chunk from the re-swept batch 1
// points at the DELIVERED render, not the source, so the check is of the file
// that shipped.
const zoomCmd = (c, s) => {
  const lo = Math.max(0, s.frame_lo - 4)
  const hi = s.frame_hi + 4
  const outdir = KALO + '/work/zoomfr/' + c.stem + '_' + zoomBand(c.band)
  const tail = c.video_path ? ' "' + outdir + '" "' + c.video_path + '"' : ''
  return 'cd "' + KALO + '" && "' + PY + '" -I zoomfr.py ' + c.vid + ' ' + lo + ' ' + hi +
    tail + ' --band=' + zoomBand(c.band)
}

const SIGHT = {
  type: 'object',
  properties: {
    sightings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          frame_lo: { type: 'integer', description: 'frame number of the first tile you can see it in' },
          frame_hi: { type: 'integer', description: 'frame number of the last tile you can see it in' },
          what: { type: 'string', description: 'what you actually see, in your own words' },
          where: { type: 'string', description: 'where in the tile, e.g. "chest, left of centre", "box on the table"' },
          confidence: { type: 'string', enum: ['sure', 'probable', 'possible'] },
        },
        required: ['frame_lo', 'frame_hi', 'what', 'where', 'confidence'],
      },
    },
    pages_read: { type: 'integer' },
    subject_visible: { type: 'boolean', description: 'was the band subject actually in frame on these pages' },
    notes: { type: 'string', description: 'anything that limits what this review can claim' },
  },
  required: ['sightings', 'pages_read', 'subject_visible', 'notes'],
}

const VERDICT = {
  type: 'object',
  properties: {
    real: { type: 'boolean' },
    reason: { type: 'string' },
    box: { type: 'array', items: { type: 'integer' }, description: 'x0,y0,x1,y1 in FRAME coordinates; omit if not real' },
    frames: { type: 'array', items: { type: 'integer' }, description: 'true [lo,hi] the mark is visible; omit if not real' },
  },
  required: ['real', 'reason'],
}

const GLYPH = [
  'The mark is a small white printed glyph - a stylised butterfly over a bar,',
  'about 20 pixels - and at this scale it is NOT a readable word. Sometimes the',
  'word "Halara" appears instead, larger and legible.',
].join('\n')

const BRIEF = {
  torso: [
    'You are looking for the Halara brand mark printed on UPPER-BODY clothing in a',
    'TikTok video - a sports bra, top, jacket, hoodie or sweatshirt.',
    '',
    'WHAT IT LOOKS LIKE. Read this calibration image FIRST, before any page:',
    '  ' + CARD.torso,
    'It is built from the one mark in this project confirmed by hand, rendered',
    'through the exact band you are reviewing. Each column is a pair: the upper tile',
    'is as your pages render it, the lower tile is the same frame with the true',
    'position ringed.',
    GLYPH,
    '',
    'WHAT YOUR PAGES ARE. Each page is a grid of crops of the shoulder-to-hip',
    'region, one crop per sampled frame, at close to native resolution. The yellow',
    'number in the corner of each tile is that tile FRAME NUMBER. Report those',
    'numbers; they are what the next stage uses.',
  ].join('\n'),

  wide: [
    'You are looking for LARGE Halara brand objects anywhere in the frame of a',
    'TikTok video - packaging, a mailer, a box, a swing tag, a hang tag, a label, a',
    'product page on a phone or laptop screen, large printed text on a wall or shirt.',
    '',
    'READ THIS FIRST, before any page:',
    '  ' + CARD.wide,
    'It is built from a confirmed Halara package held to camera, rendered through',
    'the exact band you are reviewing. That is the size of thing this band is for.',
    '',
    'WHAT THIS BAND CANNOT DO. These pages are the whole frame shrunk to about 0.4x.',
    'The small printed garment glyph - the butterfly mark on a waistband - reads at',
    'about 8 pixels here and is genuinely not findable. Do not hunt for it and do not',
    'report specks that might be it; another band covers that mark at full scale, and',
    'guesses from here would only add noise to it. Report things that are large',
    'enough to actually recognise.',
    '',
    'WHAT YOUR PAGES ARE. Each page is a grid of whole frames, one per sampled',
    'frame. The yellow number in the corner of each tile is that tile FRAME',
    'NUMBER. Report those numbers; they are what the next stage uses.',
  ].join('\n'),

  garment: [
    'You are looking for the Halara brand mark printed on clothing in a TikTok video.',
    '',
    'THESE FRAMES HAVE ALREADY BEEN DELIVERED. They come from finished, de-branded',
    'renders that were handed over as clean. The sweep that cleared them was later',
    'measured and found too small to show this mark at a findable size, so they are',
    'being re-read through a bigger one. Anything you find here is a logo that',
    'shipped - which is exactly why these pages are being looked at again.',
    '',
    'WHAT IT LOOKS LIKE. Read this calibration image FIRST, before any page:',
    '  ' + CARD.garment,
    'Each column is a pair: the upper tile is as your pages render it, the lower',
    'tile is the same frame with the true position ringed.',
    GLYPH,
    '',
    'WHAT YOUR PAGES ARE. Each page is a grid of crops of the hip-to-knee region,',
    'one crop per sampled frame, at close to native resolution. The yellow number in',
    'the corner of each tile is that tile FRAME NUMBER. Report those numbers; they',
    'are what the next stage uses.',
    '',
    'Some of these frames carry a PAINTED patch where a mark was removed - a soft',
    'round blur or a smoothed area on the waistband. That is the repair, not a mark.',
    'Report a patch only if a glyph is still legible inside or beside it.',
  ].join('\n'),
}

const COMMON = [
  '',
  'WHAT TO REPORT. Anything that could be a Halara mark. A second pass re-checks',
  'every sighting at full resolution with a coordinate grid, so a wrong guess costs',
  'one cheap check, while something you pass over is gone for good - this sweep is',
  'the only thing looking at these frames. When unsure, report it and mark it',
  '"possible".',
  '',
  'WHAT NOT TO REPORT: seams and stitching, fabric sheen and highlights, the shine',
  'on a phone or a mirror, skin, jewellery, nails, other brands logos, and the',
  'video own burned-in captions (those are handled elsewhere).',
  '',
  'Never report a mark you cannot point to on a specific tile. Give the frame',
  'number of the first and last tile you can actually see it in.',
].join('\n')

const verifyPrompt = (c, s, extra) => [
  'Check one reported Halara mark at full resolution, and try to disprove it.',
  '',
  'Rank ' + c.rank + ', video ' + c.vid + ', found in the ' + c.band + ' band. The reviewer reported:',
  '  frames ' + s.frame_lo + '-' + s.frame_hi,
  '  what:  ' + s.what,
  '  where: ' + s.where,
  '  their confidence: ' + s.confidence,
  extra || '',
  '',
  'Run this to get full-resolution views of those frames, each carrying the frame',
  'own coordinate grid (lines every 25 pixels, labelled in FRAME coordinates). The',
  '--band flag crops the same region the sighting came from, so use it as written:',
  '',
  '  ' + zoomCmd(c, s),
  '',
  'It prints the PNG paths it writes. Read them.',
  '',
  'Then decide, defaulting to real=false. Seams, fabric highlights, folds, sheen',
  'and other brands logos are far more common than Halara marks, and a confident',
  'wrong box paints a hole in clean footage. Say real=true only if you can see a',
  'Halara mark - the white butterfly glyph, or the word "Halara" - on the garment',
  'or object itself.',
  '',
  'If it IS real, read its box off the labelled grid in FRAME coordinates as',
  '[x0,y0,x1,y1], a few pixels generous on each side, and give the true first and',
  'last frames you can see it in. If the mark is still visible at the edge of the',
  'range you were given, re-run the command with a wider range and follow it to',
  'its real start and end.',
].join('\n')

phase('Dropped')
const dropped = await parallel((args.dropped || []).map((d) => () =>
  agent(
    verifyPrompt(
      { rank: d.r, vid: d.v, band: 'garment' },
      { frame_lo: d.lo, frame_hi: d.hi, what: d.what, where: d.where, confidence: d.c },
      '\nThis one matters: the first review found it and then a cap in the harness\n' +
      'trimmed it out of the list before anything verified it. Nothing has looked\n' +
      'at it since. Read ' + CARD.garment + ' first so you know what the mark\n' +
      'looks like.',
    ),
    { label: 'dropped:#' + d.r + '@' + d.lo, phase: 'Dropped', schema: VERDICT },
  ).then((v) => ({ rank: d.r, vid: d.v, band: 'garment', sighting: d, verdict: v, from: 'dropped' })),
))

phase('Look')
const CHUNKS = args.sets.flatMap(chunksOf)
log(CHUNKS.length + ' chunk(s) over ' + args.sets.reduce((a, t) => a + t.p, 0) + ' pages')
const results = await pipeline(
  CHUNKS,
  (c) => {
    const pages = pagesOf(c)
    return agent(
      [
        BRIEF[c.band],
        COMMON,
        '',
        'This is rank ' + c.rank + ', ' + c.band + ' band, part ' + (c.part + 1) + ' of ' + c.nparts + '.',
        'Read every one of these ' + pages.length + ' pages, in order:',
        pages.map((p) => '  ' + p).join('\n'),
        '',
        'Report what you see. If there is nothing, say so - that is a common and',
        'perfectly good answer - but use "notes" to say whether the band subject was',
        'actually on screen in these pages, because "no mark" and "nothing to look at"',
        'are different findings and only one of them is reassuring.',
      ].join('\n'),
      { label: c.band + ':#' + c.rank + 'p' + c.part, phase: 'Look', schema: SIGHT },
    )
  },
  (res, c) => {
    if (!res || !res.sightings || !res.sightings.length) {
      return [{ rank: c.rank, vid: c.vid, band: c.band, part: c.part, clean: true, meta: res || null }]
    }
    // Every sighting is verified. The first review capped this at 8 per chunk and
    // silently dropped 12, several of them 'sure'; a loud chunk gets a log line
    // instead of a trim.
    if (res.sightings.length > 8) {
      log(c.band + ' #' + c.rank + 'p' + c.part + ': ' + res.sightings.length +
          ' sightings - verifying all of them')
    }
    return parallel(res.sightings.map((s) => () =>
      agent(verifyPrompt(c, s, c.band === 'garment'
        ? '\nThese frames come from a render that has already been delivered, so a\nconfirmed mark here is a logo that shipped.'
        : ''), {
        label: 'verify:' + c.band + '#' + c.rank + '@' + s.frame_lo,
        phase: 'Verify',
        schema: VERDICT,
      }).then((v) => ({
        rank: c.rank, vid: c.vid, band: c.band, part: c.part,
        stem: c.stem, video_path: c.video_path || null, sighting: s, verdict: v,
      })),
    ))
  },
)

const flat = results.filter(Boolean).flat().filter(Boolean)
const checked = flat.filter((f) => f.sighting).concat(dropped.filter(Boolean))
const confirmed = checked.filter((f) => f.verdict && f.verdict.real)
const blind = flat.filter((f) => f.meta && f.meta.subject_visible === false)
log(checked.length + ' sighting(s) checked, ' + confirmed.length + ' confirmed, ' +
    blind.length + ' chunk(s) had nothing to look at')
return {
  checked: checked.length,
  confirmed,
  rejected: checked.filter((f) => !(f.verdict && f.verdict.real)),
  chunks_without_subject: blind.map((f) => ({ rank: f.rank, band: f.band, part: f.part, notes: f.meta.notes })),
}
