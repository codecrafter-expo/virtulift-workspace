"""STEP 5 — score roll-up + report outputs.

Writes verification_report.html (original | raw | token | diff per section,
sortable), verification.csv (one row per section x viewport), and
gate_summary.json (the machine verdict). Returns the gate summary for FINAL.
"""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from typing import Any

from .config import VerifyConfig
from .models import SectionScore, ViewportScore


def _gate_value(metric: str, ssim: float | None, mae: float | None) -> float | None:
    if metric == "ssim":
        return ssim
    if mae is None:
        return None
    return 1.0 - mae


def _desktop(score: SectionScore) -> ViewportScore | None:
    return score.viewports.get("desktop")


def build_summary(scores: list[SectionScore], cfg: VerifyConfig) -> dict[str, Any]:
    metric, thr, gate_pct = cfg.fidelity_metric, cfg.pass_threshold, cfg.gate_pct
    total = len(scores)

    scored = [s for s in scores if _desktop(s) and _desktop(s).raw_ssim is not None]
    raw_passes, token_passes = [], []
    for s in scored:
        d = _desktop(s)
        raw_v = _gate_value(metric, d.raw_ssim, d.raw_mae)
        tok_v = _gate_value(metric, d.token_ssim, d.token_mae)
        if raw_v is not None and raw_v >= thr:
            raw_passes.append(s)
        if tok_v is not None and tok_v >= thr:
            token_passes.append(s)

    with_token_map = [s for s in scores if s.has_token_map]
    missing_asset_sections = [s for s in scores if s.missing_asset_count > 0]
    render_error_sections = [s for s in scores if s.render_errors]

    raw_pct = len(raw_passes) / len(scored) if scored else 0.0
    token_pct = len(token_passes) / len(scored) if scored else 0.0
    token_coverage = len(with_token_map) / total if total else 0.0

    worst = sorted(
        (s for s in scored),
        key=lambda s: (_desktop(s).raw_ssim if _desktop(s).raw_ssim is not None else -1),
    )[:10]

    gate_pass = raw_pct >= gate_pct and token_coverage >= 1.0

    return {
        "target": cfg.target or "all",
        "metric": metric,
        "pass_threshold": thr,
        "gate_pct": gate_pct,
        "sections_total": total,
        "sections_scored": len(scored),
        "raw_pass_count": len(raw_passes),
        "raw_pass_pct": round(raw_pct, 4),
        "token_pass_count": len(token_passes),
        "token_pass_pct": round(token_pct, 4),
        "token_coverage_pct": round(token_coverage, 4),
        "missing_asset_sections": len(missing_asset_sections),
        "render_error_sections": len(render_error_sections),
        "worst_sections": [
            {"key": s.item.key, "raw_ssim": _desktop(s).raw_ssim, "token_ssim": _desktop(s).token_ssim}
            for s in worst
        ],
        "gate_pass": gate_pass,
    }


def write_csv(scores: list[SectionScore], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "key", "brand", "page_type", "role", "viewport", "width",
            "raw_ssim", "raw_mae", "raw_best_layer", "token_ssim", "token_mae",
            "unmapped_value_count", "missing_asset_count", "render_errors", "note",
        ])
        for s in scores:
            for vp_name, vp in s.viewports.items():
                w.writerow([
                    s.item.key, s.item.brand, s.item.page_type, s.item.role or "",
                    vp_name, vp.width,
                    _f(vp.raw_ssim), _f(vp.raw_mae), vp.raw_best_layer or "",
                    _f(vp.token_ssim), _f(vp.token_mae),
                    s.unmapped_value_count, s.missing_asset_count,
                    " | ".join(s.render_errors), vp.note,
                ])


def write_json(summary: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def write_html(scores: list[SectionScore], summary: dict[str, Any], path: Path) -> None:
    rows = []
    for s in sorted(scores, key=lambda s: (s.item.brand, s.item.page_type, s.item.section_index)):
        for vp_name, vp in s.viewports.items():
            raw_cls = _verdict_cls(vp.raw_ssim, summary["pass_threshold"])
            tok_cls = _verdict_cls(vp.token_ssim, summary["pass_threshold"])
            rows.append(
                f"<tr data-rawssim='{vp.raw_ssim or -1}' data-tokssim='{vp.token_ssim or -1}'>"
                f"<td>{html.escape(s.item.brand)}</td><td>{html.escape(s.item.page_type)}</td>"
                f"<td>{html.escape(s.item.role or '')}</td><td class='key'>{html.escape(s.item.key)}</td>"
                f"<td>{vp_name}</td>"
                f"<td>{_img(vp.original_img)}</td><td>{_img(vp.raw_img)}</td>"
                f"<td>{_img(vp.token_img)}</td><td>{_img(vp.diff_img)}</td>"
                f"<td class='{raw_cls}'>{_f(vp.raw_ssim)}</td><td>{_f(vp.raw_mae)}</td>"
                f"<td>{html.escape(vp.raw_best_layer or '')}</td>"
                f"<td class='{tok_cls}'>{_f(vp.token_ssim)}</td><td>{_f(vp.token_mae)}</td>"
                f"<td>{s.unmapped_value_count}</td><td>{s.missing_asset_count}</td>"
                f"<td class='err'>{html.escape(' | '.join(s.render_errors) or vp.note)}</td></tr>"
            )

    verdict = "PASS" if summary["gate_pass"] else "FAIL"
    verdict_color = "#0a7d2c" if summary["gate_pass"] else "#b00020"
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><title>Rebuild Verification</title>
<style>
 body{{font:13px/1.4 system-ui,Segoe UI,Arial;margin:24px;color:#111}}
 h1{{margin:0 0 4px}} .sub{{color:#555;margin-bottom:16px}}
 .verdict{{font-size:20px;font-weight:700;color:{verdict_color}}}
 table{{border-collapse:collapse;width:100%}} th,td{{border:1px solid #ddd;padding:6px;vertical-align:top;text-align:left}}
 th{{background:#f4f4f4;cursor:pointer;position:sticky;top:0}}
 img{{max-width:180px;max-height:220px;border:1px solid #eee}} .key{{font-family:monospace;font-size:11px}}
 .pass{{background:#e6f5ea;font-weight:700}} .fail{{background:#fde8ea;font-weight:700}} .na{{color:#999}}
 .err{{color:#b00020;font-size:11px;max-width:220px}}
 .summary{{background:#fafafa;border:1px solid #eee;padding:12px;border-radius:8px;margin-bottom:16px}}
</style></head><body>
<h1>Rebuild Verification — {html.escape(str(summary['target']))}</h1>
<div class="sub">metric=<b>{summary['metric']}</b> · pass_threshold={summary['pass_threshold']} · gate_pct={summary['gate_pct']}</div>
<div class="summary">
 <div class="verdict">PHASE-1 GATE: {verdict}</div>
 Sections scored: {summary['sections_scored']}/{summary['sections_total']} ·
 RAW pass: {summary['raw_pass_count']} ({summary['raw_pass_pct']*100:.1f}%) ·
 TOKEN pass: {summary['token_pass_count']} ({summary['token_pass_pct']*100:.1f}%) ·
 Token coverage: {summary['token_coverage_pct']*100:.1f}% ·
 Missing-asset sections: {summary['missing_asset_sections']} ·
 Render-error sections: {summary['render_error_sections']}
</div>
<table id="t"><thead><tr>
 <th onclick="sortBy(0)">brand</th><th onclick="sortBy(1)">page</th><th onclick="sortBy(2)">role</th>
 <th onclick="sortBy(3)">key</th><th>viewport</th>
 <th>original</th><th>raw rebuild</th><th>token rebuild</th><th>diff</th>
 <th onclick="sortNum('rawssim')">raw_ssim</th><th>raw_mae</th><th>layer</th>
 <th onclick="sortNum('tokssim')">token_ssim</th><th>token_mae</th>
 <th>unmapped</th><th>missing</th><th>errors</th>
</tr></thead><tbody>
{''.join(rows)}
</tbody></table>
<script>
 const tb=()=>document.querySelector('#t tbody');
 function sortNum(attr){{const rows=[...tb().rows];rows.sort((a,b)=>(+a.dataset[attr])-(+b.dataset[attr]));rows.forEach(r=>tb().appendChild(r));}}
 function sortBy(i){{const rows=[...tb().rows];rows.sort((a,b)=>a.cells[i].innerText.localeCompare(b.cells[i].innerText));rows.forEach(r=>tb().appendChild(r));}}
</script></body></html>"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf-8")


def write_all(scores: list[SectionScore], cfg: VerifyConfig) -> dict[str, Any]:
    report_dir = Path(cfg.report_dir)
    summary = build_summary(scores, cfg)
    write_csv(scores, report_dir / "verification.csv")
    write_json(summary, report_dir / "gate_summary.json")
    write_html(scores, summary, report_dir / "verification_report.html")
    return summary


def _verdict_cls(ssim: float | None, thr: float) -> str:
    if ssim is None:
        return "na"
    return "pass" if ssim >= thr else "fail"


def _img(rel: str | None) -> str:
    return f"<img src='{html.escape(rel)}' loading='lazy'>" if rel else "<span class='na'>—</span>"


def _f(v: float | None) -> str:
    return f"{v:.4f}" if isinstance(v, (int, float)) else ""
