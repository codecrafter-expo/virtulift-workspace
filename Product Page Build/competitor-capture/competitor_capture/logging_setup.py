"""run.log setup. One structured line per (brand, url, page_type, step, status)."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

_LOGGER_NAME = "competitor_capture"


def get_logger() -> logging.Logger:
    return logging.getLogger(_LOGGER_NAME)


def setup_logging(out_dir: str | Path, *, verbose: bool = True) -> logging.Logger:
    """Configure the package logger to write run.log (in out_dir) + stderr."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    log_path = out / "run.log"

    logger = logging.getLogger(_LOGGER_NAME)
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.propagate = False

    fmt = logging.Formatter(
        fmt="%(asctime)s %(levelname)-7s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )

    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    sh = logging.StreamHandler(sys.stderr)
    sh.setLevel(logging.DEBUG if verbose else logging.INFO)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    logger.info("run.log initialized at %s", log_path)
    return logger


def step(
    logger: logging.Logger,
    *,
    brand: str,
    url: str,
    page_type: str,
    step: str,
    status: str,
    detail: str = "",
) -> None:
    """Emit the canonical per-step trail line required by the spec."""
    msg = f"brand={brand} page_type={page_type} step={step} status={status} url={url}"
    if detail:
        msg += f" detail={detail}"
    level = logging.ERROR if status in ("error", "fail") else logging.INFO
    logger.log(level, msg)
