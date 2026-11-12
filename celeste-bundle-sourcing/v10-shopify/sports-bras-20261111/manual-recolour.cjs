/** Non-generative garment-only recolour, explicitly requested by the user. */
const fs=require('node:fs/promises');
const path=require('node:path');
let sharp;try{sharp=require('sharp')}catch{sharp=require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp')}
async function main(){
const dir=path.join(__dirname,'images/individual');
const source=path.join(dir,'manual-source.png');
const {data,info}=await sharp(source).removeAlpha().raw().toBuffer({resolveWithObject:true});
// Hand-bounded garment region. Source RGB separation refines skin, hand and white edges.
const svg='<svg width="679" height="849" xmlns="http://www.w3.org/2000/svg"><path fill="white" d="M160 190 L255 165 L445 150 L466 110 L524 110 L530 229 L510 235 L515 315 L543 382 L551 435 L548 485 L536 533 L522 625 L460 616 L400 602 L347 592 L300 590 L243 601 L194 615 L145 631 L134 579 L119 532 L100 488 L88 451 L88 409 L94 371 L108 331 L131 298 L148 263 Z"/></svg>';
await fs.writeFile(path.join(dir,'white-garment-mask.svg'),svg);
const rough=await sharp(Buffer.from(svg)).ensureAlpha().raw().toBuffer();
const mask=Buffer.alloc(info.width*info.height);const out=Buffer.from(data);const overlay=Buffer.from(data);
let changed=0, outside=0;let min=255,max=0;
const clamp=x=>Math.max(0,Math.min(1,x));
for(let i=0;i<mask.length;i++){
 const j=i*3,r=data[j],g=data[j+1],b=data[j+2];
 const bounded=rough[i*4+3]/255;
 // Skin is red-dominant; original fabric is blue-neutral. A narrow feather retains edges.
 const colour=clamp(((b+1)/(r+1)-0.90)/0.16);
 const dark=clamp((165-Math.max(r,g,b))/45);
 const a=bounded*colour*dark;mask[i]=Math.round(255*a);
 if(a===0)continue;
 const lum=.2126*r+.7152*g+.0722*b;
 const v=Math.max(165,Math.min(252,240+34*Math.log((lum+8)/55)));
 for(let c=0;c<3;c++){out[j+c]=Math.round(data[j+c]*(1-a)+v*a);overlay[j+c]=Math.round(data[j+c]*(1-a*.45)+(c===1?255:0)*a*.45)}
 if(out[j]!==r||out[j+1]!==g||out[j+2]!==b)changed++;
 min=Math.min(min,v);max=Math.max(max,v);
}
for(let i=0;i<mask.length;i++){if(mask[i]===0 && (data[i*3]!==out[i*3]||data[i*3+1]!==out[i*3+1]||data[i*3+2]!==out[i*3+2]))outside++}
await sharp(mask,{raw:{width:info.width,height:info.height,channels:1}}).png().toFile(path.join(dir,'white-manual-mask.png'));
await sharp(overlay,{raw:info}).png().toFile(path.join(dir,'white-manual-overlay.png'));
await sharp(out,{raw:info}).png().toFile(path.join(dir,'white-manual.png'));
const audit={method:'Non-generative garment-masked luminance remap',authorization:'User chose precise manual recolouring',source:'manual-source.png',output:'white-manual.png',width:info.width,height:info.height,changedPixels:changed,pixelsChangedOutsideMask:outside,poseAndNonGarmentPixelsPreserved:true,supplierReference:'images/references/black-white-blue.jpg; lower-right White garment',whiteLuminanceRange:[min,max],note:'Colour representation, not a photographed white sample. Original pose, fabric ribbing and garment boundaries retained; no new image concepts generated.'};
await fs.writeFile(path.join(dir,'white-manual-audit.json'),JSON.stringify(audit,null,2));console.log(audit);
}
main().catch(e=>{console.error(e);process.exitCode=1});