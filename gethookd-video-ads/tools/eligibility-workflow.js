export const meta = {
  name: 'gethookd-leggings-eligibility',
  description: 'Judge from pixels whether each downloaded GetHookd video ad actually advertises leggings, then adversarially verify every call',
  phases: [
    { title: 'Classify', detail: 'one agent per batch of 8 frame sheets; verdict from pixels only' },
    { title: 'Verify', detail: 'independent agent re-opens the same sheets and tries to refute each call' },
  ],
}

const CLASSIFY_SCHEMA = {
  type: 'object',
  properties: {
    results: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          file: { type: 'string', description: 'the .mp4 filename exactly as given' },
          verdict: { type: 'string', enum: ['legging', 'not_legging', 'uncertain'] },
          product_seen: { type: 'string', description: 'what garment or product the ad is actually selling, from the frames' },
          evidence: { type: 'string', description: 'which frame timestamps show it and what is visible there' },
          confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
        },
        required: ['file', 'verdict', 'product_seen', 'evidence', 'confidence'],
      },
    },
  },
  required: ['results'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          file: { type: 'string' },
          original_verdict: { type: 'string' },
          agree: { type: 'boolean' },
          final_verdict: { type: 'string', enum: ['legging', 'not_legging', 'uncertain'] },
          product_seen: { type: 'string' },
          reason: { type: 'string', description: 'what in the frames settles it; name timestamps' },
        },
        required: ['file', 'original_verdict', 'agree', 'final_verdict', 'product_seen', 'reason'],
      },
    },
  },
  required: ['verdicts'],
}

const RULE = `
ELIGIBILITY RULE — judge from PIXELS ONLY.
"legging" means the advertised product is a legging, tight, compression tight, yoga pant,
legging-style shapewear bottom, or an equivalent full-length/cropped stretch leg garment worn
on the legs. A model may be present; a styled or plain backdrop is fine.

Count as legging: leggings, yoga pants, gym tights, compression tights, scrunch/booty-lift
leggings, flare leggings, legging-cut shapewear bottoms, thermal/fleece tights sold as leggings.

Do NOT count: gym shorts, biker shorts, sweatpants/joggers, jeans/denim/jeggings-as-jeans,
wide-leg or straight-leg trousers, dresses, skirts, bodysuits, swimwear, sports bras or tops
sold alone, shoes, bags, supplements, skincare, devices, or any non-apparel product.
A full-body outfit shot only counts if the LEG GARMENT is what is being sold.

Decisive test: if the leg garment is incidental (the ad sells a top, a dress, a drink, a device)
it is NOT a legging ad, however much legwear appears.

The brand name, the headline and the ad copy are CONTEXT ONLY and are never proof. A brand
called "...Leggings" can run a non-legging ad, and a brand with no legwear in its name can run a
legging ad. Do not let the name or copy decide the verdict. Decide from what the frames show.

Use 'uncertain' only when the frames genuinely do not reveal the product (e.g. all six frames are
text cards or a face with no garment visible). State that in the evidence.
`

phase('Classify')

const results = await pipeline(
  Array.from({ length: args.count }, (_, i) => i + 1),

  // Stage 1 — classify from the frames
  (n) => agent(
`You are classifying downloaded Meta video ads for a leggings creative library.

Read the JSON file ${args.batchFile}. It is an array of batch objects. Take the object whose
"batch" field equals ${n}. It has an "ads" array of at most 8 entries, each with:
  sheet    - absolute path to a JPG contact sheet of 6 frames sampled across the video
  file     - the .mp4 filename, which you must echo back EXACTLY
  brand    - the advertiser page name (context only)
  headline - the ad headline (context only)
  body     - the ad primary text (context only)

For EVERY ad in your batch you MUST call Read on its "sheet" path and actually look at the six
frames. Do not classify from the filename, the brand, the headline or the body. If you skip
opening a sheet your answer for that ad is worthless.

${RULE}

Also write your findings to ${args.outDir}/classify-${n}.json before returning, so the work
survives if this session is interrupted. Create the directory if needed.

Return one result per ad in your batch - all of them, none skipped.`,
    { label: `classify:b${n}`, phase: 'Classify', schema: CLASSIFY_SCHEMA }
  ),

  // Stage 2 — adversarially verify every call in that batch
  (prev, n) => {
    if (!prev || !prev.results || !prev.results.length) return null
    return agent(
`You are the adversarial check on another reviewer's eligibility calls for a leggings ad library.
Your job is to REFUTE them, not to agree. Overturning a wrong call is the valuable outcome.

Read the JSON file ${args.batchFile} and take the object whose "batch" field equals ${n}.
For EVERY ad in it, call Read on its "sheet" path and look at the frames YOURSELF. The previous
reviewer's description of what is in a frame is a claim, not evidence - in past sweeps on this
project a reviewer classified from thumbnails without opening the images and got eight calls
wrong in a row. Do not repeat that. If you did not open the sheet, you cannot return a verdict
for that ad.

${RULE}

Here are the previous reviewer's calls for this batch:
${JSON.stringify(prev.results)}

Push hardest on these two failure modes, in both directions:
  1. A 'legging' call where the frames actually sell shorts, a bodysuit, shapewear that is not a
     legging, a top, a dress, or a non-apparel product - and legwear is merely present.
  2. A 'not_legging' or 'uncertain' call where a legging IS plainly the product on sale. Losing a
     real legging ad is as costly as admitting a wrong one.

For each ad set agree=true only if your own look at the frames supports the original verdict.
Set final_verdict to what YOU conclude from the frames, whether or not it matches.

Also write your verdicts to ${args.outDir}/verify-${n}.json before returning. Create the
directory if needed.

Return one verdict per ad in the batch.`,
      { label: `verify:b${n}`, phase: 'Verify', schema: VERIFY_SCHEMA }
    ).then(
      (v) => ({ batch: n, classify: prev.results, verify: v && v.verdicts }),
      (e) => ({ batch: n, classify: prev.results, verify: null, error: String(e && e.message || e) })
    )
  }
)

const done = results.filter(Boolean)
log(`batches returned: ${done.length} of ${args.count}`)
return done
