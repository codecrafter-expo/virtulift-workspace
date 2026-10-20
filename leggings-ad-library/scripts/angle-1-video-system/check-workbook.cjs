const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const {chromium}=require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
require('C:/Users/keita/OneDrive/Desktop/celeste-qa-ua').install(chromium);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 const report={views:[],errors:[]};
 const out=path.join(__dirname,'qa');fs.mkdirSync(out,{recursive:true});
 try{
  for(const width of [1440,390]){
   const page=await browser.newPage({viewport:{width,height:960}});
   page.on('pageerror',e=>report.errors.push(e.message));
   await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
   assert.equal(await page.locator('#overview.active').count(),1);
   await page.screenshot({path:path.join(out,'workbook-'+width+'.png')});
   await page.locator('nav a[href="#scripts"]').click();
   await page.locator('#scripts.active').waitFor();
   assert.equal(await page.locator('.script:visible').count(),10);
   await page.locator('#filter').selectOption('first');
   assert.equal(await page.locator('.script:visible').count(),3);
   await page.locator('#filter').selectOption('all');
   await page.locator('#search').fill('closet');
   assert.equal(await page.locator('.script:visible').count(),1);
   await page.locator('#search').fill('');
   await page.locator('a[href="#scripts/A09"]').click();
   await page.locator('#A09 details').nth(2).locator('summary').click();
   assert.ok((await page.locator('#A09 pre').innerText()).includes('VOICEOVER'));
   for(const id of ['strategy','production','economics','evidence','book','references']){
    await page.locator('nav a[href="#'+id+'"]').click();
    await page.locator('#'+id+'.active').waitFor();
    assert.equal(await page.locator('#'+id+'.active').count(),1);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2),false,'Overflow on '+id+' at '+width);
   }
   const downloads=await page.locator('a[download]').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   for(const f of downloads)assert.ok(fs.existsSync(path.join(__dirname,f)),f);
   report.views.push({width,scripts:10,firstBatch:3,sections:6,search:true,noOverflow:true,downloadsExist:true});
   await page.close();
  }
  assert.equal(report.errors.length,0);
  fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
