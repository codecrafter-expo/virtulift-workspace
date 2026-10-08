import sys, re, csv
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
import final as F
sys.stdout.reconfigure(encoding='utf-8')
# internal negation inside waistband / camel matches
for th in ['waistband_roll', 'camel_crotch', 'small_tight']:
    for x in F.r:
        t = F.txt(x)
        for m in F.COMP[th].finditer(t):
            g = m.group(0)
            pre = t[max(0, m.start()-25):m.start()]
            if re.search(r"n't|\bnot\b|\bno\b|never|without", g + ' ' + pre[-12:]) and not re.search(r"stay|true\s+to\s+size|come\s+down|go\s+up", g):
                print(th, x['review_id'], '|', pre, '<<', g, '>>', t[m.end():m.end()+40])
            break
# black marl reads grey
c = re.compile(r"grey|gray|charcoal")
bm = [x for x in F.r if 'marl' in x['reviewed_product_name'].lower() and 'black' in x['reviewed_product_name'].lower() and re.search(r"(?:grey|gray|greyish|grayish|charcoal)[^.!?]{0,30}(?:than|not|instead|rather)\s+(?:\w+\s+)?black|not\s+black|more\s+(?:of\s+a\s+)?(?:dark\s+)?(?:grey|gray)|thought\s+(?:\w+\s+){0,3}black|wanted\s+black|dark\s+(?:washed\s+)?grey\s+th|black\s+marl.{0,40}(?:grey|gray)", F.txt(x))]
print('black marl reads grey', len(bm), [x['review_id'] for x in bm])
p = list(csv.DictReader(open(F.BASE + r'\output\leggings_womens\csv\products.csv', encoding='utf-8-sig')))
for sty in ['B7A3L', 'B2C7T', 'B1A2B', 'B4B8H']:
    for row in p:
        if row['style_sku'] == sty:
            print(sty, row['title'], '| size_and_fit:', row['size_and_fit'][:300], '| materials:', row['materials_and_care'][:250], '| desc:', row['description_intro'][:250], '| features', row['features'])
            break
