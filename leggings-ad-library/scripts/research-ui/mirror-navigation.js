/* Preserve original HTML presentation; make evidence-file navigation portable. */
(()=>{'use strict';const root='/research/workspace/';
document.querySelectorAll('img').forEach(image=>{image.loading='lazy';image.decoding='async';});
document.addEventListener('click',event=>{const a=event.target.closest('a[href]');if(!a||event.defaultPrevented||event.ctrlKey||event.metaKey||event.shiftKey||a.hasAttribute('download'))return;
  const url=new URL(a.href,location.href);if(!['http:','https:'].includes(url.protocol))return;
  if(url.origin!==location.origin){a.target='_blank';a.rel='noopener';return;}
  if(!url.pathname.startsWith(root))return;const path=decodeURIComponent(url.pathname.slice(root.length));
  if(/\.(?:md|json|jsonl|csv|txt|py|js|mjs)$/i.test(path)){event.preventDefault();location.href='/research/reader.html?file='+encodeURIComponent(path)+url.hash;}
});
const path=decodeURIComponent(location.pathname.slice(root.length));
if(location.pathname.startsWith(root))parent.postMessage({type:'research-location',path},location.origin);
})();
