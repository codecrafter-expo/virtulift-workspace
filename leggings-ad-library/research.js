/* Isolated, same-origin mirror of the complete Schwartz research workspace. */
window.ResearchWorkspace={
  paint(){
    const encoded=location.hash.startsWith('#/research/')?location.hash.slice('#/research/'.length):'';
    let initial='';try{initial=decodeURIComponent(encoded);}catch{}
    const app=document.getElementById('app');app.innerHTML='<section class="research-panel" aria-label="Research workspace"><iframe class="research-frame" title="Schwartz research workspace" allow="clipboard-write"></iframe></section>';
    const frame=app.querySelector('iframe');frame.src='/research/'+(initial?'#'+encodeURIComponent(initial):'');window.scrollTo({top:0});
  }
};
window.addEventListener('message',event=>{
  const frame=document.querySelector('.research-frame');
  if(event.origin!==location.origin||event.source!==frame?.contentWindow||event.data?.type!=='research-location')return;
  const path=event.data.path;
  if(typeof path!=='string'||path.startsWith('/')||path.includes('\\')||path.split('/').includes('..'))return;
  history.replaceState(null,'',path?'#/research/'+encodeURIComponent(path):'#/research');
});
