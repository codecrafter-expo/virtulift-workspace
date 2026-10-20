const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const qaUa=require('C:/Users/keita/OneDrive/Desktop/celeste-qa-ua');qaUa.install(chromium);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 const original=new URL(fs.readFileSync(path.join(__dirname,'qa/preview-url.txt'),'utf8').trim());
 const key=original.searchParams.get('preview_key');
 const tests=[
  'https://celestelamour.com/products_preview?preview_key='+key+'&preview_theme_id=146535022643',
  'https://5k20rb-1r.myshopify.com/products_preview?preview_key='+key+'&preview_theme_id=146535022643',
  original.origin+'/products_preview?preview_key='+key+'&view=square-hero-v4&preview_theme_id=146535022643'
 ];
 for(let i=0;i<tests.length;i++){
  const ctx=await browser.newContext({userAgent:qaUa.tag('Mozilla/5.0')});
  const res=await ctx.request.get(tests[i]);
  const html=await res.text();
  const theme=html.match(/Shopify.theme\s*=\s*([^;]+)/)?.[1];
  const hit=html.includes('data-v4-chooser');
  console.log(JSON.stringify({i,status:res.status(),host:new URL(res.url()).hostname,theme,hit}));
  if(hit)fs.writeFileSync(path.join(__dirname,'qa/preview-url.txt'),tests[i]);
  await ctx.close();
 }
 await browser.close();
})().catch(e=>{console.error(e.message);process.exit(1)});
