"""Build a single-file gallery over the pulled Higgsfield renders.

Production finals are pinned at the top; everything else groups by session, then by the
concept inferred from its prompt.
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

SESSION_BLURB = {
    "20-21 Oct": ("Overnight session on the 21st, 00:59-03:52. Nothing was rendered on "
                  "the 20th. The production finals from this session are pinned above."),
    "13-14 Oct": ("Two days of concept exploration. No tracked production references any "
                  "of these, so none is marked final — they are iteration batches."),
}


def card(v):
    chips = []
    if v["role"] in ("draft", "unlinked"):
        chips.append(v["role"])
    chips.append(v["model"] or "?")
    if v.get("duration_seconds"):
        chips.append(f'{v["duration_seconds"]:g}s')
    if v.get("width"):
        chips.append(f'{v["width"]}x{v["height"]}')
    if v.get("reference_images"):
        chips.append(f'{v["reference_images"]} refs')
    if v.get("bytes"):
        chips.append(f'{v["bytes"] / 1e6:.1f} MB')
    chip_html = "".join(f'<span class="chip">{html.escape(str(c))}</span>' for c in chips)

    if v["file"]:
        media = (f'<video controls preload="metadata" playsinline '
                 f'src="videos/{html.escape(v["file"])}"></video>')
    else:
        label = "blocked as NSFW" if v["status"] == "nsfw" else v["status"]
        media = f'<div class="nomedia"><span>no video<br><em>{html.escape(label)}</em></span></div>'

    head = v["production"] or v["concept"]
    note = f'<div class="note">{html.escape(v["note"])}</div>' if v.get("production") else ""
    prompt = ""
    if v.get("prompt_excerpt"):
        prompt = ('<details><summary>prompt</summary>'
                  f'<p class="prompt">{html.escape(v["prompt_excerpt"])}…</p></details>')

    return f"""      <figure class="card">
        {media}
        <figcaption>
          <div class="prod">{html.escape(head)}</div>
          {note}
          <div class="chips">{chip_html}</div>
          <div class="meta">{html.escape(v["created_local"][:16])} · <code>{v["short_id"]}</code></div>
          {prompt}
        </figcaption>
      </figure>"""


def grid(items):
    return '      <div class="grid">\n' + "\n".join(card(v) for v in items) + "\n      </div>"


def main():
    m = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    t, vids = m["totals"], m["videos"]
    body = []

    finals = [v for v in vids if v["role"].startswith("final") and v["file"]]
    if finals:
        body.append(
            '    <section class="pinned">\n      <h2>Production finals '
            f'<span class="count">{len(finals)}</span></h2>\n'
            '      <p class="blurb">Renders a tracked production shipped or is reviewing, '
            'resolved by matching job ids against the ledgers. These are the ones that '
            'matter.</p>\n' + grid(finals) + "\n    </section>"
        )

    for session in m["session_order"]:
        rows = [v for v in vids
                if v["session"] == session and v["file"] and not v["role"].startswith("final")]
        if not rows:
            continue
        stats = m["by_session"][session]
        sub = []
        concepts = sorted({v["concept"] for v in rows},
                          key=lambda c: min(v["created_local"] for v in rows if v["concept"] == c))
        for c in concepts:
            items = [v for v in rows if v["concept"] == c]
            sub.append(f'      <h3>{html.escape(c)} <span class="count">{len(items)}</span></h3>\n'
                       + grid(items))
        body.append(
            f'    <section>\n      <h2>{html.escape(session)} '
            f'<span class="count">{len(rows)}</span></h2>\n'
            f'      <p class="blurb">{html.escape(SESSION_BLURB.get(session, ""))} '
            f'{stats["jobs"]} jobs, {stats["videos"]} with video'
            + (f', {stats["blocked"]} blocked' if stats["blocked"] else '') + '.</p>\n'
            + "\n".join(sub) + "\n    </section>"
        )

    blocked = [v for v in vids if not v["file"]]
    if blocked:
        rows = "\n".join(
            f"        <tr><td>{html.escape(v['created_local'][:16])}</td>"
            f"<td><code>{v['short_id']}</code></td><td>{html.escape(v['model'] or '')}</td>"
            f"<td>{html.escape(v['concept'])}</td>"
            f"<td>{v.get('requested_duration') or ''}s</td>"
            f"<td class=\"st\">{html.escape(v['status'])}</td></tr>" for v in blocked)
        body.append(
            f'    <section>\n      <h2>Produced no file <span class="count">{len(blocked)}</span></h2>\n'
            '      <p class="blurb">Submitted and charged against the account but returned no '
            'video — the content filter rejected them. Nothing to download.</p>\n'
            '      <table>\n        <thead><tr><th>time</th><th>job</th><th>model</th>'
            '<th>concept</th><th>len</th><th>status</th></tr></thead>\n'
            f'        <tbody>\n{rows}\n        </tbody>\n      </table>\n    </section>')

    sess_stats = " · ".join(
        f'{s}: {m["by_session"][s]["videos"]}' for s in m["session_order"])

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Higgsfield Renders</title>
<style>
  :root {{
    --bg: #ffffff; --panel: #f6f6f7; --line: #e2e2e5;
    --ink: #18181b; --mute: #6b6b75; --accent: #244317; --chip: #ececef;
  }}
  @media (prefers-color-scheme: dark) {{
    :root:not([data-theme="light"]) {{
      --bg: #121214; --panel: #1b1b1f; --line: #2c2c32;
      --ink: #ededf0; --mute: #9a9aa4; --accent: #8fd07a; --chip: #26262c;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: var(--bg); color: var(--ink);
    font: 15px/1.55 ui-sans-serif, -apple-system, "Segoe UI", system-ui, sans-serif;
    padding: 0 16px 72px;
  }}
  header {{ max-width: 1180px; margin: 0 auto; padding: 40px 0 8px; }}
  h1 {{ font-size: 1.6rem; margin: 0 0 6px; letter-spacing: -0.02em; }}
  .sub {{ color: var(--mute); margin: 0 0 20px; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
  .stat {{ background: var(--panel); border: 1px solid var(--line);
           border-radius: 10px; padding: 8px 13px; }}
  .stat b {{ font-size: 1.15rem; display: block; }}
  .stat span {{ color: var(--mute); font-size: 0.78rem; text-transform: uppercase;
                letter-spacing: 0.05em; }}
  .caveat {{ max-width: 1180px; margin: 0 auto 8px; background: var(--panel);
             border-left: 3px solid var(--accent); border-radius: 0 8px 8px 0;
             padding: 12px 15px; color: var(--mute); font-size: 0.9rem; }}
  main {{ max-width: 1180px; margin: 0 auto; }}
  section {{ margin-top: 44px; }}
  section.pinned {{ border: 1px solid var(--accent); border-radius: 14px;
                    padding: 20px 20px 24px; margin-top: 28px; }}
  h2 {{ font-size: 1.08rem; margin: 0 0 4px; display: flex; align-items: center; gap: 9px; }}
  h3 {{ font-size: 0.9rem; font-weight: 600; margin: 26px 0 12px;
        display: flex; align-items: center; gap: 8px; color: var(--ink); }}
  .count {{ background: var(--chip); color: var(--mute); border-radius: 20px;
            padding: 1px 9px; font-size: 0.8rem; font-weight: 400; }}
  .blurb {{ color: var(--mute); margin: 0 0 4px; font-size: 0.9rem; max-width: 76ch; }}
  .grid {{ display: grid; gap: 16px;
           grid-template-columns: repeat(auto-fill, minmax(232px, 1fr)); }}
  .card {{ margin: 0; background: var(--panel); border: 1px solid var(--line);
           border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }}
  .card video {{ width: 100%; aspect-ratio: 9 / 16; background: #000;
                 display: block; object-fit: contain; }}
  figcaption {{ padding: 11px 12px 13px; }}
  .prod {{ font-weight: 600; font-size: 0.86rem; margin-bottom: 3px; overflow-wrap: anywhere; }}
  .note {{ color: var(--mute); font-size: 0.82rem; margin-bottom: 8px; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 5px; margin: 7px 0; }}
  .chip {{ background: var(--chip); border-radius: 5px; padding: 1px 7px;
           font-size: 0.72rem; color: var(--mute); }}
  .meta {{ color: var(--mute); font-size: 0.74rem; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.95em; }}
  details {{ margin-top: 8px; }}
  summary {{ cursor: pointer; color: var(--mute); font-size: 0.76rem; }}
  .prompt {{ color: var(--mute); font-size: 0.76rem; margin: 6px 0 0;
             max-height: 150px; overflow: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; }}
  th, td {{ text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--line); }}
  th {{ color: var(--mute); font-weight: 500; font-size: 0.76rem;
        text-transform: uppercase; letter-spacing: 0.04em; }}
  .st {{ color: #c2410c; }}
  @media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .st {{ color: #fb923c; }} }}
  footer {{ max-width: 1180px; margin: 48px auto 0; color: var(--mute);
            font-size: 0.8rem; border-top: 1px solid var(--line); padding-top: 14px; }}
</style>
</head>
<body>
<header>
  <h1>Higgsfield renders</h1>
  <p class="sub">{html.escape(m["window_local"])} — {html.escape(sess_stats)}</p>
  <div class="stats">
    <div class="stat"><b>{t["jobs_in_window"]}</b><span>jobs</span></div>
    <div class="stat"><b>{t["completed_with_video"]}</b><span>videos</span></div>
    <div class="stat"><b>{t["production_finals"]}</b><span>finals</span></div>
    <div class="stat"><b>{t["blocked_nsfw"]}</b><span>blocked</span></div>
    <div class="stat"><b>{t["bytes_downloaded"] / 1e6:.0f} MB</b><span>pulled</span></div>
  </div>
</header>
<div class="caveat">{html.escape(m["coverage_note"])}</div>
<main>
{chr(10).join(body)}
</main>
<footer>
  Pulled {html.escape(m["pulled_at"])} · {html.escape(m["account"])} ·
  {html.escape(m["source"])} · files in <code>videos/</code>, metadata in
  <code>manifest.json</code>
</footer>
</body>
</html>
"""
    (HERE / "index.html").write_text(doc, encoding="utf-8")
    print(f"gallery -> {HERE / 'index.html'}  ({len(doc)} bytes)")


if __name__ == "__main__":
    main()
