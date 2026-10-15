"""Welcome 03: editorial hero, featured offer, compact proof and six-color grid."""
from pathlib import Path
import hashlib
import html
import importlib.util
import json
from bs4 import BeautifulSoup
import yaml

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('welcome_base',ROOT.parent/'welcome01-review/build_welcome.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
LANDING=base.LANDING
FOREST='#0F3F1C'; CREAM='#F5F5F2'; INK='#292A25'
SUBJECT='In their own words.'
PREHEADER='Read selected store reviews. Shop Buy 1, Get 1 Free: two UltraSculpt pairs for $49.95.'

def image(url,alt,width):
    return f'<img src="{html.escape(url,quote=True)}" alt="{html.escape(alt,quote=True)}" width="{width}" style="display:block;width:100%;max-width:{width}px;height:auto;border:0;"/>'

def link_image(url,alt,width):
    return f'<a href="{LANDING}" style="text-decoration:none;">{image(url,alt,width)}</a>'

def section(content,padding='22px 0',bg='#FFFFFF',align='center'):
    return f'<tr><td align="{align}" style="padding:{padding};background:{bg};">{content}</td></tr>'

def p(text,size=14,margin='12px 0 0'):
    return f'<p style="font-size:{size}px;line-height:1.55;margin:{margin};">{text}</p>'

def cta(text='SHOP BUY 1, GET 1 FREE'):
    return f'<table role="presentation" align="center" cellpadding="0" cellspacing="0" style="margin:18px auto 0;"><tr><td bgcolor="{INK}" align="center"><a href="{LANDING}" style="display:inline-block;background:{INK};color:#FFFFFF;text-decoration:none;font-size:12px;font-weight:bold;letter-spacing:0.5px;padding:16px 25px;">{text}</a></td></tr></table>'

def bar(text):
    return section(p(text,11,'0'),'11px 8px',INK).replace('<p style="','<p style="color:#FFFFFF;letter-spacing:1px;font-weight:bold;')

def review_card(row):
    quote=('…' if row.get('prefix_ellipsis') else '')+row['quote']
    stars='★'*int(row['rating'])+'☆'*(5-int(row['rating']))
    caption='Selected store review'+(' · Excerpt' if row['quote']!=row['review_body'] else '')
    return section('<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td width="88" valign="top">'+
        image(row['image_1_url'],'Photo attached to the supplied review by '+row['reviewer_name'],88)+
        '</td><td width="16"></td><td valign="top" style="text-align:left;">'+
        f'<p aria-label="{row["rating"]} out of 5 stars" style="font-size:13px;letter-spacing:2px;color:{FOREST};margin:0 0 7px;">{stars}</p>'+
        f'<blockquote style="font-size:14px;line-height:1.5;margin:0;padding:0;">“{html.escape(quote)}”</blockquote>'+
        f'<p style="font-size:12px;font-weight:bold;margin:10px 0 0;">{html.escape(row["reviewer_name"])}</p>'+
        f'<p style="font-size:10px;line-height:1.5;color:#62645D;margin:4px 0 0;">{caption}</p></td></tr></table>',padding='18px 0')

def color_row(url,names):
    labels=''.join(f'<td width="33.33%" valign="top" align="center" style="padding:4px 3px 14px;font-size:10px;line-height:1.5;font-weight:bold;"><a href="{LANDING}" style="color:{INK};text-decoration:none;">{name.upper()}</a></td>' for name in names)
    return section(link_image(url,'UltraSculpt color illustrations: '+', '.join(names),552)+'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'+labels+'</tr></table>',padding='12px 0 0')

def main():
    reviews=json.loads((ROOT/'selected-reviews.json').read_text())
    art=json.loads((ROOT/'editorial-assets.json').read_text())
    still=json.loads((ROOT/'image-receipt.json').read_text())
    hero_url=html.escape(art['hero']['url'],quote=True)
    logo=base.cfg['images']['logo']
    wordmark=f'<a href="{LANDING}" style="font-family:Georgia,serif;font-size:21px;font-weight:bold;letter-spacing:-0.5px;text-decoration:none;color:{FOREST};">Celeste <span style="font-size:12px;font-weight:normal;">L’Amour</span></a>'
    head=section('<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td>'+wordmark+'</td><td align="right" style="font-size:8px;letter-spacing:0.5px;line-height:1.5;">YOUR EVERYDAY, IN TWOS.</td></tr></table>',padding='14px 0')
    hero=f'''<tr><td class="hero" height="690" valign="bottom" background="{hero_url}" bgcolor="#746452" style="height:690px;background-image:url('{hero_url}');background-size:cover;background-position:center;">
<!--[if gte mso 9]><v:rect xmlns:v="urn:schemas-microsoft-com:vml" fill="true" stroke="false" style="width:552px;height:690px;"><v:fill type="frame" src="{hero_url}" color="#746452"/><v:textbox inset="0,0,0,0"><table role="presentation" width="552" height="690"><tr><td valign="bottom"><![endif]-->
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td class="hero-copy" style="padding:100px 24px 28px;background:linear-gradient(transparent,rgba(0,0,0,0.48));"><h1 style="margin:0;color:#FFFFFF;font-family:Arial,sans-serif;font-size:34px;line-height:1.05;font-weight:800;letter-spacing:-0.5px;">YOUR EVERYDAY.<br/>WORTH REPEATING.</h1><p style="margin:13px 0 0;color:#FFFFFF;font-size:12px;line-height:1.5;letter-spacing:0.5px;">BUY 1, GET 1 FREE · 2 PAIRS $49.95</p></td></tr></table>
<!--[if gte mso 9]></td></tr></table></v:textbox></v:rect><![endif]--></td></tr>'''
    intro=section(p('The coffee run. The long day. The plans in between.<br/>Meet a little more comfort for your everyday.',14,'0'),padding='18px 8px 6px')
    feature=section('<table role="presentation" align="center" cellpadding="0" cellspacing="0"><tr><td width="184">'+link_image(still['url'],'Styled artwork of two folded UltraSculpt pairs in Carbon and Hot Fudge',184)+'</td></tr></table>'+p('ULTRASCULPT POCKET LEGGING',11,'14px 0 0')+'<h2 style="font-size:24px;line-height:1.2;margin:9px 0 0;">Buy 1. Get 1 Free.</h2>'+p('Two pairs. $49.95. Free shipping on this offer.',13)+cta(),padding='14px 0 30px')
    proof=bar('IN THEIR OWN WORDS')+section(p('Selected reviews from our store.',12,'0'),padding='14px 0 0')+''.join(review_card(r) for r in reviews)
    grid=section('<h2 style="font-size:22px;line-height:1.2;margin:0;">Find your everyday two.</h2>'+p('Double up on a favorite, or mix your shades.',13),padding='26px 0 18px')+bar('SIX SHADES. YOUR COMBINATION.')
    grid+=color_row(art['row1']['url'],['Black','Carbon','Hot Fudge'])+color_row(art['row2']['url'],['Grass Grey Green','Volcanic Ash','Evening Red'])
    grid+=section(p('Choose both colors, then select your size and length.<br/>Both pairs use that selection.',13,'0')+cta('CHOOSE YOUR TWO PAIRS')+p('Available colors and sizes are shown on the offer page.',10),padding='16px 4px 30px')
    services=[('01','CHOOSE YOUR TWO','Explore the offer',LANDING),('02','FIND YOUR FIT','View the size guide',base.cfg['pages']['size_chart']),('03','A LITTLE HELP','Contact our team',base.cfg['pages']['contact']),('04','SHOP WITH CLARITY','Read our returns policy',base.cfg['policies']['returns'])]
    cells=[]
    for number,title,label,url in services:
        cells.append(f'<td width="50%" align="center" valign="top" style="padding:18px 5px;"><p style="font-family:Georgia,serif;font-style:italic;font-size:24px;color:{FOREST};margin:0 0 7px;">{number}</p><p style="font-size:10px;letter-spacing:0.5px;font-weight:bold;margin:0 0 5px;">{title}</p><a href="{url}" style="font-size:11px;line-height:1.5;color:{INK};">{label}</a></td>')
    service=section('<h2 style="font-size:14px;letter-spacing:1px;line-height:1.5;margin:0;padding-bottom:18px;border-bottom:1px solid #DDDDD5;">FREE SHIPPING ON YOUR TWO-PAIR OFFER</h2><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'+''.join(cells[:2])+'</tr><tr>'+''.join(cells[2:])+'</tr></table>',padding='25px 12px 9px',bg=CREAM)
    footer=section(wordmark+p('A little more love for your everyday.',11)+p('You’re receiving this email because you signed up for Celeste L’Amour.',10)+p('{{ organization.full_address }}',10)+p('<a href="{% manage_preferences_link %}" style="color:#62645D;">Preferences</a> &nbsp; · &nbsp; <a href="{% unsubscribe_link %}" style="color:#62645D;">Unsubscribe</a>',10),padding='25px 16px',bg=CREAM)
    style='''body{margin:0;padding:0}table{border-spacing:0}img{border:0}a{color:#292A25}@media only screen and (max-width:600px){.outer{padding:0!important}.gutter{padding:0 16px!important}.hero-copy{padding:90px 18px 22px!important}.hero-copy h1{font-size:28px!important}}@media only screen and (max-width:480px){.hero{height:520px!important}}@media only screen and (max-width:414px){.hero{height:448px!important}}@media only screen and (max-width:380px){.hero{height:429px!important}.hero-copy h1{font-size:26px!important}}'''
    markup=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="color-scheme" content="light"/><title>{SUBJECT}</title><style>{style}</style></head><body style="background:#EBEBE7;font-family:Arial,sans-serif;color:{INK};"><div style="display:none;max-height:0;overflow:hidden;font-size:1px;line-height:1px;mso-hide:all;">{PREHEADER}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td class="outer" align="center" style="padding:20px 0;"><!--[if mso]><table role="presentation" width="600"><tr><td><![endif]--><table class="wrap" role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#FFFFFF;"><tr><td class="gutter" style="padding:0 24px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{head}{hero}{intro}{feature}{proof}{grid}{service}{footer}</table></td></tr></table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'''
    soup=BeautifulSoup(markup,'html.parser')
    assert len(markup.encode())<90000
    assert all(i.get('alt') for i in soup.find_all('img'))
    assert all(r['quote'] in r['review_body'] for r in reviews)
    assert len(soup.select('blockquote'))==3
    assert not any(t in markup.lower() for t in ['verified buyer','last chance','free returns'])
    (ROOT/'welcome03.html').write_text(markup,encoding='utf-8')
    for tag in soup.find_all(['style','head']):tag.decompose()
    for a in soup.find_all('a'):
        if a.get_text(strip=True):a.append(' ('+a['href']+')')
    plain=soup.get_text('\n',strip=True);(ROOT/'welcome03.txt').write_text(plain,encoding='utf-8')
    creative={'creative_ref':'celeste-welcome03-reviews-bogo-v2','version':2,'name':'DRAFT · Celeste · Welcome 03 · Reviews + BOGO · Individual review','subject':SUBJECT,'preheader':PREHEADER,'offer_ok':True,'landing_page':LANDING,'primary_cta':'SHOP BUY 1, GET 1 FREE','source_of_authority':'User requested screenshot-inspired formatting and generated images while retaining CSV reviews and BOGO.','review_ids':[r['review_id'] for r in reviews],'image_generation':'Editorial hero, two three-color cutout rows and previous folded-pair artwork. All separate from source review photos.','limitations':['CSV buyer identity and exact SKU are not independently authenticated.','Generated garment artwork is illustrative; actual colors may vary.','No flow activation or send. Browser and Klaviyo render checks are not cross-client inbox tests.']}
    creative['sha256']=hashlib.sha256((json.dumps(creative,sort_keys=True)+markup+plain).encode()).hexdigest()
    (ROOT/'creative.json').write_text(json.dumps(creative,indent=2,ensure_ascii=False),encoding='utf-8')
    (ROOT/'brief.yaml').write_text(yaml.safe_dump({'email':'welcome03','version':2,'offer_ok':True,'offer':'Buy 1, Get 1 Free; two pairs $49.95; free shipping on this offer','intent':'Editorial product desire, compact social proof and six-color selection','status':'standalone-draft-review','destination':LANDING}),encoding='utf-8')
    review='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Welcome 03 · Full mobile review</title><style>*{box-sizing:border-box}body{margin:0;background:#E9EDE5;color:#0F3F1C;font:15px Arial}header{max-width:680px;margin:auto;padding:25px 20px}h1{font-size:27px;margin:10px 0}p{line-height:1.6}button{padding:12px 18px;background:#0F3F1C;color:white;border:0;cursor:pointer;margin:3px}main{padding:0 10px 30px}iframe{display:block;width:375px;max-width:100%;height:3000px;border:0;margin:auto;background:white}.note{font-size:12px}.badge{font-size:11px;letter-spacing:2px}</style></head><body><header><p class="badge">WELCOME EMAIL 3 · EDITORIAL REVISION · DRAFT</p><h1>Your everyday. Worth repeating.</h1><p><b>Subject:</b> In their own words.<br><b>Preview:</b> Read selected store reviews. Shop Buy 1, Get 1 Free: two UltraSculpt pairs for $49.95.</p><button onclick="setWidth(375)">375px mobile</button><button onclick="setWidth(390)">390px mobile</button><button onclick="setWidth(600)">Desktop width</button><p class="note">Full mobile version — scroll through every section. Hero, folded pair and color cutouts are generated brand artwork. Review photos and exact quotes come from your supplied CSV; buyer identity and exact product match are unverified. Address is a preview placeholder. Nothing is live or sending.</p></header><main><iframe scrolling="no" title="Welcome Email 3 full mobile preview" src="rendered.html"></iframe></main><script>const f=document.querySelector('iframe');function fit(){if(f.contentDocument?.body)f.style.height=(Math.ceil(f.contentDocument.body.getBoundingClientRect().height)+2)+'px'}function setWidth(n){f.style.width=n+'px';requestAnimationFrame(fit)}f.addEventListener('load',()=>{fit();new ResizeObserver(fit).observe(f.contentDocument.body)});</script></body></html>'''
    (ROOT/'REVIEW.html').write_text(review,encoding='utf-8')
    print('Built editorial Welcome 03:',len(markup.encode()),'bytes; three preserved source reviews')

if __name__=='__main__':main()
