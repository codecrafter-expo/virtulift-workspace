import http.cookiejar,re,sys,json,os
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 "
    "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
OUT=os.path.join(os.path.expanduser("~"),"OneDrive","Desktop","celeste-qty-break","audit","data","defects")
DEV=146164154419
out={}
for name,url in {
  "pkp_dev":"https://celestelamour.com/products/ultrasculpt-plus-pocket-legging-packs?preview_theme_id=%d&no_popup=1"%DEV,
  "pk_dev":"https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=%d&no_popup=1"%DEV,
}.items():
    cj=http.cookiejar.CookieJar(); op=urllib_opener=__import__("urllib.request",fromlist=["x"]).build_opener(
        __import__("urllib.request",fromlist=["x"]).HTTPCookieProcessor(cj))
    op.addheaders=[("User-Agent",UA)]
    op.open(url,timeout=90).read()
    html=op.open(url,timeout=90).read().decode("utf-8","replace")
    flat=re.sub(r"\s+"," ",html)
    out[name]={
      "review_card_nodes": len(re.findall(r'class="[^"]*cr-card[^"]*"',flat)),
      "cr_review_classes": sorted(set(re.findall(r'class="(cr-[a-z-]+)"',flat)))[:20],
      "csv_urls": sorted(set(re.findall(r'celeste_reviews[a-z_]*\.csv',flat)))[:8],
      "showing_text": re.findall(r'(?:Showing|of)\s+[\d,]+\s+reviews?',flat)[:5],
      "rating_counts": sorted(set(re.findall(r'class="pdp-review-count"[^>]*>\(([^)]+)\)',flat))),
      "star_summary": re.findall(r'cr-summary.{0,400}',flat)[:1],
    }
    print("==",name,json.dumps({k:v for k,v in out[name].items() if k!="star_summary"},ensure_ascii=False)[:900])
json.dump(out,open(os.path.join(OUT,"probe_review_cards.json"),"w",encoding="utf-8"),indent=1,ensure_ascii=False)
