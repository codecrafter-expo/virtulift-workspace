import json, time, sys, datetime as dt
from pathlib import Path
import requests
ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline"); OUT = Path(__file__).parent
env={}
for line in (ROOT/".env").read_text(encoding="utf-8-sig").splitlines():
    line=line.strip()
    if not line or line.startswith("#") or "=" not in line: continue
    k,v=line.split("=",1); env[k.strip()]=v.strip().strip('"').strip("'")
TOKEN=env["META_ACCESS_TOKEN"]; ACCT=env["META_AD_ACCOUNT_ID"]
if not ACCT.startswith("act_"): ACCT="act_"+ACCT
VER=env.get("GRAPH_VERSION","v21.0"); BASE=f"https://graph.facebook.com/{VER}"
def paged(path, **params):
    rows=[]; params["access_token"]=TOKEN; url=f"{BASE}/{path}"
    while url:
        r=None
        for a in range(6):
            r=requests.get(url,params=params,timeout=300)
            if r.status_code==200: break
            time.sleep(8*(a+1))
        if r is None or r.status_code!=200:
            print("  fail",r.status_code if r else '?',file=sys.stderr); return rows
        j=r.json(); rows.extend(j.get("data",[])); url=j.get("paging",{}).get("next"); params=None
        if url: time.sleep(1)
    return rows
out=[]
cur=dt.date(2025,12,1); end=dt.date(2026,10,14)
while cur<=end:
    nxt=min((cur.replace(day=28)+dt.timedelta(days=4)).replace(day=1)-dt.timedelta(days=1), end)
    print(f"{cur}..{nxt}",file=sys.stderr)
    rows=paged(f"{ACCT}/insights",level="ad",fields="ad_id,spend,impressions",
        time_range=json.dumps({"since":cur.isoformat(),"until":nxt.isoformat()}),limit=500,time_increment=1)
    print("  ",len(rows),file=sys.stderr); out.extend(rows)
    cur=nxt+dt.timedelta(days=1)
(OUT/"daily.json").write_text(json.dumps(out),encoding="utf-8")
print("total daily rows",len(out),file=sys.stderr)
