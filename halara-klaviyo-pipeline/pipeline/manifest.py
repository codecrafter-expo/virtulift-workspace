import json, os
PATH = os.path.join(os.path.dirname(__file__), "..", "manifest.json")

def load():
    with open(PATH) as f: return json.load(f)

def save(m):
    with open(PATH, "w") as f: json.dump(m, f, indent=2)

def bind_template(name, tid):
    m = load(); m.setdefault("templates", {})[name] = tid; save(m); return tid

def bind_email(flow, email_id, tid):
    m = load(); m.setdefault("by_email", {})[f"{flow}:{email_id}"] = tid; save(m)

def template_for(flow, email_id):
    return load().get("by_email", {}).get(f"{flow}:{email_id}")

def bind_flow(flow, fid):
    m = load(); m.setdefault("flows", {})[flow] = fid; save(m)
