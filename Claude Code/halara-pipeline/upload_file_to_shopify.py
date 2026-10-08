"""Upload a local file to Shopify Files (Settings > Files) and print its CDN URL.

Flow: stagedUploadsCreate -> POST to staged target -> fileCreate -> poll for url.
Env: SHOPIFY_SHOP, SHOPIFY_ADMIN_TOKEN.

Usage: PYTHONUTF8=1 python upload_file_to_shopify.py "<path-to-file>" [mime]
"""
import json
import os
import sys
import time
from pathlib import Path

import requests

API_VERSION = "2024-10"


def gql(shop, token, query, variables):
    r = requests.post(
        f"https://{shop}/admin/api/{API_VERSION}/graphql.json",
        headers={"X-Shopify-Access-Token": token, "Content-Type": "application/json"},
        json={"query": query, "variables": variables}, timeout=120)
    r.raise_for_status()
    data = r.json()
    if data.get("errors"):
        raise SystemExit("GraphQL errors: %s" % json.dumps(data["errors"], indent=2))
    return data["data"]


def main(argv):
    path = Path(argv[0])
    mime = argv[1] if len(argv) > 1 else "text/csv"
    if not path.exists():
        raise SystemExit("File not found: %s" % path)
    shop = os.environ["SHOPIFY_SHOP"]
    token = os.environ["SHOPIFY_ADMIN_TOKEN"]
    size = path.stat().st_size

    # 1) staged upload target
    staged = gql(shop, token, """
      mutation($input:[StagedUploadInput!]!){
        stagedUploadsCreate(input:$input){
          stagedTargets{ url resourceUrl parameters{ name value } }
          userErrors{ field message }
        }
      }""", {"input": [{
        "filename": path.name, "mimeType": mime, "resource": "FILE",
        "httpMethod": "POST", "fileSize": str(size)}]})
    su = staged["stagedUploadsCreate"]
    if su["userErrors"]:
        raise SystemExit("stagedUploadsCreate errors: %s" % su["userErrors"])
    target = su["stagedTargets"][0]
    print("staged target ok; uploading %d bytes..." % size)

    # 2) POST the file to the staged target (params first, file LAST)
    parts = [(p["name"], (None, p["value"])) for p in target["parameters"]]
    with open(path, "rb") as fh:
        parts.append(("file", (path.name, fh, mime)))
        up = requests.post(target["url"], files=parts, timeout=300)
    if up.status_code not in (200, 201, 204):
        raise SystemExit("Upload POST failed %s: %s" % (up.status_code, up.text[:500]))
    print("upload POST ok (%s)" % up.status_code)

    # 3) register the file
    created = gql(shop, token, """
      mutation($files:[FileCreateInput!]!){
        fileCreate(files:$files){
          files{ id fileStatus alt }
          userErrors{ field message }
        }
      }""", {"files": [{"originalSource": target["resourceUrl"], "contentType": "FILE"}]})
    fc = created["fileCreate"]
    if fc["userErrors"]:
        raise SystemExit("fileCreate errors: %s" % fc["userErrors"])
    fid = fc["files"][0]["id"]
    print("fileCreate ok: %s" % fid)

    # 4) poll for the public URL
    for _ in range(30):
        node = gql(shop, token, """
          query($id:ID!){ node(id:$id){ ... on GenericFile { url fileStatus } } }""",
          {"id": fid})["node"]
        if node and node.get("url"):
            print("\nCDN URL:\n%s" % node["url"])
            print("status: %s" % node.get("fileStatus"))
            return
        time.sleep(2)
    raise SystemExit("File registered but URL not ready yet (id %s). Check Settings > Files." % fid)


if __name__ == "__main__":
    main(sys.argv[1:])
