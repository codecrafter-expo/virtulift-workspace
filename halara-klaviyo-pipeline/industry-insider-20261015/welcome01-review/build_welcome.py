"""Single-email review: Welcome 01, led by the user-approved BOGO offer."""
import html
import json
from pathlib import Path
import yaml
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parent
LANDING='https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95'
cfg=yaml.safe_load((ROOT.parent.parent/'links.yaml').read_text(encoding='utf-8'))
data=json.loads((ROOT/'offer-config.json').read_text(encoding='utf-8'))
colors={c['name']:c for c in data['colors']}
SUBJECT='Your first Celeste pair comes with a second'
PREHEADER='Buy 1, Get 1 Free. Two UltraSculpt pairs for $49.95, with free shipping.'
FOREST='#0F3F1C';CREAM='#F5F5F2'
def image(url,alt,width):
    src=url+('&' if '?' in url else '?')+'width='+str(width*2)
    return f'<img src="{html.escape(src,quote=True)}" alt="{html.escape(alt)}" width="{width}" style="display:block;width:100%;max-width:{width}px;height:auto;border:0;"/>'
def cta(label='CHOOSE YOUR TWO PAIRS',light=False):
    bg=CREAM if light else FOREST;fg=FOREST if light else CREAM
    return f'<table role="presentation" align="center" cellpadding="0" cellspacing="0" style="margin:24px auto 0;"><tr><td align="center" bgcolor="{bg}" style="border-radius:2px;"><a href="{LANDING}" style="display:inline-block;padding:17px 25px;background:{bg};color:{fg};font-family:Jost,Arial,sans-serif;font-size:13px;font-weight:700;letter-spacing:1px;text-decoration:none;border:1px solid {bg};">{label}</a></td></tr></table>'
def p(text):return f'<p style="margin:15px 0 0;font-size:16px;line-height:1.65;color:#425045;">{text}</p>'
def h(text):return f'<h2 style="font-family:Oswald,Arial,sans-serif;font-size:30px;font-weight:600;line-height:1.15;letter-spacing:-.5px;margin:0;color:{FOREST};">{text}</h2>'
def main():
    hero=''.join(f'<td width="50%" valign="top"><a href="{LANDING}">{image(colors[name]["image"],"UltraSculpt Pocket Legging in "+name,300)}</a><p style="background:#E4EADF;margin:0;padding:13px 8px;font-size:11px;letter-spacing:1.5px;text-align:center;">{label}</p></td>' for name,label in [('Carbon','YOUR FIRST PAIR · CARBON'),('Grass Grey Green','YOUR SECOND PAIR · FREE')])
    benefits=''.join(f'<tr><td width="36" valign="top" style="padding:17px 0;border-bottom:1px solid #CCD7C7;font-size:13px;color:#5A745D;">{n}</td><td style="padding:15px 0;border-bottom:1px solid #CCD7C7;"><h3 style="margin:0;font-size:17px;font-weight:600;">{title}</h3><p style="margin:7px 0 0;font-size:14px;line-height:1.55;color:#425045;">{text}</p></td></tr>' for n,title,text in [('01','A smooth start.','A thick, high-rise waistband gives a smooth, held-in feel.'),('02','Less adjusting. More doing.','A stay-put fit designed for the way your day moves.'),('03','Your phone has a place.','A pocket on each side keeps the small essentials close.')])
    swatches=''.join(f'<td align="center" width="16.66%" style="padding:4px 2px;"><a href="{LANDING}" style="text-decoration:none;color:{FOREST};"><span style="display:inline-block;width:27px;height:27px;line-height:27px;border-radius:50%;border:1px solid #C8CEC4;background:{html.escape(c["hex"])};">&nbsp;</span><br/><span style="font-size:10px;line-height:1.4;display:inline-block;padding-top:6px;">{html.escape(c["name"])}</span></a></td>' for c in data['colors'][:6])
    cards=''.join(f'<td width="50%" valign="top" style="padding:{pad};"><a href="{LANDING}">{image(colors[name]["image"],"UltraSculpt Pocket Legging in "+name,260)}</a><p style="font-size:15px;margin:12px 0 0;font-weight:600;">{name}</p><p style="font-size:12px;line-height:1.6;margin:4px 0 0;color:#425045;">{desc}</p><a href="{LANDING}" style="font-size:12px;color:{FOREST};line-height:2.8;text-decoration:underline;">Choose your pair &rarr;</a></td>' for name,desc,pad in [('Hot Fudge','A warm neutral for your rotation.','0 7px 0 0'),('Carbon','A cool neutral to pair your way.','0 0 0 7px')])
    markup=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="color-scheme" content="light"/><title>{SUBJECT}</title><style>body,table,td,a{{-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%}}table{{border-collapse:collapse}}table,td{{mso-table-lspace:0;mso-table-rspace:0}}img{{-ms-interpolation-mode:bicubic}}@media only screen and (max-width:600px){{.wrap{{width:100%!important}}.pad{{padding-left:24px!important;padding-right:24px!important}}.headline{{font-size:37px!important}}.price{{font-size:36px!important}}.stack{{display:block!important;width:100%!important;box-sizing:border-box!important}}.detail-img img{{max-width:100%!important}}.benefits{{padding:28px 0 0!important}}.nav a{{font-size:10px!important}}}}</style></head><body style="margin:0;padding:0;background:#E9EDE5;font-family:Jost,Arial,sans-serif;color:{FOREST};"><div style="display:none;max-height:0;overflow:hidden;font-size:1px;line-height:1px;mso-hide:all;">{PREHEADER}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:20px 0;"><!--[if mso]><table role="presentation" width="600"><tr><td><![endif]--><table class="wrap" role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:{CREAM};">
<tr><td align="center" style="padding:22px 20px 16px;background:#FFFFFF;"><a href="{LANDING}" style="display:inline-block;text-decoration:none;">{image(cfg['images']['logo'],"Celeste L'Amour",48)}</a><p style="font-size:18px;letter-spacing:3px;margin:8px 0 0;color:{FOREST};">CELESTE L’AMOUR</p></td></tr>
<tr><td class="nav" style="background:#FFFFFF;padding:0 15px 18px;"><table role="presentation" width="100%"><tr><td width="33%" align="center"><a href="{LANDING}" style="font-size:11px;letter-spacing:1px;color:{FOREST};text-decoration:none;">SHOP THE OFFER</a></td><td width="34%" align="center"><a href="{cfg['pages']['size_chart']}" style="font-size:11px;letter-spacing:1px;color:{FOREST};text-decoration:none;">FIND YOUR FIT</a></td><td width="33%" align="center"><a href="{cfg['pages']['contact']}" style="font-size:11px;letter-spacing:1px;color:{FOREST};text-decoration:none;">NEED A HAND?</a></td></tr></table></td></tr>
<tr><td align="center" style="padding:11px 14px;background:{FOREST};color:{CREAM};font-size:11px;letter-spacing:1.5px;font-weight:600;">BUY 1, GET 1 FREE &nbsp; · &nbsp; FREE SHIPPING</td></tr>
<tr><td class="pad" align="center" style="padding:34px 42px 30px;"><p style="margin:0 0 13px;font-size:10px;letter-spacing:2px;">WELCOME TO CELESTE</p><h1 class="headline" style="font-family:Oswald,Arial,sans-serif;font-size:47px;line-height:1.04;font-weight:600;letter-spacing:-1.5px;margin:0;">Your everyday.<br/>Now, in twos.</h1>{p('Meet the UltraSculpt™ Pocket Legging.<br/>One for today. One for whatever comes next.')}</td></tr>
<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{hero}</tr></table></td></tr>
<tr><td align="center" class="pad" style="padding:29px 38px 34px;background:#FFFFFF;"><p style="font-size:12px;letter-spacing:2px;margin:0;">BUY ONE. GET YOUR SECOND FREE.</p><p class="price" style="font-family:Oswald,Arial,sans-serif;font-size:48px;line-height:1.1;font-weight:600;letter-spacing:-1px;margin:12px 0;">2 pairs. $49.95.</p><p style="margin:0;font-size:15px;">Free shipping. Your choice of colors.</p>{cta()}<p style="margin:15px 0 0;font-size:11px;line-height:1.5;color:#667467;">Offer applies to UltraSculpt leggings on the linked page.</p></td></tr>
<tr><td class="pad" style="padding:30px 38px;background:#E4EADF;">{h('Two pairs. Three easy choices.')}<table role="presentation" width="100%" style="margin-top:24px;"><tr><td valign="top" width="33%" style="padding-right:12px;"><p style="font-size:26px;margin:0 0 8px;">01</p><p style="font-size:14px;font-weight:600;margin:0;">Pick your first color.</p></td><td valign="top" width="34%" style="padding:0 9px;"><p style="font-size:26px;margin:0 0 8px;">02</p><p style="font-size:14px;font-weight:600;margin:0;">Choose your free color.</p></td><td valign="top" width="33%" style="padding-left:12px;"><p style="font-size:26px;margin:0 0 8px;">03</p><p style="font-size:14px;font-weight:600;margin:0;">Select size &amp; length.</p></td></tr></table>{p('Double up on a favorite or choose two different colors. The offer page adds both pairs together.')}</td></tr>
<tr><td class="pad" align="center" style="padding:38px 38px 26px;background:{CREAM};"><p style="font-size:10px;letter-spacing:2px;margin:0 0 12px;">MEET ULTRASCULPT</p>{h('The details you’ll reach for.')}{p('A flattering fit is a start. Practical details make it part of your routine.')}</td></tr>
<tr><td class="pad" style="padding:0 28px 38px;"><table role="presentation" width="100%"><tr><td class="stack detail-img" valign="middle" width="48%" align="center">{image(colors['Hot Fudge']['image'],'Side view showing the UltraSculpt high waistband and pocket',260)}</td><td class="stack benefits" valign="middle" width="52%" style="padding:0 0 0 23px;"><table role="presentation" width="100%">{benefits}</table></td></tr></table></td></tr>
<tr><td class="pad" align="center" style="padding:35px 38px;background:#FFFFFF;">{h('Keep a favorite.<br/>Try a new color.')}{p('Start with your everyday neutral, then make a little room for something different.')}<table role="presentation" width="100%" style="margin:23px 0 28px;"><tr>{swatches}</tr></table><table role="presentation" width="100%"><tr>{cards}</tr></table>{cta('BUILD YOUR TWO-PAIR SET')}</td></tr>
<tr><td class="pad" style="padding:35px 38px;background:{FOREST};color:{CREAM};"><p style="font-size:10px;letter-spacing:2px;margin:0 0 14px;">A LITTLE ABOUT CELESTE</p><h2 style="font-family:Oswald,Arial,sans-serif;font-size:32px;line-height:1.15;font-weight:600;margin:0;">For the day you actually have.</h2><p style="font-size:16px;line-height:1.65;margin:18px 0;">The workout. The coffee run. The plans that turn into other plans. Make room for pieces you can style around your own routine.</p><p style="font-size:16px;line-height:1.65;margin:0;">We’re glad you found us.<br/>With love, Celeste L’Amour</p></td></tr>
<tr><td class="pad" style="padding:35px 38px;background:{CREAM};">{h('A good fit starts here.')}<p style="font-size:16px;font-weight:600;margin:23px 0 8px;">Which size should I choose?</p><p style="font-size:15px;line-height:1.65;margin:0;color:#425045;">Check your measurements against the size guide before choosing. The offer page lists XS–XXL; check availability for your selection.</p><p style="font-size:16px;font-weight:600;margin:22px 0 8px;">7/8 or full length?</p><p style="font-size:15px;line-height:1.65;margin:0;color:#425045;">Choose the finish you prefer. 7/8 sits above the ankle; full length gives more coverage. Compare the lengths on the product page.</p><p style="font-size:16px;font-weight:600;margin:22px 0 8px;">Can I choose different colors?</p><p style="font-size:15px;line-height:1.65;margin:0;color:#425045;">Yes. Select your first color, then your free pair’s color. Both pairs use your selected size and length.</p><p style="font-size:13px;margin:23px 0 0;"><a href="{cfg['pages']['size_chart']}" style="color:{FOREST};text-decoration:underline;">Open the size guide &rarr;</a> &nbsp; <a href="{cfg['pages']['contact']}" style="color:{FOREST};text-decoration:underline;">Ask us a question &rarr;</a></p></td></tr>
<tr><td class="pad" align="center" style="padding:33px 38px;background:#E4EADF;"><p style="font-size:10px;letter-spacing:2px;margin:0 0 13px;">YOUR FIRST CELESTE SET</p>{h('One pair is just the beginning.')}<p style="font-size:18px;margin:16px 0 0;">Buy 1, Get 1 Free · 2 pairs for $49.95</p><p style="font-size:13px;margin:10px 0 0;">Free shipping included.</p>{cta('SHOP BUY 1, GET 1 FREE')}</td></tr>
<tr><td style="background:#FFFFFF;padding:22px 15px;"><table role="presentation" width="100%"><tr><td width="33%" align="center" style="font-size:11px;line-height:1.8;">FREE SHIPPING<br/>On this two-pair offer</td><td width="34%" align="center" style="font-size:11px;line-height:1.8;border-left:1px solid #D9E0D4;border-right:1px solid #D9E0D4;"><a href="{cfg['pages']['contact']}" style="color:{FOREST};text-decoration:none;">FIT QUESTIONS?<br/>Our team can help</a></td><td width="33%" align="center" style="font-size:11px;line-height:1.8;"><a href="{cfg['policies']['returns']}" style="color:{FOREST};text-decoration:none;">RETURNS<br/>Read our policy</a></td></tr></table></td></tr>
<tr><td align="center" style="padding:27px 24px;background:{FOREST};color:{CREAM};font-size:11px;line-height:1.9;"><p style="font-size:14px;letter-spacing:2px;margin:0 0 12px;">CELESTE L’AMOUR</p>{{{{ organization.full_address }}}}<br/><a href="{{% unsubscribe_link %}}" style="color:{CREAM};text-decoration:underline;">Unsubscribe</a> &nbsp;·&nbsp; <a href="{{% manage_preferences_link %}}" style="color:{CREAM};text-decoration:underline;">Manage preferences</a></td></tr>
</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'''
    soup=BeautifulSoup(markup,'html.parser')
    assert len(markup.encode())<90000
    assert all(x.get('alt') for x in soup.find_all('img'))
    assert not any(x in markup for x in ['WELCOME15','FRE100','10,837','79%','free returns'])
    for a in soup.find_all('a'):
        if any(x in a.get_text().upper() for x in ['SHOP','PAIR','SET','OFFER']):assert a['href']==LANDING
    (ROOT/'welcome01.html').write_text(markup,encoding='utf-8')
    plain=f'''WELCOME TO CELESTE L’AMOUR

Your everyday. Now, in twos.
Meet the UltraSculpt Pocket Legging. One for today. One for whatever comes next.

BUY 1, GET 1 FREE
2 pairs for $49.95, with free shipping on this offer.
Choose your two pairs: {LANDING}

HOW IT WORKS
1. Pick your first color.
2. Choose your free pair’s color.
3. Select your size and length. Both pairs use that selection.
Double up on a favorite or choose two different colors.

THE DETAILS YOU’LL REACH FOR
A thick, high-rise waistband for a smooth, held-in feel.
A stay-put fit designed for the way your day moves.
A pocket on each side for the small essentials.

YOUR COLOR ROTATION
Black, Carbon, Hot Fudge, Grass Grey Green, Volcanic Ash and Evening Red. Check availability on the offer page.

FOR THE DAY YOU ACTUALLY HAVE
The workout. The coffee run. The plans that turn into other plans. Make room for pieces you can style around your own routine.
We’re glad you found us. With love, Celeste L’Amour.

FIND YOUR FIT
Compare your measurements with the size guide. The offer page lists XS–XXL and 7/8 or full length. Check availability for your selection.
Size guide: {cfg['pages']['size_chart']}
Questions: {cfg['pages']['contact']}
Returns policy: {cfg['policies']['returns']}

Shop Buy 1, Get 1 Free: {LANDING}

{{{{ organization.full_address }}}}
Unsubscribe: {{% unsubscribe_link %}}
Preferences: {{% manage_preferences_link %}}
'''
    (ROOT/'welcome01.txt').write_text(plain,encoding='utf-8')
    manifest={'name':'DRAFT · Celeste · Welcome 01 · BOGO · Individual review','subject':SUBJECT,'subject_variants':[SUBJECT,'Welcome to Celeste. Your second pair is free.','Two UltraSculpt pairs. One $49.95 offer.'],'preheader':PREHEADER,'offer_ok':True,'offer':'Buy 1, Get 1 Free; two pairs for $49.95; free shipping','landing_page':LANDING,'sections':['Brand header and navigation','Offer announcement','Welcome hero and two-pair imagery','Price, offer terms and primary CTA','Three-step offer explanation','Product benefits with pocket photograph','Six-color shopping edit','Celeste introduction','Fit and offer FAQs','Closing offer and CTA','Service links and compliance footer'],'review_status':'Awaiting user design review; no other email should be redesigned yet','limitations':['No verified customer-review provenance available; no star count or testimonial reproduced','Landing page free-return claim differs from general policy; email links to policy without repeating blanket free-return promise','Checkout redemption not exercised during this design review']}
    (ROOT/'creative.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'REVIEW.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Welcome 01 · Celeste design review</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#E9EDE5;color:#0F3F1C;font:15px Arial}}header{{max-width:1080px;margin:0 auto;padding:30px 25px}}h1{{font-size:30px;margin:0 0 12px}}p{{line-height:1.6}}.badge{{font-size:11px;letter-spacing:2px}}.review{{display:grid;grid-template-columns:270px 1fr;gap:25px;max-width:1080px;margin:auto;padding:0 25px 35px}}aside{{background:#F5F5F2;padding:22px;align-self:start;position:sticky;top:20px}}li{{line-height:1.6;margin:10px 0}}iframe{{width:100%;height:3900px;border:0;background:white}}button{{padding:10px;background:#0F3F1C;color:white;border:0;cursor:pointer}}a{{color:#0F3F1C}}@media(max-width:800px){{.review{{display:block;padding:0 10px}}aside{{display:none}}}}</style><header><p class="badge">ONE EMAIL AT A TIME · DRAFT FOR REVIEW</p><h1>Welcome 01: Your everyday. Now, in twos.</h1><p><b>Subject:</b> {SUBJECT}<br/><b>Preview:</b> {PREHEADER}</p><button onclick="let f=document.querySelector('iframe');f.style.maxWidth=f.style.maxWidth?'':'375px'">Toggle phone width</button> &nbsp; <a href="welcome01.html">Open HTML source preview</a></header><div class="review"><aside><b>The complete email</b><ol>{''.join('<li>'+x+'</li>' for x in manifest['sections'])}</ol><p>All shopping links lead to your BOGO landing page.</p><p>Sample address appears in this review. Saved email uses Klaviyo’s organization address.</p></aside><iframe title="Welcome email design" src="rendered.html" onload="const f=this;new ResizeObserver(()=>f.style.height=f.contentDocument.documentElement.scrollHeight+'px').observe(f.contentDocument.body)"></iframe></div></html>''',encoding='utf-8')
    print('Built one welcome email:',len(markup.encode()),'bytes;',len(manifest['sections']),'sections')

if __name__=='__main__':main()
