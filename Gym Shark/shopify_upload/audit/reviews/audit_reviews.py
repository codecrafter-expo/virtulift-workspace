"""READ-ONLY audit of gymshark_review metaobjects + product review lists. Queries only, no mutations."""
import sys, json, random, re, html, datetime as dt, collections, os
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Admin, load_env, DEFAULT_ENV, Data, REVIEW_FIELDS, STATE_PATH

OUT = os.path.dirname(os.path.abspath(__file__))
admin = Admin(*load_env(DEFAULT_ENV)); data = Data()
state = json.load(open(STATE_PATH, encoding='utf-8'))
A = data.review_assignments()
by_id = {a[3]["Id"]: a for a in A}
FTYPE = {k: t for k, t, _n, _r in REVIEW_FIELDS}

for q in ["mutation", "Set(", "Update(", "Delete(", "Upsert(", "publish"]:
    pass  # all queries below are plain `query`/`{}` reads


def norm(key, v):
    if v is None or v == "":
        return None
    t = FTYPE.get(key)
    if t == "date_time":
        d = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return d.astimezone(dt.timezone.utc).isoformat()
    if t in ("json", "list.url"):
        return json.loads(v)
    if t == "number_integer":
        return int(v)
    return v


def expected_fields(rid):
    h, assignment, style, rv = by_id[rid]
    return {f["key"]: f["value"] for f in data.review_fields(rv, state["products"][h], assignment, style)}


def compare(rid, store_fields):
    """store_fields: dict key->value from store. returns list of (field, store, expected)."""
    exp = expected_fields(rid)
    out = []
    for k, _t, _n, _r in REVIEW_FIELDS:
        s, e = norm(k, store_fields.get(k)), norm(k, exp.get(k))
        if s != e:
            out.append((k, store_fields.get(k), exp.get(k)))
    extra = set(store_fields) - set(FTYPE)
    for k in extra:
        out.append((k, store_fields[k], "<not a defined field>"))
    return out


def utc(v):
    return norm("submitted_at", v)


# ------------------------------------------------------------ independent derivation from raw (sample only)
lead = {}
for p in sorted(data.products, key=lambda x: (x.get("position") is None, x.get("position") or 0, (x.get("sort_positions") or {}).get("highest_discount") or 0)):
    lead.setdefault(p["algolia_record"].get("sku"), p["algolia_record"]["handle"])
colour_of_handle = {}
for p in data.products:
    sz = p["algolia_record"].get("availableSizes") or []
    colour_of_handle[p["algolia_record"]["handle"]] = {s["sku"].rsplit("-", 1)[0].lower() for s in sz if s.get("sku")}


def raw_checks(rid, sf, store_product_handle):
    h, assignment, style, rv = by_id[rid]
    issues = []
    def chk(field, store, expected):
        if store != expected:
            issues.append((field, store, expected))
    chk("rating(raw)", int(sf.get("rating")) if sf.get("rating") else None, rv.get("Rating"))
    raw_body = rv.get("ReviewText")
    chk("body(raw exact)", sf.get("body"), raw_body.strip() if raw_body else None)
    raw_title = rv.get("Title")
    chk("title(raw ws-collapsed)", sf.get("title"), re.sub(r"\s+", " ", raw_title).strip() if raw_title else None)
    chk("author(raw)", sf.get("author"), rv.get("UserNickname") or None)
    chk("location(raw)", sf.get("location"), rv.get("UserLocation") or None)
    chk("submitted_at(raw)", utc(sf.get("submitted_at")), utc(rv.get("SubmissionTime")))
    rec = rv.get("IsRecommended")
    chk("recommends(raw)", sf.get("recommends"), {True: "Yes", False: "No"}.get(rec, "Not answered"))
    chk("reviewed_colour_sku(raw)", sf.get("reviewed_colour_sku"), rv.get("ProductId"))
    chk("style_sku(raw family)", sf.get("style_sku"), style)
    chk("language(raw)", sf.get("language"), rv.get("ContentLocale"))
    chk("helpful_yes(raw)", int(sf.get("helpful_yes") or 0), rv.get("TotalPositiveFeedbackCount") or 0)
    chk("helpful_no(raw)", int(sf.get("helpful_no") or 0), rv.get("TotalNegativeFeedbackCount") or 0)
    raw_photos = [(ph["Sizes"].get("large") or ph["Sizes"].get("normal"))["Url"] for ph in rv.get("Photos") or []]
    chk("photos(raw)", json.loads(sf["photos"]) if sf.get("photos") else [], raw_photos)
    resp = rv.get("ClientResponses") or []
    chk("gymshark_reply(raw)", sf.get("gymshark_reply"), "\n".join(r["Response"] for r in resp).strip() or None)
    chk("gymshark_reply_date(raw)", utc(sf.get("gymshark_reply_date")), utc(resp[0]["Date"]) if resp else None)
    sub = {k: {"value": v.get("Value"), "label": v.get("ValueLabel"), "scale": v.get("ValueRange"), "name": v.get("Label")} for k, v in (rv.get("SecondaryRatings") or {}).items()}
    chk("sub_ratings(raw)", json.loads(sf["sub_ratings"]) if sf.get("sub_ratings") else {}, sub)
    prof_keys = {(v.get("DimensionLabel") or k) for k, v in (rv.get("ContextDataValues") or {}).items()} | set((rv.get("AdditionalFields") or {}).keys())
    sp = json.loads(sf["reviewer_profile"]) if sf.get("reviewer_profile") else {}
    chk("reviewer_profile keys(raw)", sorted(sp.keys()), sorted(prof_keys))
    for k, v in (rv.get("ContextDataValues") or {}).items():
        chk(f"reviewer_profile[{v.get('DimensionLabel') or k}](raw)", sp.get(v.get("DimensionLabel") or k), v.get("ValueLabel") or v.get("Value"))
    for k, v in (rv.get("AdditionalFields") or {}).items():
        chk(f"reviewer_profile[{k}](raw)", sp.get(k), v.get("Value") if isinstance(v, dict) else v)
    # product reference = state product for the assigned handle, and that product's handle on the store
    chk("product(state id)", sf.get("product"), state["products"].get(h))
    chk("product(store handle)", store_product_handle, h)
    pid = (rv.get("ProductId") or "").lower()
    if assignment == "exact colour":
        chk("assignment(exact colour belongs to product)", pid in colour_of_handle.get(h, set()), True)
    else:
        chk("assignment(style: colour not among 169)", any(pid in s for s in colour_of_handle.values()), False)
        chk("assignment(style lead product)", h, lead.get(style))
    chk("assignment(field)", sf.get("assignment"), assignment)
    return issues


# ------------------------------------------------------------ pick sample (seeded)
rng = random.Random(20260915)
pool = list(A)
sel = collections.OrderedDict()
def take(cands, n, tag):
    cands = [a for a in cands if a[3]["Id"] not in sel]
    for a in rng.sample(cands, min(n, len(cands))):
        sel[a[3]["Id"]] = tag
take([a for a in A if a[3].get("Photos")], 10, "photos")
take([a for a in A if a[3].get("ClientResponses")], 10, "reply")
take([a for a in A if a[1] != "exact colour"], 10, "style-assigned")
big = [h for h, n in collections.Counter(a[0] for a in A).items() if n > 1024]
for h in big:
    lst = [a for a in A if a[0] == h]
    take(lst[:1024], 3, f"big-first1024:{h}")
    take(lst[1024:], 4, f"big-reviews_more:{h}")
take([a for a in A if len(a[3].get("ClientResponses") or []) > 1], 1, "multi-reply")
take([a for a in A if "\r" in (a[3].get("ReviewText") or "")], 2, "body-has-CR")
take([a for a in A if not a[3].get("ReviewText")], 1, "no-body")
take([a for a in A if not a[3].get("Title")], 1, "no-title")
take([a for a in A if a[3].get("SecondaryRatings") and a[3].get("ContextDataValues")], 2, "subratings+profile")
take(pool, max(0, 60 - len(sel)), "random")
print("sample size", len(sel), collections.Counter(v.split(":")[0] for v in sel.values()))

Q_MO = """query($id: ID!) { metaobject(id: $id) { id handle type fields { key value type reference { ... on Product { id handle } } } } }"""
sample_results = []
sample_issues = []
for rid, tag in sel.items():
    mo_id, h_state = state["reviews"][rid]
    h = by_id[rid][0]
    if h_state != h:
        sample_issues.append({"review_id": rid, "field": "state handle", "store": h_state, "expected": h})
    mo = admin.call(Q_MO, {"id": mo_id})["metaobject"]
    if not mo:
        sample_issues.append({"review_id": rid, "field": "metaobject", "store": None, "expected": mo_id}); continue
    sf = {f["key"]: f["value"] for f in mo["fields"]}
    ref = next((f.get("reference") for f in mo["fields"] if f["key"] == "product"), None) or {}
    if mo["type"] != "gymshark_review":
        sample_issues.append({"review_id": rid, "field": "type", "store": mo["type"], "expected": "gymshark_review"})
    if mo["handle"] != f"gs-review-{rid}":
        sample_issues.append({"review_id": rid, "field": "handle", "store": mo["handle"], "expected": f"gs-review-{rid}"})
    for k, s, e in compare(rid, sf):
        sample_issues.append({"review_id": rid, "tag": tag, "field": k, "store": s, "expected(review_fields)": e})
    for k, s, e in raw_checks(rid, sf, ref.get("handle")):
        sample_issues.append({"review_id": rid, "tag": tag, "field": k, "store": s, "expected(raw)": e})
    sample_results.append({"review_id": rid, "tag": tag, "metaobject": mo_id, "handle": h})
print("sample issues", len(sample_issues))
for x in sample_issues[:80]:
    print(json.dumps(x, ensure_ascii=False)[:700])

# ------------------------------------------------------------ full sweep of all gymshark_review metaobjects
Q_ALL = """query($c: String) { metaobjects(type: "gymshark_review", first: 250, after: $c) { nodes { id handle fields { key value } } pageInfo { hasNextPage endCursor } } }"""
allmo, c = [], None
while True:
    d = admin.call(Q_ALL, {"c": c})["metaobjects"]
    allmo += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    c = d["pageInfo"]["endCursor"]
cnt = admin.call("""{ metaobjectDefinitionByType(type: "gymshark_review") { metaobjectsCount } }""")["metaobjectDefinitionByType"]["metaobjectsCount"]
print("paginated metaobjects", len(allmo), "metaobjectsCount", cnt, "expected", len(A))
store_by_id = {m["id"]: m for m in allmo}
state_mo = {v[0]: k for k, v in state["reviews"].items()}
print("dup ids in pagination", len(allmo) - len(store_by_id))
print("store ids not in state", len(set(store_by_id) - set(state_mo)), list(set(store_by_id) - set(state_mo))[:5])
print("state ids not on store", len(set(state_mo) - set(store_by_id)), list(set(state_mo) - set(store_by_id))[:5])
print("state reviews missing from assignments", len(set(state["reviews"]) - set(by_id)), "assignments missing from state", len(set(by_id) - set(state["reviews"])))
handle_counter = collections.Counter(m["handle"] for m in allmo)
print("dup handles", [h for h, n in handle_counter.items() if n > 1][:5])
full_issues = collections.defaultdict(list)
for mid, rid in state_mo.items():
    m = store_by_id.get(mid)
    if not m:
        continue
    if m["handle"] != f"gs-review-{rid}":
        full_issues["handle"].append((rid, m["handle"]))
    if by_id[rid][0] != state["reviews"][rid][1]:
        full_issues["state_handle"].append((rid, state["reviews"][rid][1], by_id[rid][0]))
    sf = {f["key"]: f["value"] for f in m["fields"]}
    for k, s, e in compare(rid, sf):
        full_issues[k].append((rid, s, e))
print("full-sweep field mismatch counts", {k: len(v) for k, v in full_issues.items()})
for k, v in full_issues.items():
    for x in v[:4]:
        print(" ", k, json.dumps(x, ensure_ascii=False)[:600])

# ------------------------------------------------------------ product review lists
Q_P = """query($ids: [ID!]!) { nodes(ids: $ids) { ... on Product { id handle tags
  reviews: metafield(namespace: "gymshark", key: "reviews") { type jsonValue }
  reviewsMore: metafield(namespace: "gymshark", key: "reviews_more") { type jsonValue } } } }"""
pids = list(state["products"].items())
prod_nodes = {}
for i in range(0, len(pids), 20):
    for n in admin.call(Q_P, {"ids": [x[1] for x in pids[i:i + 20]]})["nodes"]:
        if n:
            prod_nodes[n["id"]] = n
exp_per = collections.defaultdict(list)
for h, _a, _s, rv in A:
    exp_per[h].append(state["reviews"][rv["Id"]][0])
list_issues = []
owner = collections.defaultdict(list)
for h, pid in pids:
    n = prod_nodes.get(pid)
    if not n:
        list_issues.append((h, "product missing on store", pid)); continue
    if n["handle"] != h:
        list_issues.append((h, "handle mismatch", n["handle"]))
    r1 = (n["reviews"] or {}).get("jsonValue") or []
    r2 = (n["reviewsMore"] or {}).get("jsonValue") or []
    got = r1 + r2
    exp = exp_per.get(h, [])
    if len(got) != len(exp):
        list_issues.append((h, "length", len(got), len(exp)))
    if got != exp:
        if set(got) == set(exp):
            list_issues.append((h, "order differs from expected newest-first", None))
        else:
            list_issues.append((h, "membership differs", len(set(got) - set(exp)), len(set(exp) - set(got))))
    if len(r1) > 1024 or (r2 and len(r1) != 1024):
        list_issues.append((h, "split", len(r1), len(r2)))
    if (len(exp) > 1024) != bool(r2):
        list_issues.append((h, "reviews_more presence", len(r2), len(exp)))
    if len(got) != len(set(got)):
        list_issues.append((h, "duplicate ids within product", len(got) - len(set(got))))
    times = [utc(by_id[state_mo[m]][3]["SubmissionTime"]) if m in state_mo else None for m in got]
    if any(t is None for t in times):
        list_issues.append((h, "unknown metaobject ids in list", sum(t is None for t in times)))
    elif any(times[i] < times[i + 1] for i in range(len(times) - 1)):
        list_issues.append((h, "not newest-first", next(i for i in range(len(times) - 1) if times[i] < times[i + 1])))
    for m in set(got):
        owner[m].append(h)
    # each linked review's product field points back to this product
    for m in got:
        sm = store_by_id.get(m)
        if sm:
            pf = next((f["value"] for f in sm["fields"] if f["key"] == "product"), None)
            if pf != pid:
                list_issues.append((h, "linked review product field points elsewhere", state_mo.get(m), pf))
multi_owner = {m: hs for m, hs in owner.items() if len(hs) > 1}
unlinked = set(state_mo) - set(owner)
print("products checked", len(prod_nodes), "with reviews", sum(1 for h, _ in pids if exp_per.get(h)))
print("list issues", len(list_issues))
for x in list_issues[:40]:
    print(" ", json.dumps(x, ensure_ascii=False)[:400])
print("metaobject ids on >1 product", len(multi_owner), list(multi_owner.items())[:3])
print("state review metaobjects not linked from any product", len(unlinked))
print("total linked", sum(len(v) for v in owner.values()))
print("reviews_more products", [(h, len((prod_nodes[pid]["reviewsMore"] or {}).get("jsonValue") or [])) for h, pid in pids if prod_nodes.get(pid, {}).get("reviewsMore")])
json.dump({"sample": sample_results, "sample_issues": sample_issues, "full_issue_counts": {k: len(v) for k, v in full_issues.items()},
           "full_issues_head": {k: v[:50] for k, v in full_issues.items()}, "list_issues": list_issues,
           "paginated": len(allmo), "metaobjectsCount": cnt}, open(os.path.join(OUT, "audit_result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
