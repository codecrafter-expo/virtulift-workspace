"""Build reviewable Celeste email drafts without altering the legacy pipeline."""
import hashlib
import html
import json
import re
from pathlib import Path
import yaml
from bs4 import BeautifulSoup
from inventory import ROOT

CFG=yaml.safe_load((ROOT.parent/'links.yaml').read_text(encoding='utf-8'))
PRODUCT=json.loads((ROOT/'backup/product-0.json').read_text(encoding='utf-8'))
SHOP='https://celestelamour.com/collections/leggings'
PDP='https://celestelamour.com'+PRODUCT['url']
CONTACT=CFG['pages']['contact']
IMAGES={k:CFG['images'][k] for k in ['logo','product','side_green','workout']}
IMAGES['detail']='https:'+PRODUCT['images'][1]
ALTS={'logo':"Celeste L'Amour",'product':'Sculpt Scrunch Pocket Legging in black, front view','side_green':'Sculpt Scrunch Pocket Legging in green, side and back view','workout':'Celeste activewear training photograph','detail':'Close view of the high waistband, side pocket and scrunch detail'}
OUT=ROOT/'emails'; OUT.mkdir(exist_ok=True)
E=[]

def add(key,group,subject,preheader,headline,body,cta='Explore the leggings',dest=SHOP,style='split',image='product',points=None,offer=False,source=None,dynamic=None):
    assert not offer or group in ['Welcome','Campaigns']
    E.append(dict(key=key,group=group,subject=subject,subject_variants=[subject,headline,{'Welcome':'A little introduction to Celeste','Campaigns':'Take a closer look at Celeste'}.get(group,'A note from Celeste L’Amour')],preheader=preheader,headline=headline,body=body,cta=cta,dest=dest,style=style,image=image,points=points or [],offer_ok=offer,source_message_id=source,dynamic=dynamic,reference='Gymshark April 2026 welcome / launch' if style in ['split','photo','grid'] else 'SKIMS January 2026 cart / lifecycle'))

WELCOME=[
('Welcome to Celeste — here’s $5 off','Meet your next everyday pair. Your welcome code is inside.','YOUR EVERYDAY STARTS HERE.','Welcome to Celeste L’Amour. Start with the pieces that fit into your day, from your morning plans to your evening reset. Use WELCOME15 for $5 off eligible one-time purchase products.','Find your first pair',SHOP,'split','product',True),
('A little more Celeste','Meet the pieces behind your everyday rotation.','ROOM FOR YOUR ROUTINE.','Some days call for a workout. Others call for a walk, coffee, and whatever comes next. Explore leggings you can style around your own routine.','Explore Celeste',SHOP,'photo','side_green',False),
('A closer look at Sculpt Scrunch','High waist. Four-way stretch. Pockets within reach.','IT’S IN THE DETAILS.','Meet the Sculpt Scrunch Pocket Legging. A high waistband, four-way stretch and side pockets bring the practical details together in one pair.','See the details',PDP,'feature','detail',False),
('See it from every angle','Take a closer look before you choose your pair.','YOUR NEXT CLOSE-UP.','The right pair deserves a closer look. Explore the product photos, fit details and customer reviews on the product page, then decide what works for you.','Take a closer look',PDP,'split','side_green',False),
('Let’s find your fit','Check the measurements before choosing your size.','START WITH YOUR FIT.','A label is only a starting point. Compare your measurements with the size guide, then check the fit and length options on the product page. Need a hand? Our team can help.','Open the size guide',CFG['pages']['size_chart'],'note','product',False),
('One pair. Your way.','Start with a color you love and make it your own.','MAKE IT YOUR ROTATION.','Keep it simple with black, or explore a different color for your next outfit. Add a favorite tee, layer up, and make the look yours.','Explore the colors',PDP,'grid','product',False),
('Your $5 welcome code','Use WELCOME15 if you haven’t redeemed it yet.','A LITTLE WELCOME, STILL HERE.','Still deciding on your first pair? WELCOME15 gives you $5 off eligible one-time purchase products. It can be used once per customer, so keep it handy when you’re ready.','Find your pair',SHOP,'offer','side_green',True),
('A note from Celeste','Thanks for making room for us in your inbox.','GLAD YOU’RE HERE.','We’re glad you found us. We’ll share product details, styling ideas and news from Celeste. If you ever need help choosing a size or finding something, our team is a message away.','Explore Celeste',SHOP,'note','product',False),
('Start with our best sellers','A simple place to begin your next browse.','THE EVERYDAY EDIT.','Not sure where to start? Take a look through our best-seller collection and find the pieces you want to wear your way.','Browse best sellers',CFG['collections']['best_sellers'],'split','product',False)]
welcome_ids=['VC78ai','RqeiwH','WMvX4a','SzD9qz','RWC6MW','XjTKjp','UUsPch','YviAdf','RRYQsy']
for n,(row,mid) in enumerate(zip(WELCOME,welcome_ids),1):
    subject,pre,head,body,cta,dest,style,img,offer=row
    add(f'w{n:02}','Welcome',subject,pre,head,body,cta,dest,style,img,offer=offer,source=mid)

CART=[
('Pick up where you left off','Ready for another look? Your next step is here.','STILL ON YOUR MIND?','Take another look at the pieces you chose. Check the size, color and current availability when you return.','Return to your selection','dynamic'),
('A little help with your decision','Fit questions? We’re here to help.','LET’S FIND YOUR FIT.','Before you decide, check your measurements against the size guide. For questions about fit, shipping or returns, visit our help links below.','Take another look','dynamic'),
('Take a closer look','The details can make the decision easier.','WORTH ANOTHER LOOK.','Revisit the product photos and details, compare the options, and choose the piece that works for you.','See your selection','dynamic'),
('Still deciding?','Here’s a simple way back to your selection.','WHEN YOU’RE READY.','No rush from us. If you’d like another look, return to your selection and check the current price and availability before ordering.','Return to your selection','dynamic')]
for group,prefix,ids,mode in [
('Added to Cart','atc',['WFtrvP','XQSgpF','WwcUP3','XFBKGT'],'added'),
('Checkout Recovery','co',['R3GgYC','Sd77Su','XAnLpV','TnvWLk'],'checkout'),
('Checkout Reminder','cr',['WAWJUL','TyuLb3'],'checkout'),
('Address Step','as',['U5JczW','Tn5TBV'],'checkout')]:
    rows=CART if len(ids)==4 else [CART[0],CART[3]]
    for n,(row,mid) in enumerate(zip(rows,ids),1):
        subject,pre,head,body,cta,style=row
        add(f'{prefix}{n:02}',group,subject,pre,head,body,cta,SHOP,style,source=mid,dynamic=mode)

for n,row in enumerate([
('TvKtiB','Something catch your eye?','Take another look at the piece you viewed.','A SECOND LOOK?','A little browsing can lead to a new favorite. Revisit the piece you viewed and explore the details at your own pace.'),
('R6ixbv','Make room for your next favorite','Revisit the details and decide what fits your day.','FIND YOUR EVERYDAY.','Looking for the right addition to your rotation? Take another look at the fit, fabric and available options before you choose.'),
('UFaict','One more look, whenever you’re ready','Your next browse starts here.','COME BACK TO YOUR FAVORITE.','If that piece is still on your mind, here’s your way back. Check its current colors, sizes and availability on the product page.')],1):
    mid,sub,pre,head,body=row
    add(f'br{n:02}','Browse Abandonment',sub,pre,head,body,'View the piece',SHOP,'dynamic',source=mid,dynamic='viewed')

pp=[
('Thank you for choosing Celeste','Need help with your order? Start here.','THANK YOU, FROM US.','Thank you for shopping with Celeste L’Amour. Keep your order confirmation handy, and contact our team if you have a question about your order.','Get order support',CONTACT,'note'),
('A little care goes a long way','Check your garment’s care label before washing.','CARE FOR YOUR FAVORITES.','Before the first wash, check the care label on your garment. Keep that label as your guide for washing, drying and looking after each piece.','Ask a care question',CONTACT,'editorial'),
('Your next outfit starts here','Explore another piece for your everyday rotation.','MAKE IT YOUR OWN.','A favorite pair is only the beginning. Browse the collection and find another color or style to wear your way.','Explore the collection',SHOP,'grid'),
('A note of thanks','We appreciate you choosing Celeste L’Amour.','YOU’RE PART OF CELESTE.','Thanks for choosing us. Whether this was your first order or another addition to your rotation, we appreciate it. If you need a hand with anything, we’re here.','Contact our team',CONTACT,'note')]
for n,(row,mid) in enumerate(zip(pp,['Whq6Fx','Wrzbyr','U28frj','WXWXPE']),1):
    sub,pre,head,body,cta,dest,style=row
    add(f'pp{n:02}','Post Purchase',sub,pre,head,body,cta,dest,style,source=mid)
# The inventory is the authority for the first post-purchase message ID.
summary=json.loads((ROOT/'backup/summary.json').read_text(encoding='utf-8'))
pp_source=next(f for f in summary if f['id']=='X4Aeb4')['messages']
next(e for e in E if e['key']=='pp01')['source_message_id']=pp_source[0]['id']

for n,(mid,sub,head,body) in enumerate([
('T3YFrh','How did it fit?','YOUR HONEST TAKE.','If your order has arrived and you’ve had a chance to try it, we’d love to hear what you think. Share what worked, what didn’t, and anything another shopper should know.'),
('YrgjWJ','Have a moment to share your thoughts?','TELL US HOW IT WENT.','Your feedback helps us understand your experience. If you’ve received your order, share your honest thoughts. Still waiting or need help? Contact our team below.')],1):
    add(f'rv{n:02}','Product Review',sub,'Share your experience when you’ve tried your order.',head,body,'Share your review',CFG['pages']['reviews'],'note',source=mid)

for n,(mid,sub,head,body) in enumerate([
('R6ihe2','Your restock update','BACK FOR ANOTHER LOOK.','You asked us to keep you in the loop. Visit the product page to check the current availability of the size and color you wanted.'),
('UFa4eY','Still interested in that piece?','CHECK YOUR SIZE.','If you’re still thinking about it, take another look at the current size and color options. Availability can change, so check the product page before ordering.')],1):
    add(f'bis{n:02}','Back in Stock',sub,'Check the current size and color options.',head,body,'Check availability',SHOP,'dynamic',source=mid,dynamic='viewed')

for n,(sub,head,body) in enumerate([
('Happy birthday from Celeste','A DAY FOR YOU.','Happy birthday from all of us at Celeste L’Amour. However you spend it, we hope you make a little time for yourself.'),
('A little birthday inspiration','MAKE IT YOUR DAY.','In the mood for a little outfit inspiration? Take a look through the collection and find something that feels like you.')],1):
    add(f'bd{n:02}','Birthday',sub,'A little note from Celeste L’Amour.',head,body,style='note' if n==1 else 'split',image='side_green')
for n,(sub,head,body,style) in enumerate([
('Thank you for coming back','GOOD TO SEE YOU AGAIN.','Thank you for choosing Celeste again. We appreciate every time you make us part of your wardrobe.','note'),
('A new way to wear your favorites','CHANGE UP YOUR ROTATION.','A different color can change the whole look. Browse the leggings collection and see what you’d like to wear next.','grid'),
('Your next Celeste find','FIND YOUR NEXT FAVORITE.','When you’re ready to add another piece, the collection is here to explore. Find the fit, color and details that feel right for you.','split')],1):
    add(f'vip{n:02}','VIP',sub,'Explore more from Celeste L’Amour.',head,body,style=style)
for n,(sub,head,body,style) in enumerate([
('It’s been a little while','COME TAKE A LOOK.','It’s been a while since we saw you at Celeste. If you’re in the mood to browse, here’s a simple way back to the collection.','split'),
('Meet your next everyday pair','GET BACK TO YOUR ROTATION.','From a familiar black pair to a different color, find something to build your next outfit around.','grid'),
('Still thinking about Celeste?','YOUR NEXT LOOK STARTS HERE.','Take another look at the collection, explore the details, and choose what suits you now.','editorial'),
('Keep in touch, your way','MAKE YOUR INBOX YOURS.','We’d love to stay in touch. Choose the email preferences that work for you, or use the unsubscribe link below whenever you need.','note')],1):
    add(f'wb{n:02}','Winback',sub,'A note for your next browse.' if n<4 else 'Choose how you hear from Celeste.',head,body,'Explore the collection' if n<4 else 'Manage preferences',SHOP if n<4 else '{% manage_preferences_link %}',style)

campaigns=[
('Your welcome offer, clearly stated','WELCOME15 gives eligible customers $5 off once.','YOUR $5 WELCOME.','Use WELCOME15 for $5 off eligible one-time purchase products. The code can be used once per customer. If you have already redeemed it, explore the collection for your next favorite.','Explore the collection',SHOP,'offer','product',True),
('Meet the Sculpt Scrunch Pocket Legging','High waist, four-way stretch and practical side pockets.','MEET YOUR NEXT EVERYDAY.','A high waist. Four-way stretch. Side pockets for the small essentials. Take a closer look at the Sculpt Scrunch Pocket Legging.','Meet the legging',PDP,'split','product',False),
('Choose your next color','Start with black or explore the available color options.','A COLOR FOR YOUR MOOD.','Build your outfit around a color you love. Keep black in the rotation or explore the other options on the product page.','Explore the colors',PDP,'grid','side_green',False),
('Find your fit before you choose','A quick check of the size guide is a good place to start.','FIT COMES FIRST.','Compare your measurements with the size guide before choosing. Then check the product page for length options and the fit details that matter to you.','Open the size guide',CFG['pages']['size_chart'],'editorial','product',False),
('Look after your Sculpt Scrunch leggings','Simple care instructions for your next wash.','KEEP THE ROUTINE SIMPLE.','For the Sculpt Scrunch Pocket Legging: machine wash cold with like colors and turn the garment inside out. Do not bleach, iron or dry clean. Always follow the care label on your pair.','See product care',PDP,'feature','detail',False),
('A note from Celeste L’Amour','A little outfit inspiration for the week ahead.','YOUR DAY. YOUR WAY.','There isn’t one way to wear Celeste. Start with a piece you love and make it part of your own routine. We’re glad to be a small part of it.','Explore Celeste',SHOP,'note','product',False),
('The Celeste best-seller edit','A place to start when you’re ready to browse.','START WITH THE FAVORITES.','Explore our best-seller collection and find your next everyday piece. Take your time with the photos, fit details and available options.','Browse best sellers',CFG['collections']['best_sellers'],'split','side_green',False),
('Your everyday layers start here','A simple base for your next outfit.','LAYER IT YOUR WAY.','Start with leggings, add a favorite tee, and reach for an extra layer when the day calls for it. Explore the collection for your next outfit base.','Build your everyday look',SHOP,'photo','product',False)]
for n,row in enumerate(campaigns,1):
    sub,pre,head,body,cta,dest,style,img,offer=row
    add(f'campaign{n:02}','Campaigns',sub,pre,head,body,cta,dest,style,img,offer=offer)

def esc(s):return html.escape(s,quote=True)
def img(key,width=600):
    src=IMAGES[key]+('&' if '?' in IMAGES[key] else '?')+'width='+str(width*2)
    return f'<img src="{esc(src)}" alt="{esc(ALTS[key])}" width="{width}" style="display:block;width:100%;max-width:{width}px;height:auto;border:0;"/>'
def button(label,url):
    return f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:22px auto 0;"><tr><td align="center" bgcolor="#0F3F1C" style="border-radius:2px;"><a href="{esc(url)}" style="display:inline-block;padding:16px 25px;border:1px solid #0F3F1C;font:700 14px Arial,sans-serif;letter-spacing:.5px;color:#ffffff;text-decoration:none;">{esc(label)}</a></td></tr></table>'
def paragraph(s):return f'<p style="margin:18px 0 0;font-size:17px;line-height:1.65;color:#3D473E;">{esc(s)}</p>'
def dynamic(e):
    # Preserve the field shapes actually used by each original flow, with explicit empty-event fallbacks.
    if e['dynamic']=='checkout':
        url="{% if event.extra.checkout_url %}{{ event.extra.checkout_url }}{% else %}"+SHOP+"{% endif %}"
        content='''{% if event.extra.line_items %}{% for item in event.extra.line_items %}<tr><td style="padding:20px;border-bottom:1px solid #E5E9E2;">{% if item.product.images.0.src %}<img src="{{ item.product.images.0.src }}" width="160" alt="The item in your selection" style="display:block;max-width:160px;width:100%;height:auto;margin:0 auto 16px;"/>{% endif %}<p style="font-size:18px;font-weight:bold;">{{ item.product.title|default:'Your selected item' }}</p><p style="font-size:14px;">{% if item.variant_title %}{{ item.variant_title }} · {% endif %}Quantity: {{ item.quantity|default:'1' }}</p></td></tr>{% endfor %}{% else %}<tr><td style="padding:26px;">Return to the store to review your selection and current availability.</td></tr>{% endif %}'''
    elif e['dynamic']=='added':
        url="{% if event.URL %}{{ event.URL }}{% else %}"+SHOP+"{% endif %}"
        content='''<tr><td style="padding:24px;">{% if event.ImageURL %}<img src="{{ event.ImageURL }}" width="240" alt="The product you added" style="display:block;width:100%;max-width:240px;height:auto;margin:0 auto;"/>{% endif %}<p style="font-size:20px;font-weight:bold;">{{ event|lookup:'Product Name'|default:'Your selected piece' }}</p>{% if event|lookup:'Variant Name' %}<p>{{ event|lookup:'Variant Name' }}</p>{% endif %}</td></tr>'''
    else:
        url="{% if event.URL %}{{ event.URL }}{% else %}"+SHOP+"{% endif %}"
        content='''<tr><td style="padding:24px;">{% if event.ImageURL %}<img src="{{ event.ImageURL }}" width="240" alt="The product you were interested in" style="display:block;width:100%;max-width:240px;height:auto;margin:0 auto;"/>{% endif %}<p style="font-size:20px;font-weight:bold;">{% if event.Name %}{{ event.Name }}{% else %}Find your next Celeste piece{% endif %}</p></td></tr>'''
    return '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F5F5F2;text-align:center;">'+content+'</table>'+button(e['cta'],url)

def render(e):
    title=f'<h1 class="headline" style="margin:12px 0 0;font-family:Oswald,Impact,Arial,sans-serif;font-size:42px;line-height:1.1;letter-spacing:-.5px;font-weight:600;color:#0F3F1C;">{esc(e["headline"])}</h1>'
    eyebrow='<p style="margin:0;font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#4C6850;">THE CELESTE EDIT</p>'
    copy=paragraph(e['body']); cta=button(e['cta'],e['dest']); content=''
    if e['style']=='split':
        content=f'<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td class="stack" width="300" style="vertical-align:middle;background:#E7EDE2;">{img(e["image"],300)}</td><td class="stack pad" width="300" style="padding:30px 24px;background:#F5F5F2;vertical-align:middle;">{eyebrow}{title}</td></tr></table></td></tr><tr><td class="pad" style="padding:12px 38px 36px;text-align:center;">{copy}{cta}</td></tr>'
    elif e['style']=='photo':
        content=f'<tr><td class="pad" style="padding:30px 38px;text-align:center;background:#F5F5F2;">{eyebrow}{title}</td></tr><tr><td align="center">{img(e["image"],420)}</td></tr><tr><td class="pad" style="padding:10px 38px 36px;text-align:center;">{copy}{cta}</td></tr>'
    elif e['style']=='grid':
        content=f'<tr><td class="pad" style="padding:34px 38px;text-align:center;">{eyebrow}{title}{copy}{cta}</td></tr><tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td width="50%" style="padding:0 4px 0 0;">{img("product",300)}</td><td width="50%" style="padding:0 0 0 4px;">{img("side_green",300)}</td></tr></table></td></tr><tr><td style="padding:18px;text-align:center;font-size:13px;">Explore the product page for available colors and sizes.</td></tr>'
    elif e['style']=='feature':
        content=f'<tr><td class="pad" style="padding:34px 38px;text-align:center;">{eyebrow}{title}{copy}{cta}</td></tr><tr><td>{img(e["image"])}</td></tr>'
    elif e['style']=='offer':
        content=f'<tr><td class="pad" style="padding:38px;text-align:center;background:#F5F5F2;">{eyebrow}{title}<p style="font-family:Oswald,Impact,sans-serif;font-size:88px;line-height:1;margin:28px 0;color:#0F3F1C;">$5 OFF</p><p style="font-size:17px;letter-spacing:4px;margin:0;">WELCOME15</p>{copy}{cta}</td></tr><tr><td align="center" style="padding:24px;">{img(e["image"],300)}</td></tr>'
    elif e['style']=='dynamic':
        content=f'<tr><td class="pad" style="padding:32px 38px;text-align:center;">{eyebrow}{title}{copy}</td></tr><tr><td class="pad" style="padding:0 38px 36px;">{dynamic(e)}</td></tr>'
    else:
        content=f'<tr><td class="pad" style="padding:40px 46px;background:#F5F5F2;">{eyebrow}{title}{copy}<p style="margin-top:24px;color:#0F3F1C;font-size:17px;">With love,<br/>Celeste L’Amour</p>{cta}</td></tr>'
    footer=f'''<tr><td style="padding:26px 20px;border-top:1px solid #DCE3D7;text-align:center;font-size:12px;line-height:1.8;background:#FFFFFF;color:#505A50;"><a href="{CONTACT}" style="color:#0F3F1C;">Need a hand?</a> &nbsp;·&nbsp; <a href="{CFG['pages']['size_chart']}" style="color:#0F3F1C;">Size guide</a> &nbsp;·&nbsp; <a href="{CFG['policies']['returns']}" style="color:#0F3F1C;">Returns policy</a></td></tr><tr><td style="background:#0F3F1C;color:#F5F5F2;padding:28px 25px;text-align:center;font-size:12px;line-height:1.8;">CELESTE L’AMOUR<br/>{{{{ organization.full_address }}}}<br/><a href="{{% unsubscribe_link %}}" style="color:#F5F5F2;text-decoration:underline;">Unsubscribe</a> &nbsp;·&nbsp; <a href="{{% manage_preferences_link %}}" style="color:#F5F5F2;text-decoration:underline;">Manage preferences</a></td></tr>'''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/><meta name="color-scheme" content="light"/><title>{esc(e['subject'])}</title><style>body,table,td,a{{-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%}}table,td{{mso-table-lspace:0;mso-table-rspace:0}}table{{border-collapse:collapse}}img{{border:0;outline:none;text-decoration:none;-ms-interpolation-mode:bicubic}}@media only screen and (max-width:600px){{.wrap{{width:100%!important}}.stack{{display:block!important;width:100%!important;box-sizing:border-box!important}}.stack img{{max-width:100%!important}}.pad{{padding:26px 22px!important}}.headline{{font-size:34px!important}}}}@media(prefers-color-scheme:dark){{body{{background:#E9EDE5!important}}}}</style></head><body style="margin:0;padding:0;background:#E9EDE5;font-family:Jost,Arial,sans-serif;color:#0F3F1C;"><div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;">{esc(e['preheader'])}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:24px 0;"><!--[if mso]><table role="presentation" width="600"><tr><td><![endif]--><table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#FFFFFF;"><tr><td align="center" style="padding:20px 25px;background:#FFFFFF;"><a href="{SHOP}" style="display:inline-block;">{img('logo',80)}</a></td></tr>{content}{footer}</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'''

def main():
    source_ids={m['id'] for f in summary for m in f['messages']}
    assert len(E)==49, len(E)
    assert {e['source_message_id'] for e in E if e['source_message_id']}==source_ids
    assert len({e['key'] for e in E})==49
    for e in E:
        markup=render(e)
        assert len(markup.encode())<90000
        assert '{% unsubscribe_link %}' in markup and '{% manage_preferences_link %}' in markup
        assert all(i.get('alt') for i in BeautifulSoup(markup,'html.parser').find_all('img'))
        assert not any(x in markup for x in ['FRE100','5%','20%','COMEBACK15','free returns','selling fast','expires','CSP'])
        if not e['offer_ok']: assert '$5' not in markup
        e['name']=f"DRAFT · Celeste · II 2026-10 · {e['group']} · {e['key']}"
        e['html_file']=f'emails/{e["key"]}.html'
        (ROOT/e['html_file']).write_text(markup,encoding='utf-8')
        plain=e['headline']+'\n\n'+e['body']+'\n\n'+e['cta']+': '+e['dest']+'\n\nCeleste L’Amour\n{{ organization.full_address }}\nUnsubscribe: {% unsubscribe_link %}\nPreferences: {% manage_preferences_link %}\n'
        if e['dynamic']:
            field='event.extra.checkout_url' if e['dynamic']=='checkout' else 'event.URL'
            plain=plain.replace(e['dest'],'{% if '+field+' %}{{ '+field+' }}{% else %}'+SHOP+'{% endif %}')
        (OUT/(e['key']+'.txt')).write_text(plain,encoding='utf-8')
        e['sha256']=hashlib.sha256((json.dumps({k:e[k] for k in ['subject','subject_variants','preheader','cta','dest']},sort_keys=True)+markup+plain).encode()).hexdigest()
        e['claims_status']='verified-source-wording; draft review pending'
    (ROOT/'creative-manifest.json').write_text(json.dumps(E,ensure_ascii=False,indent=2),encoding='utf-8')
    cards=''.join(f'<article data-group="{esc(e["group"])}"><div><h2>{esc(e["group"])} · {e["key"]}</h2><p><b>Subject:</b> {esc(e["subject"])}</p><p><b>Preview:</b> {esc(e["preheader"])}</p><a target="_blank" href="{e["html_file"]}">Open email</a> · <a href="emails/{e["key"]}.txt">Plain text</a></div><iframe loading="lazy" title="{esc(e["subject"])}" src="rendered/{e["key"]}-sample.html"></iframe></article>' for e in E)
    (ROOT/'REVIEW.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Celeste email review</title><style>body{margin:0;background:#e9ede5;color:#123c20;font:16px Arial}header{padding:35px;max-width:1250px;margin:auto}h1{font-size:38px;margin:0 0 12px}select,button{padding:12px;margin:12px 8px 0 0}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:24px;padding:0 28px 50px}article{background:white;border:1px solid #ccd8c8;overflow:hidden}article>div{padding:22px}h2{font-size:18px}p{line-height:1.5}iframe{width:100%;height:850px;border:0}a{color:#185c29}.mobile iframe{max-width:375px;display:block;margin:auto}.mobile article{background:#ddd}</style><header><h1>Celeste, reimagined for the inbox.</h1><p>49 drafts · 32 flow messages · 9 reusable lifecycle templates · 8 campaign formats</p><p>Research: SKIMS recovery hierarchy and Gymshark welcome/product-led campaigns. All originals remain unchanged. Previews use synthetic sample data. Dynamic product blocks need a real Klaviyo event preview before activation.</p><select id="filter"><option>All</option>'''+''.join(f'<option>{esc(g)}</option>' for g in dict.fromkeys(e['group'] for e in E))+'''</select><button onclick="document.querySelector('main').classList.toggle('mobile')">Toggle 375px preview</button></header><main>'''+cards+'''</main><script>document.querySelector('#filter').onchange=e=>{document.querySelectorAll('article').forEach(a=>a.hidden=e.target.value!=='All'&&a.dataset.group!==e.target.value)}</script></html>''',encoding='utf-8')
    print('Built',len(E),'drafts; all',len(source_ids),'source flow messages mapped; local static QA passed.')

if __name__=='__main__':main()
