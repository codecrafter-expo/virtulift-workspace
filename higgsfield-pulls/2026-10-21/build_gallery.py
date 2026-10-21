"""Build a single-file gallery over the pulled Higgsfield renders."""
import html
import json
from pathlib import Path

DEST = Path(
    r"C:\Users\keita\OneDrive\Desktop\.claude\worktrees"
    r"\higgsfields-final-videos-e3595f\higgsfield-pulls\2026-10-21"
)

SECTIONS = [
    ("final", "Production finals",
     "Renders a tracked production shipped or is reviewing. These are the ones that matter."),
    ("final-component", "Final components",
     "Built to sit inside a final cut rather than stand alone."),
    ("draft", "Draft batch",
     "Earlier attempts from the same productions, kept for comparison."),
    ("unlinked", "Unlinked renders",
     "Completed that night but not referenced by any tracked production."),
]


def card(v):
    chips = [v["model"] or "?"]
    if v.get("duration_seconds"):
        chips.append(f'{v["duration_seconds"]:g}s')
    if v.get("width"):
        chips.append(f'{v["width"]}x{v["height"]}')
    if v.get("bytes"):
        chips.append(f'{v["bytes"] / 1e6:.1f} MB')
    chip_html = "".join(f'<span class="chip">{html.escape(str(c))}</span>' for c in chips)

    if v["file"]:
        media = (
            f'<video controls preload="metadata" playsinline '
            f'poster="" src="videos/{html.escape(v["file"])}"></video>'
        )
    else:
        label = "blocked as NSFW" if v["status"] == "nsfw" else v["status"]
        media = f'<div class="nomedia"><span>no video<br><em>{html.escape(label)}</em></span></div>'

    prod = f'<div class="prod">{html.escape(v["production"])}</div>' if v.get("production") else ""
    prompt = ""
    if v.get("prompt_excerpt"):
        prompt = (
            '<details><summary>prompt</summary>'
            f'<p class="prompt">{html.escape(v["prompt_excerpt"])}…</p></details>'
        )

    return f"""      <figure class="card{'' if v['file'] else ' dead'}">
        {media}
        <figcaption>
          {prod}
          <div class="note">{html.escape(v["note"])}</div>
          <div class="chips">{chip_html}</div>
          <div class="meta">{html.escape(v["created_local"][:16])} · <code>{v["short_id"]}</code></div>
          {prompt}
        </figcaption>
      </figure>"""


def main():
    m = json.loads((DEST / "manifest.json").read_text(encoding="utf-8"))
    t = m["totals"]
    vids = m["videos"]

    body = []
    for role, title, blurb in SECTIONS:
        group = [v for v in vids if v["role"] == role and v["file"]]
        if not group:
            continue
        body.append(
            f'    <section>\n      <h2>{html.escape(title)} '
            f'<span class="count">{len(group)}</span></h2>\n'
            f'      <p class="blurb">{html.escape(blurb)}</p>\n'
            f'      <div class="grid">\n' + "\n".join(card(v) for v in group) + "\n      </div>\n    </section>"
        )

    blocked = [v for v in vids if not v["file"]]
    if blocked:
        rows = "\n".join(
            f"        <tr><td>{html.escape(v['created_local'][:16])}</td>"
            f"<td><code>{v['short_id']}</code></td>"
            f"<td>{html.escape(v['model'] or '')}</td>"
            f"<td>{v.get('requested_duration') or ''}s</td>"
            f"<td class=\"st\">{html.escape(v['status'])}</td></tr>"
            for v in blocked
        )
        body.append(
            f'    <section>\n      <h2>Produced no file '
            f'<span class="count">{len(blocked)}</span></h2>\n'
            '      <p class="blurb">Submitted and charged against the account but returned no '
            'video — the content filter rejected them. Nothing to download.</p>\n'
            '      <table>\n        <thead><tr><th>time</th><th>job</th><th>model</th>'
            '<th>len</th><th>status</th></tr></thead>\n'
            f'        <tbody>\n{rows}\n        </tbody>\n      </table>\n    </section>'
        )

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
  .stat {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
           padding: 8px 13px; }}
  .stat b {{ font-size: 1.15rem; display: block; }}
  .stat span {{ color: var(--mute); font-size: 0.78rem; text-transform: uppercase;
                letter-spacing: 0.05em; }}
  .caveat {{ max-width: 1180px; margin: 0 auto 8px; background: var(--panel);
             border-left: 3px solid var(--accent); border-radius: 0 8px 8px 0;
             padding: 12px 15px; color: var(--mute); font-size: 0.9rem; }}
  main {{ max-width: 1180px; margin: 0 auto; }}
  section {{ margin-top: 40px; }}
  h2 {{ font-size: 1.08rem; margin: 0 0 4px; display: flex; align-items: center; gap: 9px; }}
  .count {{ background: var(--chip); color: var(--mute); border-radius: 20px;
            padding: 1px 9px; font-size: 0.8rem; }}
  .blurb {{ color: var(--mute); margin: 0 0 16px; font-size: 0.9rem; max-width: 70ch; }}
  .grid {{ display: grid; gap: 16px;
           grid-template-columns: repeat(auto-fill, minmax(232px, 1fr)); }}
  .card {{ margin: 0; background: var(--panel); border: 1px solid var(--line);
           border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }}
  .card video {{ width: 100%; aspect-ratio: 9 / 16; background: #000;
                 display: block; object-fit: contain; }}
  figcaption {{ padding: 11px 12px 13px; }}
  .prod {{ font-weight: 600; font-size: 0.86rem; margin-bottom: 3px;
           overflow-wrap: anywhere; }}
  .note {{ color: var(--mute); font-size: 0.82rem; margin-bottom: 8px; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 7px; }}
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
  <p class="sub">{html.escape(m["window_local"])}</p>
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
    (DEST / "index.html").write_text(doc, encoding="utf-8")
    print(f"gallery -> {DEST / 'index.html'}  ({len(doc)} bytes)")


if __name__ == "__main__":
    main()
