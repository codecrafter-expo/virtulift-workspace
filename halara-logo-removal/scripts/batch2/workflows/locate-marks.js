export const meta = {
  name: 'locate-marks',
  description: 'Turn each confirmed garment-mark sighting into a per-frame track, by naming the cell the glyph sits in rather than reading coordinates off a grid',
  phases: [
    { title: 'Locate', detail: 'name the cell, follow the mark, then look at the boxes that came back' },
  ],
}

const KALO = args.kalo
const PY = 'C:/Users/keita/.venvs/video-edit/Scripts/python.exe'
const CARD = args.card

const RESULT = {
  type: 'object',
  properties: {
    located: { type: 'boolean', description: 'true only if you saw the glyph AND the followed boxes sit on it' },
    frame: { type: 'integer', description: 'the frame you worked from' },
    cell1: { type: 'string', description: 'coarse cell label, e.g. F2' },
    cell2: { type: 'string', description: 'fine cell label from the second pass, e.g. C2' },
    boxes_on_mark: { type: 'boolean', description: 'on the check sheet, do the drawn boxes sit on the glyph' },
    bad_rows: { type: 'string', description: 'which check-sheet rows are NOT on the glyph, by their frame labels; empty if all good' },
    followed_lo: { type: 'integer' },
    followed_hi: { type: 'integer' },
    uncovered: { type: 'string', description: 'any part of the reported range the follow did not reach, verbatim from the tool output; empty if none' },
    note: { type: 'string', description: 'anything that limits what this can claim' },
  },
  required: ['located', 'boxes_on_mark', 'note'],
}

const brief = (s) => [
  'Locate one confirmed Halara garment mark precisely enough to paint it out,',
  'and check the result by looking at it.',
  '',
  'Rank ' + s.r + ', video ' + s.v + '. A reviewer saw the mark in frames ' + s.f0 + '-' + s.f1 + ':',
  '  ' + (s.what || '(no description)'),
  '  where: ' + (s.where || '(not said)'),
  '',
  'READ THIS FIRST so you know what you are looking for:',
  '  ' + CARD,
  'The mark is a small white printed glyph - a stylised butterfly over a bar,',
  'about 20 pixels. It is NOT a readable word at this size.',
  '',
  'DO NOT report pixel coordinates. Earlier passes did, and measuring the boxes',
  'against the frames showed about half were wrong - the mark pinned to an edge,',
  'boxes 286 and 320 pixels wide for a 20-pixel glyph, one box with no mark in it',
  'at all. Every number here is computed by the tools. You name cells and you say',
  'what you see.',
  '',
  'STEP 1 - name the coarse cell.',
  '',
  '  cd "' + KALO + '" && "' + PY + '" -I cellzoom.py ' + s.v + ' ' + s.seed,
  '',
  'It writes a PNG: the garment region, enlarged, divided into cells labelled A1',
  'to H6. Read it and find the glyph.',
  '',
  'If the crop is a thin strip of fabric with no body in it, or the glyph is',
  'plainly on the person but ABOVE the top of the crop, the garment band has cut',
  'it off - that band is hip-to-knee and some shots carry the mark higher. Re-run',
  'the SAME command with --band=full and work from that. If you do, say so in',
  'note, because a cell label only means something together with the band it was',
  'read against, and a later pass re-deriving your cell from the default band',
  'will land somewhere else entirely.',
  '',
  'If you cannot see it at this frame, try',
  'another frame in the range - ' + s.alts.join(', ') + ' - by re-running with that',
  'frame number. If you cannot find it at any of them, set located=false and say',
  'so in note; that is a real answer and better than a guess.',
  '',
  'STEP 2 - name the fine cell. Re-run with the cell you chose:',
  '',
  '  cd "' + KALO + '" && "' + PY + '" -I cellzoom.py ' + s.v + ' <FRAME> --cell=<CELL1>',
  '',
  'That redraws just that cell with its own A1-H6 lattice. Find the glyph again',
  'and note its cell.',
  '',
  'STEP 3 - follow it and check the boxes.',
  '',
  '  cd "' + KALO + '" && "' + PY + '" -I locate.py ' + s.v + ' <FRAME> <CELL1> <CELL2> ' + s.f0 + ' ' + s.f1,
  '',
  'This converts your two labels to a box, follows the mark frame by frame, and',
  'writes a check sheet. It prints EVERY page of that sheet - _p00, _p01, _p02 -',
  'and then a line saying how many rows over how many pages. READ EVERY PAGE IT',
  'PRINTS, and check the count matches what you looked at. Each row is one',
  'followed frame: on the left the box drawn in context, on the right the box',
  'contents enlarged. The glyph should sit inside the box, roughly centred, in',
  'every row.',
  '',
  'Read the LAST page with particular care. The sheet used to be capped at six',
  'rows and silently dropped the tail of every run, so "the boxes sit on the',
  'mark" was really a statement about the first six frames. The end of a run is',
  'where a follow drifts, so it is the part most worth your eyes.',
  '',
  'If rows are on a seam, a garment edge, a highlight or bare fabric instead, say',
  'so in bad_rows and set boxes_on_mark=false - a wrong box paints a hole in clean',
  'footage.',
  '',
  'Judge EVERY row, including the first and the last. The follow already trims',
  'weak frames off both ends of a run by size, so the ends you are shown have',
  'passed that test; an end row still sitting on plaid or a smear is a real',
  'finding, not the run tailing off. Do not wave it through.',
  '',
  'A short run is not a failure. The mark genuinely leaves the shot when the body',
  'turns, and the follow is built to stop rather than coast. If the tool reports',
  'UNCOVERED frames, that is the honest answer and the next pass re-seeds inside',
  'them - it is not something for you to fix by widening anything.',
  '',
  'Copy the "UNCOVERED" part of the tool output into uncovered if it appears.',
].join('\n')

phase('Locate')
const out = await parallel(args.sightings.map((s) => () =>
  agent(brief(s), { label: 'locate:#' + s.r + '@' + s.f0, phase: 'Locate', schema: RESULT })
    .then((r) => ({ rank: s.r, vid: s.v, reported: [s.f0, s.f1], result: r }))))

const good = out.filter((o) => o.result && o.result.located && o.result.boxes_on_mark)
const bad = out.filter((o) => o.result && (!o.result.located || !o.result.boxes_on_mark))
log(good.length + ' of ' + out.length + ' sighting(s) located and checked; ' +
    bad.length + ' need another look')
return { located: good, unresolved: bad }
