"""Build one review-led Welcome 03 draft using exact user-supplied CSV excerpts."""
from pathlib import Path
import hashlib
import html
import importlib.util
import json
from bs4 import BeautifulSoup
import yaml

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent/'welcome01-review'
spec = importlib.util.spec_from_file_location('welcome_base', PREVIOUS/'build_welcome.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
LANDING, FOREST, CREAM = base.LANDING, base.FOREST, base.CREAM
SUBJECT = 'In their own words.'
PREHEADER = 'Read selected store reviews. Shop Buy 1, Get 1 Free: two UltraSculpt pairs for $49.95.'

def section(content, bg=CREAM, align='left', padding='34px 38px'):
    return f'<tr><td class="pad" align="{align}" style="padding:{padding};background:{bg};">{content}</td></tr>'

def kicker(text, light=False):
    return f'<p style="margin:0 0 13px;font-size:10px;line-height:1.6;letter-spacing:2px;color:{CREAM if light else FOREST};">{text}</p>'

def image(src, alt, width=600):
    return f'<img src="{html.escape(src,quote=True)}" width="{width}" alt="{html.escape(alt,quote=True)}" style="display:block;width:100%;max-width:{width}px;height:auto;border:0;"/>'

def review_card(row, number, title, bg):
    quote=('…' if row.get('prefix_ellipsis') else '')+row['quote']
    stars='★'*int(row['rating'])+'☆'*(5-int(row['rating']))
    alt={'rvw_b2_02742':'Attached review photo showing a dark high-waisted legging from the front',
         'rvw_b2_02108':'Attached review photo showing dark leggings in a mirror',
         'rvw_b2_02976':'Attached review photo showing leggings worn outdoors'}[row['review_id']]
    return section(kicker(f'IN THEIR WORDS · {number:02d}')+base.h(title)+
        '<table role="presentation" align="center" cellpadding="0" cellspacing="0" style="margin:24px auto 0;"><tr><td align="center" style="padding:9px;background:#FFFFFF;border:1px solid #D7DFD2;">'+image(row['image_1_url'],alt,176)+'</td></tr></table>'+
        '<p style="font-size:10px;letter-spacing:1px;line-height:1.5;margin:10px 0 0;text-align:center;color:#5A685D;">PHOTO ATTACHED TO THIS REVIEW</p>'+
        f'<p aria-label="{row["rating"]} out of 5 stars" style="font-size:17px;letter-spacing:3px;line-height:1.5;margin:25px 0 12px;color:{FOREST};">{stars}</p>'+
        f'<blockquote style="padding:0;margin:0;font-size:21px;line-height:1.55;font-weight:400;color:{FOREST};">“{html.escape(quote)}”</blockquote>'+
        f'<p style="font-size:14px;margin:17px 0 0;font-weight:600;">{html.escape(row["reviewer_name"])}</p>'+
        '<p style="font-size:11px;line-height:1.5;margin:5px 0 0;color:#5A685D;">Selected review from our store'+(' · Excerpt' if row['quote']!=row['review_body'] else '')+'</p>',bg=bg)

def main():
    reviews=json.loads((ROOT/'selected-reviews.json').read_text())
    art=json.loads((ROOT/'image-receipt.json').read_text())
    data=json.loads((ROOT.parent/'welcome02-review/offer-config.json').read_text())
    colors={c['name']:c for c in data['colors']}
    old=BeautifulSoup((PREVIOUS/'welcome01.html').read_text(encoding='utf-8'),'html.parser')
    rows=old.select_one('table.wrap').find_all('tr',recursive=False)
    head=''.join(str(x) for x in rows[:3]);footer=''.join(str(x) for x in rows[-2:])
    style=old.style.get_text().replace('-.5px','-0.5px')+'@media only screen and (max-width:400px){.headline{font-size:38px!important}.button-text{letter-spacing:0.5px!important}}'
    opening=section(kicker('SELECTED REVIEWS FROM OUR STORE')+'<h1 class="headline" style="font-family:Oswald,Arial,sans-serif;font-size:48px;line-height:1.06;letter-spacing:-1px;margin:0;font-weight:600;">In their<br/>own words.</h1>'+base.p('Pockets. Everyday wear. A pair worth reaching for.<br/>Here’s what shoppers have shared.'),align='center')
    hero='<tr><td><a href="'+LANDING+'">'+image(colors['Evening Red']['mobileImages'][6]+'&width=1000','UltraSculpt product photography in Evening Red, three-quarter stance')+'</a><p style="margin:0;padding:12px 15px;background:#E4EADF;text-align:center;font-size:10px;letter-spacing:1px;line-height:1.5;">ULTRASCULPT · EVENING RED · PRODUCT PHOTOGRAPHY</p></td></tr>'
    proof1=review_card(reviews[0],1,'From workout<br/>to coffee run.','#FFFFFF')
    offer=section(kicker('YOUR TWO-PAIR OFFER',True)+'<h2 style="font-family:Oswald,Arial,sans-serif;font-size:33px;line-height:1.15;margin:0;color:#F5F5F2;">Buy 1.<br/>Get 1 Free.</h2><p style="font-size:17px;line-height:1.6;color:#F5F5F2;margin:17px 0 0;">Two UltraSculpt pairs for $49.95.<br/>Free shipping on this offer.</p>'+base.cta(light=True),bg=FOREST,align='center')
    proof2=review_card(reviews[1],2,'A place for<br/>the essentials.',CREAM)
    proof3=review_card(reviews[2],3,'A little more<br/>for your everyday.','#FFFFFF')
    bridge=section(kicker('NOW, MAKE THEM YOURS')+base.h('One for today.<br/>One for tomorrow.')+base.p('Keep a favorite in rotation, or choose two different colors. Your second pair is free.'),align='center')
    artwork='<tr><td><a href="'+LANDING+'">'+image(art['url'],'Two folded UltraSculpt leggings in Carbon and Hot Fudge on a cream background')+'</a><p style="margin:0;padding:12px 15px;text-align:center;font-size:11px;letter-spacing:1px;line-height:1.5;">CARBON + HOT FUDGE · A COLOR PAIRING IDEA</p></td></tr>'
    fit=section(kicker('BEFORE YOU CHOOSE')+base.h('Find your fit.')+base.p('Choose your first color and your free pair’s color. Both pairs use the size and length you select.')+base.p('Compare your measurements with the size guide, then check availability on the offer page.')+f'<p style="font-size:14px;line-height:1.8;margin:20px 0 0;"><a href="{base.cfg["pages"]["size_chart"]}" style="color:{FOREST};">View the size guide →</a><br/><a href="{base.cfg["pages"]["contact"]}" style="color:{FOREST};">Ask us a fit question →</a></p>',bg='#E4EADF')
    closing=section(kicker('BUY 1, GET 1 FREE')+'<h2 class="price" style="font-family:Oswald,Arial,sans-serif;font-size:45px;line-height:1.15;letter-spacing:-1px;margin:0;">Your two.<br/>$49.95.</h2>'+base.p('Same shade or something different?<br/>Choose the pair you want—and the pair that’s free.')+base.cta()+'<p style="font-size:12px;line-height:1.6;margin:18px 0 0;color:#5A685D;">Free shipping on this two-pair UltraSculpt offer.<br/>Available colors and sizes are shown on the offer page.</p>',align='center')
    markup=f'<!doctype html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="color-scheme" content="light"/><title>{SUBJECT}</title><style>{style}</style></head><body style="margin:0;padding:0;background:#E9EDE5;font-family:Jost,Arial,sans-serif;color:{FOREST};"><div style="display:none;max-height:0;overflow:hidden;font-size:1px;line-height:1px;mso-hide:all;">{PREHEADER}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:20px 0;"><!--[if mso]><table role="presentation" width="600"><tr><td><![endif]--><table class="wrap" role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:{CREAM};">{head}{opening}{hero}{proof1}{offer}{proof2}{proof3}{bridge}{artwork}{fit}{closing}{footer}</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'
    soup=BeautifulSoup(markup,'html.parser')
    assert len(markup.encode())<90000
    assert all(i.get('alt') for i in soup.find_all('img'))
    assert all(r['quote'] in r['review_body'] for r in reviews)
    assert not any(t in markup.lower() for t in ['verified buyer','10,837','100,000','last chance','free returns'])
    assert len(soup.select('blockquote'))==3
    for a in soup.find_all('a'):
        if any(t in a.get_text().upper() for t in ['PAIR','SHOP']):assert a['href']==LANDING
    (ROOT/'welcome03.html').write_text(markup,encoding='utf-8')
    for tag in soup.find_all(['style','head']):tag.decompose()
    for a in soup.find_all('a'):
        if a.get_text(strip=True):a.append(' ('+a['href']+')')
    plain=soup.get_text('\n',strip=True);(ROOT/'welcome03.txt').write_text(plain,encoding='utf-8')
    creative={'creative_ref':'celeste-welcome03-reviews-bogo-v1','version':1,'name':'DRAFT · Celeste · Welcome 03 · Reviews + BOGO · Individual review','subject':SUBJECT,'preheader':PREHEADER,'subject_variants':[SUBJECT,'Read the reviews. Choose your two.','What shoppers say about their leggings'],'offer_ok':True,'landing_page':LANDING,'primary_cta':'CHOOSE YOUR TWO PAIRS','narrative_canon_id':None,'narrative_canon_version':None,'claims_projection_offset':None,'dependency_status':'approved-fallback','source_of_authority':'Explicit user instruction to use CSV reviews/photos and BOGO, following prompt-first plan.','review_ids':[r['review_id'] for r in reviews],'image_generation':'One product still life; never represented as a customer image.','limitations':['CSV imports are user-supplied source records, not independently authenticated buyers or exact SKU matches.','Source photo attachments displayed at modest size; no AI enhancement or identity modification.','Two reviews are clearly marked excerpts; original wording and ratings preserved.','No flow activation or send; browser/Klaviyo render QA is not cross-client inbox testing.']}
    creative['sha256']=hashlib.sha256((json.dumps(creative,sort_keys=True)+markup+plain).encode()).hexdigest();(ROOT/'creative.json').write_text(json.dumps(creative,indent=2,ensure_ascii=False),encoding='utf-8')
    (ROOT/'brief.yaml').write_text(yaml.safe_dump({'email':'welcome03','offer_ok':True,'offer':'Buy 1, Get 1 Free; two pairs $49.95; free shipping on this offer','audience':'New subscriber considering a first purchase','intent':'Selected store review evidence and BOGO conversion','status':'standalone-draft-review','destination':LANDING}),encoding='utf-8')
    review=(ROOT.parent/'welcome02-review/REVIEW.html').read_text(encoding='utf-8').replace('Welcome 02','Welcome 03').replace('WELCOME EMAIL 2','WELCOME EMAIL 3').replace('Welcome Email 2','Welcome Email 3').replace('Meet your next two favorites.','In their own words.').replace('Your second pair. Your choice.',SUBJECT).replace('Buy 1, Get 1 Free. Pick two colors for $49.95, with free shipping.',PREHEADER)
    review=review.replace('The address is a preview placeholder;', 'Reviews and photo attachments come from your supplied CSV; they are not independently authenticated. The two-pair still life is generated product artwork. The address is a preview placeholder;')
    review=review.replace('<iframe title=', '<iframe scrolling="no" title=').replace("f.contentDocument.body.scrollHeight+'px'", "(Math.ceil(f.contentDocument.body.getBoundingClientRect().height)+2)+'px'")
    review=review.replace('</button>', '</button> <button onclick="document.querySelector(\'iframe\').style.width=\'390px\';document.getElementById(\'toggle\').textContent=\'View desktop width\'">390px mobile</button>',1)
    (ROOT/'REVIEW.html').write_text(review,encoding='utf-8')
    print('Built Welcome 03:',len(markup.encode()),'bytes;',len(soup.find_all('img')),'images; 3 source-traced quotes')

if __name__=='__main__':main()
