"""
build_gallery.py - a local before/after review page for the edited videos.

Writes site/review.html, which plays the ORIGINAL and the EDITED clip side by side so the
only question a human has to answer is "did this stay watchable?". Each card shows what was
removed, where the hook ends, and whether the clip is waiting on a human decision.

Open it straight from disk; it points at ../videos and ../edited with relative paths.

  python tools/build_gallery.py
"""
import html
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(p, d):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d


def money(n):
    n = int(n or 0)
    if n >= 1_000_000:
        return '$%.2fm' % (n / 1e6)
    if n >= 1_000:
        return '$%.0fk' % (n / 1e3)
    return '$%d' % n


def main():
    short = load(os.path.join(HERE, 'data', 'shortlist.json'), [])
    edits = {e['video_id']: e for e in load(os.path.join(HERE, 'data', 'edit_report.json'), [])}
    qc = {q['video_id']: q for q in load(os.path.join(HERE, 'data', 'qc_report.json'), [])}
    det_dir = os.path.join(HERE, 'data', 'detections')

    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import edit as E

    def synth(vid, d):
        """edit.py only reports on what IT processed, and it skips files already on disk.
        A killed run therefore leaves edited clips with no report row. Rebuild the row from
        the detection so the page reflects the FILES, not the bookkeeping."""
        kb, km, fl = E.triage(d)
        return {'video_id': vid,
                'status': 'edited' if (kb or km) else 'clean_copy',
                'boxes_blurred': len(kb), 'spans_muted': len(km),
                'hook': d.get('hook') or [0, 0], 'flags': fl,
                'needs_human': bool(fl),
                'removed': sorted({l for b in kb for l in b.get('labels', [])} |
                                  {m.get('label') for m in km})}

    cards, n_edit, n_clean, n_flag = [], 0, 0, 0
    for r in short:
        vid = r['video_id']
        if not os.path.exists(os.path.join(HERE, 'edited', vid + '.mp4')):
            continue
        d = load(os.path.join(det_dir, vid + '.json'), {})
        e = edits.get(vid)
        if (not e or e['status'] not in ('edited', 'clean_copy')) and d and not d.get('error'):
            try:
                e = synth(vid, d)
            except Exception:
                e = None
        if not e or e['status'] not in ('edited', 'clean_copy'):
            continue
        if e['status'] == 'edited':
            n_edit += 1
        else:
            n_clean += 1
        flags = e.get('flags') or []
        if flags:
            n_flag += 1

        removed = [x for x in (e.get('removed') or []) if x]
        chips = ''.join('<span class="chip">%s</span>' % html.escape(str(x)) for x in removed[:10])
        hook = e.get('hook') or [0, 0]

        flag_html = ''
        if flags:
            items = ''.join(
                '<li><b>%s</b> at %.1fs &ndash; %s <i>(%s)</i></li>'
                % (html.escape(f.get('why', '')), (f.get('t') or [0])[0],
                   html.escape(str(f.get('text'))[:70]), html.escape(','.join(f.get('kinds', []))))
                for f in flags[:6])
            flag_html = ('<div class="flag"><b>Your call &mdash; this is in the hook</b>'
                         '<ul>%s</ul></div>' % items)

        q = qc.get(vid)
        qbadge = ''
        if q:
            qbadge = ('<span class="q ok">QC pass</span>' if q.get('pass')
                      else '<span class="q bad">QC fail</span>')

        fit = r.get('product_fit') or 'unclear'
        if fit == 'off_product':
            off = ', '.join((r.get('fit_evidence') or {}).get('off') or [])
            qbadge += '<span class="q bad">not a legging%s</span>' % (
                ' (' + html.escape(off) + ')' if off else '')
        elif fit == 'unclear':
            qbadge += '<span class="q warn">product unclear</span>'

        tr = html.escape((d.get('transcript') or '')[:220])
        cards.append("""
<article class="card" data-flag="{fl}" data-fit="{fit}">
  <header>
    <div class="rk">#{rank}</div>
    <div class="meta">
      <div class="h">{money} <span class="sub">365-day GMV</span>{qb}</div>
      <div class="sub">@{handle} &middot; {shop} &middot; {views} views &middot; hook ends {hookend}s</div>
    </div>
    <div class="ops">{ops}</div>
  </header>
  <div class="vids">
    <figure><figcaption>Original</figcaption><video src="../videos/{vid}.mp4" controls preload="none"></video></figure>
    <figure><figcaption>Edited</figcaption><video src="../edited/{vid}.mp4" controls preload="none"></video></figure>
  </div>
  {chips}
  {flags}
  <details><summary>What is said</summary><p class="tr">{tr}</p></details>
</article>""".format(
            fl='1' if flags else '0', fit=fit, rank=r.get('shortlist_rank', '?'),
            money=money(r.get('gmv_365d')), qb=qbadge,
            handle=html.escape(str(r.get('creator_handle') or '')),
            shop=html.escape(str(r.get('shop') or '')),
            views=html.escape(str(r.get('views') or '')), hookend=hook[1],
            ops='%s blurred &middot; %s muted' % (e.get('boxes_blurred', 0), e.get('spans_muted', 0)),
            vid=vid,
            chips=('<div class="chips">Removed: %s</div>' % chips) if chips else
                  '<div class="chips none">Nothing to remove &mdash; copied through untouched</div>',
            flags=flag_html, tr=tr))

    doc = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Edited Video Review</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
<style>
:root{--page:#f9f9f9;--surface:#fff;--ink:#000;--ink-10:rgba(0,0,0,.1);--ink-50:rgba(0,0,0,.5);--ink-60:rgba(0,0,0,.6);
--ink-5:rgba(0,0,0,.05);--indigo:#615fff;--indigo-ink:#4f46e5;--indigo-soft:rgba(97,95,255,.1);--green:#16a34a;--green-soft:#dcfce7;
--amber-ink:#92400e;--amber-soft:#fef3c7;--red:#fb2c36;--mono:"JetBrains Mono",ui-monospace,Consolas,monospace;
--elev:0 0 0 1px rgba(0,0,0,.1),0 6px 6px -3px rgba(0,0,0,.05),0 12px 12px -6px rgba(0,0,0,.05)}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--page:#0e0e11;--surface:#17171c;--ink:#f3f3f5;
--ink-5:rgba(255,255,255,.05);--ink-10:rgba(255,255,255,.12);--ink-50:rgba(255,255,255,.5);--ink-60:rgba(255,255,255,.65);
--indigo:#8785ff;--indigo-ink:#a5a3ff;--indigo-soft:rgba(135,133,255,.14);--green:#4ade80;--green-soft:rgba(74,222,128,.14);
--amber-ink:#fcd34d;--amber-soft:rgba(252,211,77,.14);--elev:0 0 0 1px rgba(255,255,255,.1),0 6px 6px -3px rgba(0,0,0,.3)}}
:root[data-theme="dark"]{--page:#0e0e11;--surface:#17171c;--ink:#f3f3f5;--ink-5:rgba(255,255,255,.05);--ink-10:rgba(255,255,255,.12);
--ink-50:rgba(255,255,255,.5);--ink-60:rgba(255,255,255,.65);--indigo:#8785ff;--indigo-ink:#a5a3ff;--green:#4ade80;
--green-soft:rgba(74,222,128,.14);--amber-ink:#fcd34d;--amber-soft:rgba(252,211,77,.14)}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);
font:16px/1.55 Inter,system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1040px;margin:0 auto;padding:36px 16px 80px}
h1{font-size:28px;font-weight:600;margin:0 0 8px}
.lede{color:var(--ink-60);margin:0 0 18px;max-width:62ch}
.stats{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px}
.stat{background:var(--surface);box-shadow:var(--elev);border-radius:11px;padding:9px 13px;font-size:13px}
.stat b{display:block;font-size:19px;font-weight:600;font-variant-numeric:tabular-nums}
.bar{display:flex;gap:8px;margin:16px 0 20px}
.tog{border:0;background:var(--surface);box-shadow:var(--elev);color:var(--ink-60);
font:600 13px Inter,sans-serif;padding:8px 14px;border-radius:9px;cursor:pointer}
.tog[aria-pressed="true"]{background:var(--indigo);color:#fff}
.card{background:var(--surface);border-radius:14px;box-shadow:var(--elev);padding:16px;margin-bottom:14px}
header{display:flex;gap:13px;align-items:flex-start;margin-bottom:12px}
.rk{font:600 13px var(--mono);color:var(--ink-50);padding-top:3px;white-space:nowrap}
.meta{flex:1;min-width:0}
.h{font-size:17px;font-weight:600;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.h .sub{font-size:12px;font-weight:400}
.sub{color:var(--ink-60);font-size:12.5px}
.ops{font-size:12px;color:var(--ink-50);white-space:nowrap;font-variant-numeric:tabular-nums}
.q{font-size:11px;font-weight:600;padding:2px 7px;border-radius:99px}
.q.ok{background:var(--green-soft);color:var(--green)}
.q.bad{background:rgba(251,44,54,.12);color:var(--red)}
.q.warn{background:var(--amber-soft);color:var(--amber-ink)}
.vids{display:grid;grid-template-columns:1fr 1fr;gap:10px}
figure{margin:0}
figcaption{font-size:11.5px;font-weight:600;color:var(--ink-50);text-transform:uppercase;
letter-spacing:.04em;margin-bottom:5px}
video{width:100%;aspect-ratio:9/16;border-radius:10px;background:#000;display:block}
.chips{margin-top:11px;font-size:12.5px;color:var(--ink-60)}
.chips.none{color:var(--ink-50);font-style:italic}
.chip{display:inline-block;background:var(--indigo-soft);color:var(--indigo-ink);
font:500 11.5px var(--mono);padding:2px 7px;border-radius:6px;margin:3px 4px 0 0}
.flag{margin-top:11px;background:var(--amber-soft);border-radius:10px;padding:10px 12px;font-size:13px}
.flag b{color:var(--amber-ink)}
.flag ul{margin:6px 0 0;padding-left:17px}
.flag li{margin-bottom:3px}
details{margin-top:10px}
summary{font-size:12.5px;color:var(--ink-50);cursor:pointer}
.tr{font-size:13px;color:var(--ink-60);margin:7px 0 0}
@media(max-width:640px){.vids{grid-template-columns:1fr}main{padding:24px 16px 60px}h1{font-size:23px}}
</style></head><body><main>
<h1>Edited video review</h1>
<p class="lede">Left is what the creator posted. Right is the same clip with other people&rsquo;s brand
names and off-page offers taken out. Nothing is trimmed, so both sides run the same length &mdash;
the hook should land identically on both.</p>
<div class="stats">
  <div class="stat"><b>__TOT__</b>ready to watch</div>
  <div class="stat"><b>__EDIT__</b>had something removed</div>
  <div class="stat"><b>__CLEAN__</b>were already clean</div>
  <div class="stat"><b>__FLAG__</b>need your call</div>
</div>
<div class="bar">
  <button class="tog" data-f="all" aria-pressed="true">All</button>
  <button class="tog" data-f="1" aria-pressed="false">Need your call</button>
  <button class="tog" data-fit="leggings" aria-pressed="false">Leggings only</button>
  <button class="tog" data-fit="off_product" aria-pressed="false">Wrong garment</button>
</div>
__CARDS__
</main><script>
document.querySelectorAll('.tog').forEach(function(b){
  b.addEventListener('click',function(){
    document.querySelectorAll('.tog').forEach(function(x){x.setAttribute('aria-pressed','false')});
    b.setAttribute('aria-pressed','true');
    var f=b.dataset.f, fit=b.dataset.fit;
    document.querySelectorAll('.card').forEach(function(c){
      var show = fit ? (c.dataset.fit===fit) : (f==='all'||c.dataset.flag===f);
      c.style.display=show?'':'none';
    });
  });
});
</script></body></html>"""

    doc = (doc.replace('__CARDS__', '\n'.join(cards))
              .replace('__TOT__', str(len(cards))).replace('__EDIT__', str(n_edit))
              .replace('__CLEAN__', str(n_clean)).replace('__FLAG__', str(n_flag)))
    out = os.path.join(HERE, 'site', 'review.html')
    open(out, 'w', encoding='utf-8').write(doc)
    print('wrote %s  (%d cards, %d edited, %d clean, %d need a human)'
          % (out, len(cards), n_edit, n_clean, n_flag))


if __name__ == '__main__':
    main()
