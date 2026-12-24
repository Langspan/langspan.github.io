import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const {chromium}=createRequire(new URL('./package.json',import.meta.url))('playwright');
const origin='https://langspan.dev';
const manifest=JSON.parse(readFileSync('marketing/published-assets.json','utf8'));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
let html='';
for(let i=0;i<30;i++){try{const r=await fetch(origin+'/?verify=marketing-v1',{cache:'no-store'});html=await r.text();if(r.ok&&html.includes('data-hero-loop')&&html.includes('assets/product/claude-code-statusline.webm')&&html.includes('data-release-version'))break;}catch{}await new Promise(r=>setTimeout(r,3000));}
assert.ok(html.includes('data-hero-loop')&&html.includes('assets/product/claude-code-statusline.webm')&&html.includes('data-release-version'),'homepage with the status-line recording not yet deployed');
for(const path of ['assets/latest-release.js','assets/product-first.js','assets/product-first.css','assets/evidence/hero-slice.json','assets/product/claude-code-statusline.webm','assets/product/claude-code-statusline.mp4','assets/product/claude-code-statusline-poster.png']){const r=await fetch(origin+'/'+path,{cache:'no-store'});assert.ok(r.ok,path);assert.equal(hash(Buffer.from(await r.arrayBuffer())),hash(readFileSync(path)),path+' served hash');}
for(const f of manifest.files){const r=await fetch(origin+'/'+f.path);assert.ok(r.ok,f.path+' HTTP '+r.status);const data=Buffer.from(await r.arrayBuffer());assert.equal(hash(data),f.sha256,f.path+' served hash');}
const b=await chromium.launch();try{
 const page=await b.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
 await page.goto(origin+'/?motion=static',{waitUntil:'domcontentloaded'});
 assert.ok(await page.locator('[data-product-first]').isVisible());
 assert.ok(await page.locator('[data-hero-loop] .card.held').first().isVisible(),'reduced motion shows the first held moment');
 assert.equal(await page.evaluate(()=>window.LangSpanHero.timing.cards.length),JSON.parse(readFileSync('marketing/motion/hero-loop/timing.json','utf8')).cards.length);
 const release=await page.locator('[data-release-tag-link]').evaluate(link=>({label:link.textContent.trim(),url:link.href}));
 if(release.label==='Releases')assert.equal(release.url,'https://github.com/Langspan/LangSpan.dev/releases/latest');
 else {
  assert.match(release.label,/^v\d+\.\d+\.\d+$/);
  assert.equal(release.url,'https://github.com/Langspan/LangSpan.dev/releases/tag/'+release.label);
 }
 console.log('PASS live home page: recorded hero replay and release version');
 const v=page.locator('#problem video');
 await v.scrollIntoViewIfNeeded();await v.evaluate(async e=>{e.muted=true;await e.play()});await page.waitForFunction(()=>document.querySelector('#problem video').currentTime>.1,{},{timeout:15000});await v.evaluate(e=>e.pause());
 console.log('PASS public site and all committed media hashes; actual video playback');
 await page.close();
 for(const mode of ['light','dark']){
  const p=await b.newPage({viewport:{width:1440,height:900},colorScheme:mode,reducedMotion:'no-preference'});
  await p.goto('https://github.com/Langspan/LangSpan.dev',{waitUntil:'domcontentloaded',timeout:45000});
  // The README leads with the status-line recording
  // (docs/assets/recordings/claude-code-statusline.gif, 1058x544), one GIF for both themes.
  const card=p.locator('article.markdown-body img[alt^="Claude Code\'s status bar shows LangSpan"]').first();
  // GitHub re-renders the README after load, which can detach the image the
  // locator first resolved to. Each step re-resolves the locator and retries
  // once if the element went away mid-action.
  const settle=async step=>{for(let i=0;;i++){try{return await step();}catch(e){if(i>=2||!/not attached|detached/i.test(e.message))throw e;await p.waitForTimeout(500);}}};
  await card.waitFor({timeout:20000});
  await settle(()=>card.scrollIntoViewIfNeeded());
  await settle(()=>card.evaluate(img=>img.decode()));
  const img=await settle(()=>card.evaluate(i=>({complete:i.complete,w:i.naturalWidth,h:i.naturalHeight,src:i.currentSrc})));
  assert.ok(img.complete,'GitHub-rendered '+mode+' README recording loaded');
  assert.match(img.src,/docs\/assets\/recordings\/claude-code-statusline\.gif/,'GitHub-rendered '+mode+' README recording source');
  assert.deepEqual([img.w,img.h],[1058,544],'GitHub-rendered '+mode+' README recording decoded at its natural size');
  assert.ok((await settle(()=>card.screenshot())).length>0,'GitHub-rendered '+mode+' README recording painted');
  console.log('PASS GitHub '+mode+' README lead recording decoded at 1058x544: '+img.src);
  await p.close();
 }
}finally{await b.close()}
