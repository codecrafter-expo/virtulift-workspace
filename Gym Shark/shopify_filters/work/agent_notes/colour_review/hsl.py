import json,sys,colorsys
sys.stdout.reconfigure(encoding='utf-8')
fam=json.load(open('shopify_filters/work/colour_families_v1.json',encoding='utf-8'))
for c in fam['colours']:
    h=c['swatch_hex']
    if not h: continue
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    hh,l,s=colorsys.rgb_to_hls(r,g,b)
    print(f"{c['colour_name']:24} {h} H={hh*360:5.0f} S={s:.2f} L={l:.2f} -> {c['color_family']}/{c['secondary_family']}")
