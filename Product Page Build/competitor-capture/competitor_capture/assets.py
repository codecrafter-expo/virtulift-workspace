"""STEP 7 — assets: download, content-address (SHA-256), dedupe, rewrite refs.

For each referenced URL: download, hash. If the sha is already in `assets`, reuse
it (store once). Otherwise upload the blob and record it. Then rewrite the
section's HTML + CSS url()/src refs to the content-addressed storage path, so a
rebuild resolves bytes from the bucket. A 404/timeout is logged + skipped and
recorded as a `missing` ref in the manifest (never invented).
"""

from __future__ import annotations

import mimetypes
from dataclasses import dataclass

import httpx

from .db import Database
from .hashing import sha256_bytes
from .models import AssetRef
from .storage import ObjectStorage

_EXT_BY_MIME = {
    "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/avif": "avif",
    "image/gif": "gif", "image/svg+xml": "svg", "video/mp4": "mp4", "video/webm": "webm",
    "font/woff2": "woff2", "font/woff": "woff", "font/ttf": "ttf", "application/font-woff2": "woff2",
}


@dataclass
class AssetResult:
    refs: list[AssetRef]
    url_to_ref: dict[str, str]   # original_url -> storage_ref (for rewriting)


def _ext_for(url: str, mime: str | None) -> str:
    if mime and mime.split(";")[0].strip() in _EXT_BY_MIME:
        return _EXT_BY_MIME[mime.split(";")[0].strip()]
    guessed = mimetypes.guess_extension(mime.split(";")[0].strip()) if mime else None
    if guessed:
        return guessed.lstrip(".")
    tail = url.split("?")[0].rsplit(".", 1)
    return tail[1][:5] if len(tail) == 2 and tail[1].isalnum() else "bin"


async def fetch_section_assets(
    urls: list[str],
    *,
    storage: ObjectStorage,
    db: Database,
    client: httpx.AsyncClient,
    logger=None,
) -> AssetResult:
    refs: list[AssetRef] = []
    url_to_ref: dict[str, str] = {}

    # First pass: download + hash (so we can batch the "already known?" check).
    downloaded: list[tuple[str, bytes, str]] = []  # (url, data, mime)
    for url in urls:
        try:
            resp = await client.get(url, timeout=20.0, follow_redirects=True)
            if resp.status_code != 200 or not resp.content:
                raise httpx.HTTPStatusError("non-200", request=resp.request, response=resp)
            mime = resp.headers.get("content-type", "").split(";")[0].strip() or "application/octet-stream"
            downloaded.append((url, resp.content, mime))
        except Exception as exc:
            if logger:
                logger.warning("asset fetch failed (recorded missing): %s (%s)", url, exc)
            refs.append(AssetRef(sha256="", storage_ref="", original_url=url, missing=True))

    shas = {url: sha256_bytes(data) for url, data, _ in downloaded}
    known = db.known_asset_shas(sorted(set(shas.values())))

    new_asset_rows: list[dict] = []
    seen_new: set[str] = set()
    for url, data, mime in downloaded:
        sha = shas[url]
        ext = _ext_for(url, mime)
        if sha in known:
            # Reuse: we still need its storage_ref. Content-addressed path is
            # deterministic from sha+ext, so reconstruct it (same scheme as storage).
            storage_ref = f"assets/{sha[:2]}/{sha}.{ext}"
        else:
            blob = storage.put_content_addressed("assets", data, ext=ext, content_type=mime)
            storage_ref = blob.storage_ref
            if sha not in seen_new:
                seen_new.add(sha)
                new_asset_rows.append(
                    {"sha256": sha, "mime": mime, "bytes": len(data), "storage_ref": storage_ref}
                )
        url_to_ref[url] = storage_ref
        refs.append(
            AssetRef(sha256=sha, mime=mime, bytes=len(data), storage_ref=storage_ref, original_url=url)
        )

    db.upsert_assets(new_asset_rows)
    return AssetResult(refs=refs, url_to_ref=url_to_ref)


def rewrite_refs(text: str, url_to_ref: dict[str, str]) -> str:
    """Replace every original asset URL in CSS/HTML with its content-addressed path.

    We replace longest URLs first so a URL that is a prefix of another doesn't
    corrupt the longer one.
    """
    for url in sorted(url_to_ref, key=len, reverse=True):
        text = text.replace(url, url_to_ref[url])
    return text
