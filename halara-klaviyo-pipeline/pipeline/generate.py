import yaml
from pipeline import claude

def load_spec(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)

def assert_offer_doctrine(spec):
    """Invariant: an email may carry an offer ONLY if explicitly sanctioned with
    `offer_ok: true` (welcome opt-in E1 + each flow's single last-chance email).
    Any other offer is an accidental mid-funnel discount and fails the build."""
    key = spec["flow"]["key"]
    for e in spec["emails"]:
        has_offer = e.get("offer") not in (None, "none")
        if has_offer and not e.get("offer_ok"):
            raise SystemExit(f"OFFER DOCTRINE VIOLATION: {key}:{e['id']} carries an offer without offer_ok.")
    print(f"[doctrine] {key}: OK")

def copy(email, flow):
    return claude.copy_for(email, flow)
