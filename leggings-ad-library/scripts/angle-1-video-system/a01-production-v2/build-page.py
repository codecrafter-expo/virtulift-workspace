"""Build the local A01 production workbook from package.json (stdlib only)."""
from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import quote


def esc(value: object) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def human(value: object) -> str:
    if isinstance(value, dict):
        return " · ".join(f"{k.replace('_', ' ')}: {human(v)}" for k, v in value.items())
    if isinstance(value, list):
        return " · ".join(human(v) for v in value)
    return str(value if value is not None else "")


def slug(value: object, fallback: str) -> str:
    return re.sub(r"[^a-z0-9_-]+", "-", str(value).lower()).strip("-") or fallback


CSS = r"""
:root{--bg:#f8f7f2;--paper:#fffefa;--ink:#171c1b;--muted:#65716c;--line:#dedfd5;--teal:#215d55;--lime:#d9ee9b;--soft:#eef2e9;--radius:16px;--shadow:0 12px 35px rgba(29,45,34,.04)}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:90px}body{margin:0;background:var(--bg);color:var(--ink);font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;line-height:1.65;font-size:15px}a{color:var(--teal);text-underline-offset:3px}button,input,select{font:inherit}button,a,input,select,summary{-webkit-tap-highlight-color:transparent}button{cursor:pointer}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible,pre:focus-visible{outline:3px solid var(--teal);outline-offset:4px}[hidden]{display:none!important}.wrap{width:min(1140px,calc(100% - 64px));margin:auto;min-width:0}.skip{position:fixed;left:16px;top:-100px;z-index:100;background:var(--ink);color:white;padding:10px 18px}.skip:focus{top:12px}.eyebrow,.label{font-size:11px;font-weight:750;letter-spacing:.14em;text-transform:uppercase;color:var(--teal)}.hero{padding:52px 0 32px}.hero-top{display:flex;justify-content:space-between;gap:20px;align-items:center;flex-wrap:wrap}.edition{border:1px solid var(--line);border-radius:99px;padding:5px 11px;font-size:11px;color:var(--muted)}h1{font-size:clamp(34px,4.6vw,60px);line-height:1.06;letter-spacing:-.045em;max-width:860px;margin:24px 0 18px;font-weight:750}h2{font-size:clamp(25px,3vw,34px);line-height:1.2;letter-spacing:-.03em;margin:0 0 12px}h3{font-size:23px;line-height:1.25;letter-spacing:-.025em;margin:0 0 6px}h4{font-size:16px;margin:22px 0 8px}p{margin:0 0 14px}.subtitle{font-size:18px;max-width:75ch;color:var(--muted);line-height:1.55}.statusline{display:flex;gap:9px;align-items:flex-start;margin:20px 0 0;color:var(--muted);font-size:13px;max-width:90ch}.statusdot{flex:0 0 8px;height:8px;margin-top:7px;background:var(--teal);border-radius:50%}.downloads{display:flex;flex-wrap:wrap;gap:9px;margin-top:22px}.button{display:inline-flex;align-items:center;justify-content:center;padding:9px 14px;border:1px solid var(--line);border-radius:8px;background:var(--paper);font-size:12px;font-weight:650;text-decoration:none;color:var(--ink);min-height:40px}.button.primary{background:var(--ink);border-color:var(--ink);color:#fff}.button:hover{border-color:var(--teal);background:var(--soft)}.button.primary:hover{background:var(--teal);color:white}.nav{position:sticky;top:0;z-index:20;border-top:1px solid var(--line);border-bottom:1px solid var(--line);background:rgba(248,247,242,.98);backdrop-filter:blur(12px)}.nav-inner{display:flex;gap:7px;padding:12px 0;align-items:center}.nav a{font-size:12px;line-height:1.25;padding:8px 13px;border:1px solid transparent;border-radius:99px;text-decoration:none;color:var(--muted);white-space:nowrap}.nav a:hover,.nav a.active{color:var(--ink);background:var(--lime);border-color:#c7d992}.nav .nav-mark{margin-left:auto;font-size:11px;color:var(--muted)}.section{padding:42px 0;border-bottom:1px solid var(--line);scroll-margin-top:82px}.section-head{display:flex;align-items:baseline;gap:14px;margin-bottom:22px;flex-wrap:wrap}.section-head .index{font-size:12px;color:var(--teal);font-weight:750}.section-head h2{margin:0}.prose{max-width:85ch;overflow-wrap:anywhere}.prose>:last-child{margin-bottom:0}.prose ul,.prose ol{padding-left:22px}.prose li{margin:7px 0}.prose blockquote{margin:24px 0;padding:16px 20px;border-left:3px solid var(--teal);background:var(--soft)}.prose img{max-width:100%;height:auto}.prose pre{white-space:pre-wrap;overflow-wrap:anywhere}.prose table{width:100%;border-collapse:collapse;font-size:13px;table-layout:fixed}.prose td,.prose th{padding:12px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;overflow-wrap:anywhere}.angle{background:var(--ink);color:var(--paper);border-radius:var(--radius);padding:27px 30px;margin-bottom:22px}.angle .label{color:var(--lime)}.angle p{font-size:clamp(22px,3vw,32px);line-height:1.3;letter-spacing:-.025em;margin:10px 0 0;max-width:30ch}.hero-note{font-size:14px;color:var(--muted);border-left:2px solid var(--teal);padding-left:16px;margin-top:20px;max-width:80ch}.script-card{border:1px solid var(--line);border-radius:var(--radius);background:var(--paper);padding:26px;box-shadow:var(--shadow)}.script-copy{font-size:clamp(19px,2.2vw,24px);line-height:1.65;letter-spacing:-.015em;white-space:pre-wrap;overflow-wrap:anywhere;max-width:65ch;margin:12px 0 22px}.script-tools{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.small{font-size:12px;color:var(--muted)}.toolbar{display:grid;grid-template-columns:minmax(0,1fr) minmax(240px,.8fr);gap:14px;margin:24px 0 10px}.field{min-width:0}.field label{display:block;font-size:12px;font-weight:650;margin-bottom:6px}.field input,.field select{display:block;width:100%;height:46px;border:1px solid var(--line);border-radius:9px;background:var(--paper);color:var(--ink);padding:10px 12px;min-width:0}.search-meta{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:var(--muted);margin:10px 0 18px}.text-button{border:0;background:transparent;color:var(--teal);font-size:12px;padding:0;text-decoration:underline;text-underline-offset:3px}.step-index{margin:14px 0 26px;border:1px solid var(--line);border-radius:11px;background:var(--paper);padding:12px 16px}.step-index summary{cursor:pointer;font-size:13px;font-weight:650}.step-index ol{display:grid;grid-template-columns:1fr 1fr;gap:7px 22px;margin:14px 0 3px;padding:0;list-style:none}.step-index a{font-size:12px;text-decoration:none;display:flex;gap:10px}.step-index a span{font-variant-numeric:tabular-nums;color:var(--muted);flex:0 0 22px}.step{padding:34px 0 36px;border-top:1px solid var(--line);scroll-margin-top:82px}.step-head{display:grid;grid-template-columns:42px minmax(0,1fr);gap:0 14px;margin-bottom:22px}.step-num{grid-row:1 / span 2;width:38px;height:38px;border-radius:50%;background:var(--ink);color:var(--lime);font-size:13px;font-weight:750;display:grid;place-items:center;align-self:start}.step h3{margin:3px 0 4px}.step-meta{font-size:12px;color:var(--muted);overflow-wrap:anywhere}.asset-slot{display:flex;align-items:center;gap:18px;padding:20px 22px;background:linear-gradient(120deg,#edf2e9,#f8f9f2);border:1px dashed #b7c6b5;border-radius:12px;margin:0 0 22px;min-width:0}.asset-icon{width:54px;height:66px;border:1px solid #b8c7b6;border-radius:8px;flex:0 0 54px;display:grid;place-items:center;font-size:21px;color:#63785f;background:#ffffff80}.asset-copy{min-width:0}.asset-copy b{font-size:14px}.asset-copy p{font-size:13px;line-height:1.5;margin:3px 0 5px;color:var(--muted);overflow-wrap:anywhere}.asset-copy small{font-size:10px;color:#5b6e56;letter-spacing:.08em;text-transform:uppercase}.prompt{border:1px solid var(--line);border-radius:11px;overflow:hidden;background:var(--paper);margin:16px 0}.prompt-head{display:flex;gap:10px;align-items:center;padding:11px 15px;background:#f0f2e9;border-bottom:1px solid var(--line);min-width:0;flex-wrap:wrap}.prompt-name{font-size:12px;font-weight:750;min-width:0;overflow-wrap:anywhere}.char-count{font-size:11px;color:var(--muted);margin-right:auto;white-space:nowrap}.prompt button{font-size:11px;padding:6px 10px;min-height:33px;border:1px solid #cdd3c7;border-radius:6px;background:var(--paper);color:var(--ink)}.prompt button:hover{background:var(--lime)}.prompt button.copied{background:var(--teal);border-color:var(--teal);color:#fff}.prompt pre{font:12px/1.7 ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;margin:0;padding:18px;max-height:260px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;tab-size:2;scrollbar-width:thin}.prompt.expanded pre{max-height:none;overflow:visible}.prompt-footer{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 15px;border-top:1px solid #eceee5}.prompt-feedback{font-size:11px;color:var(--teal);min-height:18px}.prompt .expand{border:0;background:transparent;color:var(--teal);padding:3px 0;min-height:28px}.note{font-size:14px;line-height:1.75;color:#4d5c55;max-width:85ch;margin:19px 0 22px;white-space:pre-line;overflow-wrap:anywhere}.refs{padding-top:4px}.refs-head{font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);font-weight:750}.ref-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px;margin-top:12px}.ref{margin:0;min-width:0}.ref-media{aspect-ratio:4/3;border:1px solid var(--line);border-radius:9px;background:#eff1e9;overflow:hidden;display:flex;align-items:center;justify-content:center;position:relative}.ref-media img{display:block;width:100%;height:100%;object-fit:contain;background:#fff}.ref-media a{display:block;width:100%;height:100%}.pending-tile{display:grid;place-content:center;text-align:center;padding:14px;color:var(--muted);font-size:11px;line-height:1.5;gap:5px;overflow-wrap:anywhere}.pending-tile b{color:var(--ink);font-size:12px}.ref figcaption{font-size:11px;line-height:1.5;margin-top:7px;overflow-wrap:anywhere}.ref figcaption b{display:block;font-size:12px}.ref figcaption span{color:var(--muted)}.empty-refs{font-size:12px;color:var(--muted);margin-top:10px}.econ-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:22px 0}.econ-card{border:1px solid var(--line);border-radius:11px;padding:18px;background:var(--paper);overflow-wrap:anywhere}.econ-card dt{font-size:11px;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);margin-bottom:7px}.econ-card dd{margin:0;font-size:18px;line-height:1.5;font-weight:650}.econ-card dd.long{font-size:13px;font-weight:450}.econ-card dl{margin:0}.no-results{padding:30px;border:1px dashed var(--line);border-radius:12px;color:var(--muted);background:var(--paper)}.footer{padding:28px 0 50px;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;font-size:12px;color:var(--muted)}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:760px){.wrap{width:calc(100% - 36px)}.hero{padding:30px 0 25px}.hero-top{gap:8px}.hero h1{margin-top:20px}.subtitle{font-size:16px}.nav-inner{gap:2px;padding:10px 0;justify-content:space-between}.nav a{font-size:11px;padding:7px 9px}.nav .nav-mark{display:none}.section{padding:31px 0;scroll-margin-top:75px}.angle{padding:23px}.script-card{padding:21px}.toolbar{grid-template-columns:1fr;gap:13px}.step-index ol{grid-template-columns:1fr}.step-head{grid-template-columns:34px minmax(0,1fr);gap:0 11px}.step-num{width:31px;height:31px;font-size:12px}.step h3{font-size:22px}.step{padding:29px 0}.asset-slot{padding:16px;gap:13px}.asset-icon{width:42px;height:56px;flex-basis:42px}.ref-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 11px}.prompt-head{padding:10px 12px;gap:7px}.prompt-name{flex:1 1 100%}.prompt pre{padding:15px;font-size:11.5px;max-height:240px}.prompt-footer{padding:8px 12px}.econ-grid{grid-template-columns:1fr 1fr}.econ-card{padding:14px}.econ-card dd{font-size:16px}.prose table{font-size:11px}.prose td,.prose th{padding:9px 6px}.footer{padding-bottom:35px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
@media print{.nav,.toolbar,.step-index,.downloads,.prompt button,.script-tools,.prompt-footer,.search-meta{display:none!important}body{background:white}.wrap{width:100%}.hero{padding-top:0}h1{font-size:36px}.step{break-inside:avoid}.prompt pre{max-height:none!important;overflow:visible}.asset-slot{min-height:0}.section{padding:20px 0}.step[hidden]{display:block!important}}
"""

JS = r"""
(() => {
  const search = document.querySelector('#step-search');
  const jump = document.querySelector('#step-jump');
  const steps = [...document.querySelectorAll('.step')];
  const count = document.querySelector('#search-count');
  const empty = document.querySelector('#no-results');
  const filter = () => {
    const query = search.value.toLocaleLowerCase().trim();
    const terms = query.split(/\s+/).filter(Boolean);
    let shown = 0;
    steps.forEach(step => { step.hidden = !terms.every(term => step.textContent.toLocaleLowerCase().includes(term)); if (!step.hidden) shown++; });
    count.textContent = query ? `${shown} of ${steps.length} steps match` : `${steps.length} production steps · all prompts are complete and copyable`;
    empty.hidden = shown !== 0;
    document.querySelector('#clear-search').hidden = !query;
  };
  search.addEventListener('input', filter);
  document.querySelector('#clear-search').addEventListener('click', () => {search.value = ''; filter(); search.focus();});
  function go(id) { const target = document.getElementById(id); if (!target) return; search.value = ''; filter(); setActiveNav('workflow'); target.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); history.replaceState(null, '', '#' + id); scheduleNav(); }
  jump.addEventListener('change', () => {if(jump.value) go(jump.value);});
  document.querySelectorAll('[data-step-jump]').forEach(link => link.addEventListener('click', e => {e.preventDefault(); go(link.dataset.stepJump);}));
  document.querySelectorAll('[data-expand]').forEach(button => button.addEventListener('click', () => {
    const box = button.closest('.prompt'); const open = box.classList.toggle('expanded');
    button.setAttribute('aria-expanded', String(open)); button.textContent = open ? 'Collapse prompt ↑' : 'Expand full prompt ↓';
  }));
  async function copyText(value) {
    try {if (navigator.clipboard && window.isSecureContext) {await navigator.clipboard.writeText(value); return true;}} catch (_) {}
    const area = document.createElement('textarea'); area.value = value; area.setAttribute('readonly',''); area.style.cssText='position:fixed;left:-9999px;top:0'; document.body.append(area); area.select();
    let ok = false; try {ok = document.execCommand('copy');} catch (_) {} area.remove(); return ok;
  }
  document.querySelectorAll('[data-copy]').forEach(button => button.addEventListener('click', async () => {
    const source = document.getElementById(button.dataset.copy); const ok = await copyText(source.textContent);
    const feedback = document.getElementById(button.dataset.feedback); feedback.textContent = ok ? 'Copied — ready to paste.' : 'Copy unavailable. Select the text and copy it manually.';
    button.textContent = ok ? 'Copied ✓' : 'Copy text'; button.classList.toggle('copied', ok); button.focus();
    window.setTimeout(() => {button.textContent = 'Copy text'; button.classList.remove('copied');}, 2400);
  }));
  document.querySelectorAll('.ref img').forEach(img => img.addEventListener('error', () => {
    const media = img.closest('.ref-media'); const tile = document.createElement('div'); tile.className = 'pending-tile'; const title = document.createElement('b'); title.textContent = img.alt; const note = document.createElement('span'); note.textContent = 'Reference file unavailable'; tile.append(title,note); media.replaceChildren(tile);
  }));
  const navBar = document.querySelector('.nav');
  const navLinks = [...navBar.querySelectorAll('a')];
  const navSections = [...document.querySelectorAll('main > .section')];
  let navFrame = 0;
  function setActiveNav(id) {
    navLinks.forEach(link => {const active = link.hash === '#' + id; link.classList.toggle('active', active); if(active) link.setAttribute('aria-current','location'); else link.removeAttribute('aria-current');});
  }
  function updateNav() {
    navFrame = 0;
    const probe = Math.max(0, navBar.getBoundingClientRect().bottom) + 30;
    let current = navSections[0];
    navSections.forEach(section => {if(section.getBoundingClientRect().top <= probe) current = section;});
    if(current) setActiveNav(current.id);
  }
  function scheduleNav() {if(!navFrame) navFrame = requestAnimationFrame(updateNav);}
  window.addEventListener('scroll', scheduleNav, {passive:true});
  window.addEventListener('resize', scheduleNav, {passive:true});
  window.addEventListener('hashchange', scheduleNav);
  filter();
  scheduleNav();
})();
"""


def prompt_html(prompt: dict, prefix: str) -> str:
    text = str(prompt.get("text", ""))
    return f'''<div class="prompt"><div class="prompt-head"><span class="prompt-name">{esc(prompt.get('label', 'Production prompt'))}</span><span class="char-count">{len(text):,} characters</span><button type="button" data-copy="{prefix}" data-feedback="{prefix}-feedback" aria-label="Copy {esc(prompt.get('label', 'production prompt'))}">Copy text</button></div><pre id="{prefix}" tabindex="0">{esc(text)}</pre><div class="prompt-footer"><button class="expand" type="button" data-expand aria-expanded="false" aria-controls="{prefix}">Expand full prompt ↓</button><span class="prompt-feedback" id="{prefix}-feedback" role="status" aria-live="polite"></span></div></div>'''


def ref_html(ref: dict, root: Path) -> str:
    name, role = str(ref.get("name", "Reference asset")), human(ref.get("role", ""))
    raw = ref.get("path")
    candidate = Path(str(raw)) if raw else None
    if candidate and not candidate.is_absolute():
        candidate = root / candidate
    exists = bool(candidate and candidate.is_file())
    media = ""
    if exists:
        import os
        try:
            url = quote(Path(os.path.relpath(candidate, root)).as_posix(), safe="/")
        except ValueError:
            url = candidate.as_uri()
        if candidate.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".avif"}:
            media = f'<a href="{esc(url)}" aria-label="Open reference: {esc(name)}"><img src="{esc(url)}" alt="{esc(name)}" loading="lazy"></a>'
        else:
            media = f'<a class="pending-tile" href="{esc(url)}"><b>{esc(name)}</b><span>Open reference file</span></a>'
    else:
        media = f'<div class="pending-tile"><b>{esc(name)}</b><span>{esc(ref.get("status") or "Pending reference asset")}</span></div>'
    status = human(ref.get("status", "Reference available" if exists else "Not yet supplied"))
    return f'<figure class="ref"><div class="ref-media">{media}</div><figcaption><b>{esc(name)}</b><span>{esc(role)}</span><br><span>{esc(status)}</span></figcaption></figure>'


def step_html(step: dict, index: int, root: Path, step_id: str) -> str:
    n = step.get("number", index)
    prompts = "".join(prompt_html(p, f"{step_id}-prompt-{i}") for i, p in enumerate(step.get("prompts", []), 1))
    refs = step.get("refs", [])
    ref_markup = '<div class="ref-grid">' + "".join(ref_html(r, root) for r in refs) + '</div>' if refs else '<p class="empty-refs">No additional reference asset is listed for this step.</p>'
    note = f'<p class="note">{esc(human(step.get("note", "")))}</p>' if step.get("note") else ""
    return f'''<article class="step" id="{step_id}" aria-labelledby="{step_id}-title"><header class="step-head"><span class="step-num">{esc(str(n).zfill(2))}</span><h3 id="{step_id}-title">{esc(step.get('title','Production step'))}</h3><div class="step-meta">{esc(human(step.get('meta','')))}</div></header><div class="asset-slot"><div class="asset-icon" aria-hidden="true">{esc(str(n).zfill(2))}</div><div class="asset-copy"><b>Output slot · not generated</b><p>{esc(human(step.get('asset_status','Production output has not been generated.')))}</p><small>No generated asset is shown</small></div></div>{prompts}{note}<div class="refs"><div class="refs-head">Reference assets for this step</div>{ref_markup}</div></article>'''


def section_body(sections: list[dict], ids: set[str]) -> str:
    return "".join(f'<div class="prose">{s.get("body_html", "")}</div>' for s in sections if s.get("id") in ids)


def build(root: Path) -> Path:
    package = root / "package.json"
    if not package.is_file():
        raise SystemExit(f"Waiting for root-authored input: {package}")
    data = json.loads(package.read_text(encoding="utf-8-sig"))
    sections = data.get("sections", [])
    steps = data.get("steps", [])
    used_ids = {"brief", "script", "workflow", "economics", "checklist"}
    step_ids = []
    for i, step in enumerate(steps, 1):
        base = slug(step.get("id", f"step-{i:02}"), f"step-{i:02}")
        ident = base if base not in used_ids else f"production-{base}-{i}"
        used_ids.add(ident)
        step_ids.append(ident)
    known = {"brief", "script", "workflow", "economics", "checklist"}
    extra = "".join(f'<div class="prose"><h3>{esc(s.get("title", ""))}</h3>{s.get("body_html", "")}</div>' for s in sections if s.get("id") not in known)
    script = data.get("spoken_script") or data.get("voiceover") or "Spoken script pending."
    if not isinstance(script, str):
        script = "\n\n".join(human(x) for x in script) if isinstance(script, list) else human(script)
    nav = "".join(f'<a href="#{x}"{chr(32)+"class=active" if x=="brief" else ""}>{label}</a>' for x, label in [("brief","The brief"),("script","Script"),("workflow","Workflow"),("economics","Economics"),("checklist","Checklist")])
    option = "".join(f'<option value="{sid}">{esc(str(s.get("number",i)).zfill(2))} · {esc(s.get("title", ""))}</option>' for i,(s,sid) in enumerate(zip(steps,step_ids),1))
    index = "".join(f'<li><a href="#{sid}" data-step-jump="{sid}"><span>{esc(str(s.get("number",i)).zfill(2))}</span>{esc(s.get("title", ""))}</a></li>' for i,(s,sid) in enumerate(zip(steps,step_ids),1))
    downloads = '<a class="button primary" href="package.json" download>Download production package</a>'
    brief_candidates = ["FULL-BRIEF.md", "full-brief.md", "PRODUCTION-BRIEF.md", "production-brief.md", "README.md"]
    for filename in brief_candidates:
        if (root / filename).is_file():
            downloads += f'<a class="button" href="{quote(filename)}" download>Download full brief</a>'
            break
    economics = data.get("economics", {})
    cards = ""
    for key,value in economics.items():
        if value is None:
            rendered = "Pending confirmation"
        elif isinstance(value, (int, float)) and key in {"revenue", "unit_cost", "shipping_fulfillment", "payment_fee_model", "returns_allowance", "autods_tax", "contribution_before_tax", "budget_ceiling"}:
            rendered = f"${value:,.2f}"
        else:
            rendered = human(value)
        cards += f'<div class="econ-card"><dl><dt>{esc(key.replace("_", " "))}</dt><dd{chr(32)+"class=long" if len(rendered)>55 else ""}>{esc(rendered)}</dd></dl></div>'
    document = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light"><title>{esc(data.get('title','A01 production workbook'))}</title><style>{CSS}</style></head><body><a class="skip" href="#brief">Skip to production brief</a><header class="hero wrap"><div class="hero-top"><span class="eyebrow">Celeste L'Amour / Creative production</span><span class="edition">A01 · Production workbook v2</span></div><h1>{esc(data.get('title','A01 production workbook'))}</h1><p class="subtitle">{esc(data.get('subtitle','One angle, one reference film, a complete production path.'))}</p><div class="statusline"><span class="statusdot" aria-hidden="true"></span><span>{esc(data.get('status','Prepared for production. Assets have not been generated.'))}</span></div><div class="downloads">{downloads}</div></header><nav class="nav" aria-label="Workbook sections"><div class="wrap nav-inner">{nav}<span class="nav-mark">One angle. A complete build.</span></div></nav><main class="wrap"><section id="brief" class="section"><div class="section-head"><span class="index">01 /</span><h2>The brief</h2></div><div class="angle"><div class="label">The first angle</div><p>{esc(data.get('angle',''))}</p></div>{section_body(sections,{'brief'})}{extra}<div class="hero-note">{esc(data.get('hero_note','This is a production plan. Reference assets and generated outputs are kept distinct below.'))}</div></section><section id="script" class="section"><div class="section-head"><span class="index">02 /</span><h2>The spoken script</h2></div><div class="script-card"><span class="label">Complete voice track</span><div id="spoken-script" class="script-copy">{esc(script)}</div><div class="script-tools"><button class="button primary" type="button" data-copy="spoken-script" data-feedback="script-feedback">Copy text</button><span class="small">{len(script):,} characters · {len(script.split()):,} written words</span><span id="script-feedback" class="small" role="status" aria-live="polite"></span></div></div><div style="margin-top:28px">{section_body(sections,{'script'})}</div></section><section id="workflow" class="section"><div class="section-head"><span class="index">03 /</span><h2>The production workflow</h2></div>{section_body(sections,{'workflow'})}<div class="toolbar"><div class="field"><label for="step-search">Find a production step or prompt</label><input id="step-search" type="search" placeholder="Search character, garment, shot, voice…" autocomplete="off"></div><div class="field"><label for="step-jump">Jump to a step</label><select id="step-jump"><option value="">Choose a production step</option>{option}</select></div></div><div class="search-meta"><span id="search-count" role="status" aria-live="polite"></span><button id="clear-search" class="text-button" type="button" hidden>Clear search</button></div><details class="step-index"><summary>All {len(steps)} steps at a glance</summary><ol>{index}</ol></details><div id="no-results" class="no-results" hidden>No matching step. Try a shorter term or clear the search.</div>{''.join(step_html(s,i,root,sid) for i,(s,sid) in enumerate(zip(steps,step_ids),1))}</section><section id="economics" class="section"><div class="section-head"><span class="index">04 /</span><h2>Economics & test boundaries</h2></div>{section_body(sections,{'economics'})}<div class="econ-grid">{cards}</div></section><section id="checklist" class="section"><div class="section-head"><span class="index">05 /</span><h2>Before generation & launch</h2></div>{section_body(sections,{'checklist'})}</section></main><footer class="wrap footer"><span>Celeste L'Amour · A01 production workbook</span><a href="#">Back to top ↑</a></footer><script>{JS}</script></body></html>'''
    out = root / "index.html"
    out.write_text(document, encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    result = build(args.root.resolve())
    print(f"Built {result}")
