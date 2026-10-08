"""Verify-harness config: reuses the base capture Config (bucket, UA, locale,
viewports, out_dir) and adds the verify-specific knobs from the `verify:` block
of config.yaml. Precedence: CLI > env > config.yaml > default.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from ..config import Config, load_config


@dataclass
class VerifyConfig:
    base: Config
    source: str                 # local | db
    target: str | None          # None | domain | domain:page_type | section_id
    fidelity_metric: str        # ssim | mae
    pass_threshold: float
    gate_pct: float
    ignore_aa_px: int
    render_settle_ms: int
    report_dir: str

    @property
    def viewports(self) -> dict[str, int]:
        return self.base.viewports


_ENV = {
    "source": ("SOURCE", str),
    "target": ("TARGET", str),
    "fidelity_metric": ("FIDELITY_METRIC", str),
    "pass_threshold": ("PASS_THRESHOLD", float),
    "gate_pct": ("GATE_PCT", float),
    "ignore_aa_px": ("IGNORE_AA_PX", int),
    "render_settle_ms": ("RENDER_SETTLE_MS", int),
    "report_dir": ("REPORT_DIR", str),
}


def load_verify_config(config_path: str | Path = "config.yaml", cli: dict[str, Any] | None = None) -> VerifyConfig:
    base = load_config(config_path)
    raw = yaml.safe_load(Path(config_path).read_text(encoding="utf-8")) or {}
    v = raw.get("verify", {}) or {}

    cfg = VerifyConfig(
        base=base,
        source=str(v.get("source", "local")),
        target=(v.get("target") if v.get("target") not in (None, "null", "") else None),
        fidelity_metric=str(v.get("fidelity_metric", "ssim")),
        pass_threshold=float(v.get("pass_threshold", 0.90)),
        gate_pct=float(v.get("gate_pct", 0.90)),
        ignore_aa_px=int(v.get("ignore_aa_px", 2)),
        render_settle_ms=int(v.get("render_settle_ms", 2000)),
        report_dir=str(v.get("report_dir", "verification")),
    )

    for fieldname, (env_name, caster) in _ENV.items():
        val = os.environ.get(env_name)
        if val is not None and val != "":
            setattr(cfg, fieldname, caster(val))

    if cli:
        for k, val in cli.items():
            if val is not None and hasattr(cfg, k):
                setattr(cfg, k, val)

    if cfg.source not in ("local", "db"):
        raise ValueError(f"verify.source must be 'local' or 'db', got {cfg.source!r}")
    if cfg.fidelity_metric not in ("ssim", "mae"):
        raise ValueError(f"verify.fidelity_metric must be 'ssim' or 'mae', got {cfg.fidelity_metric!r}")
    if not (0 < cfg.pass_threshold <= 1) or not (0 < cfg.gate_pct <= 1):
        raise ValueError("pass_threshold and gate_pct must be in (0, 1]")
    return cfg
