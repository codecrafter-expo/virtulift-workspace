"""Stdlib .env parser. Never hardcode secrets; fail fast naming the missing var.

No python-dotenv dependency — the spec asks for a stdlib parser. We read a `.env`
file (if present) into os.environ without overriding already-set process env, then
expose `require()` which raises a clear error naming any missing variable.
"""

from __future__ import annotations

import os
from pathlib import Path


class MissingEnvVar(RuntimeError):
    """Raised when a required environment variable is absent. Names the var."""


def load_env(dotenv_path: str | Path = ".env") -> None:
    """Load KEY=VALUE lines from a .env file into os.environ.

    - Process env wins over the file (so CI / Docker -e overrides work).
    - Supports `export KEY=value`, quoted values, inline `#` comments only when
      preceded by whitespace, and blank/comment lines.
    - Silently does nothing if the file is absent (env may come from the host).
    """
    path = Path(dotenv_path)
    if not path.is_file():
        return

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            continue

        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()

        # Strip surrounding quotes; only then strip trailing inline comments.
        if value and value[0] in "\"'" and value[-1] == value[0] and len(value) >= 2:
            value = value[1:-1]
        else:
            hash_idx = value.find(" #")
            if hash_idx != -1:
                value = value[:hash_idx].rstrip()

        if key and key not in os.environ:
            os.environ[key] = value


def require(name: str) -> str:
    """Return os.environ[name] or raise MissingEnvVar naming it (fail fast)."""
    value = os.environ.get(name)
    if value is None or value == "":
        raise MissingEnvVar(
            f"Required environment variable {name!r} is not set. "
            f"Add it to .env (see .env.example) or the process environment."
        )
    return value


def optional(name: str, default: str | None = None) -> str | None:
    """Return os.environ[name] or `default` if unset/empty."""
    value = os.environ.get(name)
    return value if value else default
