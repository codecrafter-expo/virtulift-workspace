/* Same-origin, read-only document viewer. Nothing from research data executes. */
(()=>{'use strict';
const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const path=new URLSearchParams(location.search).get('file')||'';
const root=new URL('/research/workspace/',location.origin);
let files=new Map(),sourceURL;
function safePath(p){return p&&!p.startsWith('/')&&!p.includes('\\')&&!p.split('/').includes('..')&&files.has(p);}
function linkURL(value){
  const url=new URL(value,sourceURL);
  if(!['http:','https:'].includes(url.protocol))return '#';
  if(url.origin===location.origin&&url.pathname.startsWith(root.pathname)){
    const p=decodeURIComponent(url.pathname.slice(root.pathname.length));
    if(files.has(p)&&!p.match(/\.(?:html?|jpe?g|png|webp|gif|svg|pdf|mp4|webm)$/i))return '/research/reader.html?file='+encodeURIComponent(p)+url.hash;
  }
  return url.href;
}
function inline(value){
  let s=esc(value),links=[];
  s=s.replace(/\[([^\]]+)\]\(([^)]+)\)/g,(_,label,url)=>{const href=linkURL(url.replaceAll('&amp;','&'));const external=new URL(href,location.href).origin!==location.origin;links.push('<a href="'+esc(href)+'"'+(external?' target="_blank" rel="noopener"':'')+'>'+label+'</a>');return '\u0001'+(links.length-1)+'\u0001';});
  s=s.replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/`([^`]+)`/g,'<code>$1</code>').replace(/(?<!\*)\*([^*]+)\*(?!\*)/g,'<em>$1</em>');
  return s.replace(/\u0001(\d+)\u0001/g,(_,i)=>links[+i]);
}
function markdown(s){
  const lines=s.split(/\r?\n/);let out=[],i=0;
  while(i<lines.length){const line=lines[i];if(!line.trim()){i++;continue;}
    if(/^(?:```|~~~)/.test(line)){const fence=line.slice(0,3),code=[];i++;while(i<lines.length&&!lines[i].startsWith(fence))code.push(lines[i++]);i++;out.push('<pre><code>'+esc(code.join('\n'))+'</code></pre>');continue;}
    if(/^#{1,6} /.test(line)){const m=line.match(/^(#+) (.*)/),level=Math.min(4,m[1].length);out.push('<h'+level+'>'+inline(m[2])+'</h'+level+'>');i++;continue;}
    if(line.startsWith('|')){const rows=[];while(i<lines.length&&lines[i].startsWith('|')){const cells=lines[i++].replace(/^\||\|$/g,'').split('|').map(x=>x.trim());if(!cells.every(x=>/^[: -]+$/.test(x)))rows.push(cells);}out.push('<div class="table-wrap"><table><thead><tr>'+rows.shift().map(x=>'<th>'+inline(x)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+inline(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>');continue;}
    if(/^(?:\d+\. |[-*] )/.test(line)){const ordered=/^\d+\./.test(line),tag=ordered?'ol':'ul',items=[];while(i<lines.length&&/^(?:\d+\. |[-*] )/.test(lines[i]))items.push(lines[i++].replace(/^(?:\d+\. |[-*] )/,''));out.push('<'+tag+'>'+items.map(x=>'<li>'+inline(x)+'</li>').join('')+'</'+tag+'>');continue;}
    if(/^---+$/.test(line)){out.push('<hr>');i++;continue;}
    if(line.startsWith('>')){out.push('<blockquote>'+inline(line.replace(/^>\s?/,''))+'</blockquote>');i++;continue;}
    const p=[];while(i<lines.length&&lines[i].trim()&&!/^(?:#|\||\d+\. |[-*] |```|~~~|>)/.test(lines[i]))p.push(lines[i++]);if(!p.length){p.push(lines[i++]);}out.push('<p>'+inline(p.join(' '))+'</p>');
  }return out.join('\n');
}
function csv(s){let rows=[],row=[],cell='',quoted=false;for(let i=0;i<s.length;i++){const c=s[i];if(c==='"'){if(quoted&&s[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}else if(c===','&&!quoted){row.push(cell);cell='';}else if(c==='\n'&&!quoted){row.push(cell.replace(/\r$/,''));rows.push(row);row=[];cell='';}else cell+=c;}if(cell||row.length){row.push(cell);rows.push(row);}return rows;}
async function load(){try{
  const mr=await fetch('/research/manifest.json');if(!mr.ok)throw Error('Research index is unavailable.');const manifest=await mr.json();files=new Map(manifest.files.map(f=>[f.path,f]));
  if(!safePath(path))throw Error('This file is not in the research index. Use Research home to find it.');
  const meta=files.get(path);sourceURL=new URL(path,root);$('#title').textContent=meta.title;$('#path').textContent=path;document.title=meta.title+' · Research';$('#raw').href=sourceURL;$('#raw').target='_blank';$('#raw').rel='noopener';$('#download').href=sourceURL;
  const response=await fetch(sourceURL);if(!response.ok)throw Error('The saved file could not be loaded.');let text=await response.text();$('#status').hidden=true;
  if(path.endsWith('.md'))$('#content').innerHTML=markdown(text);
  else if(path.endsWith('.csv')){const rows=csv(text),head=rows.shift()||[];let count=100;const render=()=>{$('#content').innerHTML='<p class="muted">'+Math.min(count,rows.length)+' of '+rows.length+' rows shown. The original download includes every row.</p><div class="table-wrap"><table><thead><tr>'+head.map(x=>'<th>'+esc(x)+'</th>').join('')+'</tr></thead><tbody>'+rows.slice(0,count).map(r=>'<tr>'+r.map(x=>'<td>'+esc(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';$('#more').hidden=count>=rows.length;};$('#more').onclick=()=>{count+=200;render();};render();}
  else{if(path.endsWith('.json')){try{text=JSON.stringify(JSON.parse(text),null,2);}catch{}}let limit=120000;const render=()=>{const pre=document.createElement('pre');pre.textContent=text.slice(0,limit);$('#content').replaceChildren(pre);$('#more').hidden=limit>=text.length;$('#more').textContent='Show more ('+Math.min(limit,text.length).toLocaleString()+' of '+text.length.toLocaleString()+' characters)';};$('#more').onclick=()=>{limit+=240000;render();};render();}
  if(path.includes('wave-1-snapshot/')||path.includes('wave-2-snapshot/')||path.includes('previous-summaries/')){const note=document.createElement('p');note.className='notice';note.textContent='Historical snapshot. Links repaired to current root documents are references to the current documents, not recreated historical versions.';$('#content').prepend(note);}
  parent.postMessage({type:'research-location',path},location.origin);
}catch(error){$('#status').textContent=error.message;$('#status').className='notice';}}
load();
})();
