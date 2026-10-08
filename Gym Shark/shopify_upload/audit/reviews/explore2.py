import sys, json, collections, re, html
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Data, clean, one_line, iso
print(sys.version)
data = Data()
A = data.review_assignments()
# reply date formats
fm = collections.Counter()
for h,a,s,rv in A:
    for r in rv.get("ClientResponses") or []:
        fm[re.sub(r"\d","9",str(r.get("Date")))] += 1
        if iso(r.get("Date")) is None: print("UNPARSEABLE reply date", rv["Id"], r.get("Date"))
print(fm)
print("reply keys", collections.Counter(tuple(sorted(r.keys())) for h,a,s,rv in A for r in rv.get("ClientResponses") or []))
ex = next(rv for h,a,s,rv in A if rv.get("ClientResponses"))
print(json.dumps(ex["ClientResponses"], ensure_ascii=False)[:800])
multi = [rv for h,a,s,rv in A if len(rv.get("ClientResponses") or [])>1]
print("MULTI", json.dumps([ (m["Id"], m["ClientResponses"]) for m in multi], ensure_ascii=False)[:1500])
# submission time format
print(collections.Counter(re.sub(r"\d","9",str(rv.get("SubmissionTime"))) for h,a,s,rv in A))
# body changes by clean
diff = collections.Counter()
samples = {}
for h,a,s,rv in A:
    t = rv.get("ReviewText")
    if t is None: diff["none"] += 1; continue
    c = clean(t)
    if c != t:
        kind = []
        if html.unescape(t) != t: kind.append("unescape")
        if t != t.strip(): kind.append("strip")
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", t): kind.append("ctrl")
        diff[tuple(kind)] += 1
        samples.setdefault(tuple(kind), (rv["Id"], repr(t[:200])))
print("body clean diffs", diff, samples)
print("bodies with \r", sum(1 for h,a,s,rv in A if "\r" in (rv.get("ReviewText") or "")))
print("bodies with \n", sum(1 for h,a,s,rv in A if "\n" in (rv.get("ReviewText") or "")))
print("bodies with <tags", sum(1 for h,a,s,rv in A if re.search(r"<[a-zA-Z/]", rv.get("ReviewText") or "")))
print("title>250", sum(1 for h,a,s,rv in A if len(re.sub(r"\s+"," ",clean(rv.get("Title")) or ""))>250))
print("title whitespace collapse", sum(1 for h,a,s,rv in A if rv.get("Title") and one_line(rv.get("Title"),250)!=rv.get("Title")))
print("author>120", sum(1 for h,a,s,rv in A if len(clean(rv.get("UserNickname")) or "")>120), "loc>120", sum(1 for h,a,s,rv in A if len(clean(rv.get("UserLocation")) or "")>120))
print("null title", sum(1 for h,a,s,rv in A if not rv.get("Title")), "null body", sum(1 for h,a,s,rv in A if not rv.get("ReviewText")))
print("rating dist", collections.Counter(rv.get("Rating") for h,a,s,rv in A))
print("locale", collections.Counter(rv.get("ContentLocale") for h,a,s,rv in A))
print("rec", collections.Counter(rv.get("IsRecommended") for h,a,s,rv in A))
# context data label collisions
coll = 0
for h,a,s,rv in A:
    labels = [v.get("DimensionLabel") or k for k,v in (rv.get("ContextDataValues") or {}).items()]
    af = list((rv.get("AdditionalFields") or {}).keys())
    if len(set(labels)) != len(labels) or set(labels) & set(af): coll += 1
print("profile key collisions", coll)
print("CDV example", next((json.dumps(rv["ContextDataValues"],ensure_ascii=False)[:600] for h,a,s,rv in A if rv.get("ContextDataValues")), None))
print("AF example", next((json.dumps(rv["AdditionalFields"],ensure_ascii=False)[:600] for h,a,s,rv in A if rv.get("AdditionalFields")), None))
print("SR example", next((json.dumps(rv["SecondaryRatings"],ensure_ascii=False)[:600] for h,a,s,rv in A if rv.get("SecondaryRatings")), None))
print("Photo example", next((json.dumps(rv["Photos"],ensure_ascii=False)[:900] for h,a,s,rv in A if rv.get("Photos")), None))
print("photos w/o large/normal url", sum(1 for h,a,s,rv in A for ph in rv.get("Photos") or [] if not ((ph.get("Sizes") or {}).get("large") or (ph.get("Sizes") or {}).get("normal") or {}).get("Url")))
print("photos >128 lists", sum(1 for h,a,s,rv in A if len(rv.get("Photos") or [])>128))
# colour sku dupes
cs = collections.Counter((v or "").lower() for v in data.colour_sku.values())
print("dup colour skus among 169", [(k,n) for k,n in cs.items() if n>1])
# reviewed product url
cnt = collections.Counter()
for h,a,s,rv in A:
    f = {x["key"]:x["value"] for x in data.review_fields(rv,"X",a,s)}
    cnt["url" if f.get("reviewed_product_url") else "nourl"] += 1
print(cnt)
print("feedback counts non-int", sum(1 for h,a,s,rv in A if not isinstance(rv.get("TotalPositiveFeedbackCount"),int)))
