export const meta = {
  name: 'garment-mark-review',
  description: 'Look at every garment-sweep page of batch 2 for Halara marks, then verify each sighting at full resolution',
  phases: [
    { title: 'Look', detail: 'one agent per 25-page chunk of the hip-to-knee sweep' },
    { title: 'Verify', detail: 'each sighting re-checked on a full-resolution zoom with frame coordinates' },
  ],
}

const KALO = args.kalo
const DIR = args.dir
const REF = args.refcard
const PY = 'C:/Users/keita/.venvs/video-edit/Scripts/python.exe'

const pad = (n) => String(n).padStart(2, '0')
const pagesOf = (c) => {
  const out = []
  for (let i = c.p0; i <= c.p1; i++) out.push(`${DIR}/${c.vid}_p${pad(i)}.png`)
  return out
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
          where: { type: 'string', description: 'where on the garment, e.g. "left waistband", "outer thigh"' },
          confidence: { type: 'string', enum: ['sure', 'probable', 'possible'] },
        },
        required: ['frame_lo', 'frame_hi', 'what', 'where', 'confidence'],
      },
    },
    pages_read: { type: 'integer' },
    garment_visible: { type: 'boolean', description: 'was a garment actually in frame on these pages' },
    notes: { type: 'string', description: 'anything that limits what this review can claim' },
  },
  required: ['sightings', 'pages_read', 'garment_visible', 'notes'],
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

const BRIEF = `You are looking for the Halara brand mark printed on clothing in a TikTok video.

WHAT IT LOOKS LIKE. Read this calibration image FIRST, before any page:
  ${REF}
It is built from the one mark in this project confirmed by hand. Each column is
a pair: the upper tile is exactly as your pages render it, the lower tile is the
same frame with the true position ringed. The mark is a small white printed
glyph - a stylised butterfly over a bar - about 18-20 pixels, usually on the
waistband or upper thigh. At that size it is NOT a readable word. Sometimes the
word "Halara" appears instead, larger and legible.

WHAT YOUR PAGES ARE. Each page is a grid of crops of the hip-to-knee region,
one crop per sampled frame, at close to native resolution. The yellow number in
the corner of each tile is that tile's FRAME NUMBER. Report those numbers; they
are what the next stage uses.

WHAT TO REPORT. Anything that could be a printed mark on the fabric. A second
pass re-checks every sighting at full resolution with a coordinate grid, so a
wrong guess costs one cheap check, while something you pass over is gone for
good - this sweep is the only thing looking at these frames. When unsure,
report it and mark it "possible".

WHAT NOT TO REPORT: seams and stitching, fabric sheen and highlights, the shine
on a phone or a mirror, skin, jewellery, nails, and the video's own burned-in
captions (those are handled elsewhere; you want marks printed on cloth).

Never report a mark you cannot point to on a specific tile. Give the frame
number of the first and last tile you can actually see it in.`

phase('Look')
const results = await pipeline(
  args.chunks,
  (c) => {
    const pages = pagesOf(c)
    return agent(
      `${BRIEF}

This is rank ${c.rank}, video ${c.vid}, part ${c.part + 1} of ${c.nparts}.
Read every one of these ${pages.length} pages, in order:
${pages.map((p) => '  ' + p).join('\n')}

Report what you see. If there is nothing, say so - that is a common and
perfectly good answer - but use "notes" to say whether a garment was actually
on screen in these pages, because "no mark" and "no garment visible" are
different findings and only one of them is reassuring.`,
      { label: `look:#${c.rank}p${c.part}`, phase: 'Look', schema: SIGHT },
    )
  },
  (res, c) => {
    if (!res || !res.sightings || !res.sightings.length) {
      return [{ rank: c.rank, vid: c.vid, part: c.part, clean: true, meta: res || null }]
    }
    // No silent cap. The first run sliced this to 8 and quietly dropped 12
    // sightings across 4 chunks - several of them 'sure', including a legible
    // chest wordmark - which would have shipped. Verify every one, and say so
    // if a chunk is unusually loud rather than trimming it out of sight.
    if (res.sightings.length > 8) log(`#${c.rank}p${c.part}: ${res.sightings.length} sightings - verifying all of them`)
    return parallel(res.sightings.map((s) => () =>
      agent(
        `Check one reported Halara mark at full resolution, and try to disprove it.

Rank ${c.rank}, video ${c.vid}. The reviewer reported:
  frames ${s.frame_lo}-${s.frame_hi}
  what:  ${s.what}
  where: ${s.where}
  their confidence: ${s.confidence}

Run this to get full-resolution views of those frames, each carrying the
frame's own coordinate grid (lines every 25 pixels, labelled in FRAME
coordinates):

  cd "${KALO}" && "${PY}" -I zoomfr.py ${c.vid} ${Math.max(0, s.frame_lo - 4)} ${s.frame_hi + 4}

It prints the PNG paths it writes. Read them.

Then decide, defaulting to real=false. Seams, fabric highlights, folds and
sheen are far more common than marks, and a confident wrong box paints a hole
in clean footage. Say real=true only if you can see a printed mark - the white
butterfly glyph, or the word "Halara" - on the garment itself.

If it IS real, read its box off the labelled grid in FRAME coordinates as
[x0,y0,x1,y1], a few pixels generous on each side, and give the true first and
last frames you can see it in. If the mark is still visible at the edge of the
range you were given, re-run zoomfr.py with a wider range and follow it to its
real start and end.`,
        { label: `verify:#${c.rank}@${s.frame_lo}`, phase: 'Verify', schema: VERDICT },
      ).then((v) => ({ rank: c.rank, vid: c.vid, part: c.part, sighting: s, verdict: v })),
    ))
  },
)

const flat = results.filter(Boolean).flat().filter(Boolean)
const checked = flat.filter((f) => f.sighting)
const confirmed = checked.filter((f) => f.verdict && f.verdict.real)
const noGarment = flat.filter((f) => f.meta && f.meta.garment_visible === false)
log(`${checked.length} sighting(s) checked, ${confirmed.length} confirmed, ${noGarment.length} chunk(s) had no garment on screen`)
return {
  checked: checked.length,
  confirmed,
  rejected: checked.filter((f) => !(f.verdict && f.verdict.real)),
  chunks_without_garment: noGarment.map((f) => ({ rank: f.rank, part: f.part, notes: f.meta.notes })),
}
