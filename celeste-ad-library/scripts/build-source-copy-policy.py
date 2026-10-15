"""Reviewed Oct 14 source transformations; rerun explicitly after reviewing new sources.

Keep source whitespace and Unicode emphasis. Product/offer details are contextual;
testimonials and proof are retained for this internal library at the owner's request.
This script is not run automatically when new, unreviewed source copy arrives.
"""
import json
from pathlib import Path
import re
import unicodedata
from copy_adaptations import source_hash

ROOT = Path(__file__).resolve().parents[1]
BRAND = 'Celeste L’Amour'
PRODUCT = 'UltraSculpt'
URL = 'https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95'
OFFER = 'Buy 1, Get 1 Free · 2 pairs $49.95 · Free shipping'

def styled(text, example):
    # Preserve the source's mathematical bold / sans-bold / italic alphabet.
    letter = next((c for c in example if 'MATHEMATICAL' in unicodedata.name(c, '') and c.isalpha()), None)
    if not letter:
        return text
    name = unicodedata.name(letter)
    prefix = name.split(' CAPITAL ')[0].split(' SMALL ')[0]
    result = ''
    for c in text:
        category = 'CAPITAL' if c.isupper() else 'SMALL'
        if c.isascii() and c.isalpha():
            try: c = unicodedata.lookup(prefix + ' ' + category + ' ' + c.upper())
            except KeyError: pass
        elif c.isascii() and c.isdigit():
            digit_prefix = prefix.replace(' ITALIC', '')
            try: c = unicodedata.lookup(digit_prefix + ' DIGIT ' + ['ZERO','ONE','TWO','THREE','FOUR','FIVE','SIX','SEVEN','EIGHT','NINE'][int(c)])
            except KeyError: pass
        result += c
    return result

def replace(text, old, new):
    # Map normalized matching offsets back to the original styled characters.
    normalized, offsets = '', []
    for i, c in enumerate(text):
        value = unicodedata.normalize('NFKC', c)
        normalized += value
        offsets.extend([i] * len(value))
    matches = list(re.finditer(re.escape(unicodedata.normalize('NFKC', old)), normalized, re.I))
    for match in reversed(matches):
        start, end = offsets[match.start()], offsets[match.end()-1] + 1
        text = text[:start] + styled(new, text[start:end]) + text[end:]
    return text

def lines(source, translations):
    rows = source.split('\n')
    assert sum(bool(row.strip()) for row in rows) == len(translations), (rows, translations)
    translated = iter(translations)
    return '\n'.join(re.match(r'^\s*', row)[0] + next(translated) + re.search(r'\s*$', row)[0] if row.strip() else row for row in rows)

# Full English translations retain each original nonblank line and its whitespace.
TRANSLATIONS = {
 'hero-05': ['😍 Top offer 😍 UltraSculpt sport leggings 🍑', '🚚 Fast delivery', URL],
 '03-02-V3913': [
  'The offer is finally live!☀️Buy 1, Get 1 Free!' + URL + ' ←',
  'Get 2 pairs for $49.95!', '✅ Enjoy free shipping at checkout',
  'Why EVERYONE loves UltraSculpt ... 🤍', '🍑 Shapes a beautiful silhouette',
  '♻️ Visibly conceals cellulite', '👀 Completely opaque',
  'PS: Enjoy 30-day free returns ❤️'],
 '04-01-V4988': [
  '🎟️ The Celeste L’Amour offer is now available — get 2 pairs for $49.95.',
  'Discover UltraSculpt and enjoy Buy 1, Get 1 Free on your next pair.',
  'Explore the benefits designed for our community:',
  '✨ Buy 1, Get 1 Free → get your second pair FREE',
  '✨ 2 pairs for $49.95', '✨ Free shipping on your order',
  '✨ Choose your favorite colors',
  'Find your favorite pair… and get a second pair free.',
  'If you want everyday comfort, your favorite colors and an offer to enjoy:',
  '👉 Shop UltraSculpt now and get your second pair free.',
  'Your future self will thank you. 💛'],
 '04-03-U0805': ['"UltraSculpt leggings have 5000 5-star reviews!', '🌟🌟🌟🌟🌟"'],
 '07-02-V0760': ['Your curves called ☎️', 'We answered with Buy 1, Get 1 Free'],
 '08-01-V0625': ['Look stylish and comfortable so you can push yourself with confidence through every rep.'],
 '13-03-V15667': ['Thousands have seen the difference in 2 weeks.', 'Want sculpted legs for summer? Now is the time 🌸'],
 '18-03-U0010': ['2 High-Waisted UltraSculpt Leggings', '💥 Soft stretch fabric', '✅ Not see-through', '✅ Does not highlight cellulite'],
 '24-01-W0774': ['You may be doing everything right… but still feeling stuck?', 'Here are the 3 mistakes that keep 90% of women from losing weight despite their efforts.', 'Number 3 is the most overlooked… yet it is the key.'],
 '24-02-V29735': ['UltraSculpt leggings have 500 5-star reviews!', '🌟🌟🌟🌟🌟'],
 '25-01-V3934': [
  'The offer is finally live!☀️ Get 2 pairs for $49.95!', URL + ' ←',
  '✅ Simply enjoy Buy 1, Get 1 Free',
  'UltraSculpt leggings lift your silhouette, shape your legs, improve circulation and are incredibly comfortable to wear! 💕',
  'Get the offer now:', URL + ' ←', 'PS: Enjoy 30-day free returns ❤️', 'What are YOU waiting for?'],
 '25-02-V15335': [
  'Do you have clothes you will wear "someday"?', 'I used to, too.',
  'I bought a size bigger.', 'I chose fabrics that hung loosely.', 'I avoided anything fitted.',
  'It was not a weight problem.', 'It was a texture problem. The way everything showed.',
  'And a bigger size does not fix that — it just hides it, and not very well.',
  'A friend mentioned UltraSculpt™ almost in passing.', 'She told me that since wearing them, her clothes fit differently.',
  'I ordered them without expecting much.', 'The first time I put them on, I noticed everything fit differently.',
  'As if everything was more in place.', 'I put on jeans I had not touched in months.', 'I buttoned them up. I looked at myself.',
  'I had not lost a single pound.', 'But the outline was different. Smoother.',
  'Without that feeling that something is sticking out where it should not.',
  'Since then, I open my wardrobe differently.', 'I choose what I feel like wearing. Not what hides things.',
  'BUY 1, GET 1 FREE', 'LINK: ' + URL],
 '28-02-W0757': ['Almost sold out ⏳ UltraSculpt leggings are nearly gone… Enjoy Buy 1, Get 1 Free before it is too late 😍'],
}
# Ad-specific changes: preserve the hook and format; adapt incompatible product,
# audience, offer, subscription and promotional mechanics instead of copying them.
CHANGES = {
 'fb-01': [('riding leggings','UltraSculpt leggings'),('Stronger grip','Supportive fit'),('Better grip','Supportive fit'),('Millie ','')],
 'fb-02': [('Simple Seamed Flared Leg Yoga Legging','UltraSculpt High-Rise Pocket Legging')],
 'fb-03': [('Riding Leggings','UltraSculpt Leggings')],
 'fb-04': [('Snakes & Flowers','UltraSculpt'),('Handmade with love','Made for everyday comfort')],
 'fb-06': [('Basic High Waisted Leggings','UltraSculpt High Waisted Leggings'),('Get 20% off first order(code:ML20)','Buy 1, Get 1 Free'),('Butt Lift Design','High-Rise Sculpting Design')],
 'fb-08': [('Happy Birthday leggings','UltraSculpt leggings')],
 'fb-09': [('Buy 2 Get 15%','Buy 1, Get 1 Free'),('Buy 3 Get 20%','2 pairs $49.95'),('No front seam, no camel-toe','High-rise fit, everyday comfort'),('Hidden scrunch,Cargo pockets','Sculpting fit,Side pockets')],
 'fb-10': [('Yeoreo Eddiy 31.5" Straight Leggings','UltraSculpt High-Rise Pocket Leggings'),('Buy 3 Get 20% OFF','Buy 1, Get 1 Free'),('Buy 2 Get 15% OFF','2 pairs $49.95'),('High-waist straight-leg','High-waist sculpting fit'),('Fast global shipping and stress-free','Free shipping and stress-free')],
 'fb-11': [('Buy 3 Get 15% OFF','Buy 1, Get 1 Free'),('Buy 2 Get 10% OFF','2 pairs $49.95'),('Available in styles and lengths','Available in sizes and colors'),('Utility pockets and high tech fabric','Side pockets and soft stretch fabric'),('Fast global shipping and stress-free','Free shipping and stress-free')],
 'fb-12': [('Trendy V-waistband','Trendy high-rise waistband'),('Flare Leggings','UltraSculpt Leggings'),('Buy 3 Get 15%','Buy 1, Get 1 Free'),('[ CODE:YEO15 ]','[ 2 PAIRS $49.95 ]'),('Buy 2 Get 10%','Free shipping'),('[ CODE:YE10 ]','[ NO CODE NEEDED ]'),('Scrunch butt, V cross waistband','Sculpting fit, high-rise waistband'),('Two inseam length options','Side pockets for essentials'),('Vintage flared pants','Versatile everyday leggings')],
 'fb-13': [('Stylish Cargo Flare Pocket Leggings','Stylish UltraSculpt Pocket Leggings'),('Buy 2 Save 15%','Buy 1, Get 1 Free'),('Buy 3 Save 20%','2 pairs $49.95'),('Exclusive Discount: Only for Cargo Style','Special Offer: UltraSculpt Pocket Leggings'),('Cargo pockets','Side pockets'),('No front seam, no camel toe','High-rise fit, everyday comfort')],
 'fb-14': [('Cartoonized Leggings','UltraSculpt Leggings'),('Cartoon-ize','Refresh')],
 'hero-01': [('organic leggings','UltraSculpt leggings')],
 'hero-02': [('signature Rep fabric','soft stretch fabric'),('26” inseam for a flattering, full-length fit','A flattering, full-length fit'),('No front seam for a distraction-free silhouette','Side pockets for your everyday essentials'),('Shop Progression','Shop UltraSculpt')],
 'hero-03': [('NKD V Scrunch','UltraSculpt'),('NKD leggings and shorts','UltraSculpt leggings'),('Scrunch','Comfort')],
 'hero-04': [('ZASUWA LEGGINGS','ULTRASCULPT LEGGINGS')],
 'hero-06': [('Define Flared Tights','UltraSculpt Pocket Leggings'),('Flared leggings & tights - ICANIWILL | ICIW','Pocket leggings - UltraSculpt | Celeste L’Amour')],
 'hero-07': [('Sharp Leggings','UltraSculpt Leggings'),('Laser cut seams','Practical side pockets'),('Bonded waistband','High-rise waistband')],
 'hero-09': [('Solid Ribbed Flared Seamless Legging','UltraSculpt High-Rise Pocket Legging'),('Enjoy 20% off entire order(code:QM20)','Enjoy Buy 1, Get 1 Free'),('Flared Seamless Legging','High-Rise Pocket Legging'),('Stylish Ribbed design','Stylish sculpting design'),('Free shipping over $49','Free shipping')],
 'hero-11': [('responsive belly panel','high-rise waistband'),('your bump','your waist'),('maternity leggings','UltraSculpt leggings')],
 'hero-12': [('News coming soon!','Meet UltraSculpt!'),('pants','leggings'),('ZIP POCKETS','SIDE POCKETS'),('*Will release Wednesday','*Buy 1, Get 1 Free')],
 'hero-13': [('Free standard shipping over 350zł and free returns.','Free shipping and 30-day free returns.'),('THE FIRST-EVER FIGS SCRUBLEGGING™️','ULTRASCULPT POCKET LEGGINGS™️')],
 'hero-14': [('Cherry Blossom Leggings','UltraSculpt Leggings'),('Bold, One-of-a-kind Prints','Sculpting, High-Rise Fit'),('Sustainably Handmade','Made for Everyday Comfort')],
 'hero-15': [('an Extra 15% savings with CODE: 15FANKA','Buy 1, Get 1 Free — 2 pairs $49.95')],
 '01-01-C0130': [('After growing a tiny human, mamas','After a busy day, you'),('Snapback Postpartum Leggings','UltraSculpt Pocket Leggings'),('hospital bag','everyday bag'),('perfect for both vaginal delivery and ongoing c-section recovery so that the compression area sits above your waist (or c-section incision)','perfect for everyday movement so that the supportive waistband sits above your waist'),('after baby','every day'),('postpartum leggings','everyday leggings')],
 '01-02-U0724': [('Black Friday','Buy 1, Get 1 Free'),('Shaping Leggings at a 50%OFF.','UltraSculpt Leggings — 2 pairs for $49.95.')],
 '01-03-V12794': [('Vegan Leather Leggings','UltraSculpt Pocket Leggings'),('Built-in shaping panels add','A high-rise waistband adds')],
 '03-01-V9228': [("Fanka's body sculpt leggings","Celeste L’Amour's UltraSculpt leggings"),('full-length leggings and shorts','full-length leggings')],
 '04-02-U0629': [('Chill & Conquer Lounge Set','UltraSculpt Pocket Leggings'),('Chill & Conquer set','UltraSculpt legging'),('with the set that moves','with the legging that moves'),("This set isn't","This legging isn't"),('One Set Does','One Pair Does')],
 '05-02-U0106': [('Terra','UltraSculpt'),('*Use code FIRST10 to get a discount off your first purchase.','*Buy 1, Get 1 Free — 2 pairs for $49.95 with free shipping.')],
 '05-03-V16570': [('High Waist Threaded Legging','UltraSculpt High Waist Pocket Legging'),('classic thread design','classic sculpting design')],
 '06-01-V30313': [('Ines riding leggings','UltraSculpt leggings'),('in the stable','on a walk')],
 '07-01-V2313': [('Transcend','UltraSculpt')],
 '08-02-C0138': [('Lululemon Quality at Half the Price','Premium Comfort at a Great Price')],
 '08-03-W1191': [('designs and original patterns','designs and beautiful colors'),('Voodoo Collection','UltraSculpt Collection')],
 '09-01-V9230': [('FeelSculpt','UltraSculpt'),('Sculp & Lift Leggings','High-Rise Pocket Leggings')],
 '10-01-W0060': [('The Pump','UltraSculpt'),('Pump','UltraSculpt'),('7 colors','multiple colors')],
 '13-01-U0559': [('Fusion','UltraSculpt')],
 '14-01-V9557': [('bold prints','sculpting fits'),('Bold, One-of-a-kind Prints','Sculpting, High-Rise Fit'),('Sustainably Handmade','Made for Everyday Comfort')],
 '14-03-V14107': [('Flare Pants','UltraSculpt Pocket Leggings'),('Longer, Smoother & Comfier','Softer, Smoother & Comfier')],
 '15-02-U0758': [('Get 20% off your first pair of 5* rated Power Leggings with code POWER20. And then? Treat yourself to the new matching bra (new customers only).','Buy 1, Get 1 Free on 5* rated UltraSculpt Leggings. And then? Treat yourself to a second pair — 2 pairs for $49.95, with free shipping.'),('20% off Power Leggings','Buy 1, Get 1 Free on UltraSculpt Leggings')],
 '15-03-V9227': [('Body Sculpt Leggings','UltraSculpt Leggings')],
 '16-01-V0261': [('Invisible Scrunch Tights','UltraSculpt Pocket Leggings')],
 '16-02-V11273': [('American pride','everyday confidence'),('American Patriot Leggings','UltraSculpt Pocket Leggings'),('Unique American design','Sculpting high-rise design'),('Up to 15% off, but only for a limited time!','Buy 1, Get 1 Free — 2 pairs for $49.95!'),('patriotic pair','UltraSculpt pair'),('Patriotic Leggings','UltraSculpt Leggings')],
 '17-01-W1154': [('Faux Leather Leggings','UltraSculpt Pocket Leggings')],
 '18-02-C0116': [('Kids outgrown their leggings again?','Ready to refresh your leggings again?'),('some unbeatable bundle offers for a limited time: 3 for 20% off, 4 for 25%, or 5 for a huge 30% saving.','an unbeatable offer: Buy 1, Get 1 Free — 2 pairs for $49.95 with free shipping.'),('SootheKnit™ fabric','UltraSculpt™ fabric'),('babies and sensitive little ones','your everyday comfort'),('Save Up To 30%','Buy 1, Get 1 Free')],
 '19-01-C0032': [('2 Leggings for £24 with your Fabletics subscription.','2 UltraSculpt Leggings for $49.95 — Buy 1, Get 1 Free.'),('Shop or skip each month to avoid £49 charge.','Shop your favorite colors with free shipping.')],
 '22-01-U0012': [('my new print','my new color')],
 '22-02-U0303': [('Hand-Made In The USA','Made For Everyday Comfort')],
 '22-03-U0250': [('Sustainably Handmade','Made for Everyday Comfort'),('every pattern tells a story','every color tells a story')],
 '23-01-V15386': [('Amy Leggings','UltraSculpt Leggings')],
 '23-02-C0149': [('Up to 50% off. But not for long.','Buy 1, Get 1 Free. 2 pairs for $49.95.')],
 '23-03-V4926': [('3D sculpting short-leggings','UltraSculpt sculpting leggings')],
 '26-01-C0010': [('Hiking Pants','UltraSculpt Leggings'),('Tapered legs make it easy to get into a pair of high hiking shoes.','Full-length legs make it easy to pair with your favorite shoes.'),('Wind and water-repellent materials','Soft and stretchy fabric'),('Reinforced panels in the front, knees and seat.','A sculpting fit for everyday movement.'),('Adjustment options in the hip and ankles for a better fit.','A high-rise waistband for a supportive fit.'),('The hiking pants come with several pockets','The UltraSculpt leggings come with side pockets')],
 '26-02-V30360': [('Riding Leggings','UltraSculpt Leggings')],
 '28-03-W0230': [('Our Biggest SALE of the year is coming! BLACK FRIDAY Starts Thursday 11/21 at 6am PST!','Our UltraSculpt offer is here! Buy 1, Get 1 Free — 2 pairs for $49.95!'),('Download our app for 1 hour early access!','Shop our website for free shipping!'),('#blackfriday','#buy1get1free')],
}
CHANGES['hero-08'] = CHANGES['fb-10']
CHANGES['26-01-C0010'].append(('come with several pockets','come with side pockets'))

BRANDS = ['We are Pomme','Pomme','Mooslover','FIERCEPULSE','Fanka','Yeoreo-Us','Yeoreo','PACT','LSKD','Ryderwear','Zasuwa','ICANIWILL','ICIW','STRONGER','Go Colors','BLANQI','BARA Sportswear','BARA','FIGS','Preggo Leggings','Shapenwear','Honeylove','BoomBooty','Cellumove','Making Moves','VivaCuerpo','AYBL','DHVANI','Sweaty Betty','Athleta','adidas','Sand Cloud','POPFLEX','Luveon','Muscle Nation','Kica Active','Halara','Active Basics','GearBunch','Oner Active','SPANX','Peachista','SET Active','Little & Lively','Fabletics','Paragon Fitwear','AvaRose','Lorna Jane','Thrivin Gymwear','Thrivin','PLUMI','LOODS Bodywear','Bombshell Sportswear','bombshellsportswear']
URL_RE = re.compile(r'(?:https?://|www\.)[^\s<>"←⬅️]+|\b(?:[\w-]+\.)+(?:com|co|de|it|es|au|ly)(?:/[^\s<>"←⬅️]*)?', re.I)

def common(text):
    text = URL_RE.sub(lambda m: URL + ('.' if m[0].endswith('.') else ''), text)
    for old in BRANDS:
        # Brands in hashtags need a single valid hashtag token.
        text = replace(text, '#' + old, '#CelesteLAmour')
        text = replace(text, old, BRAND)
    for old in ['IONIX Anti-Cellulite Leggings','IONIX 3D cellulite-reducing leggings','IONIX leggings']:
        text = replace(text, old, 'UltraSculpt leggings')
    text = replace(text, 'IONIX', PRODUCT)
    return text

def contextual(text, ad_id):
    for old, new in CHANGES.get(ad_id, []):
        text = replace(text, old, new)
    return common(text)

# Owner-supplied product-page credibility, October 14. The separate checkout
# figures describe a broader surface and are not blended with the product rating.
CREDIBILITY = {
    'description': '4.6★ · 10,837 reviews · 30-day returns',
    'productRating': 4.6,
    'productReviewCount': 10837,
    'returnWindowDays': 30,
    'source': 'Owner-provided UltraSculpt landing-page and mobile-checkout screenshots, 2026-10-14',
    'productScreenshot': 'codex-clipboard-bf67753b-c915-4719-af7e-e33b4518de19.png',
    'checkoutScreenshot': 'codex-clipboard-7de6c6eb-194c-4d6a-b1bf-9bfc2e05e32a.png',
    'checkoutFiguresKeptSeparate': {'rating':4.8,'reviews':22104,'customerPurchases':'500K+'},
}

def remove_inline_hook_urls(text):
    rows = []
    for row in text.split('\n'):
        match = URL_RE.search(row)
        if match:
            prefix = row[:match.start()]
            # Standalone links and dedicated shopping CTAs keep the Celeste URL.
            if prefix.strip() and not re.fullmatch(r'\s*(?:shop(?: now| the look)?|link)?\s*[:→➡️➤]*\s*', prefix, re.I):
                row = prefix.rstrip() + row[match.end():].replace(' ←','').replace(' ⬅️','')
        rows.append(row)
    return '\n'.join(rows)

# Original sources without primary text keep their previously authored
# companion drafts. They are not described as translations of missing originals.
SOURCELESS_PRIMARY = {'06-02-V16568': "A closer look at your next everyday pair. Discover UltraSculpt's soft stretch, high-rise waistband and side pockets, then pick your favourite colours.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour.", '07-03-V11384': "Bring a little colour to your everyday movement. Discover UltraSculpt's soft stretch, high-rise waistband and useful side pockets.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour.", '09-02-V18787': 'From a relaxed morning to your afternoon plans, build your outfit around UltraSculpt. Soft stretch and side pockets keep things practical.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour.', '14-02-V17494': 'See UltraSculpt from different angles, then make the look your own. Soft stretch, a high-rise fit and side pockets work together in every pair.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour.', '16-03-V18875': "Take a closer look before choosing your leggings. Explore UltraSculpt's high-rise waistband, soft stretch and side pockets, then check the size guide.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour.", '17-03-V24142': 'Swipe through a closer look at UltraSculpt. Discover the high-rise fit, soft stretch fabric and side pockets behind this everyday essential.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour.', '20-01-V19542': 'Keep both pairs in your rotation or share one with someone you love. UltraSculpt brings soft stretch, a high-rise waistband and pockets to everyday dressing.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour.', '26-02-V30360': "Get to know UltraSculpt's soft stretch and high-rise fit. Explore the details, find your colour and keep the essentials close in the side pockets.\n\nBuy 1, Get 1 Free — 2 pairs $49.95, with free shipping. Shop UltraSculpt by Celeste L’Amour."}

def offer_headline(ad):
    # Owner-approved exceptions retain offer emphasis and useful stock framing;
    # product names, brand names and unrelated source hooks do not prefix offers.
    key = ad['id']
    if key == 'hero-07':
        return 'BESTSELLER IS BACK IN STOCK ✨ · ' + OFFER
    if key in ['fb-09','fb-10','fb-11','fb-12','fb-13','hero-08']:
        return '💥' + styled('Buy 1, Get 1 Free', ad['originalCopy']['headline']) + ' · 2 pairs $49.95 · Free shipping'
    emoji = {'fb-15':'📣','15-01-U0344':'📣','03-02-V3913':'☀️','25-01-V3934':'☀️','24-02-V29735':'🎁'}.get(key)
    if emoji:
        return 'Buy 1, Get 1 Free ' + emoji + ' · 2 pairs $49.95 · Free shipping'
    if key == '23-02-C0149':
        return '✨ Buy 1, Get 1 Free ✨ · 2 pairs $49.95 · Free shipping'
    return OFFER

def build():
    ads = json.loads((ROOT/'data/library.json').read_text(encoding='utf-8'))['ads']
    policy = {'schemaVersion':2, 'verifiedAt':'2026-10-14', 'productUrl':URL,
              'offer': {'headline': OFFER}, 'credibility':CREDIBILITY,
              'linkPolicy':'Keep dedicated shopping CTA links; remove raw URLs embedded in hooks or prose.',
              'note':'English source-faithful review copy. Preserve emojis, spacing, structure and Unicode emphasis. Contextually adapt product, brand, URLs and offer. Retain source testimonials/proof without additional flags at owner request. Every current headline is offer-focused: preserve offer emojis and Unicode styling plus the owner-approved BESTSELLER IS BACK IN STOCK framing, but remove product/brand/benefit prefixes; descriptions contain credibility/social proof only. Previously authored companion drafts are retained when the original source supplies no primary text. Archived offers and original research remain untouched. Review new or changed source copy before import.',
              'adaptations':{}}
    for ad in ads:
        key = ad['id']; original = ad['originalCopy']
        primary = lines(original['primary'], TRANSLATIONS[key]) if key in TRANSLATIONS else original['primary']
        primary = remove_inline_hook_urls(contextual(primary, key)) if primary else SOURCELESS_PRIMARY[key]
        copy = {'primary':primary, 'headline':offer_headline(ad), 'description':CREDIBILITY['description']}
        policy['adaptations'][key] = {'sourceHash':source_hash(ad), 'primaryOrigin':'adapted-source' if original['primary'] else 'retained-companion-draft-no-source-primary', 'copy':copy, 'cards': {
            c['id']:dict(copy)
            for c in ad['cards']}}
    (ROOT/'copy-policy.json').write_text(json.dumps(policy,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Reviewed source copy:',len(policy['adaptations']),'ads')

if __name__ == '__main__': build()
