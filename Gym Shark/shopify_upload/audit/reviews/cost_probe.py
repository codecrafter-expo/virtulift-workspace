import sys, json
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Admin, load_env, DEFAULT_ENV
admin = Admin(*load_env(DEFAULT_ENV))
q = """query($c:String){ metaobjects(type:"gymshark_review", first:250, after:$c){ nodes{ id handle type updatedAt fields{ key value } } pageInfo{hasNextPage endCursor} } }"""
r = admin.s.post(admin.url, json={"query": q, "variables": {"c": None}}, timeout=120)
d = r.json()
print("errors", d.get("errors"))
print("cost", json.dumps(d.get("extensions")))
n = d["data"]["metaobjects"]["nodes"]
print(len(n), n[0]["handle"], n[0]["type"])
print(json.dumps(n[0], ensure_ascii=False)[:3000])
q2 = """{ metaobjectDefinitionByType(type:"gymshark_review"){ id type metaobjectsCount fieldDefinitions{ key type{name} required } } shop { myshopifyDomain primaryDomain{host} } }"""
print(json.dumps(admin.call(q2), ensure_ascii=False))
