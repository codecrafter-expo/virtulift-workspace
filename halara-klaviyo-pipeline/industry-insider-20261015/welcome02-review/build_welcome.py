"""Welcome 02: product education and color discovery, one review draft only."""
import hashlib
import html
import json
import sys
from pathlib import Path
import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent/'welcome01-review'
sys.path.insert(0, str(PREVIOUS))
from build_welcome import image, cta, h, p, cfg, LANDING, FOREST, CREAM

SUBJECT = 'Your second pair. Your choice.'
PREHEADER = 'Buy 1, Get 1 Free. Pick two colors for $49.95, with free shipping.'

def section(content, bg=CREAM, align='left', padding='34px 38px'):
    return f'<tr><td class="pad" align="{align}" style="padding:{padding};background:{bg};">{content}</td></tr>'

def kicker(text, light=False):
    return f'<p style="margin:0 0 13px;font-size:10px;letter-spacing:2px;color:{CREAM if light else FOREST};">{text}</p>'

def main():
    data=json.loads((ROOT/'offer-config.json').read_text(encoding='utf-8'))
    colors={x['name']:x for x in data['colors']}
    old=BeautifulSoup((PREVIOUS/'welcome01.html').read_text(encoding='utf-8'),'html.parser')
    base=old.select_one('table.wrap')
    rows=base.find_all('tr',recursive=False)
    assert len(rows)>12
    head=''.join(str(x) for x in rows[:3])
    footer=''.join(str(x) for x in rows[-2:])
    style=old.style.get_text()+'.pair-card a{word-break:normal}@media only screen and (max-width:400px){.headline{font-size:35px!important}.pair-title{font-size:17px!important}.button-text{letter-spacing:0.5px!important}}'
    selected={'Carbon':(5,'rear view'),'Hot Fudge':(5,'front view'),'Grass Grey Green':(0,'walking side view'),'Evening Red':(6,'three-quarter view with hand in pocket')}
    def photo(name,width=300):
        index,angle=selected[name]
        return f'<a href="{LANDING}">{image(colors[name]["mobileImages"][index],"UltraSculpt Pocket Legging in "+name+", "+angle,width)}</a>'
    hero='<tr><td><a href="'+LANDING+'">'+image(colors['Hot Fudge']['mobileImages'][9],'Full-body view of UltraSculpt Pocket Legging in Hot Fudge with a white top',600)+'</a><p style="margin:0;padding:13px 6px;background:#E4EADF;text-align:center;font-size:11px;letter-spacing:1px;">ULTRASCULPT · HOT FUDGE</p></td></tr>'
    opening=section(kicker('GET TO KNOW ULTRASCULPT')+'<h1 class="headline" style="font-family:Oswald,Arial,sans-serif;font-size:46px;line-height:1.08;letter-spacing:-1px;margin:0;font-weight:600;">Meet your next<br/>two favorites.</h1>'+p('A high waist. Pockets on both sides.<br/>And a second pair that’s yours for free.'),align='center')
    offer=section(kicker('BUY 1, GET 1 FREE')+'<p class="price" style="font-family:Oswald,Arial,sans-serif;font-size:48px;line-height:1.1;font-weight:600;letter-spacing:-1px;margin:0 0 12px;">2 pairs. $49.95.</p><p style="font-size:15px;line-height:1.6;margin:0;">Choose the same color or mix two.<br/>Free shipping on this offer.</p>'+cta('CHOOSE YOUR TWO PAIRS')+'<p style="margin:14px 0 0;font-size:11px;line-height:1.5;color:#667467;">Applies to UltraSculpt leggings on the linked offer page.</p>',bg='#FFFFFF',align='center')
    brand=section(kicker('THE CELESTE EVERYDAY',True)+'<h2 style="font-family:Oswald,Arial,sans-serif;font-size:31px;line-height:1.15;margin:0;color:#F5F5F2;">Make room for<br/>the rest of your day.</h2><p style="font-size:16px;line-height:1.65;color:#F5F5F2;margin:18px 0 0;">Getting dressed should feel simple. A pair for a morning walk. Another with an oversized shirt for the coffee run.</p><p style="font-size:16px;line-height:1.65;color:#F5F5F2;margin:14px 0 0;">Start with the details you want in a legging. Then make the colors your own.</p>',bg=FOREST)
    benefits=''
    for n,title,body in [('01','A little support up top.','The thick, high-rise waistband gives a smooth, held-in feel.'),('02','A fit that stays with you.','A stay-put design means less stopping to pull your waistband back up.'),('03','Your essentials, close by.','A pocket on each side gives your phone a place when you’re on the go.')]:
        benefits+=f'<tr><td width="38" valign="top" style="padding:20px 0;border-bottom:1px solid #CCD7C7;font-size:13px;color:#5A745D;">{n}</td><td style="padding:18px 0;border-bottom:1px solid #CCD7C7;"><h3 style="font-size:18px;line-height:1.3;margin:0 0 8px;">{title}</h3><p style="font-size:15px;line-height:1.65;color:#425045;margin:0;">{body}</p></td></tr>'
    detail_photos='<table role="presentation" width="100%" style="margin-top:23px;"><tr>'+''.join('<td width="50%" valign="top" style="padding:'+pad+';">'+image(colors['Hot Fudge']['mobileImages'][index],alt,260)+'<p style="margin:9px 0 0;font-size:11px;letter-spacing:0.5px;line-height:1.5;">'+label+'</p></td>' for index,alt,label,pad in [(7,'Close-up of the high-rise waistband in Hot Fudge','HIGH-RISE WAISTBAND','0 6px 0 0'),(8,'Close-up of the side pocket in Hot Fudge','POCKETS ON BOTH SIDES','0 0 0 6px')])+'</tr></table>'
    detail=section(kicker('LOOK A LITTLE CLOSER')+h('Three details.<br/>Every pair.')+detail_photos+'<table role="presentation" width="100%" style="margin-top:12px;">'+benefits+'</table>')
    swatches=''
    for start in [0,3]:
        swatches+='<tr>'+''.join(f'<td align="center" width="33.33%" style="padding:14px 4px;vertical-align:top;"><a href="{LANDING}" style="color:{FOREST};text-decoration:none;"><span style="display:inline-block;width:28px;height:28px;line-height:28px;border-radius:50%;background:{html.escape(c["hex"])};border:1px solid #C8CEC4;">&nbsp;</span><br/><span style="display:block;font-size:12px;line-height:1.4;margin-top:7px;">{html.escape(c["name"])}</span></a></td>' for c in data['colors'][start:start+3])+'</tr>'
    color_intro=section(kicker('SIX COLORS. YOUR COMBINATION.')+h('How will you<br/>wear your two?')+p('Keep it neutral, add a little color, or double up on the shade you already reach for.')+'<table role="presentation" width="100%" style="margin-top:14px;">'+swatches+'</table>',bg='#FFFFFF',align='center')
    pair_rows=''
    for number,title,names,desc in [('01','Keep it understated.',['Carbon','Hot Fudge'],'Two easy neutrals. Try Carbon with a white tee and Hot Fudge with a cream knit.'),('02','Add a little color.',['Grass Grey Green','Evening Red'],'Earthy green and a deeper red. Let the leggings bring the color; keep the rest simple.')]:
        photos='<table role="presentation" width="100%"><tr>'+''.join(f'<td class="pair-card" width="50%" valign="top" style="padding:0 {"6px 0 0" if i==0 else "0 0 6px"};">{photo(name,260)}<p style="font-size:13px;line-height:1.4;margin:10px 0 0;">{name}</p></td>' for i,name in enumerate(names))+'</tr></table>'
        pair_rows+=section(kicker('COLOR IDEA '+number)+'<h3 class="pair-title" style="font-size:23px;margin:0 0 18px;">'+title+'</h3>'+photos+p(desc),bg='#FFFFFF',padding='18px 28px 25px')
    color_end=section('<p style="font-size:13px;line-height:1.6;margin:0;color:#425045;">These are styling ideas. Choose either combination—or make your own—on the offer page.</p>'+cta('CHOOSE YOUR TWO PAIRS'),bg='#FFFFFF',align='center',padding='4px 38px 35px')
    fit=section(kicker('A FEW DETAILS BEFORE YOU CHOOSE')+h('Your color. Your fit.')+'<table role="presentation" width="100%" style="margin-top:20px;"><tr><td style="padding:0 0 17px;border-bottom:1px solid #CCD7C7;"><h3 style="font-size:17px;margin:0 0 7px;">XS–XXL</h3><p style="font-size:15px;line-height:1.6;margin:0;color:#425045;">Compare your measurements with the size guide, then check availability for your selection.</p></td></tr><tr><td style="padding:17px 0;border-bottom:1px solid #CCD7C7;"><h3 style="font-size:17px;margin:0 0 7px;">Two lengths</h3><p style="font-size:15px;line-height:1.6;margin:0;color:#425045;">7/8 finishes above the ankle. Full length gives more coverage. Compare both on the product page.</p></td></tr><tr><td style="padding:17px 0 0;"><h3 style="font-size:17px;margin:0 0 7px;">One size and length for both</h3><p style="font-size:15px;line-height:1.6;margin:0;color:#425045;">Choose your first color and your free pair’s color. Both pairs use the size and length you select.</p></td></tr></table>'+f'<p style="font-size:14px;line-height:1.8;margin:22px 0 0;"><a href="{cfg["pages"]["size_chart"]}" style="color:{FOREST};">View the size guide &rarr;</a><br/><a href="{cfg["pages"]["contact"]}" style="color:{FOREST};">Ask us a fit question &rarr;</a></p>',bg='#E4EADF')
    close=section(kicker('YOUR NEXT STEP')+h('Pick one.<br/>Make the second yours.')+p('Select two colors, choose your size and length, then add both pairs to your bag.')+'<p style="font-size:18px;line-height:1.5;font-weight:600;margin:22px 0 0;">Buy 1, Get 1 Free</p><p style="font-size:15px;line-height:1.6;margin:5px 0 0;">Two UltraSculpt pairs for $49.95.<br/>Free shipping included.</p>'+cta('CHOOSE YOUR TWO PAIRS'),align='center')
    markup=f'<!doctype html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="color-scheme" content="light"/><title>{SUBJECT}</title><style>{style}</style></head><body style="margin:0;padding:0;background:#E9EDE5;font-family:Jost,Arial,sans-serif;color:{FOREST};"><div style="display:none;max-height:0;overflow:hidden;font-size:1px;line-height:1px;mso-hide:all;">{PREHEADER}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:20px 0;"><!--[if mso]><table role="presentation" width="600"><tr><td><![endif]--><table class="wrap" role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:{CREAM};">{head}{opening}{hero}{offer}{brand}{detail}{color_intro}{pair_rows}{color_end}{fit}{close}{footer}</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'
    soup=BeautifulSoup(markup,'html.parser')
    assert len(markup.encode())<90000
    assert all(i.get('alt') for i in soup.find_all('img'))
    assert all(a['href']==LANDING for a in soup.find_all('a') if any(x in a.get_text().upper() for x in ['SHOP','PAIR']))
    assert not any(x in markup.lower() for x in ['welcome15','fre100','five-star','last chance','free returns'])
    (ROOT/'welcome02.html').write_text(markup,encoding='utf-8')
    for tag in soup.find_all(['style','head']):tag.decompose()
    for a in soup.find_all('a'):
        if a.get_text(strip=True):a.append(' ('+a['href']+')')
    plain=soup.get_text('\n',strip=True)
    (ROOT/'welcome02.txt').write_text(plain,encoding='utf-8')
    sections=['Brand header and BOGO announcement','Product introduction and full-body hero','Offer details and primary action','Celeste everyday positioning','Waistband and pocket close-ups with three benefits','Six-color guide','Two curated color combinations','Size and length guidance','Closing BOGO offer','Service and compliance footer']
    creative={'creative_ref':'celeste-welcome02-bogo-v2','version':2,'name':'DRAFT · Celeste · Welcome 02 · BOGO · Individual review','subject':SUBJECT,'subject_variants':[{'id':'SUBJ-A','angle':'choice','text':SUBJECT},{'id':'SUBJ-B','angle':'offer','text':'Two UltraSculpt pairs. One $49.95 offer.'},{'id':'SUBJ-C','angle':'question','text':'Which two colors feel like you?'}],'preheader':PREHEADER,'offer_ok':True,'landing_page':LANDING,'sections':sections,'primary_cta':'CHOOSE YOUR TWO PAIRS','narrative_canon_id':None,'narrative_canon_version':None,'claims_projection_offset':None,'dependency_status':'approved-fallback','source_of_authority':'User-approved Email 1 visual direction and explicit BOGO brief; current landing page refreshed 2026-10-15. No formal narrative registry supplied.','review_status':'Welcome 02 only; awaiting full mobile review. Do not advance or activate.','limitations':['No founder history invented.','No unverified reviews, counts, urgency or guarantee included.','No claim of winning performance for archived competitor examples.','Checkout redemption and cross-client inbox rendering not tested.']}
    creative['sha256']=hashlib.sha256((json.dumps(creative,sort_keys=True)+markup+plain).encode()).hexdigest()
    (ROOT/'creative.json').write_text(json.dumps(creative,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'brief.yaml').write_text(yaml.safe_dump({'email':'welcome02','offer_ok':True,'offer':'Buy 1, Get 1 Free; two pairs for $49.95; free shipping','landing_page':LANDING,'audience':'Welcome-series subscriber considering a first purchase','intent':'Explain UltraSculpt and help choose two colors','status':'draft-review'},sort_keys=False),encoding='utf-8')
    review='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Welcome 02 · Full mobile review</title><style>*{box-sizing:border-box}body{margin:0;background:#E9EDE5;color:#0F3F1C;font:15px Arial}header{max-width:680px;margin:auto;padding:25px 20px}h1{font-size:27px;margin:10px 0}p{line-height:1.6}button{padding:12px 18px;background:#0F3F1C;color:#F5F5F2;border:0;border-radius:2px;cursor:pointer}main{padding:0 10px 30px}iframe{display:block;width:375px;max-width:100%;height:5000px;border:0;margin:auto;background:white}a{color:#0F3F1C}.note{font-size:12px}.badge{font-size:11px;letter-spacing:2px}</style></head><body><header><p class="badge">WELCOME EMAIL 2 · DRAFT FOR REVIEW</p><h1>Meet your next two favorites.</h1><p><b>Subject:</b> SUBJECT<br><b>Preview:</b> PREHEADER</p><button id="toggle" onclick="const f=document.querySelector('iframe');const wide=f.style.width==='600px';f.style.width=wide?'375px':'600px';this.textContent=wide?'View desktop width':'Return to mobile width'">View desktop width</button><p class="note">Full mobile view · Scroll through every section to the footer. The address is a preview placeholder; the saved template uses Klaviyo’s organization address.</p></header><main><iframe title="Complete Welcome Email 2 mobile preview" src="rendered.html" onload="const f=this;new ResizeObserver(()=>f.style.height=f.contentDocument.body.scrollHeight+'px').observe(f.contentDocument.body)"></iframe></main></body></html>'''.replace('SUBJECT',SUBJECT).replace('PREHEADER',PREHEADER)
    (ROOT/'REVIEW.html').write_text(review,encoding='utf-8')
    print('Built Welcome 02:',len(markup.encode()),'bytes;',len(sections),'sections')

if __name__=='__main__':main()
