"""Config loading. Precedence: CLI flag > env var > config.yaml > built-in default.

Secrets never live here — those come from env.py (.env). This is operational config.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Config:
    brands: list[str]
    page_types: list[str]
    viewports: dict[str, int]
    device_scale: int
    locale: str
    timezone: str
    user_agent: str
    out_dir: str
    storage_bucket: str
    settle_timeout_ms: int
    mode: str                       # verify | full
    token_normalize: str            # rules | rules+ai
    anthropic_model: str
    proxy: str | None
    seed_urls: dict[str, dict[str, str]] = field(default_factory=dict)

    @property
    def ai_enabled(self) -> bool:
        return "ai" in self.token_normalize

    def viewport_set(self) -> dict[str, int]:
        return dict(self.viewports)


# Maps Config field -> (env var name, caster).
_ENV_OVERRIDES: dict[str, tuple[str, Any]] = {
    "out_dir": ("OUT_DIR", str),
    "storage_bucket": ("STORAGE_BUCKET", str),
    "settle_timeout_ms": ("SETTLE_TIMEOUT_MS", int),
    "mode": ("MODE", str),
    "token_normalize": ("TOKEN_NORMALIZE", str),
    "anthropic_model": ("ANTHROPIC_MODEL", str),
    "user_agent": ("USER_AGENT", str),
    "locale": ("LOCALE", str),
    "timezone": ("TIMEZONE", str),
    "device_scale": ("DEVICE_SCALE", int),
    "proxy": ("PROXY", str),
}


def load_config(
    config_path: str | Path = "config.yaml",
    cli_overrides: dict[str, Any] | None = None,
) -> Config:
    path = Path(config_path)
    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path.resolve()}")

    raw: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    cfg = Config(
        brands=list(raw.get("brands", [])),
        page_types=list(raw.get("page_types", [])),
        viewports={k: int(v) for k, v in (raw.get("viewports") or {}).items()},
        device_scale=int(raw.get("device_scale", 1)),
        locale=str(raw.get("locale", "en-US")),
        timezone=str(raw.get("timezone", "America/New_York")),
        user_agent=str(raw.get("user_agent", "")),
        out_dir=str(raw.get("out_dir", "captures")),
        storage_bucket=str(raw.get("storage_bucket", "competitor-captures")),
        settle_timeout_ms=int(raw.get("settle_timeout_ms", 15000)),
        mode=str(raw.get("mode", "verify")),
        token_normalize=str(raw.get("token_normalize", "rules")),
        anthropic_model=str(raw.get("anthropic_model", "claude-opus-4-8")),
        proxy=(raw.get("proxy") or None),
        seed_urls={
            brand: {pt: str(u) for pt, u in (urls or {}).items()}
            for brand, urls in (raw.get("seed_urls") or {}).items()
        },
    )

    # env overrides
    for fieldname, (env_name, caster) in _ENV_OVERRIDES.items():
        val = os.environ.get(env_name)
        if val is not None and val != "":
            setattr(cfg, fieldname, caster(val))

    # CLI overrides (highest precedence)
    if cli_overrides:
        for k, v in cli_overrides.items():
            if v is not None and hasattr(cfg, k):
                setattr(cfg, k, v)

    _validate(cfg)
    return cfg


def _validate(cfg: Config) -> None:
    if cfg.mode not in ("verify", "full"):
        raise ValueError(f"mode must be 'verify' or 'full', got {cfg.mode!r}")
    if cfg.token_normalize not in ("rules", "rules+ai"):
        raise ValueError(f"token_normalize must be 'rules' or 'rules+ai', got {cfg.token_normalize!r}")
    if not cfg.user_agent:
        raise ValueError("user_agent must be set (pinned desktop UA string)")
    if "mobile" not in cfg.viewports or "desktop" not in cfg.viewports:
        raise ValueError("viewports must define both 'mobile' and 'desktop' widths")
    # Phase-1 guard: hard-target brands belong to Phase 6, not here.
    forbidden = {"lululemon.com", "aritzia.com", "madewell.com", "reformation.com"}
    bad = forbidden.intersection(b.lower() for b in cfg.brands)
    if bad:
        raise ValueError(
            f"Brands {sorted(bad)} are SFCC/Akamai-class (Phase 6). "
            f"Remove them from Phase 1 config."
        )
