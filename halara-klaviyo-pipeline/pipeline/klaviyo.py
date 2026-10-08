"""Thin Klaviyo REST client (requests-based) for GA template + metric/list endpoints.
Flow beta endpoints live in assemble_flow.py."""
import os, time, requests
BASE = "https://a.klaviyo.com/api"

def _headers(revision="2024-10-15"):
    return {"Authorization": f"Klaviyo-API-Key {os.environ['KLAVIYO_API_KEY']}",
            "accept": "application/vnd.api+json",
            "content-type": "application/vnd.api+json",
            "revision": revision}

def _req(method, path, **kw):
    for attempt in range(5):
        r = requests.request(method, f"{BASE}{path}", headers=_headers(), **kw)
        if r.status_code == 429:
            time.sleep(int(r.headers.get("Retry-After", 3))); continue
        r.raise_for_status(); return r.json() if r.text else {}
    raise RuntimeError("rate-limited after retries")

def list_templates():
    out, url = {}, "/templates"
    data = _req("GET", url)
    for t in data.get("data", []):
        out[t["attributes"]["name"]] = t["id"]
    return out

def create_template(name, html):
    body = {"data":{"type":"template","attributes":{"name":name,"editor_type":"CODE","html":html}}}
    return _req("POST", "/templates", json=body)["data"]["id"]

def update_template(tid, name, html):
    # NB: PATCH /templates rejects editor_type ("not a valid field"); only POST accepts it.
    body = {"data":{"type":"template","id":tid,"attributes":{"name":name,"html":html}}}
    _req("PATCH", f"/templates/{tid}", json=body); return tid

def resolve_metric_id(name):
    for m in _req("GET", "/metrics")["data"]:
        if m["attributes"]["name"].lower() == name.lower(): return m["id"]
    raise LookupError(f"metric '{name}' not found (is Shopify connected?)")

def resolve_list_id(name):
    for l in _req("GET", "/lists")["data"]:
        if l["attributes"]["name"].lower() == name.lower(): return l["id"]
    raise LookupError(f"list '{name}' not found")

def resolve_segment_id(name):
    for s in _req("GET", "/segments")["data"]:
        if s["attributes"]["name"].lower() == name.lower(): return s["id"]
    raise LookupError(f"segment '{name}' not found")
