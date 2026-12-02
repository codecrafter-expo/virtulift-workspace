"""Configuration: locate credentials and runtime paths.

The Shopify admin token is NOT stored in this repo. It is read from the
halara-pipeline .env file, which is the established location for this
workspace. Override with CELESTE_ENV_FILE if it ever moves.
"""
import os
import pathlib

DEFAULT_ENV_CANDIDATES = [
    r"C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env",
    os.path.expanduser("~/OneDrive/Desktop/Claude Code/halara-pipeline/.env"),
]

PKG_ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = PKG_ROOT / "data"
OUT_DIR = PKG_ROOT / "out"
AUDIT_LOG = OUT_DIR / "audit-log.jsonl"
SUPPLIER_FILE = DATA_DIR / "supplier_delivery.json"

# Global workspace rule: anything this workspace points at a Celeste host
# identifies itself as CelesteQAbot so Shopify never counts it as a shopper.
USER_AGENT = (
    "celeste-chargeback-automation/1.0 "
    "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
)

# Shopify auto-submits saved evidence when the deadline passes, so a save is
# treated as an outward-facing action and requires an explicit --yes.
SUBMIT_IS_IRREVERSIBLE_AT_DEADLINE = True


class ConfigError(RuntimeError):
    pass


def _parse_env_file(path):
    values = {}
    with open(path, "r", encoding="utf-8-sig") as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def load():
    """Return {shop, token, api_version, env_path} or raise ConfigError."""
    candidates = []
    override = os.environ.get("CELESTE_ENV_FILE")
    if override:
        candidates.append(override)
    candidates.extend(DEFAULT_ENV_CANDIDATES)

    env_path = next((c for c in candidates if c and os.path.isfile(c)), None)

    values = _parse_env_file(env_path) if env_path else {}
    # Real environment variables win over the file.
    for key in ("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN", "SHOPIFY_API_VERSION"):
        if os.environ.get(key):
            values[key] = os.environ[key]

    missing = [k for k in ("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN") if not values.get(k)]
    if missing:
        raise ConfigError(
            "Missing %s. Looked in %s and the environment."
            % (", ".join(missing), env_path or "(no .env found)")
        )

    return {
        "shop": values["SHOPIFY_SHOP"],
        "token": values["SHOPIFY_ADMIN_TOKEN"],
        "api_version": values.get("SHOPIFY_API_VERSION", "2024-10"),
        "env_path": env_path,
    }
