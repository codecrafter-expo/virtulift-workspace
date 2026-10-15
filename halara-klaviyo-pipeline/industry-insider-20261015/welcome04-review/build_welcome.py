"""Build Welcome 04 as a distinct fit-and-details email using the approved layout."""
from pathlib import Path
import importlib.util
import json
import hashlib
from bs4 import BeautifulSoup
import yaml

ROOT=Path(__file__).resolve().parent
PREV=ROOT.parent/'welcome03-review'
spec=importlib.util.spec_from_file_location('welcome3_design',PREV/'build_welcome.py')
design=importlib.util.module_from_spec(spec);spec.loader.exec_module(design)
LANDING=design.LANDING
section,p,cta,bar,image=design.section,design.p,design.cta,design.bar,design.image
SUBJECT='Find your fit. Your second pair is free.'
PREHEADER='A closer look at UltraSculpt, plus a simple guide to choosing your two pairs for $49.95.'

def heading(text):
    return f'<h2 style="font-size:23px;line-height:1.2;margin:0;">{text}</h2>'

def step(number,title,body):
    return '<tr><td width="38" valign="top" style="padding:16px 0;border-top:1px solid #DDDDD5;font-family:Georgia,serif;font-size:22px;font-style:italic;color:#0F3F1C;">'+number+'</td><td style="padding:16px 0;border-top:1px solid #DDDDD5;text-align:left;"><h3 style="font-size:15px;line-height:1.4;margin:0;">'+title+'</h3>'+p(body,13,'7px 0 0')+'</td></tr>'

def main():
    approval=json.loads((PREV/'approval.json').read_text())
    assert hashlib.sha256((PREV/'welcome03.html').read_bytes()).hexdigest()==approval['html_sha256']
    doc=BeautifulSoup((PREV/'welcome03.html').read_text(encoding='utf-8'),'html.parser')
    inner=doc.select_one('table.wrap > tr > td > table')
    rows=inner.find_all('tr',recursive=False)
    header,hero,services,footer=map(str,[rows[0],rows[1],rows[-2],rows[-1]])
    asset=json.loads((ROOT/'editorial-assets.json').read_text())['hero']
    old=json.loads((PREV/'editorial-assets.json').read_text())['hero']['url']
    hero=hero.replace(old,asset['url']).replace('YOUR EVERYDAY.<br/>WORTH REPEATING.','FIND YOUR FIT.<br/>MAKE IT YOURS.')
    intro=section(p('A high waist. Room for your phone.<br/>The details that make your everyday feel easier.',14,'0')+cta(),padding='20px 4px 28px')
    sources=json.loads((ROOT.parent/'welcome02-review/image-selection.json').read_text())
    detail_urls={r['index']:r['url'] for r in sources if r['name']=='Hot Fudge'}
    tiles=[]
    for idx,title,body,alt in [(7,'A smooth, high-rise waist.','A wide waistband designed for a smooth, held-in feel.','UltraSculpt Hot Fudge waistband detail'),(8,'Space for the essentials.','A pocket on each side keeps your phone close.','UltraSculpt Hot Fudge side pocket detail')]:
        tiles.append('<td width="50%" valign="top" style="padding:0 6px;text-align:left;"><a href="'+LANDING+'">'+image(detail_urls[idx]+'&width=600',alt,264)+'</a><h3 style="font-size:15px;line-height:1.4;margin:14px 0 0;">'+title+'</h3>'+p(body,13,'7px 0 0')+'</td>')
    details=bar('THE DETAILS, UP CLOSE')+section('<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'+''.join(tiles)+'</tr></table>',padding='20px 0 28px')
    guide=section(heading('Your fit, in three steps.')+p('A little guidance before you choose.',13,'10px 0 20px')+'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">'+
        step('01','Start with your measurements.','Compare your measurements with the size guide. Sizes on the offer page range from XS to XXL.')+
        step('02','Choose your length.','Select 7/8 or full length on the offer page, depending on the look you prefer.')+
        step('03','Choose both colors.','Pick your first pair and your free pair. Both use the size and length you select.')+
        '</table><a href="'+design.base.cfg['pages']['size_chart']+'" style="display:inline-block;padding:14px 10px;color:#0F3F1C;font-size:13px;font-weight:bold;text-decoration:underline;">OPEN THE SIZE GUIDE →</a>',padding='26px 18px 16px',bg=design.CREAM)
    colors=json.loads((PREV/'editorial-assets.json').read_text())
    rotation=section(heading('Your neutrals, on repeat.')+p('Keep it classic in Black, go cool in Carbon,<br/>or warm things up with Hot Fudge.',13),padding='28px 0 8px')+design.color_row(colors['row1']['url'],['Black','Carbon','Hot Fudge'])
    rotation+=section(p('Prefer a little color? Explore Grass Grey Green,<br/>Volcanic Ash and Evening Red on the offer page.',12,'0'),padding='2px 2px 26px')
    faq=bar('A COUPLE OF GOOD QUESTIONS')+section('<h3 style="font-size:15px;margin:0;">Do my two pairs have to match?</h3>'+p('Only if you want them to. Choose the same color twice, or choose a different shade for your free pair.',13,'8px 0 0')+'<h3 style="font-size:15px;margin:23px 0 0;">Need a hand before ordering?</h3>'+p('Our team can help with product questions. <a href="'+design.base.cfg['pages']['contact']+'" style="color:#0F3F1C;">Get in touch&nbsp;→</a>',13,'8px 0 0'),padding='22px 6px 28px',align='left')
    closing=section(p('YOUR FIRST PAIR + YOUR FREE PAIR',10,'0')+'<h2 style="font-size:30px;line-height:1.2;margin:12px 0 0;">Two pairs. $49.95.</h2>'+p('Buy 1, Get 1 Free.<br/>Free shipping on this UltraSculpt offer.',14)+cta('CHOOSE YOUR TWO PAIRS')+p('Check the offer page for available colors, sizes and lengths.',10),padding='27px 12px 30px')
    inner.clear()
    for row in BeautifulSoup(header+hero+intro+details+guide+rotation+faq+closing+services+footer,'html.parser').find_all('tr',recursive=False):inner.append(row)
    doc.title.string=SUBJECT
    doc.body.find('div',recursive=False).string=PREHEADER
    markup=str(doc)
    assert len(markup.encode())<90000
    assert all(i.get('alt') for i in doc.find_all('img'))
    assert not doc.find_all('blockquote')
    assert 'FIND YOUR FIT.' in markup and 'WORTH REPEATING' not in markup
    assert not any(x in markup.lower() for x in ['last chance','free returns','verified buyer'])
    (ROOT/'welcome04.html').write_text(markup,encoding='utf-8')
    for e in doc.find_all(['head','style']):e.decompose()
    for a in doc.find_all('a'):
        if a.get_text(strip=True):a.append(' ('+a['href']+')')
    plain=doc.get_text('\n',strip=True);(ROOT/'welcome04.txt').write_text(plain,encoding='utf-8')
    creative={'creative_ref':'celeste-welcome04-fit-details-bogo-v1','version':1,'email_number':4,'name':'DRAFT · Celeste · Welcome 04 · Fit + Details + BOGO · Individual review','subject':SUBJECT,'preheader':PREHEADER,'offer_ok':True,'landing_page':LANDING,'primary_cta':'CHOOSE YOUR TWO PAIRS','intent':'Reduce fit and selection uncertainty after Welcome 03 social proof.','source_of_authority':'User approved Welcome 03 and requested Email 4 with existing design and offer direction.','images':{'hero':asset['url'],'details':detail_urls,'color_grid':colors['row1']['url']},'limitations':['Generated hero and color illustrations are brand artwork.','No fit percentage, sizing guarantee, artificial urgency or performance claim.','No activation or send; awaiting individual mobile review.']}
    creative['sha256']=hashlib.sha256((json.dumps(creative,sort_keys=True)+markup+plain).encode()).hexdigest()
    (ROOT/'creative.json').write_text(json.dumps(creative,indent=2,ensure_ascii=False),encoding='utf-8')
    (ROOT/'brief.yaml').write_text(yaml.safe_dump({'email':'welcome04','offer_ok':True,'audience':'New subscribers who have not yet purchased','intent':creative['intent'],'offer':'Buy 1, Get 1 Free; two pairs $49.95; free shipping on this offer','status':'individual-draft-review','destination':LANDING}),encoding='utf-8')
    wrapper=(PREV/'REVIEW.html').read_text(encoding='utf-8').replace('Welcome 03','Welcome 04').replace('WELCOME EMAIL 3 · EDITORIAL REVISION','WELCOME EMAIL 4 · FIT & DETAILS').replace('Welcome Email 3','Welcome Email 4').replace('Your everyday. Worth repeating.','Find your fit. Make it yours.').replace('In their own words.',SUBJECT).replace(design.PREHEADER,PREHEADER)
    wrapper=wrapper.replace('Hero, folded pair and color cutouts are generated brand artwork. Review photos and exact quotes come from your supplied CSV; buyer identity and exact product match are unverified.','Welcome 3 is saved as your third email. This fourth email covers product details, fit, color selection and your BOGO offer. Hero and color cutouts are generated artwork; detail images come from the product gallery.')
    (ROOT/'REVIEW.html').write_text(wrapper,encoding='utf-8')
    print('Built Welcome 04:',len(markup.encode()),'bytes; distinct fit-and-details content; Welcome 03 unchanged')

if __name__=='__main__':main()
