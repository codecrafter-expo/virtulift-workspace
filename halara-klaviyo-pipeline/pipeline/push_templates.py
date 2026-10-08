from pipeline import klaviyo, manifest

def template_name(flow_name, email):
    return f"{flow_name} · {email['id']}"

def upsert(flow_key, flow_name, email, html):
    name = template_name(flow_name, email)
    m = manifest.load()
    tid = m.get("templates", {}).get(name)
    if tid:
        try:
            klaviyo.update_template(tid, name, html)
        except Exception:
            # cached id is stale (e.g. seeded from another account) — create fresh and rebind
            tid = klaviyo.create_template(name, html)
            manifest.bind_template(name, tid)
    else:
        tid = klaviyo.create_template(name, html)
        manifest.bind_template(name, tid)
    manifest.bind_email(flow_key, email["id"], tid)
    return tid
