"""Content addressing + structural/content hashing.

struct_hash and content_hash are computed in Phase 1 even though dedup is Phase 3:
they are cheap, and P4 change-detection needs a stable baseline from the first run.

- sha256_bytes: content addressing for blobs (html/css/assets/screenshots).
- struct_hash:  structure only — tag skeleton, ignoring text and attribute values.
                Stable across copy/price changes; changes when layout changes.
- content_hash: structure + normalized visible text + asset identities.
"""

from __future__ import annotations

import hashlib
import re

_TAG_RE = re.compile(rb"<\s*(/?)([a-zA-Z][a-zA-Z0-9-]*)\b[^>]*?(/?)>")
_WS_RE = re.compile(r"\s+")


def sha256_bytes(data: bytes) -> str:
    """Hex SHA-256 of raw bytes (the content-address key)."""
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def struct_hash(html: str) -> str:
    """Hash of the tag skeleton only.

    We keep tag names and open/close/self-close markers, drop every attribute and
    all text content. Two sections with the same DOM shape but different copy/images
    hash identically — exactly what P3 dedup and P4 "did the structure change?" want.
    """
    skeleton: list[bytes] = []
    for m in _TAG_RE.finditer(html.encode("utf-8")):
        closing, name, self_close = m.group(1), m.group(2).lower(), m.group(3)
        skeleton.append(b"</" + name + b">" if closing else b"<" + name + (b"/>" if self_close else b">"))
    return sha256_bytes(b"".join(skeleton))


def content_hash(html: str, asset_shas: list[str]) -> str:
    """Hash of structure + normalized visible text + referenced asset identities.

    Changes when copy, prices, or imagery change (P4 content-change signal), while
    being insensitive to insignificant whitespace.
    """
    text = re.sub(r"<[^>]+>", " ", html)
    text = _WS_RE.sub(" ", text).strip()
    payload = struct_hash(html) + "\x1f" + text + "\x1f" + "\x1f".join(sorted(asset_shas))
    return sha256_text(payload)
