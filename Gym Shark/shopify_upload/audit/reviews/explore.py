import sys, json, collections
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Data
data = Data()
A = data.review_assignments()
print("assignments", len(A))
per = collections.Counter(a[0] for a in A)
print("products with reviews", len(per), "max", per.most_common(5))
print("style-assigned", sum(1 for a in A if a[1] != "exact colour"))
print("photos", sum(1 for a in A if a[3].get("Photos")))
print("replies", sum(1 for a in A if a[3].get("ClientResponses")))
print("multi replies", sum(1 for a in A if len(a[3].get("ClientResponses") or [])>1))
print("None handles", sum(1 for a in A if a[0] is None))
# family totals raw
tot = sum(len(f["Results"]) for f in data.reviews)
ids = [rv["Id"] for f in data.reviews for rv in f["Results"]]
print("raw results", tot, "unique", len(set(ids)))
print("families", len(data.reviews), [ (f["family"], f.get("TotalResults"), len(f["Results"])) for f in data.reviews][:50])
rv = A[0][3]
print(json.dumps({k: (v if k not in ("ReviewText",) else v[:50]) for k,v in rv.items()}, ensure_ascii=False, indent=0)[:4000])
# dupes submission time ties
st = collections.Counter((a[0], a[3].get("SubmissionTime")) for a in A)
print("tie submission times on same product", sum(1 for k,v in st.items() if v>1))
print("missing SubmissionTime", sum(1 for a in A if not a[3].get("SubmissionTime")))
print("bv catalog size", len(data.bv_catalog), "page_status", len(data.page_status))
