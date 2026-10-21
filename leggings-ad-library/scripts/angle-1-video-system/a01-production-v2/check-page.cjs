/* Local-only workbook QA. Never loads a storefront or external resource. */
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const {chromium} = require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');

(async () => {
  const root = __dirname;
  const data = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8').replace(/^\uFEFF/,''));
  const qa = path.join(root,'qa'); fs.mkdirSync(qa,{recursive:true});
  const browser = await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
  const errors = [], results = [];
  try {
    for (const width of [1440,390]) {
      const page = await browser.newPage({viewport:{width,height:width===390?844:1000},deviceScaleFactor:1,permissions:['clipboard-read','clipboard-write']});
      page.on('pageerror',e=>errors.push(String(e)));
      await page.route(/^https?:/,route=>route.abort());
      await page.goto(pathToFileURL(path.join(root,'index.html')).href,{waitUntil:'load'});
      assert.equal(await page.locator('.step').count(),data.steps.length);
      assert.equal(await page.locator('.prompt').count(),data.steps.reduce((n,s)=>n+(s.prompts||[]).length,0));
      for (const id of ['brief','script','workflow','economics','checklist']) assert.equal(await page.locator('#'+id).count(),1);
      const overflow = await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth);
      assert.equal(overflow,false,`Horizontal overflow at ${width}`);
      await page.screenshot({path:path.join(qa,`workbook-${width}-hero.png`)});
      const scriptFirst = await page.locator('#script').evaluate(section=>{
        const card=section.querySelector('.script-card'), prose=section.querySelector('.prose');
        return !!card && (!prose || !!(card.compareDocumentPosition(prose)&Node.DOCUMENT_POSITION_FOLLOWING));
      });
      assert.equal(scriptFirst,true,'Spoken script should precede timeline/rationale');
      await page.locator('#script').evaluate(el=>window.scrollTo({top:el.offsetTop-75,behavior:'instant'}));
      await page.waitForFunction(()=>document.querySelector('.nav a[href="#script"]').classList.contains('active'));
      await page.screenshot({path:path.join(qa,`workbook-${width}-script.png`)});
      await page.locator('.step').first().scrollIntoViewIfNeeded();
      await page.waitForFunction(()=>document.querySelector('.nav a[href="#workflow"]').classList.contains('active'));
      await page.screenshot({path:path.join(qa,`workbook-${width}-step.png`)});
      const first = page.locator('.prompt').first();
      if(await first.count()) {
        const original = await first.locator('pre').textContent();
        assert.equal(original,data.steps.flatMap(s=>s.prompts||[])[0].text);
        await first.locator('[data-expand]').click();
        assert.equal(await first.locator('[data-expand]').getAttribute('aria-expanded'),'true');
        assert.equal(await first.locator('pre').evaluate(el=>getComputedStyle(el).maxHeight),'none');
        assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth),false,'Expanded prompt overflows');
        await first.locator('[data-expand]').click();
        assert.equal(await first.locator('[data-expand]').getAttribute('aria-expanded'),'false');
        await first.locator('[data-copy]').click();
        await page.waitForFunction(()=>[...document.querySelectorAll('.prompt-feedback')].some(e=>e.textContent.length));
        const feedback=await first.locator('.prompt-feedback').textContent();
        assert.ok(feedback.includes('Copied'),'Copy action failed');
        const copied = await page.evaluate(()=>navigator.clipboard.readText());
        assert.equal(copied.replace(/\r\n/g,'\n'),original.replace(/\r\n/g,'\n'),'Clipboard does not match complete prompt');
      }
      const refs=page.locator('.ref-grid').first();
      if(await refs.count()){await refs.scrollIntoViewIfNeeded();await page.screenshot({path:path.join(qa,`workbook-${width}-references.png`)});}
      await page.locator('#economics').scrollIntoViewIfNeeded();
      await page.waitForFunction(()=>document.querySelector('.nav a[href="#economics"]').classList.contains('active'));
      await page.screenshot({path:path.join(qa,`workbook-${width}-economics.png`)});
      await page.locator('#step-search').fill('zzzz-no-matching-production-step-zzzz');
      assert.equal(await page.locator('.step:visible').count(),0);
      assert.equal(await page.locator('#no-results').isVisible(),true);
      await page.locator('#clear-search').click();
      assert.equal(await page.locator('.step:visible').count(),data.steps.length);
      const options = await page.locator('#step-jump option').evaluateAll(nodes=>nodes.map(n=>n.value).filter(Boolean));
      if(options.length){await page.locator('#step-jump').selectOption(options.at(-1)); await page.waitForFunction(id=>location.hash==='#'+id,options.at(-1)); await page.waitForFunction(()=>document.querySelector('.nav a[href="#workflow"]').classList.contains('active'));}
      const references = await page.locator('main img').evaluateAll(async images=>{
        for (const image of images) {image.loading='eager';try{await image.decode();}catch(_){}}
        return images.map(image=>({src:image.getAttribute('src'),ok:image.complete&&image.naturalWidth>0}));
      });
      assert.ok(references.every(x=>x.ok),'Broken reference image');
      const fileLinks = await page.locator('.downloads a').evaluateAll(links=>links.map(a=>a.getAttribute('href')));
      assert.ok(fileLinks.every(href=>fs.existsSync(path.resolve(root,decodeURIComponent(href)))),'Missing download');
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth),false);
      results.push({width,steps:data.steps.length,prompts:await page.locator('.prompt').count(),overflow:false,images:references.length,search:true,jump:true,activeNavScrollAndJump:true,expand:true,copyFeedback:true,clipboardExact:true,downloads:fileLinks.length});
      await page.close();
    }
    assert.deepEqual(errors,[]);
    const report={checkedAt:new Date().toISOString(),results,pageErrors:errors};
    fs.writeFileSync(path.join(qa,'page-check.json'),JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify(report));
  } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
