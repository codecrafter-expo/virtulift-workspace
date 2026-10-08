import json,sys
sys.stdout.reconfigure(encoding='utf-8')
c={x['handle']:x for x in json.load(open('shopify_filters/work/celeste_leggings_products.json',encoding='utf-8'))}
p={x['handle']:x for x in json.load(open('shopify_filters/work/proposed_values_corrected.json',encoding='utf-8'))['products']}
m=json.load(open('shopify_filters/work/gymshark_mirror_values_v1.json',encoding='utf-8'))['products']
out=open('shopify_filters/work/agent_notes/mirror/rv_dump.txt','w',encoding='utf-8')
for i,x in enumerate(m):
    h=x['handle']; s=c[h]; q=p[h]
    out.write(f"\n########## {i} {h}\n")
    out.write("MIRROR: "+json.dumps({k:x[k] for k in ['title','product_type','features','fit','rise','activity','collection']},ensure_ascii=False)+"\n")
    out.write("MIRROR needs_check: "+json.dumps(x.get('needs_check'),ensure_ascii=False)+"\n")
    out.write("PROPOSED: "+json.dumps({k:q.get(k) for k in ['waist_rise','pants_length_type','fit','activity','activewear_clothing_features','leggings_waistband_style','pocket_type','size_type','custom_product_line','custom_legging_style','custom_legging_benefits','custom_inseam_length']},ensure_ascii=False)+"\n")
    out.write("SRC: "+json.dumps({k:s.get(k) for k in ['title','status','tags','sizes','fit_features','designed_for','feature_tags','materials','fabric_title']},ensure_ascii=False)+"\n")
    out.write("DESC: "+(s.get('description_text') or '')+"\n")
    extra={k:v for k,v in s.items() if k not in ['id','handle','title','status','productType','category','tags','price_min','price_max','colours','sizes','collections','fit_features','designed_for','feature_tags','materials','fabric_title','care','description_text']}
    if extra: out.write("EXTRA: "+json.dumps(extra,ensure_ascii=False)[:1500]+"\n")
out.close()
import os; print(os.path.getsize('shopify_filters/work/agent_notes/mirror/rv_dump.txt'))
