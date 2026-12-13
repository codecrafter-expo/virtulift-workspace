"""Put local video files at a public HTTPS URL.

Instagram's Content Publishing API will not accept uploaded bytes -- it fetches
the video from a URL you give it -- so every Instagram slot needs its file
hosted somewhere public first. Facebook does not need this (it takes the bytes
directly), so hosting is only run for Instagram slots.

Default host is the store's own Shopify Files CDN. Files are uploaded as
GenericFile so the bytes are served back unchanged; uploading as VIDEO would
make Shopify transcode them and change the encode Instagram receives.

A file uploaded here is NOT attached to any product, collection or page. It sits
in the Files library at an unlisted CDN URL and changes nothing on the
storefront.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import time
from pathlib import Path

import requests

from . import config

STAGED_UPLOAD = """
mutation stagedUploadsCreate($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}
"""

FILE_CREATE = """
mutation fileCreate($files: [FileCreateInput!]!) {
  fileCreate(files: $files) {
    files {
      id
      fileStatus
      ... on GenericFile { url mimeType originalFileSize }
      ... on Video { sources { url format mimeType } }
    }
    userErrors { field message }
  }
}
"""

FILE_STATUS = """
query fileStatus($id: ID!) {
  node(id: $id) {
    ... on GenericFile { id fileStatus url mimeType originalFileSize }
    ... on Video {
      id
      fileStatus
      sources { url format mimeType width height fileSize }
    }
  }
}
"""

# Shopify serves a generic file back byte-for-byte, which is what we want: the
# renders have been checked frame by frame and nothing should re-encode them.
# But a staged GenericFile upload is capped, and past the cap the S3 policy
# rejects the POST with EntityTooLarge. Anything bigger has to go up as a
# VIDEO, which Shopify transcodes. That is acceptable for the copy Instagram
# fetches -- a transcode cannot reintroduce a mark that is not in the source,
# and Facebook still uploads the untouched local file.
GENERIC_FILE_MAX_BYTES = 20 * 1024 * 1024
VIDEO_POLL_SECONDS = 900


class HostError(RuntimeError):
    pass


def _admin_endpoint() -> str:
    shop = config.get("SHOPIFY_SHOP")
    version = config.get("SHOPIFY_API_VERSION") or "2025-10"
    if not shop:
        raise HostError("SHOPIFY_SHOP is not set")
    if not shop.endswith(".myshopify.com"):
        shop = f"{shop}.myshopify.com"
    return f"https://{shop}/admin/api/{version}/graphql.json"


def _admin(query: str, variables: dict) -> dict:
    token = config.get("SHOPIFY_ADMIN_TOKEN")
    if not token:
        raise HostError("SHOPIFY_ADMIN_TOKEN is not set")
    resp = requests.post(
        _admin_endpoint(),
        json={"query": query, "variables": variables},
        headers={
            "X-Shopify-Access-Token": token,
            "Content-Type": "application/json",
        },
        timeout=120,
    )
    try:
        payload = resp.json()
    except ValueError as exc:
        raise HostError(f"Shopify returned non-JSON (HTTP {resp.status_code})") from exc
    if payload.get("errors"):
        raise HostError(f"Shopify GraphQL errors: {payload['errors']}")
    return payload.get("data") or {}


def _user_errors(block: dict, key: str) -> None:
    errs = (block.get(key) or {}).get("userErrors") or []
    if errs:
        raise HostError("; ".join(f"{e.get('field')}: {e.get('message')}" for e in errs))


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def load_manifest() -> dict:
    if config.HOSTED_PATH.is_file():
        return json.loads(config.HOSTED_PATH.read_text(encoding="utf-8"))
    return {}


def save_manifest(data: dict) -> None:
    config.ensure_state()
    config.HOSTED_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


def verify_public(url: str) -> tuple[bool, str]:
    """Confirm the URL is fetchable without credentials and looks like a video."""
    try:
        resp = requests.get(url, headers={"Range": "bytes=0-1023"}, timeout=60)
    except requests.RequestException as exc:
        return False, f"not reachable: {exc}"
    if resp.status_code not in (200, 206):
        return False, f"HTTP {resp.status_code}"
    ctype = resp.headers.get("Content-Type", "")
    if "video" not in ctype and "octet-stream" not in ctype:
        return False, f"served as {ctype or 'unknown type'}, not video"
    return True, ctype


def _best_mp4(sources: list[dict]) -> str | None:
    """Pick the largest progressive MP4 a transcoded Video exposes.

    Shopify returns several renditions, and some are HLS/DASH manifests that
    Instagram cannot fetch. Take the biggest real MP4 so the reel keeps the
    resolution it was rendered at.
    """
    mp4s = [
        s for s in sources
        if (s.get("mimeType") == "video/mp4"
            or str(s.get("format", "")).lower() == "mp4")
        and s.get("url")
    ]
    if not mp4s:
        return None
    mp4s.sort(key=lambda s: (s.get("height") or 0) * (s.get("width") or 0),
              reverse=True)
    return mp4s[0]["url"]


def upload_one(path: Path, alt: str | None = None, poll_seconds: int = 180) -> str:
    """Upload one local file to Shopify Files and return its public CDN URL."""
    if not path.is_file():
        raise HostError(f"no such file: {path}")
    size = path.stat().st_size
    mime = mimetypes.guess_type(path.name)[0] or "video/mp4"
    as_video = size > GENERIC_FILE_MAX_BYTES
    if as_video:
        poll_seconds = max(poll_seconds, VIDEO_POLL_SECONDS)

    data = _admin(
        STAGED_UPLOAD,
        {
            "input": [
                {
                    "resource": "VIDEO" if as_video else "FILE",
                    "filename": path.name,
                    "mimeType": mime,
                    "httpMethod": "POST",
                    "fileSize": str(size),
                }
            ]
        },
    )
    _user_errors(data, "stagedUploadsCreate")
    targets = (data.get("stagedUploadsCreate") or {}).get("stagedTargets") or []
    if not targets:
        raise HostError("Shopify returned no staged upload target")
    target = targets[0]

    form = [(p["name"], (None, p["value"])) for p in target.get("parameters", [])]
    with path.open("rb") as fh:
        form.append(("file", (path.name, fh, mime)))
        put = requests.post(target["url"], files=form, timeout=900)
    if put.status_code not in (200, 201, 204):
        detail = put.text[:300]
        if "EntityTooLarge" in detail:
            detail = (
                f"{path.name} is {size / 1e6:.1f} MB and Shopify's staged upload "
                f"policy refused it (limit is about "
                f"{GENERIC_FILE_MAX_BYTES / 1e6:.0f} MB for a generic file)"
            )
        raise HostError(f"staged upload rejected: HTTP {put.status_code} {detail}")

    data = _admin(
        FILE_CREATE,
        {
            "files": [
                {
                    "originalSource": target["resourceUrl"],
                    "contentType": "VIDEO" if as_video else "FILE",
                    "alt": alt or path.stem,
                }
            ]
        },
    )
    _user_errors(data, "fileCreate")
    files = (data.get("fileCreate") or {}).get("files") or []
    if not files:
        raise HostError("fileCreate returned no file")
    file_id = files[0]["id"]

    deadline = time.time() + poll_seconds
    last_status = files[0].get("fileStatus")
    while time.time() < deadline:
        node = _admin(FILE_STATUS, {"id": file_id}).get("node") or {}
        last_status = node.get("fileStatus")
        url = node.get("url")
        if not url:
            url = _best_mp4(node.get("sources") or [])
        if last_status == "READY" and url:
            return url
        if last_status == "FAILED":
            raise HostError(f"Shopify could not process {path.name}")
        time.sleep(3)
    raise HostError(
        f"{path.name} still {last_status} after {poll_seconds}s -- re-run host to resume"
    )


def host_files(paths: list[Path], force: bool = False) -> dict:
    """Upload each file once. Results are cached by content hash in hosted.json."""
    manifest = load_manifest()
    for path in paths:
        key = f"{path.name}:{file_digest(path)}"
        cached = manifest.get(key)
        if cached and not force:
            ok, _ = verify_public(cached["url"])
            if ok:
                print(f"  cached  {path.name}")
                continue
            print(f"  stale   {path.name} -- re-uploading")
        print(f"  upload  {path.name} ({path.stat().st_size / 1e6:.1f} MB)")
        url = upload_one(path)
        ok, detail = verify_public(url)
        if not ok:
            raise HostError(f"{path.name} uploaded but URL is not usable: {detail}")
        manifest[key] = {
            "file": str(path),
            "name": path.name,
            "url": url,
            "hosted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        save_manifest(manifest)
        print(f"          -> {url}")
    save_manifest(manifest)
    return manifest


def url_for(path: Path) -> str | None:
    manifest = load_manifest()
    entry = manifest.get(f"{path.name}:{file_digest(path)}")
    return entry["url"] if entry else None
