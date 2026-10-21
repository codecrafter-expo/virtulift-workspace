import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def escape(value):
    return html.escape(str(value), quote=True)


def main():
    youtube = json.loads((ROOT / "youtube-top10.json").read_text(encoding="utf-8"))
    instagram = json.loads((ROOT / "instagram-sample.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "download-manifest.json").read_text(encoding="utf-8"))
    pieces = ["""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Celeste | Siim Land study and draft review</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f6f3ee;color:#191919;font-family:Arial,sans-serif;line-height:1.5}header,main{max-width:1280px;margin:auto;padding:36px 24px}header{border-bottom:1px solid #d8d0c8}h1{font-size:clamp(30px,5vw,58px);line-height:1.06;max-width:950px}h2{margin-top:48px;font-size:30px}.eyebrow{letter-spacing:.12em;text-transform:uppercase;font-size:12px}.note{background:#fff;padding:20px;border-left:4px solid #a04e39;max-width:950px}nav{display:flex;gap:16px;flex-wrap:wrap}a{color:#793b2e}article{background:white;border:1px solid #ddd7ce;border-radius:8px;padding:18px;margin:18px 0}video{width:min(100%,340px);max-height:620px;background:#111;border-radius:6px}.videos{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px}.videos article{margin:0}.carousel{display:flex;gap:12px;overflow:auto;scroll-snap-type:x mandatory;padding:10px 0}.carousel img{height:440px;max-width:90vw;object-fit:contain;scroll-snap-align:start}.metadata{font-size:14px;color:#555}.contact{max-width:100%;height:auto}.button{display:inline-block;border:1px solid #bfb6ad;border-radius:4px;padding:7px 12px;margin:8px 6px 0 0}.draft{color:#88422e;font-weight:bold}details{margin:12px 0}summary{cursor:pointer}footer{padding:32px 24px;max-width:1280px;margin:auto;color:#666;font-size:13px}</style></head><body>
    <header><p class="eyebrow">Celeste L'Amour / creative research / October 20–21, 2026</p><h1>Useful structure.<br>Original product stories.</h1><p class="note">Delivered: <strong>three 15-second video drafts. Actual task spend: 149.5 / 200 Higgsfield credits.</strong> Full production and Instagram generation are not approved. This study does not establish that these techniques cause sales.</p><nav><a href="#drafts">Video drafts</a><a href="#youtube">YouTube top ten</a><a href="#instagram">Instagram sample top ten</a><a href="RESEARCH.md">Full research report</a><a href="DRAFT-PRODUCTION.md">Draft brief</a><a href="DRAFT-LEDGER.json">Credit ledger</a><a href="DRAFT-REVIEW.md">Review notes</a><a href="celeste-three-drafts.zip" download>Download three-draft ZIP</a></nav></header><main><section id="drafts"><h2>Draft review</h2><p>Three distinct creative hypotheses. Lower-resolution concept drafts, not final production or verified performance demonstrations.</p><div class="videos">"""]
    if (ROOT / "final20" / "celeste-superfoods-style-20s.mp4").exists():
        pieces[0] = pieces[0].replace("Full production and Instagram generation are not approved.", "A separate 20-second talking-UGC adaptation is now rendered for 140 / 220 newly authorized credits. Instagram generation remains deferred.")
        pieces[0] = pieces[0].replace('<nav>', '<nav><a href="final20/index.html">NEW: 20-second talking-UGC render</a>', 1)
    names = [("draft-a-checklist.mp4", "A / Three details to check"), ("draft-b-support.mp4", "B / Support versus squeeze"), ("draft-c-everyday.mp4", "C / One pair, three plans")]
    for filename, title in names:
        local = ROOT / "drafts" / filename
        pieces.append(f"<article><h3>{escape(title)}</h3>")
        if local.exists():
            relative = "drafts/" + filename
            pieces.append(f'<video controls playsinline preload="metadata" src="{relative}"></video><p class="draft">480p-source concept draft</p><a class="button" href="{relative}" download>Download draft</a>')
        else:
            pieces.append('<p class="draft">Not yet generated.</p>')
        pieces.append("</article>")
    pieces.append('</div></section><section id="youtube"><h2>YouTube Shorts — Popular top ten</h2><p>Official channel Popular order at capture. Local MP4 reference copies; captions and six-frame visual sampling informed the analysis. Not a complete audit of every channel upload.</p><div class="videos">')
    for row in youtube:
        pieces.append(f'<article><p class="eyebrow">Reference {row["rank"]:02d}</p><h3>{escape(row["title"])}</h3><p class="metadata">{row["views"]:,} views · {row["duration_seconds"]}s · {escape(row["upload_date"])}</p><video controls playsinline preload="none" src="{escape(row["reference_path"])}"></video><p><a href="{escape(row["url"])}">Original post</a> · <a href="{escape(row["reference_path"])}" download>Local copy</a></p><details><summary>Sampled frames</summary><img class="contact" loading="lazy" src="review-sheets/youtube-{row["rank"]:02d}-{row["id"]}.jpg" alt="Six sampled frames from this Short"></details></article>')
    pieces.append('</div></section><section id="instagram"><h2>Instagram — top ten within the audited sample</h2><p class="note">Ranked by visible comments among 19 recent non-Reel posts. <strong>Not verified all-time winners.</strong> Likes, saves, reach and sales were unavailable. Keyword comments can inflate this proxy. Scroll horizontally to inspect every downloaded slide.</p>')
    for row in instagram[:10]:
        pictures = [entry for entry in manifest if entry["code"] == row["code"] and entry["status"] == "downloaded"]
        pieces.append(f'<article><h3>{row["sample_rank"]:02d} / {escape(row["code"])}</h3><p class="metadata">{escape(row["comments_display"])} comments · {escape(row["reposts_display"])} reposts · {len(pictures)} slides · <a href="{escape(row["url"])}">Original post</a></p><div class="carousel">')
        for picture in pictures:
            pieces.append(f'<a href="{escape(picture["path"])}"><img loading="lazy" src="{escape(picture["path"])}" alt="{escape(row["code"])} slide {picture["slide"]}"></a>')
        pieces.append("</div></article>")
    pieces.append('</section></main><footer>Reference copies are for private study. They are not licensed ad assets and are not incorporated into the Celeste drafts. No endorsement by Siim Land. No publishing or ad spend performed.</footer></body></html>')
    (ROOT / "index.html").write_text("".join(pieces), encoding="utf-8")
    print(ROOT / "index.html")


if __name__ == "__main__":
    main()
