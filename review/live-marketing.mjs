import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {checkAgentEvidence,checkArchitecture} from './agent-evidence-check.mjs';
const {chromium}=createRequire(new URL('./package.json',import.meta.url))('playwright');
const origin='https://langspan.dev';
const manifest=JSON.parse(readFileSync('marketing/published-assets.json','utf8'));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
let html='';
for(let i=0;i<30;i++){try{const r=await fetch(origin+'/?verify=marketing-v1',{cache:'no-store'});html=await r.text();if(r.ok&&html.includes('data-hero-loop')&&html.includes('id="onboarding"')&&html.includes('data-release-version'))break;}catch{}await new Promise(r=>setTimeout(r,3000));}
assert.ok(html.includes('data-hero-loop')&&html.includes('id="onboarding"')&&html.includes('data-release-version'),'homepage with onboarding film not yet deployed');
for(const path of ['assets/latest-release.js','assets/product-first.js','assets/product-first.css','assets/evidence/hero-slice.json','assets/evidence/delivery-v0.35.0.json','assets/product/onboarding-poster.webp','assets/product/onboarding.webm','assets/product/onboarding.mp4','assets/product/onboarding.en.vtt','assets/product/langspan-live-v0.2.0.html','technical.html','walkthrough.html']){const r=await fetch(origin+'/'+path,{cache:'no-store'});assert.ok(r.ok,path);assert.equal(hash(Buffer.from(await r.arrayBuffer())),hash(readFileSync(path)),path+' served hash');}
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
 console.log('PASS live home page: recorded hero replay, inspector and release version');
 await page.goto(origin+'/technical.html#film',{waitUntil:'domcontentloaded'});
 const film=page.locator('.launch-film');await film.locator('summary').click();const v=film.locator('video');
 assert.ok(await v.isVisible());await v.evaluate(e=>{e.preload='metadata';e.load()});await page.waitForFunction(()=>document.querySelector('.launch-film video').readyState>=1,{},{timeout:20000});
 assert.ok(Math.abs(await v.evaluate(e=>e.duration)-33)<.1);await v.evaluate(async e=>{e.muted=true;await e.play()});await page.waitForFunction(()=>document.querySelector('.launch-film video').currentTime>.1,{},{timeout:15000});await v.evaluate(e=>e.pause());
 console.log('PASS public site and all committed media hashes; actual video playback');
 await page.goto(origin+'/technical.html',{waitUntil:'domcontentloaded'});
 await page.locator('[data-scale-count="10"]').waitFor();
 await page.locator('#langspan-live iframe').scrollIntoViewIfNeeded();
 const live=page.frameLocator('#langspan-live iframe');await live.locator('#status-text').getByText('Simulated data',{exact:true}).waitFor();
 assert.equal(await live.locator('#kpis li').count(),7);
 assert.equal(await page.locator('[data-release-target]:visible').count(),4);
 await checkAgentEvidence(page,1440);
 await checkArchitecture(page,1440);
 assert.equal(await page.locator('[data-scale-slot]:visible').count(),10);
 await page.locator('[data-scale-count="6"]').click();assert.equal(await page.locator('[data-scale-slot]:visible').count(),6);
 await page.locator('[data-sem-step="1"]').click();assert.ok(await page.locator('[data-semantic-beat="1"] .sem-result').isVisible());
 assert.equal(await page.locator('[data-positioning-contrast] dt').count(),3);
 assert.equal(await page.locator('.evidence-next a[href$="/issues/172"]').count(),1);
 await page.goto(origin+'/technical.html#semantic-awareness',{waitUntil:'domcontentloaded'});
 assert.ok(await page.locator('#semantic-awareness .source-advisory').isVisible());
 assert.ok(await page.locator('#semantic-awareness .source-advisory-status').getByText('Advisory context, not an edit refusal').isVisible());
 assert.equal(await page.locator('[data-semantic-layer] h4').count(),2);
 console.log('PASS live semantic-awareness section, tagged evidence links and four-part architecture');
 console.log('PASS live parallel-work topology, semantic conflict story, contrast and benchmark link');
 await page.goto(origin+'/technical.html#team-awareness',{waitUntil:'domcontentloaded'});
 await page.locator('#team-awareness .cx-demo').waitFor({timeout:20000});
 assert.equal(await page.locator('#cap-tab-team-awareness').getAttribute('aria-selected'),'true');
 assert.equal(await page.locator('#team-awareness .cx-demo').getAttribute('data-beat'),'2');
 assert.equal(await page.locator('[data-cap-tab]').count(),6);
 await page.locator('#cap-tab-edit-coordination').click();await page.locator('.ls-scene-button').last().waitFor();
 console.log('PASS live capability explorer, named deep link and existing Stageshow edit demo');
 await page.close();
 for(const mode of ['light','dark']){
  const p=await b.newPage({viewport:{width:1440,height:900},colorScheme:mode,reducedMotion:'no-preference'});
  await p.goto('https://github.com/Langspan/LangSpan.dev',{waitUntil:'domcontentloaded',timeout:45000});
  // The README leads with a still of the Live view (docs/assets/dashboard/live/held-write.png, 1280x640),
  // one PNG for both themes, since the docs rewrite of LangSpan.dev#766.
  const card=p.locator('article.markdown-body img[alt^="The Live view from a real run"]').first();
  // GitHub re-renders the README after load, which can detach the image the
  // locator first resolved to. Each step re-resolves the locator and retries
  // once if the element went away mid-action.
  const settle=async step=>{for(let i=0;;i++){try{return await step();}catch(e){if(i>=2||!/not attached|detached/i.test(e.message))throw e;await p.waitForTimeout(500);}}};
  await card.waitFor({timeout:20000});
  await settle(()=>card.scrollIntoViewIfNeeded());
  await settle(()=>card.evaluate(img=>img.decode()));
  const img=await settle(()=>card.evaluate(i=>({complete:i.complete,w:i.naturalWidth,h:i.naturalHeight,src:i.currentSrc})));
  assert.ok(img.complete,'GitHub-rendered '+mode+' Live view still loaded');
  assert.match(img.src,/docs\/assets\/dashboard\/live\/held-write\.png/,'GitHub-rendered '+mode+' Live view still source');
  assert.deepEqual([img.w,img.h],[1280,640],'GitHub-rendered '+mode+' Live view still decoded at its natural size');
  assert.ok((await settle(()=>card.screenshot())).length>0,'GitHub-rendered '+mode+' Live view still painted');
  console.log('PASS GitHub '+mode+' README lead image decoded at 1280x640: '+img.src);
  await p.close();
 }
}finally{await b.close()}
