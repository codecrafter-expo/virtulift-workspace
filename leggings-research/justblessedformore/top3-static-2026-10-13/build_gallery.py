from pathlib import Path
import json,html
ROOT=Path(__file__).resolve().parent
E=lambda x:html.escape(str(x or ''))
s=json.loads((ROOT/'selection.json').read_text(encoding='utf-8'))
short=json.loads((ROOT/'shortfalls.json').read_text(encoding='utf-8'))
parts=['<!doctype html><meta charset="utf-8"><title>Celeste — Top 3 per format review</title><style>body{font:16px system-ui;background:#f5f1eb;color:#232323;margin:32px}h1{font-size:32px}article{background:white;padding:24px;margin:24px 0;border-radius:12px}.row{display:flex;gap:20px}.row>div{flex:1;min-width:0}img{width:100%;max-height:680px;object-fit:contain;background:#eee}pre{white-space:pre-wrap;font:14px system-ui}.notice{background:#fff0bf;padding:18px;border:1px solid #a86b00}.tag{font-size:14px;font-weight:bold}input{padding:12px;width:60%}a{color:#7e2256}</style><h1>Celeste — Top 3 per format</h1><p>Ranked references from the Leggings Ad Library dashboard. Original source media and copy remain unchanged. Previous 30-ad batch excluded by source ID. Recorded duration is a longevity signal, not verified sales or ROAS.</p><p class="notice"><b>INTERNAL DESIGN REVIEW — NOT APPROVED TO PUBLISH.</b> At the owner’s request, some mockups retain competitor before/after results, press endorsements, VIP access, deadlines or exact claims to compare rendering. These are competitor source elements, not verified Celeste evidence. Preggo’s exact-claim version is shown by explicit request. The current Celeste offer is Buy 1, Get 1 Free: 2 pairs $49.95, free shipping.</p><input id="q" placeholder="Filter by format, brand or ad ID"><p>Available selections: '+str(len(s))+'. Generation and QA status is shown separately for each item.</p>']
parts.append('<p>Dashboard shortfalls: '+E('; '.join(x['name']+': '+str(x['selected'])+'/3' for x in short))+'.</p>')
generated=0
for j in s:
 a=j['source'];key=j['key'];exact=ROOT/'images'/(key+'-exact-claims.png');out=ROOT/'images'/(key+'.png');out=exact if exact.exists() else out
 for suffix in ['-english.png','-corrected.png']:
  candidate=ROOT/'images'/(key+suffix)
  if candidate.exists(): out=candidate
 exists=out.exists();generated+=exists
 parts.append('<article data-search="'+E(key+' '+a['brand']+' '+j['format_name']).lower()+'" id="'+key+'"><h2>'+E(j['format']+' · '+j['format_name']+' — '+a['brand'])+'</h2><p>'+E(key)+' · Dashboard rank '+str(j['dashboard_rank'])+' · '+str(a['days'])+' days</p><p class="tag">'+('GENERATED — REVIEW PENDING'+(' · EXACT COMPETITOR CLAIMS MOCKUP' if exact.exists() else '') if exists else 'SELECTED — GENERATION PENDING')+'</p><div class="row"><div><h3>Original</h3><img src="originals/'+key+'.webp"></div><div><h3>Celeste recreation</h3>'+('<img src="images/'+out.name+'">' if exists else '<p>Not generated yet. Carousel originals and sequence are retained in source data.</p>')+'</div></div><p><a href="'+E(a['foreplay'])+'">Original source</a> · <a href="https://leggings-ad-library.vercel.app/#/dashboard">Dashboard</a></p><details><summary>Exact original copy and selection notes</summary><h4>Primary text</h4><pre>'+E(a['primary_text'])+'</pre><h4>Headline</h4><pre>'+E(a['headline'])+'</pre><p>Link description: '+E(a.get('link_description') or 'not supplied in single-image source schema')+'</p><pre>'+E(json.dumps(j['selection_notes'],ensure_ascii=False,indent=2))+'</pre></details></article>')
parts.append('<script>q.oninput=()=>document.querySelectorAll("article").forEach(a=>a.hidden=!a.dataset.search.includes(q.value.toLowerCase()))</script>')
(ROOT/'GALLERY.html').write_text('\n'.join(parts),encoding='utf-8')
(ROOT/'STATUS.json').write_text(json.dumps({'selected_ads':len(s),'ads_with_generated_image':generated,'remaining_ads':len(s)-generated,'shortfalls':short,'publication':'none; internal review only'},indent=2),encoding='utf-8')
print('gallery saved;',generated,'ads with images of',len(s))
