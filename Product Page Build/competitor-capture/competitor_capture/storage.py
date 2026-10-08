"""Object storage (Supabase Storage), content-addressed.

Every blob (html, css, screenshots, assets) is stored at a path derived from its
SHA-256, so identical bytes are written once and refs are stable across runs.
Writes retry with backoff (max 5); on exhaustion we raise so the pipeline stops
rather than half-writing.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from supabase import Client, create_client

from .hashing import sha256_bytes

_MAX_RETRIES = 5


@dataclass
class StoredBlob:
    sha256: str
    storage_ref: str   # path within the bucket
    bytes: int


class StorageWriteError(RuntimeError):
    pass


class ObjectStorage:
    def __init__(self, url: str, service_key: str, bucket: str) -> None:
        self._client: Client = create_client(url, service_key)
        self._bucket = bucket

    def ensure_bucket(self) -> None:
        """Pre-flight: confirm the bucket exists (create if missing)."""
        try:
            buckets = self._client.storage.list_buckets()
            names = {getattr(b, "name", None) or (b.get("name") if isinstance(b, dict) else None) for b in buckets}
            if self._bucket not in names:
                self._client.storage.create_bucket(self._bucket, options={"public": False})
        except Exception as exc:  # pragma: no cover - surfaced by pre-flight
            raise StorageWriteError(f"Cannot reach / create bucket {self._bucket!r}: {exc}") from exc

    def _upload(self, path: str, data: bytes, content_type: str) -> None:
        last: Exception | None = None
        for attempt in range(_MAX_RETRIES):
            try:
                self._client.storage.from_(self._bucket).upload(
                    path=path,
                    file=data,
                    file_options={"content-type": content_type, "upsert": "true"},
                )
                return
            except Exception as exc:  # transient network / storage errors
                last = exc
                time.sleep(0.5 * (2**attempt))
        raise StorageWriteError(f"Storage write failed for {path!r} after {_MAX_RETRIES} tries: {last}")

    def put_content_addressed(
        self, prefix: str, data: bytes, *, ext: str, content_type: str
    ) -> StoredBlob:
        sha = sha256_bytes(data)
        path = f"{prefix}/{sha[:2]}/{sha}.{ext}"
        self._upload(path, data, content_type)
        return StoredBlob(sha256=sha, storage_ref=path, bytes=len(data))

    def try_download(self, path: str) -> bytes | None:
        """Read a blob by storage ref. Returns None if absent (a missing-blob
        finding for the verify harness), raises only on repeated transport errors.

        Read-only — added for the rebuild-verification harness; does not affect
        capture behavior.
        """
        last: Exception | None = None
        for attempt in range(_MAX_RETRIES):
            try:
                return self._client.storage.from_(self._bucket).download(path)
            except Exception as exc:
                msg = str(exc).lower()
                if "not found" in msg or "404" in msg or "does not exist" in msg:
                    return None
                last = exc
                time.sleep(0.5 * (2**attempt))
        raise StorageWriteError(f"Storage read failed for {path!r} after {_MAX_RETRIES} tries: {last}")

    @property
    def bucket(self) -> str:
        return self._bucket
