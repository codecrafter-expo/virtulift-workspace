"""Derive golden_flows/<key>.definition.json from flows/<key>.yaml.
Definitions become a build artifact: add a flow = add a YAML, run this.
Email content stays in templates; here we only author structure
(triggers, time-delays, send-email actions with {{TPL:<id>}} slots)."""
import glob, json, os, yaml

UNIT = {"m": "minutes", "h": "hours", "d": "days"}

def parse_delay(s):
    s = str(s).strip(); return UNIT[s[-1]], int(s[:-1])

def trigger_block(t):
    ty = t["type"]
    if ty == "metric":
        return {"type": "metric", "id": "{{TRIGGER_METRIC_ID}}", "trigger_filter": None}
    if ty == "list":
        return {"type": "list", "id": "{{LIST_ID}}"}
    if ty == "segment":
        return {"type": "segment", "id": "{{SEGMENT_ID}}"}
    if ty == "date":
        return {"_note": "date-trigger schema is under-documented; confirm keys vs Flows Postman on first run",
                "type": "date", "date_property": t.get("date_property", "birthday"),
                "timezone": "account", "recurring": True,
                "trigger_window": {"unit": "days", "value": t.get("days_before", 0)}}
    raise ValueError(f"unknown trigger type: {ty}")

NO_ORDER = {
    "condition_groups": [{"conditions": [{
        "type": "profile-metric", "metric_id": "{{PLACED_ORDER_METRIC_ID}}", "measurement": "count",
        "measurement_filter": {"type": "numeric", "operator": "equals", "value": 0},
        "timeframe_filter": {"type": "date", "operator": "flow-start"},
        "metric_filters": None}]}]}

def delay_action(tid, nxt, unit, val):
    return {"temporary_id": tid, "type": "time-delay", "links": {"next": nxt},
            "data": {"unit": unit, "value": val, "secondary_value": 0, "timezone": "profile",
                     "delay_until_time": None, "delay_until_weekdays": None}}

def email_action(tid, nxt, eid, name, subj, prev):
    return {"temporary_id": tid, "type": "send-email", "links": {"next": nxt},
            "data": {"status": "draft", "message": {
                "name": name, "subject_line": subj, "preview_text": prev,
                "template_id": "{{TPL:%s}}" % eid,
                "from_email": "{{FROM_EMAIL}}", "from_label": "{{FROM_LABEL}}",
                "reply_to_email": "{{REPLY_TO_EMAIL}}", "cc_email": None, "bcc_email": None,
                "smart_sending_enabled": True, "transactional": False,
                "add_tracking_params": True, "custom_tracking_params": None,
                "additional_filters": None}}}

def build(spec):
    flow = spec["flow"]; emails = spec["emails"]
    actions, prev_link = [], None
    # forward-reference ids: delays d1.., emails e1..
    seq = []
    for i, e in enumerate(emails, 1):
        unit, val = parse_delay(e["delay"])
        if val > 0:
            seq.append(("delay", f"d{i}", unit, val))
        seq.append(("email", f"e{i}", e))
    # link them
    for idx, node in enumerate(seq):
        nxt = seq[idx + 1][1] if idx + 1 < len(seq) else None
        if node[0] == "delay":
            actions.append(delay_action(node[1], nxt, node[2], node[3]))
        else:
            e = node[2]
            actions.append(email_action(node[1], nxt, e["id"], e["id"].upper().replace("_", " · "),
                                        e["subject_variants"][0], e["preview"]))
    entry = seq[0][1]
    pfilter = NO_ORDER if flow.get("suppress_if_converted") else None
    return {"data": {"type": "flow", "attributes": {"name": flow["name"], "definition": {
        "triggers": [trigger_block(flow["trigger"])], "profile_filter": pfilter,
        "actions": actions, "entry_action_id": entry}}}}

def main():
    base = os.path.join(os.path.dirname(__file__), "..")
    for f in sorted(glob.glob(os.path.join(base, "flows", "*.yaml"))):
        spec = yaml.safe_load(open(f, encoding="utf-8"))
        key = spec["flow"]["key"]
        out = os.path.join(base, "golden_flows", f"{key}.definition.json")
        json.dump(build(spec), open(out, "w"), indent=2)
        print(f"[def] {key} -> {out}")

if __name__ == "__main__":
    main()
