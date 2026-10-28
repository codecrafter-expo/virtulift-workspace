import csv,html,json
from pathlib import Path
OUT=Path(__file__).resolve().parent
esc=lambda s:html.escape(str(s))

def enrich(report,groups):
    videos=json.loads((OUT/'video-audience-mapping.json').read_text(encoding='utf-8'))
    lookup={g['id']:g for g in groups}
    matched=lambda g:[v for v in videos if g['id']==v['primary_group_id'] or g['id'] in v['secondary_group_ids']]
    for g in groups:
        entries=matched(g)
        links=' · '.join(f'<a href="#video-{v["rank"]}">V{v["rank"]:02d}: {esc(v["title"])}</a>' for v in entries) or 'No strong video match in the supplied set; use the assigned static ads.'
        marker=f'<section class="group" id="g{g["id"]}">'
        block=f'<div class="notice"><b>Test rank #{g["test_rank"]} — rationale</b><p>{esc(g["ranking_reason"])}</p><b>Matched videos</b><p>{links}</p><p class="meta">Video numbers are source filenames, not audience ranks. Secondary matches may be indirect; see each video’s review notes.</p></div>'
        report=report.replace(marker,marker+block)
    old_start=report.index('<div class="tablewrap">')
    old_end=report.index('</div>',old_start)+len('</div>')
    rows=[];csvrows=[]
    for g in groups:
        d=g['estimate']['data'];size=f"{d['users_lower_bound']/1e6:.1f}–{d['users_upper_bound']/1e6:.1f}M"
        vn=', '.join(f'V{v["rank"]:02d}' for v in matched(g)) or 'Static only'
        rows.append(f'<tr><td><b>{g["test_rank"]}</b></td><td><a href="#g{g["id"]}">{esc(g["name"])}</a></td><td>{esc(" OR ".join(g["interests"]))}</td><td>{size}</td><td>{esc(vn)}</td></tr>')
        csvrows.append({'rank':g['test_rank'],'group_id':g['id'],'audience':g['name'],'interests_or':' OR '.join(g['interests']),'us_estimate':size,'static_image_numbers':','.join(map(str,g['ads'])),'video_numbers':vn,'reason':g['ranking_reason']})
    table='<div class="tablewrap"><table><thead><tr><th>Rank</th><th>Audience</th><th>Exact interests (OR)</th><th>US estimate</th><th>Video matches</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
    report=report[:old_start]+table+report[old_end:]
    intro='<div class="notice"><h2>Ranked for images + videos</h2><p><b>30 audiences, ranked 1–30.</b> Priority considers product-shopping intent, observed creative fit across both formats, and usable audience scale. This is an editorial test order, not observed CPA/ROAS or a prediction that rank 1 will win.</p><p><b>23 supplied videos:</b> 7 top20 renders and 16 batch2 renders, totaling 15.4 minutes. Review used eight frames per video (including the opening) and saved source transcripts. It is not a complete playback/audio or logo-removal QA pass. Videos 26 and 36 have empty saved transcripts; their audio remains unverified.</p><p>The strongest plain-legging video concepts are V21, V23, V25, V28 and V40. V26 adds a direct aerobics/workout demonstration. Several other videos describe booty bands, scrunch construction or offers absent from the BOGO source; those receive conditional mappings and specific review notes. Audience interest is not evidence of a viewer’s body type, health history or purchases.</p><p><a href="ranked-audiences.csv" download>Download the 1–30 ranking</a> · <a href="video-audience-mapping.csv" download>Download all 23 video mappings</a> · <a href="#video-catalogue">Open video catalogue</a></p><p>Original static copy is preserved; no video ad copy was invented or attached as a verified creator endorsement. The ZIP contains the static PNGs, copy and video-review stills; video players link to the original local MP4 files, which are not duplicated in the ZIP.</p></div>'
    report=report.replace('</header>','</header>'+intro,1)
    catalogue=['<section id="video-catalogue"><h2>All 23 video files and audience matches</h2><p>Use the original-file link to play the full render. Filmstrips show eight sampled times. No source videos were modified.</p>']
    for v in videos:
        links=' · '.join(f'<a href="#g{gid}">#{lookup[gid]["test_rank"]} {esc(lookup[gid]["name"])}</a>' for gid in [v['primary_group_id'],*v['secondary_group_ids']])
        uri=Path(v['path']).as_uri()
        catalogue.append(f'<div class="notice" id="video-{v["rank"]}"><h3>V{v["rank"]:02d} · {esc(v["title"])}</h3><p class="meta">{esc(v["file_name"])} · {v["duration_seconds"]:.1f}s · {esc(v["folder"])}</p><img style="max-height:none" src="video-review/video-{v["rank"]:02d}.jpg" alt="Eight sampled frames for video {v["rank"]}"><details><summary>Play original video</summary><video controls preload="none" style="width:100%;max-height:650px" src="{uri}"></video></details><p><a href="{uri}">Open original MP4</a></p><p><b>Audience matches, primary first:</b> {links}</p><p class="flag">{esc(v["review_note"])}</p><p class="meta">{esc(v["transcript_status"])}</p></div>')
    catalogue.append('</section>')
    report=report.replace('<footer>',''.join(catalogue)+'<footer>',1)
    with (OUT/'ranked-audiences.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(csvrows[0]));w.writeheader();w.writerows(csvrows)
    return report
