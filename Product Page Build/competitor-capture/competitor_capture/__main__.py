"""CLI entry: `python -m competitor_capture` (verify) / `--full` (4 brands x 4 types).

Precedence for config: CLI flag > env var > config.yaml > default. Secrets come
only from the environment (.env), and a missing one fails fast naming the var.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from .config import load_config
from .env import MissingEnvVar, load_env
from .logging_setup import setup_logging
from .pipeline import BlockRateExceeded, CaptureRun


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="competitor_capture", description="Phase 1 capture pipeline")
    p.add_argument("--config", default="config.yaml", help="path to config.yaml")
    p.add_argument("--full", action="store_true", help="run all brands x all page types (MODE=full)")
    p.add_argument("--mode", choices=["verify", "full"], help="override mode")
    p.add_argument("--token-normalize", choices=["rules", "rules+ai"], dest="token_normalize")
    p.add_argument("--proxy", help="residential proxy URL (e.g. http://user:pass@host:port)")
    p.add_argument("--out-dir", dest="out_dir", help="override OUT_DIR")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])

    load_env(".env")

    cli_overrides: dict = {}
    if args.full:
        cli_overrides["mode"] = "full"
    if args.mode:
        cli_overrides["mode"] = args.mode
    if args.token_normalize:
        cli_overrides["token_normalize"] = args.token_normalize
    if args.proxy:
        cli_overrides["proxy"] = args.proxy
    if args.out_dir:
        cli_overrides["out_dir"] = args.out_dir

    try:
        cfg = load_config(args.config, cli_overrides=cli_overrides)
    except (FileNotFoundError, ValueError) as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 2

    logger = setup_logging(cfg.out_dir)
    logger.info("mode=%s token_normalize=%s proxy=%s", cfg.mode, cfg.token_normalize, bool(cfg.proxy))

    try:
        run = CaptureRun(cfg)
    except MissingEnvVar as exc:
        print(f"ENV ERROR: {exc}", file=sys.stderr)
        return 2

    try:
        summary = asyncio.run(run.run())
    except BlockRateExceeded as exc:
        logger.error("ABORTED: %s", exc)
        print(f"\nABORTED — {exc}", file=sys.stderr)
        return 3
    except MissingEnvVar as exc:
        print(f"ENV ERROR: {exc}", file=sys.stderr)
        return 2

    _print_final(cfg, summary)
    return 0


def _print_final(cfg, summary: dict) -> None:
    if cfg.mode == "verify":
        skims = summary.get("brands", {}).get("skims.com", {})
        home = skims.get("homepage", {})
        n = home.get("sections", 0)
        ok, partial, blocked = home.get("ok", 0), home.get("partial", 0), home.get("blocked", 0)
        manifest_path = Path(cfg.out_dir) / "skims.com" / "homepage" / "manifest.json"
        print(
            f"""
VERIFY COMPLETE — SKIMS homepage. Sections captured: {n} (ok {ok} / partial {partial} / blocked {blocked}).
Open: {manifest_path}  and  the screenshots in storage (bucket: {cfg.storage_bucket}).
Check:
  1. Each section has html + computed CSS + authored CSS + 390 & 1440 screenshots
  2. token_map populated and mapped to OUR tokens (not raw hexes/px)
  3. A spot-rebuild of 2-3 sections from the manifest alone looks faithful (raw layer)
  4. assets content-addressed (no duplicate blobs); refs rewritten
  5. status=ok (no silent blocks)
If sections rebuild faithfully AND tokens are mapped, advance to MODE='full' (4 brands x 4 page types).
Phase-2 (rrweb interaction recording) starts only after the >=90%-rebuild gate holds on full.
"""
        )
    else:
        print("\nFULL RUN COMPLETE.")
        for brand, pages in summary.get("brands", {}).items():
            print(f"  {brand}:")
            for pt, info in pages.items():
                print(f"    {pt}: status={info.get('status')} sections={info.get('sections')} "
                      f"(ok {info.get('ok',0)}/partial {info.get('partial',0)}/blocked {info.get('blocked',0)})")
        print(f"  block_rate={summary.get('block_rate')}")
        print("\nNext: verify >=90% of sections rebuild faithfully AND every section has a token_map.")
        print("Only then advance to Phase 2 (rrweb interaction recording).")


if __name__ == "__main__":
    raise SystemExit(main())
