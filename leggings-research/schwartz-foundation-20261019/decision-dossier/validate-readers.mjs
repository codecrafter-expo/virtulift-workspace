import fs from 'node:fs/promises';
import path from 'node:path';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
const d=path.dirname(fileURLToPath(import.meta.url)), b=path.dirname(d);
const files=['decision-dossier/index.html','decision-dossier/ad-audit/ad-review-browser.html','review-archive/review-browser.html','evidence-explorer.html'];
const results=[];
for(const file of files){
  const text=await fs.readFile(path.join(b,file),'utf8');let scripts=0,jsonPayloads=0;
  for(const match of text.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)){
    if(match[1].includes('application/json')){JSON.parse(match[2]);jsonPayloads++;}
    else{new vm.Script(match[2],{filename:file});scripts++;}
  }
  results.push({file,scripts,jsonPayloads,status:'syntax valid'});
}
const groups=JSON.parse(await fs.readFile(path.join(d,'ad-audit/copy-groups-complete.json'),'utf8'));
if(groups.some(g=>!Array.isArray(g.copy)||!Array.isArray(g.brands)||!Array.isArray(g.ids)))throw Error('Ad reader data shape mismatch');
// Exercise initial rendering and search/show-more without a browser or network.
const nodes=new Map();
const node=()=>({value:'',children:[],append(...x){this.children.push(...x);},replaceChildren(){this.children=[];}});
const document={querySelector(s){if(!nodes.has(s))nodes.set(s,node());return nodes.get(s);},createElement(){return node();}};
const adHtml=await fs.readFile(path.join(d,'ad-audit/ad-review-browser.html'),'utf8');
const runtime=[...adHtml.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
vm.runInNewContext(runtime,{document},{timeout:5000});
if(nodes.get('#results').children.length!==60)throw Error('Initial ad render count');
nodes.get('#q').value='SINOPHANT';nodes.get('#q').oninput();
nodes.get('#more').onclick();
const report={status:'PASS',files:results,adReaderInitialRender:60,adReaderSearchAndMore:'exercised with in-memory DOM stubs; no browser visual QA'};
await fs.writeFile(path.join(d,'reader-check.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report));
