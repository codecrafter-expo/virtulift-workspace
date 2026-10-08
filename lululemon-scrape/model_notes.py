"""Write the per-colour model note metafield read by the PDP gallery.

The gallery reads product.metafields.custom.model_notes (JSON object keyed by the
colour option value) and swaps the bottom-right badge when a swatch is picked.
Every entry here comes from lululemon's own published modelInfo for the exact
styleColorId that colour's photos were sourced from - nothing is estimated.
Colours with no published data are OMITTED so they inherit the section default
rather than display a number we invented.

lululemon numeric size -> Celeste band: 0/2=XS, 4/6=S, 8/10=M, 12/14=L, 16=XL.
"""
import json, re, sys
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
ENV = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env")
cfg = {}
for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1); cfg[k.strip()] = v.strip().strip('"').strip("'")
GQL = f"https://{cfg['SHOPIFY_SHOP']}/admin/api/{cfg.get('SHOPIFY_API_VERSION','2024-10')}/graphql.json"
HDR = {"X-Shopify-Access-Token": cfg["SHOPIFY_ADMIN_TOKEN"], "Content-Type": "application/json"}
P = "gid://shopify/Product/7953126916147"

# Celeste colour -> (lululemon styleColorId the photos came from, that colourway's published modelInfo)
SOURCE = {
    "Carbon":              ("LW5JZ3S-077648", "Model is 5'9\" and wears a size 6"),
    "Deep Woodland Green": ("LW5IDCS-077066", "Model is 5'9\" and wears a size 6"),
    "Mood Indigo":         ("LW5CTAS-076950", "Model is 5'8\" and wears a size 6"),
    "Red Plum":            ("LW5JZ3S-077007", "Model is 5'9\" and wears a size 6"),
    "Aura Orange":         ("LW5IH1S-072757", "Model is 5'9\" and wears a size 6"),
    "Volcanic Ash":        ("LW5IDCS-030210", "Model is 5'9\" and wears a size 6"),
    "Evening Red":         ("LW5II6S-072756", "Model is 5'9\" and wears a size 6"),
    "Hot Fudge":           ("LW5CT3S-074110", "Model is 5'8\" and wears a size 6"),
    "Grass Grey Green":    ("LW5IDCS-072763", "Model is 5'9\" and wears a size 6"),
    "Night's Purple":      ("LW5IDCS-0554",   "Model is 5'9\" and wears a size 6"),
    "Vallarta Blue":       ("LW5IVBS-074056", "Model is 5'9\" and wears a size 6"),
    "Blue Flower Gray":    ("LW5IDCS-1179",   "Model is 5'10\" and wears a size S"),
    "Woodsmoke":           ("LW5IIJS-045797", "Model is 5'9\" and wears a size 6"),
    "Pink Power":          ("LW5JZXS-077584", "Model is 5'10\" and wears a size 6"),
    "Blackberry Cordial":  ("LW5DQ1S-071168", "Model is 5'11\" and wears a size 6"),
    "Dawn Brown":          ("LW5IH1S-027216", "Model is 5'10\" and wears a size 6"),
}
# No published modelInfo, and a vision check found the model matches none of the
# labelled sets (different faces; grey sweep vs white = separate shoot).
OMITTED = {
    "Black":       "LW5JHIS-0001 absent from lululemon's carousel; model matches no labelled set",
    "Silent Blue": "LW5CT3S-030210 description is empty on lululemon; model matches no labelled set",
}

BAND = [({0, 2}, "XS"), ({4, 6}, "S"), ({8, 10}, "M"), ({12, 14}, "L"), ({16}, "XL")]


def to_note(desc):
    h = re.search(r"(\d)'(\d{1,2})\"", desc)
    if not h:
        raise ValueError(f"no height in {desc!r}")
    height = f"{h.group(1)}'{h.group(2)}\""
    m = re.search(r"size\s+(\d{1,2}|X?S|M|X{0,2}L)\b", desc, re.I)
    if not m:
        raise ValueError(f"no size in {desc!r}")
    raw = m.group(1)
    if raw.isdigit():
        n = int(raw)
        size = next((lab for nums, lab in BAND if n in nums), None)
        if size is None:
            raise ValueError(f"size {n} outside the Celeste ladder")
    else:
        size = raw.upper()
    return f"Model is {height} | Size {size}."


def gql(q, v=None):
    r = requests.post(GQL, headers=HDR, json={"query": q, "variables": v or {}}, timeout=120)
    r.raise_for_status(); d = r.json()
    if "errors" in d:
        raise RuntimeError(json.dumps(d["errors"])[:400])
    return d["data"]


def main():
    apply = "--apply" in sys.argv
    colours = next(o["values"] for o in gql("""query($id:ID!){product(id:$id){options{name values}}}""",
                                           {"id": P})["product"]["options"] if "colo" in o["name"].lower())
    notes = {}
    print(f"{'Celeste colour':21} {'source styleColorId':20} {'lululemon published':38} -> badge")
    print("-" * 118)
    for c in colours:
        if c in SOURCE:
            sc, desc = SOURCE[c]
            note = to_note(desc)
            notes[c] = note
            print(f"{c:21} {sc:20} {desc:38} -> {note}")
        else:
            print(f"{c:21} {'-':20} {'(none published)':38} -> DEFAULT   [{OMITTED.get(c,'')}]")
    missing = [c for c in SOURCE if c not in colours]
    if missing:
        raise SystemExit(f"colour names not on the product: {missing}")
    print(f"\n{len(notes)}/{len(colours)} colours get a published note; {len(colours)-len(notes)} inherit the default")
    (ROOT / "MODEL_NOTES.json").write_text(json.dumps(notes, indent=1, ensure_ascii=False), encoding="utf-8")

    if not apply:
        print("\ndry run - pass --apply to write the metafield")
        return
    d = gql("""mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){
        metafields{namespace key type} userErrors{field message}}}""",
            {"m": [{"ownerId": P, "namespace": "custom", "key": "model_notes",
                    "type": "json", "value": json.dumps(notes, ensure_ascii=False)}]})["metafieldsSet"]
    if d["userErrors"]:
        raise SystemExit(f"write failed: {d['userErrors']}")
    print("wrote", d["metafields"])
    back = gql("""query($id:ID!){product(id:$id){status metafield(namespace:"custom",key:"model_notes"){type value}}}""",
               {"id": P})["product"]
    got = json.loads(back["metafield"]["value"])
    ok = got == notes and back["status"] == "DRAFT"
    print(f"read back: status={back['status']} type={back['metafield']['type']} entries={len(got)}")
    print("VERIFY:", "PASS - metafield matches and product still DRAFT" if ok else "FAIL")
    sys.exit(0 if ok else 1)


main()
