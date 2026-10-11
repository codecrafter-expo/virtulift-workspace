import os,sys,json
sys.path.insert(0, os.path.join(os.path.expanduser("~"),"OneDrive","Desktop","celeste-pdp-rebuild","tools"))
from shopify_api import gql
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
OUT=os.path.join(os.path.expanduser("~"),"OneDrive","Desktop","celeste-qty-break","audit","data","defects")
Q="""query($cursor:String){ products(first:150, after:$cursor){ pageInfo{hasNextPage endCursor}
 nodes{ legacyResourceId handle status metafields(first:150){ nodes{ namespace key value } } } } }"""
cur=None; vocab={}; labels={}; secs={}; fams={}
pairs={}
while True:
    d=gql(Q,{"cursor":cur})["products"]
    for p in d["nodes"]:
        mf={"%s.%s"%(n["namespace"],n["key"]):n["value"] for n in p["metafields"]["nodes"]}
        t=mf.get("custom.offer_type"); 
        if t: vocab[t]=vocab.get(t,0)+1
        l=mf.get("custom.offer_primary_label")
        if l: labels[l]=labels.get(l,0)+1
        s=mf.get("custom.offer_secondary_label")
        if s: secs[s]=secs.get(s,0)+1
        f=mf.get("custom.offer_family")
        if f: fams[f]=fams.get(f,0)+1
        if f and l: pairs.setdefault(f,{}).setdefault(l,0); pairs[f][l]+=1
    if not d["pageInfo"]["hasNextPage"]: break
    cur=d["pageInfo"]["endCursor"]
print("offer_type values:", json.dumps(vocab,indent=1))
print("offer_family values:", json.dumps(fams,indent=1))
print("offer_primary_label values:", json.dumps(labels,indent=1,ensure_ascii=False))
print("offer_secondary_label values:", json.dumps(secs,indent=1,ensure_ascii=False))
print("family -> primary_label:", json.dumps(pairs,indent=1,ensure_ascii=False))
json.dump({"offer_type":vocab,"offer_family":fams,"primary":labels,"secondary":secs,"family_label_pairs":pairs},
          open(os.path.join(OUT,"probe_offer_vocab.json"),"w",encoding="utf-8"),indent=1,ensure_ascii=False)
