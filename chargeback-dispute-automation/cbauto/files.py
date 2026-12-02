"""Upload a supporting document (a delivery screenshot, a policy PDF) to Shopify.

UNVERIFIED PATH. The token this project runs under does not yet hold
write_shopify_payments_dispute_evidences, so the final hop -- handing the
uploaded file's id to disputeEvidenceUpdate -- has never been executed against
the live account. The staged-upload and fileCreate steps below are the standard
Admin API flow and are exercised by `cbauto upload --check`, but treat the
attachment step as needing one supervised run before it is trusted.
"""
import json
import mimetypes
import os
import urllib.request
import uuid

from . import config

STAGED_UPLOAD = """
mutation StagedUpload($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}
"""

FILE_CREATE = """
mutation FileCreate($files: [FileCreateInput!]!) {
  fileCreate(files: $files) {
    files { id fileStatus alt createdAt
            ... on GenericFile { url mimeType originalFileName }
            ... on MediaImage { image { url } } }
    userErrors { field message }
  }
}
"""

FILE_STATUS = """
query FileStatus($id: ID!) {
  node(id: $id) { ... on GenericFile { id fileStatus url }
                  ... on MediaImage { id fileStatus image { url } } }
}
"""


def _encode_multipart(fields, file_field, filename, payload, content_type):
    boundary = "----celeste%s" % uuid.uuid4().hex
    body = bytearray()
    for name, value in fields:
        body.extend(("--%s\r\n" % boundary).encode())
        body.extend(
            ('Content-Disposition: form-data; name="%s"\r\n\r\n' % name).encode()
        )
        body.extend(("%s\r\n" % value).encode())
    body.extend(("--%s\r\n" % boundary).encode())
    body.extend(
        (
            'Content-Disposition: form-data; name="%s"; filename="%s"\r\n'
            % (file_field, filename)
        ).encode()
    )
    body.extend(("Content-Type: %s\r\n\r\n" % content_type).encode())
    body.extend(payload)
    body.extend(("\r\n--%s--\r\n" % boundary).encode())
    return bytes(body), "multipart/form-data; boundary=%s" % boundary


def upload(client, path):
    """Upload a local file and return its Shopify File gid."""
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    filename = os.path.basename(path)
    size = os.path.getsize(path)
    content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    resource = "IMAGE" if content_type.startswith("image/") else "FILE"

    staged = client.mutate(
        STAGED_UPLOAD,
        {
            "input": [
                {
                    "filename": filename,
                    "mimeType": content_type,
                    "resource": resource,
                    "fileSize": str(size),
                    "httpMethod": "POST",
                }
            ]
        },
        "stagedUploadsCreate",
    )
    targets = staged.get("stagedTargets") or []
    if not targets:
        raise RuntimeError("Shopify returned no staged upload target for %s" % filename)
    target = targets[0]

    with open(path, "rb") as handle:
        payload = handle.read()
    fields = [(p["name"], p["value"]) for p in target.get("parameters") or []]
    body, content_header = _encode_multipart(
        fields, "file", filename, payload, content_type
    )
    request = urllib.request.Request(
        target["url"],
        data=body,
        headers={"Content-Type": content_header, "User-Agent": config.USER_AGENT},
    )
    urllib.request.urlopen(request, timeout=120).read()

    created = client.mutate(
        FILE_CREATE,
        {
            "files": [
                {
                    "originalSource": target["resourceUrl"],
                    "contentType": "IMAGE" if resource == "IMAGE" else "FILE",
                    "alt": "Dispute evidence: %s" % filename,
                }
            ]
        },
        "fileCreate",
    )
    files = created.get("files") or []
    if not files:
        raise RuntimeError("fileCreate returned nothing for %s" % filename)
    return files[0]["id"]


def describe(path):
    """Metadata used in the dry-run packet, without uploading anything."""
    return {
        "path": path,
        "name": os.path.basename(path),
        "exists": os.path.isfile(path),
        "bytes": os.path.getsize(path) if os.path.isfile(path) else 0,
        "content_type": mimetypes.guess_type(path)[0] or "application/octet-stream",
    }
