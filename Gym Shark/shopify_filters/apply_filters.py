"""Apply APPROVED leggings filter values to celestelamour.com. DRY-RUN BY DEFAULT.

  python apply_filters.py                      # dry run of the Gymshark-mirror demo plan (no network)
  python apply_filters.py --plan planned_changes_standard.json   # dry run of the Shopify-standard profile
  python apply_filters.py --check-live         # dry run + read-only comparison with the live store
  python apply_filters.py --apply --confirm celestelamour.com --limit 1    # real write, one product first
  python apply_filters.py --rollback backups/backup_<timestamp>.json --confirm celestelamour.com

Credentials: env SHOPIFY_SHOP + SHOPIFY_ADMIN_TOKEN, or --env-file (default: ../../Claude Code/halara-pipeline/.env).
Values are never printed or written to disk. Needs scopes read/write_products and read/write_metaobjects.
Approvals come from Celeste_Leggings_Filters_DRAFT.xlsx: only rows with Approve = Yes are used.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = "celestelamour.com"
API_VERSION = "2026-07"
DEFAULT_ENV = os.path.normpath(os.path.join(HERE, "..", "..", "Claude Code", "halara-pipeline", ".env"))

Q_SHOP = "query { shop { name myshopifyDomain primaryDomain { host } } }"
Q_STATE = """query ProductFilterState($id: ID!) {
  product(id: $id) {
    id handle category { id fullName }
    metafields(first: 50, namespace: "shopify") { nodes { key type value } }
    lineStyle: metafield(namespace: "custom", key: "legging_style") { type value }
    benefits: metafield(namespace: "custom", key: "legging_benefits") { type value }
    productLine: metafield(namespace: "custom", key: "product_line") { type value }
    custom: metafields(first: 50, namespace: "custom") { nodes { key type value } }
  }
}"""
Q_DEFS = """query { metafieldDefinitions(first: 100, ownerType: PRODUCT, namespace: "shopify") { nodes { key type { name } } }
  custom: metafieldDefinitions(first: 100, ownerType: PRODUCT, namespace: "custom") { nodes { key type { name } } } }"""
M_CATEGORY = """mutation SetLeggingsCategory($product: ProductUpdateInput!) {
  productUpdate(product: $product) { product { id category { id fullName } } userErrors { field message } } }"""
M_UPSERT = """mutation UpsertCategoryValue($handle: MetaobjectHandleInput!, $metaobject: MetaobjectUpsertInput!) {
  metaobjectUpsert(handle: $handle, metaobject: $metaobject) { metaobject { id handle displayName } userErrors { field message code } } }"""
M_SET = """mutation SetFilterMetafields($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) { metafields { key namespace value } userErrors { field message code } } }"""
M_DEF = """mutation CreateCustomFilterDefinition($definition: MetafieldDefinitionInput!) {
  metafieldDefinitionCreate(definition: $definition) { createdDefinition { id namespace key type { name } } userErrors { field message code } } }"""
M_DELETE = """mutation DeleteFilterMetafields($metafields: [MetafieldIdentifierInput!]!) {
  metafieldsDelete(metafields: $metafields) { deletedMetafields { key namespace ownerId } userErrors { field message } } }"""


def load_env(path):
    shop, token = os.environ.get("SHOPIFY_SHOP"), os.environ.get("SHOPIFY_ADMIN_TOKEN")
    if (not shop or not token) and path and os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            m = re.match(r"\s*(SHOPIFY_SHOP|SHOPIFY_ADMIN_TOKEN)\s*=\s*(.+?)\s*$", line)
            if m:
                val = m.group(2).strip().strip('"').strip("'")
                if m.group(1) == "SHOPIFY_SHOP":
                    shop = shop or val
                else:
                    token = token or val
    if not shop or not token:
        sys.exit("Missing SHOPIFY_SHOP / SHOPIFY_ADMIN_TOKEN (set env vars or --env-file).")
    return shop, token


class Admin:
    def __init__(self, shop, token):
        host = shop if shop.endswith(".myshopify.com") else f"{shop}.myshopify.com"
        self.url = f"https://{host}/admin/api/{API_VERSION}/graphql.json"
        self.s = requests.Session()
        self.s.headers.update({"X-Shopify-Access-Token": token, "Content-Type": "application/json"})

    def call(self, query, variables=None):
        for attempt in range(6):
            r = self.s.post(self.url, json={"query": query, "variables": variables or {}}, timeout=60)
            if r.status_code == 429 or (r.ok and "THROTTLED" in r.text):
                time.sleep(2 ** attempt)
                continue
            r.raise_for_status()
            d = r.json()
            if d.get("errors"):
                raise RuntimeError(json.dumps(d["errors"])[:500])
            return d["data"]
        raise RuntimeError("throttled too many times")


def read_approvals(workbook):
    from openpyxl import load_workbook
    wb = load_workbook(workbook, read_only=True)

    def rows(name, key_col):
        it = wb[name].iter_rows(values_only=True)
        head = list(next(it))
        out = {}
        for r in it:
            rec = dict(zip(head, r))
            out[rec[key_col]] = rec
        return out
    prods = rows("Products", "Handle")
    cols = rows("Colour_Families", "Colour Name")
    approved_products = {h for h, r in prods.items() if str(r.get("Approve (Yes/No)") or "").strip().lower() == "yes"}
    approved_colours = {n: r["Colour Family"] for n, r in cols.items() if str(r.get("Approve (Yes/No)") or "").strip().lower() == "yes"}
    return approved_products, approved_colours


def build_operations(plan, approved_products, approved_colours, limit):
    source = {p["handle"]: p for p in json.load(open(os.path.join(HERE, "work", "celeste_leggings_products.json"), encoding="utf-8"))}
    mo_index = {(m["type"], m["label"]): m for m in plan["metaobjects_needed"]}
    ops = {"definitions": plan["custom_definitions_to_create"], "products": [], "skipped": [], "metaobjects": {}}
    for p in plan["products"]:
        if p["handle"] not in approved_products:
            ops["skipped"].append({"handle": p["handle"], "why": "not approved in workbook"})
            continue
        fields = []
        for mf in p["metafields"]:
            if mf["key"] == "color-pattern":
                names = source.get(p["handle"], {}).get("colours", [])
                unapproved = [n for n in names if n not in approved_colours]
                if unapproved:
                    ops["skipped"].append({"handle": p["handle"], "why": f"colour families withheld: {len(unapproved)} colour names not approved"})
                    continue
                label_map = plan.get("color_label_map") or {}
                fams = sorted({label_map.get(approved_colours[n], approved_colours[n]) for n in names})
                mf = {**mf, "labels": fams}
            if mf.get("labels"):
                for lab in mf["labels"]:
                    ops["metaobjects"][(f"shopify--{mf['key']}", lab)] = mo_index.get((f"shopify--{mf['key']}", lab)) or {
                        "type": f"shopify--{mf['key']}", "label": lab, "handle": re.sub(r"[^a-z0-9]+", "-", lab.lower()).strip("-")}
            fields.append(mf)
        ops["products"].append({**p, "metafields": fields})
        if limit and len(ops["products"]) >= limit:
            break
    return ops


def metaobject_fields(mo):
    if mo["type"] == "shopify--color-pattern":
        fields = [{"key": "label", "value": mo["label"]},
                  {"key": "color_taxonomy_reference", "value": json.dumps([mo["color_taxonomy_value_id"]])},
                  {"key": "pattern_taxonomy_reference", "value": mo["pattern_taxonomy_value_id"]}]
        if mo.get("color_hex"):
            fields.append({"key": "color", "value": mo["color_hex"]})
        return fields
    return [{"key": "label", "value": mo["label"]}, {"key": "taxonomy_reference", "value": mo["taxonomy_value_id"]}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--rollback")
    ap.add_argument("--confirm", default="")
    ap.add_argument("--check-live", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--env-file", default=DEFAULT_ENV)
    ap.add_argument("--workbook", default=os.path.join(HERE, "Celeste_Leggings_Filters_DRAFT.xlsx"))
    ap.add_argument("--plan", default=os.path.join(HERE, "planned_changes_mirror.json"))
    a = ap.parse_args()
    plan = json.load(open(a.plan if os.path.isabs(a.plan) else os.path.join(HERE, a.plan), encoding="utf-8"))

    if a.rollback:
        if a.confirm != STORE:
            sys.exit(f"Rollback needs --confirm {STORE}")
        admin = Admin(*load_env(a.env_file))
        backup = json.load(open(a.rollback, encoding="utf-8"))
        for b in backup["products"]:
            prev = b["before"]
            if prev["category"] != b.get("category_after"):
                admin.call(M_CATEGORY, {"product": {"id": b["id"], "category": (prev["category"] or {}).get("id")}})
            restore = [{"ownerId": b["id"], "namespace": m["namespace"], "key": m["key"], "type": m["type"], "value": m["value"]} for m in prev["metafields"]]
            added = [{"ownerId": b["id"], "namespace": k.split(".")[0], "key": k.split(".")[1]} for k in b["keys_written"]
                     if k not in {f"{m['namespace']}.{m['key']}" for m in prev["metafields"]}]
            if restore:
                admin.call(M_SET, {"metafields": restore})
            if added:
                admin.call(M_DELETE, {"metafields": added})
            print("restored", b["handle"])
        return

    approved_products, approved_colours = read_approvals(a.workbook)
    ops = build_operations(plan, approved_products, approved_colours, a.limit)
    preview = {"store": STORE, "mode": "APPLY" if a.apply else "DRY RUN", "profile": plan.get("profile"), "definitions_to_create": ops["definitions"],
               "metaobjects_to_upsert": [{"type": t, "label": l, "existing_id": (m or {}).get("existing_metaobject_id")} for (t, l), m in ops["metaobjects"].items()],
               "products": [{"handle": p["handle"], "set_category_to": plan["category"] if p["set_category"] else None,
                             "metafields": [{"key": f"{m['namespace']}.{m['key']}", "values": m.get("labels") or m.get("value")} for m in p["metafields"]]}
                            for p in ops["products"]], "skipped": ops["skipped"]}
    os.makedirs(os.path.join(HERE, "runs"), exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    with open(os.path.join(HERE, "runs", f"preview_{stamp}.json"), "w", encoding="utf-8") as f:
        json.dump(preview, f, ensure_ascii=False, indent=1)
    print(f"{preview['mode']}: {len(preview['products'])} products approved, {len(ops['skipped'])} skipped, "
          f"{len(preview['metaobjects_to_upsert'])} category values, {len(ops['definitions'])} new definitions -> runs/preview_{stamp}.json")

    if not a.apply and not a.check_live:
        print("Nothing was sent to Shopify. Review the preview, then re-run with --apply --confirm celestelamour.com --limit 1.")
        return
    admin = Admin(*load_env(a.env_file))
    shop = admin.call(Q_SHOP)["shop"]
    if STORE not in (shop["primaryDomain"]["host"], shop["myshopifyDomain"]):
        sys.exit(f"Connected store is {shop['primaryDomain']['host']} - refusing to continue.")
    before = {p["handle"]: admin.call(Q_STATE, {"id": p["id"]})["product"] for p in ops["products"]}
    if not a.apply:
        for p in ops["products"]:
            cur = before[p["handle"]]
            print(p["handle"], "| category now:", (cur["category"] or {}).get("fullName"), "| shopify filter keys set now:",
                  [m["key"] for m in cur["metafields"]["nodes"]])
        print("Read-only check finished. Nothing was written.")
        return
    if a.confirm != STORE:
        sys.exit(f"--apply needs --confirm {STORE}")
    if input(f"Type APPLY to write {len(ops['products'])} products on {STORE}: ").strip() != "APPLY":
        sys.exit("Cancelled.")

    backup = {"store": STORE, "created": stamp, "products": []}
    for p in ops["products"]:
        cur = before[p["handle"]]
        mfs = [{"namespace": "shopify", "key": m["key"], "type": m["type"], "value": m["value"]} for m in cur["metafields"]["nodes"]]
        written_custom = {m["key"] for m in p["metafields"] if m["namespace"] == "custom"}
        for m in cur["custom"]["nodes"]:
            if m["key"] in written_custom:
                mfs.append({"namespace": "custom", "key": m["key"], "type": m["type"], "value": m["value"]})
        backup["products"].append({"id": p["id"], "handle": p["handle"], "before": {"category": cur["category"], "metafields": mfs},
                                   "category_after": {"id": plan["category_id"]} if p["set_category"] else cur["category"],
                                   "keys_written": [f"{m['namespace']}.{m['key']}" for m in p["metafields"]]})
    os.makedirs(os.path.join(HERE, "backups"), exist_ok=True)
    bpath = os.path.join(HERE, "backups", f"backup_{stamp}.json")
    with open(bpath, "w", encoding="utf-8") as f:
        json.dump(backup, f, ensure_ascii=False, indent=1)
    print("backup written:", bpath)

    defs = admin.call(Q_DEFS)
    have_custom = {n["key"] for n in defs["custom"]["nodes"]}
    for d in ops["definitions"]:
        if d["key"] not in have_custom:
            out = admin.call(M_DEF, {"definition": d})["metafieldDefinitionCreate"]
            if out["userErrors"]:
                sys.exit(f"definition {d['key']}: {out['userErrors']}")
    for p in ops["products"]:
        if p["set_category"]:
            out = admin.call(M_CATEGORY, {"product": {"id": p["id"], "category": plan["category_id"]}})["productUpdate"]
            if out["userErrors"]:
                sys.exit(f"category {p['handle']}: {out['userErrors']}")
    have_std = {n["key"] for n in admin.call(Q_DEFS)["metafieldDefinitions"]["nodes"]}
    ids = {}
    for (typ, label), mo in ops["metaobjects"].items():
        key = typ.replace("shopify--", "")
        if key not in have_std:
            print(f"WARNING: shopify.{key} is not enabled after setting the category - values for it are skipped")
            continue
        if mo.get("existing_metaobject_id"):
            ids[(typ, label)] = mo["existing_metaobject_id"]
            continue
        out = admin.call(M_UPSERT, {"handle": {"type": typ, "handle": mo["handle"]}, "metaobject": {"fields": metaobject_fields(mo)}})["metaobjectUpsert"]
        if out["userErrors"]:
            sys.exit(f"metaobject {typ}/{label}: {out['userErrors']}")
        ids[(typ, label)] = out["metaobject"]["id"]
    batch = []
    for p in ops["products"]:
        for m in p["metafields"]:
            if m.get("labels") is not None:
                refs = [ids[(f"shopify--{m['key']}", lab)] for lab in m["labels"] if (f"shopify--{m['key']}", lab) in ids]
                if refs:
                    batch.append({"ownerId": p["id"], "namespace": "shopify", "key": m["key"], "type": m["type"], "value": json.dumps(refs)})
            else:
                val = m["value"]
                batch.append({"ownerId": p["id"], "namespace": m["namespace"], "key": m["key"], "type": m["type"],
                              "value": json.dumps(val if isinstance(val, list) else [val]) if m["type"].startswith("list.") else str(val)})
    for i in range(0, len(batch), 25):
        out = admin.call(M_SET, {"metafields": batch[i:i + 25]})["metafieldsSet"]
        if out["userErrors"]:
            sys.exit(f"metafieldsSet: {out['userErrors']} (restore with --rollback {bpath})")
    bad = []
    for p in ops["products"]:
        after = admin.call(Q_STATE, {"id": p["id"]})["product"]
        keys = {m["key"] for m in after["metafields"]["nodes"]}
        missing = [m["key"] for m in p["metafields"] if m["namespace"] == "shopify" and m["key"] not in keys]
        if missing:
            bad.append((p["handle"], missing))
    print(f"applied {len(ops['products'])} products; read-back problems: {bad or 'none'}; rollback file: {bpath}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
