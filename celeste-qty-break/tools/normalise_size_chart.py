"""Normalise custom.pdp_size_chart_data into ONE canonical shape, whichever dialect it is in.

Two incompatible dialects ship on Celeste today:

  A "underscore"  pack + plus   lengths[].code '7/8_length' / 'full_length', 7 country ladders,
                                model_fit.title is an OBJECT {in, cm}
  B "bare"        flare + boot  lengths[].code '78' / 'full', 4 country ladders,
                                model_fit.title is a STRING, plus model_fit.models[] and
                                extra section-title keys (model_title, measure_title)

snippets/clx-pack-sizechart.liquid builds the SAME canonical object in Liquid and renders only
that. This module is the reference implementation: audit/gallery/qa_sizechart.py compares the
rendered DOM against the canonical shape computed here, so a divergence between the Liquid and
this file is a test failure rather than a silent wrong number.

    python tools/normalise_size_chart.py 7999863226419            # from Shopify, prints a summary
    python tools/normalise_size_chart.py 7999863226419 --json     # the canonical object
    python tools/normalise_size_chart.py --all --out audit/data/sizechart
    python tools/normalise_size_chart.py --file path/raw.json --lengths "7/8 Length,Full Length"

Nothing here writes to Shopify.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA = "clx-sizechart/1"

# The leg-silhouette products. The two UNLISTED pack COPIES are the pack pages; the other three are
# LIVE customer-facing PDPs and must never be written.
PRODUCTS = {
    "straight_pack": {"id": 7999863226419, "live": False},
    "plus_pack": {"id": 8003770712115, "live": False},
    "plus_donor": {"id": 7988999553075, "live": True},
    "flare": {"id": 7847409844275, "live": True},
    "bootcut": {"id": 7844806590515, "live": True},
}

MEASURE_BODY = ("waist", "hip")
MEASURE_PRODUCT = ("inseam", "outseam")
UNITS = ("in", "cm")


# --------------------------------------------------------------------------- helpers
def _s(v):
    """A trimmed string, or '' - never None, so nothing leaks into the DOM as the text "None"."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return ""
    if isinstance(v, (int, float)):
        return "%g" % v
    return str(v).strip()


def _pair(obj):
    """{"in": x, "cm": y} -> {"in": str, "cm": str}; a bare scalar becomes the IN value only."""
    if obj is None:
        return None
    if not isinstance(obj, dict):
        v = _s(obj)
        return {"in": v, "cm": ""} if v else None
    out = {u: _s(obj.get(u) if obj.get(u) is not None else obj.get(u.upper())) for u in UNITS}
    return out if (out["in"] or out["cm"]) else None


def dialect_of(raw):
    codes = [_s(l.get("code")) for l in (raw.get("lengths") or []) if isinstance(l, dict)]
    if any("_length" in c for c in codes):
        return "underscore"
    if codes:
        return "bare"
    return "none"


def _length_defs(raw):
    out = []
    for l in (raw.get("lengths") or []):
        if not isinstance(l, dict):
            continue
        code, label = _s(l.get("code")), _s(l.get("label"))
        if not code and not label:
            continue
        out.append({"code": code or label, "label": label or code})
    return out


def _rows(raw, section, keys):
    """One canonical row per size: its country ladder (body only) and a per-length-code bucket.

    A bucket with no usable value for ANY key is dropped, so "never render a row whose data is
    absent" is decidable in the renderer by asking whether by_length[code] exists. That is what
    keeps plus's 4X off the Full Length table - the metafield ships 4X/full_length as {}.
    """
    out = []
    for row in (raw.get(section) or []):
        if not isinstance(row, dict):
            continue
        size = _s(row.get("size"))
        if not size:
            continue
        measurements = row.get("measurements")
        measurements = measurements if isinstance(measurements, dict) else {}
        by_length = {}
        for code, bucket in measurements.items():
            if not isinstance(bucket, dict):
                continue
            vals = {}
            for k in keys:
                p = _pair(bucket.get(k))
                if p:
                    vals[k] = p
            if vals:
                by_length[_s(code)] = vals
        entry = {"size": size, "by_length": by_length}
        if section == "body_measurements":
            cs = row.get("country_sizes")
            entry["country"] = {_s(k): _s(v) for k, v in cs.items()} if isinstance(cs, dict) else {}
        out.append(entry)
    return out


def _model(raw):
    mf = raw.get("model_fit")
    if not isinstance(mf, dict):
        return None
    title = mf.get("title")
    if isinstance(title, dict):                      # dialect A
        line = {"in": _s(title.get("in")), "cm": _s(title.get("cm"))}
    else:                                            # dialect B: one string, used for both units
        t = _s(title)
        line = {"in": t, "cm": t}
    det = mf.get("details") if isinstance(mf.get("details"), dict) else {}
    pairs = []
    for key, label in (("bust", "Bust"), ("waist", "Waist"), ("hip", "Hip")):
        p = _pair(det.get(key))
        if p:
            pairs.append({"key": key, "label": label, "in": p["in"], "cm": p["cm"]})
    if not line["in"] and not line["cm"] and not pairs:
        return None
    return {"image": _s(mf.get("image")), "alt": _s(mf.get("image_alt")) or "Model fit",
            "line": line, "pairs": pairs, "size_worn": _s(det.get("size_worn"))}


def _measure(raw):
    hm = raw.get("how_to_measure")
    if not isinstance(hm, dict):
        return None

    def steps(lst):
        out = []
        for s in (lst or []):
            if not isinstance(s, dict):
                continue
            t, c = _s(s.get("title")), _s(s.get("copy") if s.get("copy") is not None else s.get("content"))
            if t or c:
                out.append({"n": len(out) + 1, "title": t, "copy": c})
        return out

    b, p = steps(hm.get("body_tips")), steps(hm.get("product_tips"))
    if not b and not p:
        return None
    return {"body_image": _s(hm.get("body_image")), "product_image": _s(hm.get("product_image")),
            "body_steps": b, "product_steps": p}


def _order_sizes(rows_body, rows_product, size_order):
    seen, out = set(), []
    for s in (size_order or []):
        s = _s(s)
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    for r in list(rows_body) + list(rows_product):
        if r["size"] not in seen:
            seen.add(r["size"])
            out.append(r["size"])
    present = set(r["size"] for r in rows_body) | set(r["size"] for r in rows_product)
    return [s for s in out if s in present]


def _norm_key(v):
    return _s(v).replace(" ", "_").replace("/", "_").lower()


# --------------------------------------------------------------------------- the canonical shape
def normalise(raw, sold_lengths=None, has_length_option=None, size_order=None, fit_matrix=None):
    """raw: the parsed custom.pdp_size_chart_data (either dialect).

    sold_lengths       the product's own Length option VALUES, in option order. The length pills are
                       rendered from these, never from raw["lengths"] - flare and bootcut declare
                       two lengths and sell neither choice.
    has_length_option  False -> no pills at all; the tables use raw["default_length"].
    fit_matrix         the Height x Weight matrix, with provenance. None -> the Size Guide section
                       must not render. Never synthesised here.
    """
    raw = raw or {}
    declared = _length_defs(raw)
    by_code = dict((d["code"], d) for d in declared)
    by_label = dict((d["label"], d) for d in declared)
    by_norm = dict((_norm_key(d["code"]), d) for d in declared)
    for d in declared:
        by_norm.setdefault(_norm_key(d["label"]), d)
    default_length = _s(raw.get("default_length")) or (declared[0]["code"] if declared else "")

    if has_length_option is None:
        has_length_option = bool(sold_lengths)
    lengths, unmatched = [], []
    if has_length_option:
        for v in (sold_lengths or []):
            v = _s(v)
            d = by_label.get(v) or by_code.get(v) or by_norm.get(_norm_key(v))
            if d:
                lengths.append({"code": d["code"], "label": v or d["label"]})
            else:
                unmatched.append(v)
    if not lengths:
        # no Length option (or none of its values matched a bucket): ONE untabbed bucket, no pills
        code = default_length or (declared[0]["code"] if declared else "")
        if code:
            lengths = [{"code": code, "label": by_code.get(code, {}).get("label", code)}]
        has_length_option = False
    codes = [l["code"] for l in lengths]
    if lengths and default_length not in codes:
        default_length = codes[0]

    body_rows = _rows(raw, "body_measurements", MEASURE_BODY)
    product_rows = _rows(raw, "product_measurements", MEASURE_PRODUCT)

    countries = []
    for c in (raw.get("countries") or []):
        if isinstance(c, dict) and _s(c.get("code")):
            countries.append({"code": _s(c["code"]),
                              "label": _s(c.get("label")) or (_s(c["code"]) + " SIZE")})
    default_country = _s(raw.get("default_country")) or (countries[0]["code"] if countries else "")
    if countries and default_country not in [c["code"] for c in countries]:
        default_country = countries[0]["code"]

    unit = (_s(raw.get("default_unit")) or "in").lower()
    canon = {
        "schema": SCHEMA,
        "dialect": dialect_of(raw),
        "title": _s(raw.get("title")) or "Size Chart",
        "units": list(UNITS),
        "default_unit": unit if unit in UNITS else "in",
        "countries": countries,
        "default_country": default_country,
        "lengths": lengths,
        "length_pills": bool(has_length_option) and len(lengths) > 1,
        "default_length": default_length,
        "unmatched_sold_lengths": unmatched,
        "sizes": _order_sizes(body_rows, product_rows, size_order),
        "body": {"title": _s(raw.get("body_title")) or "Body Measurements",
                 "note": _s(raw.get("body_note")), "rows": body_rows},
        "product": {"title": _s(raw.get("product_title")) or "Product Measurements",
                    "note": _s(raw.get("product_note")), "rows": product_rows},
        "model": _model(raw),
        "model_title": _s(raw.get("model_title")) or "Model Fit",
        "measure": _measure(raw),
        "measure_title": _s(raw.get("measure_title")) or "How To Measure",
        "fit_matrix": fit_matrix or None,
    }
    return canon


def visible_rows(canon, section, length_code):
    """The rows a correct renderer prints for one length - the "no empty row" contract."""
    rows = canon[section]["rows"]
    out = []
    for s in canon["sizes"]:
        for r in rows:
            if r["size"] == s and r["by_length"].get(length_code):
                out.append(r)
                break
    return out


def strip_values(canon, size, length_code):
    """What the measurement strip under the size chips should read for one size + Length value.

    The live strip is frozen on cfg.default_length, so Full Length prints the 7/8 inseam. This is
    the correct answer, derived from the ACTIVE Length option mapped onto the canonical code.
    """
    out = {}
    for sec, keys in (("body", MEASURE_BODY), ("product", MEASURE_PRODUCT)):
        for r in canon[sec]["rows"]:
            if r["size"] != size:
                continue
            bucket = r["by_length"].get(length_code) or {}
            for k in keys:
                if bucket.get(k):
                    out[k] = bucket[k]
    return out


def length_code_for(canon, option_value):
    """Map a Length OPTION VALUE ("Full Length") onto a canonical length code. Never hard-coded."""
    v = _s(option_value)
    for l in canon["lengths"]:
        if l["label"] == v or l["code"] == v or _norm_key(l["label"]) == _norm_key(v) or _norm_key(l["code"]) == _norm_key(v):
            return l["code"]
    return canon["default_length"]


# --------------------------------------------------------------------------- Shopify / CLI
def _gql():
    sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                    "celeste-pdp-rebuild", "tools"))
    from shopify_api import gql
    return gql


def from_shopify(pid):
    gql = _gql()
    q = """query($id:ID!){ product(id:$id){ id title handle status options{ name position values }
            metafields(namespace:"custom", first:60){ nodes{ key value } } } }"""
    p = gql(q, {"id": "gid://shopify/Product/%s" % pid})["product"]
    mf = dict((n["key"], n["value"]) for n in p["metafields"]["nodes"])
    raw = json.loads(mf["pdp_size_chart_data"]) if mf.get("pdp_size_chart_data") else {}
    length_opt = None
    for o in p["options"]:
        if _s(o["name"]).lower() == "length":
            length_opt = o
    try:
        size_order = json.loads(mf.get("pdp_size_order") or "[]")
    except Exception:
        size_order = []
    canon = normalise(raw, sold_lengths=(length_opt or {}).get("values"),
                      has_length_option=bool(length_opt), size_order=size_order,
                      fit_matrix=raw.get("fit_matrix"))
    canon["_product"] = {"id": p["id"], "handle": p["handle"], "title": p["title"],
                         "status": p["status"],
                         "length_option_values": (length_opt or {}).get("values")}
    return canon


def summary(canon):
    codes = [l["code"] for l in canon["lengths"]]
    out = ["dialect=%s  pills=%s  lengths=%s  default=%s"
           % (canon["dialect"], canon["length_pills"], codes, canon["default_length"]),
           "countries=%s default=%s  unit=%s"
           % ([c["code"] for c in canon["countries"]], canon["default_country"], canon["default_unit"]),
           "sizes=%s" % canon["sizes"],
           "fit_matrix=%s" % ("ABSENT - the Size Guide section must not render" if not canon["fit_matrix"]
                              else "present, source " + json.dumps(canon["fit_matrix"].get("source")))]
    for sec in ("body", "product"):
        for c in codes:
            out.append("  %-7s %-12s rows: %s" % (sec, c, [r["size"] for r in visible_rows(canon, sec, c)]))
    if canon["unmatched_sold_lengths"]:
        out.append("  WARNING sold Length values with no chart bucket: %s" % canon["unmatched_sold_lengths"])
    if not canon["model"]:
        out.append("  WARNING no model_fit - the Model Fit section will not render")
    if not canon["measure"]:
        out.append("  WARNING no how_to_measure - the How To Measure section will not render")
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    as_json = "--json" in args
    out_dir = args[args.index("--out") + 1] if "--out" in args else None

    if "--file" in args:
        raw = json.load(open(args[args.index("--file") + 1], encoding="utf-8"))
        sold = None
        if "--lengths" in args:
            sold = [x.strip() for x in args[args.index("--lengths") + 1].split(",") if x.strip()]
        canon = normalise(raw, sold_lengths=sold, has_length_option=bool(sold),
                          fit_matrix=raw.get("fit_matrix"))
        print(json.dumps(canon, indent=1, ensure_ascii=False) if as_json else summary(canon))
        return

    if "--all" in args:
        targets = sorted(PRODUCTS.items())
    else:
        pid = None
        for a in args:
            if a.isdigit():
                pid = a
        if not pid:
            raise SystemExit(__doc__)
        name = "product_%s" % pid
        for k, v in PRODUCTS.items():
            if str(v["id"]) == pid:
                name = k
        targets = [(name, {"id": int(pid)})]

    bundle = {}
    for name, meta in targets:
        canon = from_shopify(meta["id"])
        bundle[name] = canon
        if not as_json:
            print("=" * 78)
            print("%s  %s  (%s)" % (name, canon["_product"]["handle"], canon["_product"]["status"]))
            print(summary(canon))
        if out_dir:
            d = out_dir if os.path.isabs(out_dir) else os.path.join(ROOT, out_dir)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "canonical_%s.json" % name), "w", encoding="utf-8") as f:
                json.dump(canon, f, indent=1, ensure_ascii=False)
    if as_json:
        print(json.dumps(bundle if len(bundle) > 1 else list(bundle.values())[0],
                         indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
