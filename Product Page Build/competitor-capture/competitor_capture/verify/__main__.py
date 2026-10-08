"""CLI: `python -m competitor_capture.verify` — the Phase-1 gate referee.

Runs with ZERO network to brand sites, reads already-captured data, produces
verification_report.html + verification.csv + gate_summary.json + diff images,
and prints an objective PASS/FAIL. Never modifies capture data or capture code.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from ..env import MissingEnvVar, load_env
from ..logging_setup import setup_logging
from .config import load_verify_config
from .run import run_verify


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="competitor_capture.verify", description="Rebuild-verification harness")
    p.add_argument("--config", default="config.yaml")
    p.add_argument("--source", choices=["local", "db"])
    p.add_argument("--target", help='None=all | "skims.com" | "skims.com:homepage" | <section_id>')
    p.add_argument("--metric", choices=["ssim", "mae"], dest="fidelity_metric")
    p.add_argument("--pass-threshold", type=float, dest="pass_threshold")
    p.add_argument("--gate-pct", type=float, dest="gate_pct")
    p.add_argument("--report-dir", dest="report_dir")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    load_env(".env")

    cli = {
        k: v
        for k, v in {
            "source": args.source,
            "target": args.target,
            "fidelity_metric": args.fidelity_metric,
            "pass_threshold": args.pass_threshold,
            "gate_pct": args.gate_pct,
            "report_dir": args.report_dir,
        }.items()
        if v is not None
    }

    try:
        cfg = load_verify_config(args.config, cli=cli)
    except (FileNotFoundError, ValueError) as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 2

    setup_logging(cfg.report_dir)
    try:
        summary = asyncio.run(run_verify(cfg))
    except MissingEnvVar as exc:
        print(f"ENV ERROR: {exc}", file=sys.stderr)
        return 2
    except SystemExit as exc:  # loader's "nothing matched" / bad target
        print(str(exc), file=sys.stderr)
        return 2

    _print_final(cfg, summary)
    return 0 if summary["gate_pass"] else 1


def _print_final(cfg, s: dict) -> None:
    report_html = Path(cfg.report_dir) / "verification_report.html"
    worst = ", ".join(w["key"] for w in s["worst_sections"][:5]) or "(none)"
    verdict = "PASS" if s["gate_pass"] else "FAIL"
    print(
        f"""
REBUILD VERIFICATION COMPLETE — {s['target']}.
Sections scored: {s['sections_scored']}.  RAW rebuild >= {cfg.pass_threshold} {cfg.fidelity_metric.upper()}: """
        f"""{s['raw_pass_pct']*100:.0f}%  (gate needs >= {cfg.gate_pct*100:.0f}%).
TOKEN rebuild >= threshold: {s['token_pass_pct']*100:.0f}%.   Token coverage (sections with token_map): """
        f"""{s['token_coverage_pct']*100:.0f}%.
Missing assets: {s['missing_asset_sections']} sections.  Render errors: {s['render_error_sections']} sections.
PHASE-1 GATE: {verdict}.
Open: {report_html}   (original | raw | token | diff, per section)
Worst sections to inspect: {worst}.
If FAIL, the report shows whether the gap is capture fidelity (raw fails) or token mapping (token fails
while raw passes) — fix that layer in the capture pipeline and re-capture those sections before Phase 2.
"""
    )


if __name__ == "__main__":
    raise SystemExit(main())
