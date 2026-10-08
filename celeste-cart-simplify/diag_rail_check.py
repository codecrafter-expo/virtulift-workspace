import io,re,sys,urllib.request,http.cookiejar
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
TH='146156912691'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[('User-Agent',UA)]
url='https://celestelamour.com/cart?view=halara&preview_theme_id=%s&no_popup=1'%TH
h=op.open(url).read().decode('utf-8','replace')
m=re.search(r'Shopify\.theme\s*=\s*\{(.*?)\}',h,re.S)
print('theme blob:', (m.group(1)[:120].replace('\n',' ') if m else 'NOT FOUND'))
print('page bytes:',len(h))
# rail cards
cards=re.findall(r'<a[^>]*class="[^"]*hl-cyf__item[^"]*"[^>]*href="([^"]+)"',h)
print('\nCYF cards found:',len(cards))
for c in cards: print('   ',c.split('?')[0])
# the hero image each card renders
imgs=re.findall(r'hl-cyf__item.{0,900}?<img[^>]+src="([^"]+)"',h,re.S)
for i,u in enumerate(imgs): print('   img%d %s'%(i+1,u.split('?')[0][-46:]))
# offer labels
labs=re.findall(r'hl-rec__label">([^<]+)<',h)
print('\nlabels:',labs)
tits=re.findall(r'hl-rec__title">([^<]+)<',h)
print('titles:',[t.strip() for t in tits])
