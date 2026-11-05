from pathlib import Path
import shutil, re
from bs4 import BeautifulSoup
base=Path(__file__).parent
src=base/'offer-leggings-only';out=base/'offer-v3-bundles';out.mkdir(exist_ok=True)
for f in ['app.js','style.css','supplier-catalog.js','supplier-catalog.json']:
 shutil.copy2(src/f,out/f)
shutil.copytree(src/'assets',out/'assets',dirs_exist_ok=True)
doc=BeautifulSoup((src/'index.html').read_text(encoding='utf-8'),'html.parser')
ref=BeautifulSoup((base/'v6-claude-handoff/package/source-v3/storefront.html').read_text(encoding='utf-8'),'html.parser')
def html(s):return BeautifulSoup(s,'html.parser')
doc.title.string='Celeste L’Amour · V3 bundle preview'
doc.select_one('head').append(html('<link rel="stylesheet" href="v3.css?v=1">'))
doc.select_one('.previewbar>span').string='V3 + BUNDLE OFFERS · LOCAL PREVIEW'
header=doc.select_one('header');header.clear()
header.append(html('''<button class="nav-icon" id="menu" aria-label="Open menu"><svg viewBox="0 0 24 24"><path d="M3 5h18M3 12h18M3 19h18"/></svg></button><a class="brand" href="#">CELESTE L’AMOUR</a><div class="header-actions"><button class="nav-icon" id="help" aria-label="Fit guide"><svg viewBox="0 0 24 24"><circle cx="12" cy="7" r="4"/><path d="M3 23v-3a9 9 0 0 1 18 0v3"/></svg></button><button id="bag" class="nav-icon" aria-label="View preview bag"><svg viewBox="0 0 24 24"><path d="M4 8h16v15H4zM8 8V5a4 4 0 0 1 8 0v3"/></svg><span id="bagcount">0</span></button></div>'''))
announcement=doc.select_one('.announcement');announcement.extract();header.insert_after(announcement)
announcement.string='EARLY BLACK FRIDAY SALE · BUY 1, GET 1 FREE + FREE SHIPPING'
doc.select_one('.gallerytag').decompose();doc.select_one('.herocaption').decompose();doc.select_one('.galleryfooter').decompose()
doc.select_one('.hero-wrap').append(html('<span class="model-label">Model is 5′9″ wearing size S</span>'))
doc.select_one('#gallerycolors').insert_before(html('<div class="gallery-color-label"><b>Colour</b> <span id="gallerycolorname">Black</span></div>'))
purchase=doc.select_one('.purchase')
for el in list(purchase.children):
 if getattr(el,'get',None) and 'stepheading' in el.get('class',[]):break
 el.extract()
intro='''<div class="product-intro"><a class="rating" href="#reviews"><span class="stars">★★★★★</span><span>Rated <b>4.6 Excellent</b></span><span class="review-count">10,837+ reviews</span></a><p class="product-brand">Celeste L'Amour UltraSculpt™</p><h1><span>High-Waisted Tummy Control</span> Leggings</h1><h2 class="tagline">A smoother silhouette. Comfort you can live in.</h2><p class="product-description"><strong>See a smoother silhouette the moment you pull them on. A noticeably flatter, firmer midsection all day — backed by our 30-day money-back guarantee.</strong> A triple-layer sandwich waistband holds you in without the squeeze, buttery-soft four-way stretch moves with you, and two side pockets sit deep enough for your phone.</p></div>'''
intro=html(intro)
benefits=doc.new_tag('ul',attrs={'class':'v3-benefits'})
for el in ref.select('.clx-sq-benefit')[:4]:
 clean=str(el).replace('viewbox=','viewBox=').replace('�','—');benefits.append(html(clean))
intro.select_one('.product-intro').append(benefits);purchase.insert(0,intro)
doc.select_one('.color-editor')['hidden']=''
doc.select_one('.customizer>.stepheading').decompose()
doc.select_one('.instruction').insert_after(html('<p id="progress" class="pair-progress" aria-live="polite"></p>'))
doc.select_one('.same').insert_after(html('<p id="fitcontext" class="fit-context"></p>'))
doc.select_one('footer').clear();doc.select_one('footer').append(html('<b>CELESTE L’AMOUR</b><nav><a href="#product-details">Product details</a><a href="#reviews">Reviews</a><button id="footerfit">Size guide</button></nav>'))
details_container=doc.new_tag('section',id='product-details',attrs={'class':'product-details'})
details_container.append(html('<h2>Product Details</h2>'))
detail_heading=next((h for h in ref.select('h2') if h.get_text(strip=True)=='Product Details'),None)
if detail_heading:
 for h in detail_heading.parent.select('h3'):
  parent=h.parent.parent
  title=h.get_text(' ',strip=True).replace('�','™')
  lines=[]
  for e in parent.select('h4,p,li'):
   t=e.get_text(' ',strip=True).replace('�','×')
   if t and t!='7/8 Length' and t not in lines:lines.append(t)
  d=doc.new_tag('details');summary=doc.new_tag('summary');summary.string=title;d.append(summary)
  for line in lines:
   p=doc.new_tag('p');p.string=line;d.append(p)
  details_container.append(d)
doc.select_one('main').insert_after(details_container)
reviews=html('''<section id="reviews" class="reviews"><h2>Reviews</h2><div class="review-summary"><span class="stars">★★★★★</span><b>4.6 Excellent</b><span>10,837+ reviews</span></div><p class="snapshot-note">Review summary carried over from the existing product page. The live review feed will remain connected when implemented in Shopify.</p></section>''')
details_container.insert_after(reviews)
fabric=html('''<section class="fabric"><h3>Curve-Hugging, UltraSculpt™ Fabric</h3><p>Highlight your curves with our contour-sculpting fabric.</p><ul><li>Four-way stretch</li><li>Breathable</li><li>Soft and sleek</li><li>Compression for shaping</li><li>Moisture-wicking</li></ul><h3>What Our Community Loves</h3><p>49 customers love its flattering, tummy-sculpting fit.<br>72 customers rave about its curve-lifting effect.</p><h3>Designed for</h3><p>Yoga, Pilates, Workouts, Office/Commute, Travel</p></section>''')
doc.select_one('.buyarea').insert_after(fabric)
doc.select_one('.previewnote').string='Local design preview only. Existing V3 copy, review counts and model label are preserved for layout review and require confirmation for the supplier product before launch. Color edits are illustrative; shipping dates, stock and payment eligibility are not live. No real orders are placed.'
doc.body.append(html('''<dialog id="guide"><button class="close" id="closeguide" aria-label="Close guide">×</button><div id="guidecontent"></div></dialog><dialog id="navigation"><button class="close" id="closenav" aria-label="Close menu">×</button><h2>Celeste L’Amour</h2><a href="#offers">Choose your offer</a><a href="#customizer">Choose colors & fit</a><a href="#product-details">Product details</a><a href="#reviews">Reviews</a></dialog>'''))
doc.body.append(html('<script src="v3.js?v=1"></script>'))
(out/'index.html').write_text(str(doc),encoding='utf-8',newline='\n')
print(out)
