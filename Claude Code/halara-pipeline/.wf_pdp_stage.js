export const meta = {
  name: 'pdp-metafield-stage',
  description: 'Generate PDP metafield values + Matrixify sheet for 15 Halara products and make the two Celeste PDP Liquid sections metafield-driven with ZERO visual change, then adversarially verify.',
  phases: [
    { title: 'Transform', detail: 'write build_pdp_metafields.py + emit sheet/defs/unmapped-log for 15 products' },
    { title: 'LiquidA', detail: 'Section A: swatch case -> pdp_swatch_hex_map lookup + fabric-feature icon URL fix' },
    { title: 'LiquidB', detail: 'Section B accordion: wire 4 tabs to metafields with static fallbacks' },
    { title: 'Verify', detail: 'per-product metafield fidelity + adversarial zero-visual-change review' },
  ],
}

const ROOT = String.raw`C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline`
const RAW = ROOT + String.raw`\runs\main\data\raw`
const OUTDIR = ROOT + String.raw`\runs\main\output\pdp`
const SECTION_A = String.raw`C:\Users\keita\Downloads\shopdev-halara-legging-product-page-new.liquid`
const SECTION_B = String.raw`C:\Users\keita\Downloads\ai_gen_block_cab90a9.liquid`

const SLUGS = [
  'SoCinched-High-Waisted-Butt-Lifting-Tummy-Control-Side-Pocket-Shaping-Yoga-UltraSculpt-Bootcut-Leggings-10-771',
  'everyday-leggings-high-rise-full-length-side-pocket',
  'body-shaping-crossover-pocket-leggings-7-8',
  'SoCinched-High-Waisted-Tummy-Control-Side-Pocket-Shaping-Yoga-UltraSculpt-Slight-Flare-Leggings-10-642',
  'High-Waisted-Drawstring-Side-Pocket-Wide-Leg-Casual-Pants-10-602',
  'Halara-Flex-High-Waisted-Side-Zipper-Pocket-Work-Flare-Pants-10-566',
  'high-waisted-back-side-pocket-slight-flare-work-pants',
  'ecocloudful™-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants',
  'high-waisted-button-multiple-pockets-straight-leg-casual-pants',
  'high-waisted-plicated-side-pocket-wide-leg-solid-palazzo-waffle-casual-pants',
  'Softlyzero-Airy-High-Waisted-Multiple-Pockets-Cool-Touch-Yoga-Bermuda-Shorts-10-63',
  'SoCinched-High-Waisted-Butt-Lifting-Tummy-Control-Side-Pocket-Shaping-Workout-UltraSculpt-Biker-Shorts-5-10-573',
  'in-my-feels-waistband-pocket-2-in-1-shorts',
  'Softlyzero-Airy-Super-High-Waisted-2-in-1-Cool-Touch-Yoga-Shorts-7-with-Pockets-10-807',
  'super-high-waisted-back-pocket-2-in-1-side-pocket-yoga-shorts-longer-length',
]

const TRANSFORM_SCHEMA = {
  type: 'object',
  required: ['script_path', 'sheet_path', 'defs_path', 'unmapped_log_path', 'products_processed', 'per_product', 'unmapped_colors', 'notes'],
  properties: {
    script_path: { type: 'string' },
    sheet_path: { type: 'string' },
    defs_path: { type: 'string' },
    unmapped_log_path: { type: 'string' },
    products_processed: { type: 'number' },
    per_product: { type: 'array', items: { type: 'object',
      required: ['slug', 'feature_tags', 'highlight_cards', 'fabric_source', 'sizes', 'materials_lines', 'care_lines'],
      properties: {
        slug: { type: 'string' },
        feature_tags: { type: 'number' },
        highlight_cards: { type: 'number' },
        fabric_source: { type: 'string' },
        sizes: { type: 'number' },
        materials_lines: { type: 'number' },
        care_lines: { type: 'number' } } } },
    unmapped_colors: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
}

const REVIEW_SCHEMA = {
  type: 'object',
  required: ['file', 'visual_change_risk', 'fallbacks_present', 'issues', 'verdict'],
  properties: {
    file: { type: 'string' },
    visual_change_risk: { type: 'string', enum: ['none', 'low', 'medium', 'high'] },
    fallbacks_present: { type: 'boolean' },
    issues: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string', enum: ['pass', 'fail'] },
  },
}

const VERDICT_SCHEMA = {
  type: 'object',
  required: ['slug', 'faithful', 'fabrication_found', 'type_errors', 'notes'],
  properties: {
    slug: { type: 'string' },
    faithful: { type: 'boolean' },
    fabrication_found: { type: 'boolean' },
    type_errors: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
}

const SCHEMA_FACTS = [
  'SCHEMA FACTS (verified by scouting the actual 15 next_data.json files; the original spec was partly wrong):',
  '- Per product, content lives at props.pageProps.dataResult.props.reqGoodsBasicInfo (basic) and .goodsDetailExtendedInfo (ext).',
  '- ext.feature.tags = list of fit/feature strings (exists for ALL products). ext.feature.title = e.g. "Fit & Features".',
  '- ext.spuFabricSeries EXISTS only for some products (branded-fabric leggings/shorts) with keys {fabricSeriesDesc, fabricIntroduction, fabricFeatureList[].{icon, fabricFeatureDesc}, productImg, fabricImg}. It is ABSENT for plain pants. CODE MUST handle both: prefer spuFabricSeries else fall back to ext.spuMaterialFabricCareDesc (keys {title, content} where content is HTML).',
  '- ext.spuMaterialFabricCareDesc.content is HTML with a "Materials" <p> heading then <li> items, and a "Care" <p> heading then <li> items. Parse <li> under each heading -> one bullet per line. Strip <font>/<span>/style.',
  '- ext.productHighlights.data = array of {title, desc(list or str), pcImg, h5Img}; can be EMPTY for some products -> emit empty so Liquid falls back.',
  '- basic.colors[] have {label, skcId, imgs[].skcImageUrl, productSkuList[].{sizeName, ussize, uksize, eusize, ausize}, skcUrl}. Color labels are novel (e.g. "Dawn Brown").',
  '- basic.score (rating), basic.totalReview (count), basic.seo.seoDesc.',
].join('\n')

const SLUG_LIST = SLUGS.map(s => '  ' + RAW + '\\' + s + '\\next_data.json').join('\n')

phase('Transform')
const transform = await agent(
  [
'You are adding a deterministic transform stage to an existing Python pipeline at ' + ROOT + '. Work ONLY in that repo. Use PYTHONUTF8=1 on every python invocation. stdlib + openpyxl only.',
'',
'TASK: write ' + ROOT + '\\build_pdp_metafields.py and run it over these 15 scraped products:',
SLUG_LIST,
'',
SCHEMA_FACTS,
'',
'For each product read its next_data.json and compute these metafield VALUES (Shopify types in brackets), then emit a Matrixify-importable sheet.',
'',
'EXISTING value metafields (custom.* unless noted):',
'- pdp_brand_name [single_line_text_field] = constant "Celeste L\'Amour UltraSculpt"',
'- pdp_title_override [single_line_text_field] = rebranded title (replace Halara/UltraSculpt-owner naming with Celeste; keep descriptors)',
'- pdp_rating [single_line_text_field] = basic.score',
'- pdp_review_count [single_line_text_field] = basic.totalReview',
'- pdp_fabric_title [single_line_text_field] = spuFabricSeries.fabricSeriesDesc else spuMaterialFabricCareDesc.title',
'- pdp_fabric_description [multi_line_text_field] = spuFabricSeries.fabricIntroduction else stripped materials intro (rebranded)',
'- pdp_fabric_features [json] = [{"icon": icon_url, "text": fabricFeatureDesc}] from spuFabricSeries.fabricFeatureList; [] if no spuFabricSeries',
'- pdp_enable_size_chart [boolean] = true',
'- pdp_size_chart_title [single_line_text_field] = "Size Chart"',
'- pdp_size_chart_data [json] = for each colors[].productSkuList[] row emit {size: sizeName, us: ussize, uk: uksize, eu: eusize, au: ausize}; DEDUPE by size; preserve order.',
'- descriptors.short_description [multi_line_text_field] = basic.seo.seoDesc (rebranded) [namespace descriptors, not custom]',
'',
'NEW metafields (custom.*):',
'- pdp_swatch_hex_map [json] = {colorLabel: hex} for colors[].label. Build a named-color table for confident mappings (Black=#000000, White=#FFFFFF, etc.). KEY = RAW label (e.g. "Dawn Brown"). If a label has no confident hex, DO NOT invent one - leave it OUT and append to unmapped_colors.log. (Section A handleizes the label before lookup, so also is fine to include the handleized key.)',
'- pdp_highlight_cards [json] = productHighlights.data -> [{image: pcImg, title, description: desc joined}]; [] if none.',
'- pdp_fit_features_title [single_line_text_field] = feature.title',
'- pdp_feature_tags [list.single_line_text_field] = feature.tags de-duplicated, order preserved',
'- pdp_materials_text [multi_line_text_field] = parsed <li> under "Materials", one per line',
'- pdp_care_text [multi_line_text_field] = parsed <li> under "Care", one per line',
'',
'OUTPUT to ' + OUTDIR + '\\ (create it):',
'1. pdp-metafields-import.xlsx -- Matrixify "Products" sheet. Columns: Handle then one column per metafield with EXACT header "Metafield: <namespace>.<key> [<type>]". json and list.* cells = JSON STRING (json.dumps). One row per product. Handle = celeste new_handle from ' + ROOT + '\\runs\\main\\output\\halara_index.csv (column new_handle keyed by slug); fallback "celeste-"+slugified(slug).',
'2. metafield_definitions.csv -- columns name,namespace,key,type,owner (owner=PRODUCT) for ONLY the 6 NEW keys.',
'3. unmapped_colors.log -- one unmapped color label per line (deduped across all products).',
'',
'Mirror build_import.py for Matrixify metafield header format + JSON encoding of list/json types; reuse halara_common (import halara_common as hc). Idempotent + re-runnable. After writing, RUN it (PYTHONUTF8=1 python build_pdp_metafields.py), fix errors, confirm all 3 artifacts exist with correct counts. Return the structured result.',
  ].join('\n'),
  { schema: TRANSFORM_SCHEMA, label: 'build-transform', phase: 'Transform' })

phase('LiquidA')
const liqA = await agent(
  [
'Edit the Shopify theme section file (absolute path): ' + SECTION_A,
'',
'HARD RULE: ZERO visual change. Do NOT restyle, rename classes, reorder DOM, change spacing/colors/markup. SOURCING change only. When the new metafield is empty, output must be byte-identical to today.',
'',
'EDIT 1 - SWATCH MAP -> metafield. Around line ~1205 the file has:',
'    {%- assign swatch_key = value | handleize -%}',
"    {%- assign swatch_color = '#D9D9D9' -%}",
'    {%- case swatch_key -%} ... long hardcoded whens ... {%- endcase -%}',
'There is also a CSS block using [data-swatch="..."] (search data-swatch). Change: read a JSON metafield map and use it as PRIMARY lookup, keeping the existing case as FALLBACK only:',
'    {%- assign swatch_key = value | handleize -%}',
"    {%- assign swatch_color = '#D9D9D9' -%}",
'    {%- assign swatch_hex_map = selected_product.metafields.custom.pdp_swatch_hex_map.value -%}',
'    {%- if swatch_hex_map -%}',
'      {%- assign _hex = swatch_hex_map[value] -%}',
'      {%- if _hex == blank -%}{%- assign _hex = swatch_hex_map[swatch_key] -%}{%- endif -%}',
'      {%- if _hex != blank -%}{%- assign swatch_color = _hex -%}{%- endif -%}',
'    {%- endif -%}',
"    {%- if swatch_color == '#D9D9D9' -%}{%- case swatch_key -%} ...existing whens unchanged... {%- endcase -%}{%- endif -%}",
'Keep downstream usage of swatch_color untouched. Do NOT touch the existing [data-swatch] CSS rules.',
'',
'EDIT 2 - FABRIC FEATURE ICON. mf_fabric_features is assigned at line 16 from custom.pdp_fabric_features. Find where it is iterated and the icon rendered via the "| image_url" filter (which breaks for an external string URL). Adjust ONLY the icon render so a STRING url outputs <img src="{{ feature.icon }}" ...> while still supporting a file object via image_url fallback, e.g.:',
"    {%- if feature.icon contains 'http' -%}<img src=\"{{ feature.icon }}\" alt=\"\" />{%- else -%}{{ feature.icon | image_url: width: 48 | image_tag }}{%- endif -%}",
'Preserve surrounding markup, classes, alt, sizes exactly.',
'',
'Use Grep/Read to locate exact lines first (file is 312KB). Minimal Edits. Re-read changed regions to confirm. Return a concise summary with before/after of each changed snippet (NOT the whole file).',
  ].join('\n'),
  { label: 'liquid-section-a', phase: 'LiquidA' })

phase('LiquidB')
const liqB = await agent(
  [
'Edit the Shopify theme block file (absolute path): ' + SECTION_B + '  (the "Product details accordion").',
'',
'HARD RULE: ZERO visual change. Keep all classes, layout, the ai_gen_id assign pattern, schema ids, the <script>, and DOM order identical. Only change how each tab SOURCES content, and EVERY metafield read MUST fall back to the existing block.settings default so nothing renders blank.',
'',
'The product is available in Liquid as the variable named product (read product.metafields.custom.<key>). Wire:',
'- Tab 1 (Product Highlights 4 cards): read custom.pdp_highlight_cards (JSON list of {image,title,description}). If present and non-empty, iterate it rendering the SAME card markup (image via the url string -> <img src=...>, title, description). If empty/absent, render the existing 4 block.settings cards EXACTLY (keep as fallback branch).',
'- Tab 2 (Fabric): title from custom.pdp_fabric_title (fallback block.settings.tab2_title); intro from custom.pdp_fabric_description (fallback block.settings.tab2_intro). Benefit pills: iterate custom.pdp_fabric_features (SAME key Section A uses; list of {icon,text}); render existing benefit-item markup; if empty/absent keep current 4 hardcoded benefit items. No parallel key.',
'- Tab 3 (Fit & Features): REPLACE the hardcoded assign features = "...|split" with iteration over custom.pdp_feature_tags. Fallback: keep current hardcoded split string when empty. Title from custom.pdp_fit_features_title (fallback block.settings.tab3_title). Keep .ai-feature-pill markup identical.',
'- Tab 4 (Fabric & Care): Materials bullets from custom.pdp_materials_text (multi_line; one <li> per line by splitting on newline), Care bullets from custom.pdp_care_text. Fallback to block.settings.materials_text / care_text (single bullet) when empty. Keep both subheadings and bullet markup exactly.',
'',
'For multi_line metafields split on newline (split by the newline char). Minimal Edits. Re-read changed regions to confirm. Return a concise summary listing each tab change and confirming a fallback branch exists for each.',
  ].join('\n'),
  { label: 'liquid-section-b', phase: 'LiquidB' })

phase('Verify')
const verds = await parallel([
  ...SLUGS.map(s => () => agent(
    [
'Validate fidelity of the generated PDP metafields for ONE product against its source. NO FABRICATION allowed.',
'Source JSON: ' + RAW + '\\' + s + '\\next_data.json',
'Generated sheet: ' + OUTDIR + '\\pdp-metafields-import.xlsx (find the row whose Handle maps to this slug via ' + ROOT + '\\runs\\main\\output\\halara_index.csv).',
'Use PYTHONUTF8=1 python + openpyxl. Check: (a) pdp_feature_tags == feature.tags deduped in order; (b) pdp_size_chart_data sizes/us/uk/eu/au match colors[].productSkuList deduped by size; (c) pdp_materials_text/pdp_care_text only contain text present in spuMaterialFabricCareDesc.content (no invented bullets); (d) nothing in tags/highlight_cards absent from source; (e) json/list cells are valid JSON and column [type] matches. faithful=false if any fail.',
    ].join('\n'),
    { schema: VERDICT_SCHEMA, label: 'verify:' + s.slice(0, 26), phase: 'Verify' })),
  () => agent(
    'Adversarially review the edited Section A file ' + SECTION_A + ' for ZERO-VISUAL-CHANGE. Default to skepticism. Confirm the only changes are (1) swatch lookup tries pdp_swatch_hex_map BEFORE the existing case (kept as fallback) and (2) fabric-feature icon render handles a string URL while preserving markup. Verify NO class renames, NO DOM reorder, NO CSS rule changes, and that an EMPTY metafield yields identical output. Read the changed regions. List any visual-change risks.',
    { schema: REVIEW_SCHEMA, label: 'review:A', phase: 'Verify' }),
  () => agent(
    'Adversarially review the edited Section B file ' + SECTION_B + ' for ZERO-VISUAL-CHANGE. Confirm each of the 4 tabs reads metafields but FALLS BACK to prior block.settings defaults when empty, and that all classes/DOM/markup/<script> are unchanged. An empty metafield must render byte-identically to today. List any visual-change risks or missing fallbacks.',
    { schema: REVIEW_SCHEMA, label: 'review:B', phase: 'Verify' }),
]).then(r => r.filter(Boolean))

return { transform, liquidA_summary: liqA, liquidB_summary: liqB, verify: verds }
