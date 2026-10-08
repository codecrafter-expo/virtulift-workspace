import csv,sys,random
sys.stdout.reconfigure(encoding='utf-8')
r=list(csv.DictReader(open('review_insights/data/seamless_negative_1_3.csv',encoding='utf-8')))
random.seed(int(sys.argv[1])); n=int(sys.argv[2])
for x in random.sample(r,n):
    print(f"[{x['review_id']}|{x['style_name'][:22]}|{x['reviewed_product_name'].split(' - ')[-1][:20]}|{x['stars']}*|sq{x['squat_proof_1to5']}|sz{x['sizing_1tight_2tts_3loose']}|ln{x['length_1short_2spot_3long']}] {x['title'][:60]} :: {x['text'][:450]}")
