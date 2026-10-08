"""Stage 5 — fully headless flow creation via the beta Flows API.
No UI step: authors definition from golden_flows/<flow>.definition.json, fills metric/list
+ template ids, POSTs (Draft), optionally sets live. Never deletes a LIVE flow."""
import os, json, time, requests
from pipeline import klaviyo, manifest
BASE = "https://a.klaviyo.com/api"

def _h():
    return {"Authorization": f"Klaviyo-API-Key {os.environ['KLAVIYO_API_KEY']}",
            "revision": "2024-10-15.pre",            # BETA
            "accept": "application/vnd.api+json",
            "content-type": "application/vnd.api+json"}

def load_def(flow_key):
    p = os.path.join(os.path.dirname(__file__), "..", "golden_flows", f"{flow_key}.definition.json")
    return json.load(open(p))

def fill(defn, flow_key, trigger, from_email, from_label, reply_to_email=None):
    s = json.dumps(defn)
    # Reply-to defaults to the sending address so replies never land in an unwatched mailbox.
    subs = {"FROM_EMAIL": from_email, "FROM_LABEL": from_label,
            "REPLY_TO_EMAIL": reply_to_email or from_email}
    ty = trigger["type"]
    if ty == "metric":
        subs["TRIGGER_METRIC_ID"]      = _safe(klaviyo.resolve_metric_id, trigger.get("metric_name",""))
        subs["PLACED_ORDER_METRIC_ID"] = _safe(klaviyo.resolve_metric_id, "Placed Order")
    elif ty == "list":
        subs["LIST_ID"] = _safe(klaviyo.resolve_list_id, trigger.get("list_name",""))
    elif ty == "segment":
        subs["SEGMENT_ID"] = _safe(klaviyo.resolve_segment_id, trigger.get("segment_name",""))
    elif ty == "date":
        pass  # date triggers carry no resolvable id
    for k, v in subs.items():
        if v: s = s.replace("{{%s}}" % k, v)
    for full, tid in (manifest.load().get("by_email") or {}).items():
        if full.startswith(flow_key + ":"):
            eid = full.split(":", 1)[1]
            s = s.replace("{{TPL:%s}}" % eid, tid)
    d = json.loads(s)
    return _strip_meta(d)

def _strip_meta(obj):
    """Remove documentation-only keys (prefixed with _) before POST."""
    if isinstance(obj, dict):
        return {k: _strip_meta(v) for k, v in obj.items() if not str(k).startswith("_")}
    if isinstance(obj, list):
        return [_strip_meta(x) for x in obj]
    return obj

def _safe(fn, arg):
    try: return fn(arg)
    except Exception as e: print(f"[resolve] {arg!r}: {e}"); return ""

def find_existing(name):
    r = requests.get(f"{BASE}/flows", headers=_h()); r.raise_for_status()
    for f in r.json()["data"]:
        if f["attributes"]["name"] == name:
            return f["id"], f["attributes"]["status"]
    return None, None

def delete(fid):
    requests.delete(f"{BASE}/flows/{fid}/", headers=_h()).raise_for_status()

def create(defn):
    r = requests.post(f"{BASE}/flows/", headers=_h(), data=json.dumps(defn))
    if r.status_code == 429:
        time.sleep(int(r.headers.get("Retry-After", 5))); return create(defn)
    r.raise_for_status(); return r.json()["data"]["id"]

def set_status(fid, status):
    body = {"data":{"type":"flow","id":fid,"attributes":{"status":status}}}
    requests.patch(f"{BASE}/flows/{fid}/", headers=_h(), data=json.dumps(body)).raise_for_status()

def assemble(flow_spec, set_live=False):
    flow = flow_spec["flow"]; key = flow["key"]; name = flow["name"]
    from_email = os.environ.get("HALARA_FROM_EMAIL", "Administrator@celestelamour.com")
    defn = fill(load_def(key), key, flow["trigger"],
                from_email,
                os.environ.get("HALARA_FROM_LABEL", "Celeste L'Amour"),
                os.environ.get("HALARA_REPLY_TO_EMAIL", from_email))
    fid, status = find_existing(name)
    if fid:
        if status and status.lower() == "live":
            raise RuntimeError(f"'{name}' is LIVE — refusing to auto-delete. Pause it first.")
        delete(fid)
    new_id = create(defn)                # Draft by default
    manifest.bind_flow(key, new_id)
    if set_live: set_status(new_id, "live")
    return new_id
