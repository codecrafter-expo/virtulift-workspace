export const meta = {
  name: 'tail-check',
  description: 'Look at every row of every located track, including the tails the old check sheet silently dropped',
  phases: [
    { title: 'Tails', detail: 'one agent per track, reading every page of its full sheet' },
  ],
}

const FOLLOW = args.follow
const CARD = args.card

const RESULT = {
  type: 'object',
  properties: {
    all_rows_on_mark: { type: 'boolean', description: 'true only if EVERY row on EVERY page has the glyph inside the box' },
    pages_read: { type: 'integer', description: 'how many pages you actually opened' },
    rows_seen: { type: 'integer', description: 'how many rows you actually judged' },
    bad_rows: { type: 'string', description: 'frame labels of rows NOT on the glyph, with what is in the box instead; empty if none' },
    last_row_ok: { type: 'boolean', description: 'is the FINAL row of the LAST page on the glyph' },
    trim_to: { type: 'integer', description: 'if the run goes bad partway and is good before that, the last frame label that is still good; 0 if not applicable' },
    note: { type: 'string', description: 'anything limiting what this can claim' },
  },
  required: ['all_rows_on_mark', 'pages_read', 'rows_seen', 'bad_rows', 'note'],
}

const brief = (t) => {
  const pages = []
  for (let i = 0; i < t.np; i++) {
    pages.push(FOLLOW + '/' + t.name + '_full_p' + String(i).padStart(2, '0') + '.png')
  }
  return [
    'Judge whether a tracked Halara garment mark is really inside its box in every',
    'frame that will be painted.',
    '',
    'Track ' + t.name + ', video ' + t.vid + ', frames ' + t.f0 + '-' + t.f1 + '.',
    'It has ' + t.kf + ' keyframes, drawn as ' + t.rows + ' rows across ' + t.np + ' page(s).',
    '',
    'WHY THIS EXISTS. These rows were signed off once already, but the sheet was',
    'capped at six rows and silently dropped the rest - on this track ' +
      (t.unseen > 0 ? t.unseen + ' keyframe(s) were never drawn at all' : 'all rows were shown') + '.',
    'The tail of a run is where a follow drifts onto a seam, a garment edge or a',
    'highlight, so the dropped part is the part most likely to be wrong. Assume',
    'nothing from the earlier pass.',
    '',
    'READ THE CARD FIRST so you know the mark:',
    '  ' + CARD,
    'It is a small white printed glyph, a stylised butterfly over a bar, roughly',
    '20px at full resolution and sometimes much smaller in a wide shot. It is NOT',
    'a readable word at this size.',
    '',
    'READ EVERY ONE OF THESE PAGES, in order:',
    ...pages.map((p) => '  ' + p),
    '',
    'Each row is one frame. Left: the box drawn in its surroundings. Right: the',
    'contents of that box enlarged. The label on each row gives its frame number.',
    '',
    'For every row ask one question: is the glyph inside the box, roughly centred?',
    '',
    'Set all_rows_on_mark=false if ANY row has the box on a seam, a garment edge, a',
    'specular highlight, skin, background or plain fabric with no mark in it. Name',
    'those rows by their frame labels in bad_rows and say what is in the box',
    'instead. A wrong box paints a hole in clean footage, so a row you are unsure',
    'about is a row you report.',
    '',
    'Pay particular attention to the final row of the final page. Report',
    'last_row_ok separately.',
    '',
    'If the run is good up to a point and then goes bad and stays bad, put the last',
    'good frame number in trim_to - that lets the track be cut rather than thrown',
    'away. Leave it 0 if the run is fine throughout or the bad rows are scattered.',
    '',
    'Report pages_read and rows_seen honestly as what you actually opened and',
    'judged. If a page will not open, say so in note rather than inferring it.',
  ].join('\n')
}

phase('Tails')
const out = await parallel(args.tracks.map((t) => () =>
  agent(brief(t), { label: 'tail:' + t.name, phase: 'Tails', schema: RESULT })
    .then((r) => ({ name: t.name, vid: t.vid, kf: t.kf, unseen: t.unseen, result: r }))))

const good = out.filter((o) => o.result && o.result.all_rows_on_mark)
const bad = out.filter((o) => o.result && !o.result.all_rows_on_mark)
const partial = out.filter((o) => o.result && o.result.rows_seen < t_rows(o))
function t_rows(o) {
  const t = args.tracks.find((x) => x.name === o.name)
  return t ? t.rows : 0
}
log(good.length + ' track(s) clean on every row; ' + bad.length + ' with a bad row')
if (partial.length) log(partial.length + ' track(s) where fewer rows were judged than drawn - check those notes')
return { clean: good, bad, partial: partial.map((p) => p.name) }
