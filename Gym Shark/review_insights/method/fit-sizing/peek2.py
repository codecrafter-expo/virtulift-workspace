import csv, sys, random
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
R = list(csv.DictReader(open(BASE + r'\review_insights\data\reviews_all.csv', encoding='utf-8')))
mode = sys.argv[1]; n = int(sys.argv[2])
TALLH = ('5ft8-5ft11 (173cm - 182cm)', '6ft-6ft3 (183cm-192)', '6ft4+(193cm)')
PET = ('<5ft (152cm)', '5ft-5ft3 (153cm-162cm)')
sel = {
 'loose': lambda r: r['sizing_1tight_2tts_3loose']=='3' and len(r['text'])>60,
 'adapt_tight': lambda r: r['style_sku'] in ('B4B8C','B4B8E') and r['sizing_1tight_2tts_3loose']=='1',
 'tall_short': lambda r: r['height'] in TALLH and r['length_1short_2spot_3long']=='1' and len(r['text'])>60,
 'pet_long_flare': lambda r: r['height'] in PET and r['length_1short_2spot_3long']=='3' and 'lare' in r['style_name'],
 'tight_newform_lowsq': lambda r: r['sizing_1tight_2tts_3loose']=='1' and r['date']>='2024-10-21' and r['squat_proof_1to5'] in ('1','2'),
 'hourglass_lowsq': lambda r: r['body_type']=='Hourglass' and r['squat_proof_1to5'] in ('1','2'),
 'pear_lowcomf': lambda r: r['body_type']=='Shoulders narrower than hips' and r['comfort_1to5'] in ('1','2','3'),
 'xs_vital_tight': lambda r: r['style_sku'] in ('B1A2B','B1A2Q') and r['usual_size'] in ('XS','XXS') and r['sizing_1tight_2tts_3loose']=='1',
}[mode]
rs = [r for r in R if sel(r)]
print('n', len(rs))
random.seed(7)
for r in random.sample(rs, min(n, len(rs))):
    print(f"[{r['review_id']}] {r['style_name']} | {r['stars']}* | siz {r['sizing_1tight_2tts_3loose']} len {r['length_1short_2spot_3long']} sq {r['squat_proof_1to5']} comf {r['comfort_1to5']} | h {r['height'][:9]} us {r['usual_size']} bt {r['body_type']} :: {(r['title']+' / '+r['text'])[:280]}")
