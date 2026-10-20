"""Upload only the three authorized V4 image files to Shopify's staged targets."""
from pathlib import Path
import hashlib
import json
import urllib.request
import urllib.error
import uuid

root = Path(__file__).resolve().parent
targets = json.loads((root / ".private/staged-targets.json").read_text(encoding="utf-8"))
report = []
for entry in targets:
    filename = entry["filename"]
    path = (root / "generated" / filename).resolve()
    assert path.parent == (root / "generated").resolve()
    target = entry["target"]
    assert target["url"].startswith("https://")
    params = {item["name"]: item["value"] for item in target["parameters"]}
    boundary = "V4Upload" + uuid.uuid4().hex
    parts = []
    for name, value in params.items():
        assert all(c not in name for c in '"\r\n')
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
        )
    assert all(c not in filename for c in '"\r\n')
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: image/png\r\n\r\n'.encode()
        + path.read_bytes() + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    request = urllib.request.Request(
        target["url"], data=b"".join(parts), method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"Upload failed for {filename}: HTTP {error.code}") from None
    if status not in (200, 201, 204):
        raise RuntimeError(f"Upload failed for {filename}: HTTP {status}")
    report.append({
        "filename": filename,
        "statusCode": status,
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    })
    print(f"Uploaded {filename}: HTTP {status}", flush=True)
(root / "upload-receipt.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
