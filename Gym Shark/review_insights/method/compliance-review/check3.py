import csv, sys, re, glob
sys.stdout.reconfigure(encoding='utf-8')
csv.field_size_limit(10**9)
phr = [r'soft\s*(\+|and|&)?\s*sculpt', r'second[- ]skin', r'buttery', r'stays? (up|put)', r'squat[- ]proof', r'snatch', r'colou?r rotation', r'subtle scrunch', r'scrunch', r'your size', r'won.?t roll', r'build your']
files = ['output/leggings_womens/csv/products.csv','output/leggings_womens/csv/content_blocks.csv','output/leggings_womens/csv/collection_page.csv']
for f in files:
    try:
        txt = open(f, encoding='utf-8').read()
    except Exception as e:
        print(f, e); continue
    for p in phr:
        ms = re.findall(r'.{0,50}'+p+r'.{0,50}', txt, re.I)
        print(f.split('/')[-1], p, len(ms), [m[:100] for m in ms[:2]])
