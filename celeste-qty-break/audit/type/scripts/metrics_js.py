"""In-page font measurement shared by the TC page (family "Modernist") and the candidate page."""

GLYPHS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%/-:+,."
REF = ("Quantity: 3 6-Pack Save $111 3-Pack Save $39 Singles 28 colors Colors: Black, Navy +1 More Top Seller "
       "Customize Your Bundle | tap to customize 0 / 3 $33.33/shirt $119.97 $99.99 $80 20% OFF with FALLSALE "
       "Apply Code Arrives 10/07 - 10/12 Select A Size Add To Cart")
PANGRAM = "The quick brown fox jumps over the lazy dog 0123456789"

# family, weights to measure, specs [{id,text,fs,fw,ls,ffs,fvn,kern,stretch}], extra css per span (e.g. font-stretch)
METRICS_JS = r"""async ([family, weights, specs, glyphs, ref, pangram, opts]) => {
  const doStrip = !!(opts && opts.strip), precise = !(opts && opts.precise === false);
  const out = {family, weights: {}, specs: {}, strips: {}};
  const q = '"' + family + '"';
  for (const w of weights) { try { await document.fonts.load(w + ' 100px ' + q, ref + glyphs + pangram); } catch (e) {} }
  await document.fonts.ready;
  const cv = document.createElement('canvas'); cv.width = 400; cv.height = 300; const ctx = cv.getContext('2d');
  const M = s => { const t = ctx.measureText(s); return {w: t.width, l: t.actualBoundingBoxLeft, r: t.actualBoundingBoxRight, a: t.actualBoundingBoxAscent, d: t.actualBoundingBoxDescent, fa: t.fontBoundingBoxAscent, fd: t.fontBoundingBoxDescent}; };
  for (const w of weights) {
    ctx.font = w + ' 100px ' + q;
    const digits = {}; for (const d of '0123456789') digits[d] = ctx.measureText(d).width;
    out.weights[w] = {check: document.fonts.check(w + ' 100px ' + q, 'Hx'), font: ctx.font,
      x: M('x'), H: M('H'), Hg: M('Hg'), o: M('o'), p: M('p'), l: M('l'), I: M('I'), O: M('O'), n: M('n'),
      ref: M(ref), pangram: M(pangram), avgAdvanceRef: ctx.measureText(ref).width / ref.length,
      avgAdvancePangram: ctx.measureText(pangram).width / pangram.length, digits, space: ctx.measureText(' ').width};
    { const adv = {}; for (const ch of new Set([...(ref + glyphs + pangram + 'WMHTGhitwyskCcSmxz')])) adv[ch] = ctx.measureText(ch).width / 100; out.weights[w].adv = adv; }
    if (precise) {
    // the same bounding boxes at 1000px: canvas snaps glyph bounds to whole pixels, so 100px only gives 2 digits
    ctx.font = w + ' 1000px ' + q;
    out.weights[w].p1000 = {x: M('x'), H: M('H'), Hg: M('Hg'), o: M('o'), l: M('l'), I: M('I'), d: M('d'), p: M('p')};
    ctx.font = w + ' 100px ' + q;
    // pixel-exact ink bounds at 1000px (baseline y=1150): top/bottom relative to the baseline, stem = ink run at 1/3 x-height
    {
      const pc = document.createElement('canvas'); pc.width = 1300; pc.height = 1500; const c4 = pc.getContext('2d', {willReadFrequently: true});
      const PX = g => { c4.fillStyle = '#fff'; c4.fillRect(0, 0, 1300, 1500); c4.fillStyle = '#000'; c4.font = w + ' 1000px ' + q; c4.fillText(g, 150, 1150);
        const px = c4.getImageData(0, 0, 1300, 1500).data; let y0 = 1e9, y1 = -1, x0 = 1e9, x1 = -1;
        for (let y = 0; y < 1500; y++) for (let x = 0; x < 1300; x++) { if (px[(y * 1300 + x) * 4] < 128) { if (y < y0) y0 = y; if (y > y1) y1 = y; if (x < x0) x0 = x; if (x > x1) x1 = x; } }
        const row = 1150 - 160; let run = 0, best = 0; for (let x = 0; x < 1300; x++) { if (px[(row * 1300 + x) * 4] < 128) { run++; if (run > best) best = run; } else run = 0; }
        return {top: (1150 - y0) / 1000, bottom: (y1 + 1 - 1150) / 1000, inkW: (x1 + 1 - x0) / 1000, stem: best / 1000}; };
      out.weights[w].px1000 = {x: PX('x'), H: PX('H'), p: PX('p'), d: PX('d'), o: PX('o'), l: PX('l'), I: PX('I'), n: PX('n')};
    }
    }
    {
      // darkness: total ink of the glyph set at 100px, in em^2 per glyph
      const ic = document.createElement('canvas'); ic.width = 140 * 24; ic.height = 160; const c3 = ic.getContext('2d', {willReadFrequently: true});
      let ink = 0; const gl = [...glyphs];
      for (let i = 0; i < gl.length; i += 24) {
        c3.fillStyle = '#fff'; c3.fillRect(0, 0, ic.width, ic.height); c3.fillStyle = '#000'; c3.font = w + ' 100px ' + q;
        gl.slice(i, i + 24).forEach((g, j) => c3.fillText(g, j * 140 + 20, 125));
        const px = c3.getImageData(0, 0, ic.width, ic.height).data;
        for (let k = 0; k < px.length; k += 4) ink += (255 - px[k]) / 255;
      }
      out.weights[w].ink = ink / gl.length / 10000;
    }
    if (doStrip) {
      // one strip per weight: each glyph in a 150x190 cell, baseline at y=150, origin x=30, black on white
      const cw = 150, ch = 190; const st = document.createElement('canvas'); st.width = cw * glyphs.length; st.height = ch;
      const c2 = st.getContext('2d'); c2.fillStyle = '#fff'; c2.fillRect(0, 0, st.width, st.height); c2.fillStyle = '#000';
      c2.font = w + ' 100px ' + q; c2.textBaseline = 'alphabetic';
      [...glyphs].forEach((g, i) => c2.fillText(g, i * cw + 30, 150));
      out.strips[w] = st.toDataURL('image/png');
    }
  }
  const box = document.createElement('x-mbox'); box.style.cssText = 'all:initial;position:absolute;left:0;top:0;white-space:pre;display:block;';
  document.body.appendChild(box);
  for (const sp of specs) {
    const s = document.createElement('x-m');
    s.style.cssText = 'all:initial;display:inline;white-space:pre;font-style:normal;line-height:normal;text-transform:none;' +
      'font-family:' + q + ';font-size:' + sp.fs + ';font-weight:' + sp.fw + ';letter-spacing:' + (sp.ls || 'normal') +
      ';font-feature-settings:' + (sp.ffs || 'normal') + ';font-variant-numeric:' + (sp.fvn || 'normal') + ';font-kerning:' + (sp.kern || 'auto') +
      (sp.stretch ? ';font-stretch:' + sp.stretch : '') + (sp.extra || '');
    s.textContent = sp.text; box.appendChild(s);
    const r = document.createRange(); r.selectNodeContents(s); const b = r.getBoundingClientRect();
    out.specs[sp.id] = Math.round(b.width * 1000) / 1000;
    box.removeChild(s);
  }
  box.remove();
  return out;
}"""
