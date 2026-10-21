"""Build an offline searchable library and portable notes from reviewed evidence."""
import argparse
import csv
import html
import json
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def display_views(value):
    """Approximation from Instagram's rounded display, never an exact metric."""
    match = re.fullmatch(r'([\d,.]+)\s*([KMB]?)', str(value or '').strip(), re.I)
    if not match:
        return None
    return round(float(match[1].replace(',', '')) * {'': 1, 'K': 1000, 'M': 1000000, 'B': 1000000000}[match[2].upper()])


def esc(value):
    return html.escape(str(value or ''), quote=True)


def webpath(value):
    return esc(str(value).replace('\\', '/'))


def export(root):
    manifest = load(root / 'manifest.json')
    rows = manifest['videos']
    cards, catalog, notes = [], [], ['# Individual video notes', '',
        'Selection: first 100 unique Reels in the observed @thebranding.ai grid on October 20, 2026.', '',
        'Editorial reading of full machine transcripts and sampled frames. This is not frame-by-frame viewing. Speech recognition and approximate timestamps can be wrong. Creator claims about virality are not independently verified.', '']
    mechanisms = set()
    for row in rows:
        ident, rank = row['id'], row['rank']
        review_path = root / 'reviews' / f'{ident}.json'
        review = load(review_path) if review_path.exists() else {}
        transcript_path = root / 'transcripts' / f'{ident}.json'
        transcript = load(transcript_path) if transcript_path.exists() else {'segments': []}
        receipt_path = root / 'evidence' / f'{ident}.json'
        receipt = load(receipt_path) if receipt_path.exists() else {}
        title = review.get('title', ident)
        mechanism = review.get('mechanism', 'Review pending')
        mechanisms.add(mechanism)
        views = display_views(row.get('views'))
        duration = row.get('duration', 0)
        date = datetime.fromtimestamp(row['timestamp'], timezone.utc).date().isoformat() if row.get('timestamp') else ''
        transcript_text = '\n'.join(f"[{s['start']:.1f}s] {s['text']}" for s in transcript['segments'])
        searchable = ' '.join([ident, str(rank), f'{rank:03d}', title, mechanism, row.get('caption') or '', transcript_text] + [str(review.get(k, '')) for k in ('visual_observations', 'lesson', 'application', 'caveats')])
        overview = f'review-sheets/{rank:03d}-{ident}.jpg'
        poster = f'overview_frames/{ident}/02.jpg'
        links = ' · '.join(f'<a href="{webpath(path)}" target="_blank" rel="noopener">Sheet {i+1}</a>' for i, path in enumerate(receipt.get('sheets', [])))
        fields = ''.join(f'<section><h3>{label}</h3><p>{esc(review.get(key, "Pending"))}</p></section>' for key, label in [
            ('visual_observations', 'What happens'), ('lesson', 'Main lesson'), ('application', 'How to adapt it'), ('cta', 'Call to action'), ('caveats', 'Limits to the claim')])
        video = f'<video controls playsinline preload="none" poster="{poster}" src="{webpath(row["file"])}" aria-label="Video {rank}: {esc(title)}"></video>' if row.get('file') else '<p>Video unavailable</p>'
        cards.append(f'''<article id="v{rank}" data-rank="{rank}" data-views="{views or 0}" data-mechanism="{esc(mechanism)}" data-search="{esc(searchable.lower())}">
<header><span class="eyebrow">REEL {rank:03d} · {esc(date)} UTC</span><h2>{esc(title)}</h2><p class="meta">{esc(row.get('views', 'Unavailable'))} displayed views · {duration:.1f} sec · <a href="{esc(row['url'])}" target="_blank" rel="noopener">Instagram source ↗</a></p><span class="tag">{esc(mechanism)}</span></header>
<div class="body"><div class="media">{video}<a class="evidence" href="{overview}" target="_blank">Open eight-frame overview ↗</a><details><summary>More visual evidence</summary><p>{links}</p><p>Frames sampled every two seconds. An available sheet is not proof every frame was reviewed.</p></details></div><div class="notes">{fields}</div></div>
<details><summary>Full machine transcript</summary><pre>{esc(transcript_text)}</pre><p><a href="transcripts/{ident}.txt">Transcript text</a> · <a href="transcripts/{ident}.json">Timing and model record</a></p></details>
<details><summary>Caption and review provenance</summary><pre>{esc(row.get('caption'))}</pre><p><a href="reviews/{ident}.json">Editorial evidence record</a> · ID {ident}</p></details></article>''')
        catalog.append({'rank': rank, 'id': ident, 'url': row['url'], 'date_utc': date, 'views_displayed': row.get('views'), 'views_approx': views,
            'duration_seconds': round(duration, 3), 'title': title, 'mechanism': mechanism, **{k: review.get(k, '') for k in ('visual_observations', 'lesson', 'application', 'cta', 'caveats')},
            'local_video': row.get('file', '').replace('\\', '/'), 'transcript': f'transcripts/{ident}.txt', 'review': f'reviews/{ident}.json'})
        notes.extend([f'## {rank:03d}. {title}', '', f"[Instagram source]({row['url']}) · {row.get('views')} displayed views · {duration:.1f}s · {date} UTC", '', f'**Mechanism:** {mechanism}', ''])
        for key, label in [('visual_observations', 'What happens'), ('lesson', 'Lesson'), ('application', 'Application'), ('cta', 'CTA'), ('caveats', 'Caveat')]:
            notes.extend([f"**{label}:** {review.get(key, 'Pending')}", ''])
    counts = [x['views_approx'] for x in catalog if x['views_approx'] is not None]
    metrics = {'account': manifest['account'], 'reels': len(rows), 'minutes': sum(r.get('duration', 0) for r in rows)/60,
        'video_bytes': sum(r.get('bytes', 0) for r in rows), 'approx_displayed_views_sum': sum(counts),
        'approx_displayed_views_median': statistics.median(counts), 'approx_displayed_views_mean': statistics.mean(counts),
        'top_ten_by_displayed_views': sorted(catalog, key=lambda r: r['views_approx'] or 0, reverse=True)[:10],
        'warning': 'Views are rounded snapshots, not unique viewers or age-normalized performance. Like counts from extraction are suspect and excluded.'}
    (root/'metrics.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    with (root/'catalog.csv').open('w', newline='', encoding='utf-8-sig') as out:
        writer = csv.DictWriter(out, fieldnames=list(catalog[0]))
        writer.writeheader()
        for row in catalog:
            # Treat text as data when opened in spreadsheet software.
            writer.writerow({k: ("'"+v if isinstance(v, str) and v.startswith(('=', '+', '-', '@')) else v) for k, v in row.items()})
    (root/'VIDEO-NOTES.md').write_text('\n'.join(notes), encoding='utf-8')
    options = ''.join(f'<option value="{esc(x)}">{esc(x)}</option>' for x in sorted(mechanisms))
    page = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TheBranding.ai · 100-video study</title><style>
:root{color-scheme:dark;--bg:#0e151b;--surface:#17222b;--border:#36444f;--text:#e8eef2;--muted:#acbbc5;--accent:#bce5ad}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 system-ui,sans-serif}main{max-width:1200px;margin:auto;padding:34px 24px 80px}a{color:var(--accent);text-underline-offset:3px}h1{font-size:clamp(32px,5vw,54px);line-height:1.12;letter-spacing:-1.8px;margin:14px 0}h2{font-size:27px;line-height:1.25;letter-spacing:-.5px;margin:8px 0}h3{font-size:12px;text-transform:uppercase;letter-spacing:1.2px;color:var(--accent);margin:0 0 4px}p{margin:0 0 14px}.eyebrow{font-size:12px;letter-spacing:1.5px;color:var(--muted)}.intro{max-width:850px;color:var(--muted)}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:28px 0}.stat{padding:16px;border:1px solid var(--border);border-radius:12px}.stat b{display:block;font-size:28px;line-height:1.2}.stat span{font-size:12px;color:var(--muted)}.findings{background:#1d2e28;border-left:3px solid var(--accent);padding:20px;border-radius:0 10px 10px 0;margin-bottom:28px}.findings p:last-child{margin:0}.toolbar{position:sticky;top:0;background:#0e151bf5;border-bottom:1px solid var(--border);padding:14px 0;z-index:2;display:grid;grid-template-columns:2fr 1.3fr 1fr;gap:12px}.toolbar label{display:block;font-size:12px;color:var(--muted)}input,select{font:inherit;color:var(--text);background:#1c2933;border:1px solid #596c7b;border-radius:7px;padding:10px;width:100%;margin-top:4px;min-width:0}input:focus-visible,select:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:3px}#result-count{font-size:13px;color:var(--muted);padding-top:14px}article{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:28px;margin:24px 0;scroll-margin-top:125px}article[hidden]{display:none}.meta{font-size:13px;color:var(--muted)}.tag{display:inline-block;border:1px solid #4d6554;border-radius:30px;padding:4px 11px;color:var(--accent);font-size:12px}.body{display:grid;grid-template-columns:290px 1fr;gap:30px;margin-top:24px}.media video{display:block;width:100%;aspect-ratio:9/16;background:#050709;object-fit:contain;border-radius:8px}.evidence{display:block;font-size:13px;margin:10px 0}.notes section{margin-bottom:18px}.notes p{font-size:15px;margin:0}details{border-top:1px solid var(--border);padding:12px 0}summary{cursor:pointer;font-size:14px}details p,pre{font-size:13px;margin-top:12px}pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#c8d7e0}.no-results{padding:32px;text-align:center}footer{color:var(--muted);font-size:13px;margin-top:32px}@media(max-width:680px){main{padding:22px 14px 50px}.stats{grid-template-columns:repeat(2,1fr)}.toolbar{position:static;grid-template-columns:1fr}.body{grid-template-columns:1fr}.media{max-width:330px;margin:auto;width:100%}article{padding:20px}h2{font-size:23px}}
</style></head><body><main>
<div class="eyebrow">ACCOUNT RESEARCH / OCTOBER 2026</div><h1>TheBranding.ai<br>100 videos, unpacked.</h1>
<p class="intro">The first 100 unique Reels in the observed grid. Each entry pairs the downloaded video with its transcript, visual sequence, attention mechanism, main lesson and an original adaptation idea.</p>
<div class="stats"><div class="stat"><b>__COUNT__</b><span>videos + editorial reviews</span></div><div class="stat"><b>__MINUTES__ min</b><span>total video runtime</span></div><div class="stat"><b>__MEDIAN__K</b><span>median displayed views, approximate</span></div><div class="stat"><b>462.6 MB</b><span>local video archive</span></div></div>
<div class="findings"><h3>The central pattern</h3><p>A compelling example opens the video. The account then names a few attention mechanisms, presents them as a reusable formula, and usually asks viewers to comment for a hook library.</p><p><a href="ANALYSIS.md">Read the account analysis</a> · <a href="catalog.csv">Download the 100-row CSV</a> · <a href="VIDEO-NOTES.md">Read all individual notes</a></p></div>
<p class="intro">Review method: full machine transcripts plus eight sampled frames across each video, with denser inspection where noted. This is not frame-by-frame viewing. Displayed view counts are rounded snapshots; psychological and algorithm claims made by the account are not verified causal findings. The 100-Reel sample does not cover all 331 posts.</p>
<div class="toolbar"><label>Search the notes, captions and transcripts<input id="search" type="search" placeholder="Try: product reveal, pottery, behind the scenes"></label><label>Attention mechanism<select id="mechanism"><option value="">All mechanisms</option>__OPTIONS__</select></label><label>Order<select id="sort"><option value="rank">Original grid order</option><option value="views">Highest displayed views</option></select></label></div>
<p id="result-count" aria-live="polite"></p><div id="library">__CARDS__</div><p class="no-results" hidden id="empty">No matching videos. Try another search or choose all mechanisms.</p>
<footer>Source: <a href="https://www.instagram.com/thebranding.ai/">@thebranding.ai</a>. Grid observed October 20, 2026, America/New_York. Videos and image evidence are local files. Machine transcripts may contain errors. <a href="coverage.json">Coverage record</a> · <a href="verification.json">Archive verification</a></footer>
</main><script>
const cards=[...document.querySelectorAll('article')];const search=document.getElementById('search'),mechanism=document.getElementById('mechanism'),sort=document.getElementById('sort'),library=document.getElementById('library');
function update(){const words=search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);let count=0;for(const card of cards){card.hidden=!(words.every(w=>card.dataset.search.includes(w))&&(!mechanism.value||card.dataset.mechanism===mechanism.value));if(!card.hidden)count++;}const ordered=[...cards].sort((a,b)=>sort.value==='views'?Number(b.dataset.views)-Number(a.dataset.views):Number(a.dataset.rank)-Number(b.dataset.rank));for(const card of ordered)library.appendChild(card);document.getElementById('result-count').textContent=`${count} of ${cards.length} videos`;document.getElementById('empty').hidden=count!==0;}
search.addEventListener('input',update);mechanism.addEventListener('change',update);sort.addEventListener('change',update);document.addEventListener('play',event=>{if(event.target.tagName==='VIDEO')document.querySelectorAll('video').forEach(v=>{if(v!==event.target)v.pause()})},true);update();
</script></body></html>'''
    page = page.replace('__COUNT__', str(len(rows))).replace('__MINUTES__', f"{metrics['minutes']:.1f}").replace('__MEDIAN__', f"{metrics['approx_displayed_views_median']/1000:.1f}").replace('__OPTIONS__', options).replace('__CARDS__', '\n'.join(cards))
    (root/'library.html').write_text(page, encoding='utf-8')
    print(json.dumps({k: v for k, v in metrics.items() if k != 'top_ten_by_displayed_views'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).parent/'data'/'thebranding.ai')
    export(parser.parse_args().root)
