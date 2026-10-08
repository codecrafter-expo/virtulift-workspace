import json
A="120249315035630073"; B="120249400824310073"; C="120249500843860073"
NAMES={A:"Creative Testing (Img) | 5 Interest (Lulu/Legging/Spanx/Tights/Yoga",
       B:"Creative Testing  | 5 Interest (Lulu/Broad/Fabeletics/Spanx/Yoga)",
       C:"Creative Testing - (ABO| 1 Adset | TOF UGC Winners)"}
ROWS="""2026-08-22|A|Lululemon|5.47|0|92|0|0|0
2026-08-22|A|Yoga|4.79|2|108|0|0|2
2026-08-22|A|Leggings|8.02|2|116|0|0|1
2026-08-22|A|Pilates|5.96|5|94|0|0|2
2026-08-22|A|Tights|6.37|2|95|0|0|2
2026-08-22|B|Lululemon|0.23|0|5|0|0|0
2026-08-22|B|Spanx|5.78|4|117|0|0|4
2026-08-22|B|Broad|5.86|4|101|0|0|3
2026-08-22|B|Fabletics|12.65|10|187|0|0|7
2026-08-22|B|Yoga|5.01|4|100|0|0|3
2026-08-22|B|Lulu|6.03|5|104|0|0|5
2026-08-23|A|Lululemon|1.06|1|37|0|0|1
2026-08-23|A|Yoga|1.32|0|30|0|0|0
2026-08-23|A|Leggings|1.08|0|32|0|0|0
2026-08-23|A|Pilates|1.10|0|27|0|0|0
2026-08-23|A|Tights|1.16|0|32|0|0|0
2026-08-23|B|Spanx|9.77|7|127|0|0|5
2026-08-23|B|Fabletics|10.87|12|102|0|0|9
2026-08-23|B|Broad|10.35|6|191|0|0|7
2026-08-23|B|Yoga|10.98|3|96|0|0|2
2026-08-23|B|Lulu|10.89|3|137|1|68.33|4
2026-08-24|A|Lululemon|0.26|1|9|0|0|1
2026-08-24|A|Yoga|0.57|0|17|0|0|0
2026-08-24|A|Leggings|0.65|0|13|0|0|0
2026-08-24|A|Pilates|0.65|0|17|0|0|0
2026-08-24|A|Tights|0.82|0|12|0|0|0
2026-08-24|B|Fabletics|13.08|8|137|0|0|6
2026-08-24|B|Broad|12.90|8|199|0|0|5
2026-08-24|B|Yoga|13.70|4|101|0|0|4
2026-08-24|B|Lulu|27.84|9|248|1|44.85|7
2026-08-24|B|Spanx|12.55|6|185|0|0|5
2026-08-25|B|Fabletics|11.68|7|137|0|0|6
2026-08-25|B|Broad|11.00|8|147|0|0|7
2026-08-25|B|Yoga|10.79|1|153|0|0|1
2026-08-25|B|Lulu|28.52|21|392|1|48.35|21
2026-08-25|B|Spanx|12.78|4|112|0|0|4
2026-08-26|B|Fabletics|10.72|14|174|0|0|14
2026-08-26|B|Broad|10.34|4|166|0|0|5
2026-08-26|B|Yoga|11.05|14|159|0|0|10
2026-08-26|B|Lulu|27.89|29|512|2|89.09|25
2026-08-26|B|Spanx|9.50|8|144|0|0|8
2026-08-26|C|Broad|0.57|1|6|0|0|1
2026-08-27|B|Fabletics|11.69|8|179|0|0|7
2026-08-27|B|Broad|10.11|5|144|0|0|5
2026-08-27|B|Yoga|12.74|8|185|0|0|8
2026-08-27|B|Lulu|27.96|25|605|0|0|21
2026-08-27|B|Spanx|10.21|4|125|0|0|4
2026-08-27|C|Broad|64.06|75|1272|2|94.19|61
2026-08-28|B|Fabletics|9.16|9|236|0|0|8
2026-08-28|B|Broad|8.21|8|159|0|0|7
2026-08-28|B|Yoga|9.67|14|231|0|0|12
2026-08-28|B|Lulu|25.04|27|713|2|129.24|25
2026-08-28|B|Spanx|9.33|7|186|0|0|6
2026-08-28|C|Broad|47.44|90|1413|1|49.34|83
2026-08-29|B|Fabletics|5.63|6|124|2|44.85|4
2026-08-29|B|Broad|5.91|2|94|0|0|2
2026-08-29|B|Yoga|5.65|5|112|0|0|5
2026-08-29|B|Lulu|12.90|20|311|0|0|16
2026-08-29|B|Spanx|4.81|6|114|0|0|5
2026-08-29|C|Broad|39.87|59|1103|2|133.82|51
2026-08-30|B|Fabletics|1.77|3|40|0|0|3
2026-08-30|B|Broad|3.14|5|82|0|0|4
2026-08-30|B|Yoga|2.78|4|46|0|0|4
2026-08-30|B|Lulu|8.42|13|207|0|0|11
2026-08-30|B|Spanx|1.76|4|50|0|0|3
2026-08-30|C|Broad|10.29|11|304|1|69.41|7"""
KEY={"A":A,"B":B,"C":C}
daily=[]
for ln in ROWS.strip().split("\n"):
    d,ck,ad,sp,cl,im,pu,pv,lc=ln.split("|")
    daily.append({"date":d,"campaign_id":KEY[ck],"campaign":NAMES[KEY[ck]],"adset_name":ad,
                  "spend":float(sp),"clicks":int(cl),"impressions":int(im),
                  "purchases":int(pu),"purchase_value":float(pv),"link_clicks":int(lc)})
# campaign totals as independently returned by Windsor (cross-check source)
totals_reported={A:{"spend":39.28,"clicks":13,"impressions":731,"purchases":0,"purchase_value":0.0},
                 B:{"spend":499.65,"clicks":386,"impressions":8176,"purchases":9,"purchase_value":424.71},
                 C:{"spend":162.23,"clicks":236,"impressions":4098,"purchases":6,"purchase_value":346.76}}
agg={}
for r in daily:
    a=agg.setdefault(r["campaign_id"],{"spend":0.0,"clicks":0,"impressions":0,"purchases":0,"purchase_value":0.0})
    for k in a: a[k]+=r[k]
ok=True
for cid,rep in totals_reported.items():
    for k,v in rep.items():
        got=round(agg[cid][k],2)
        if abs(got-v)>0.011: ok=False; print("MISMATCH",cid,k,got,v)
print("daily rows:",len(daily),"| reconciles to reported campaign totals:",ok)
print("TOTAL META SPEND: %.2f | pixel purchases: %d | pixel value: %.2f"%(
    sum(r['spend'] for r in daily),sum(r['purchases'] for r in daily),sum(r['purchase_value'] for r in daily)))
json.dump({"account_id":"1197919442286046",
           "account_name":"Shopify: 5k20rb1r 1765515831 business's ad account",
           "source":"Windsor.ai facebook connector (Meta Ads MCP unavailable - billing 402)",
           "window":{"start":"2026-08-22","end":"2026-08-30"},
           "campaign_names":NAMES,"daily":daily,"campaign_totals":agg,
           "campaign_totals_reported_by_api":totals_reported},
          open("data/meta.json","w",encoding="utf-8"),indent=1)
