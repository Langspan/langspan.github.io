import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {checkSetupFilm} from './setup-film-check.mjs';
// The replays below the hero (LangSpan.dev#862): their clock is
// marketing/motion/scenes/timing.json, written onto the page by
// marketing/scripts/build-scenes.py, and each cites an evidence file.
const read=f=>readFileSync(new URL('../'+f,import.meta.url),'utf8');
const timing=JSON.parse(read('marketing/motion/scenes/timing.json'));
const land=JSON.parse(read('assets/evidence/land-gate-v0.21.0.json'));
const delivery=JSON.parse(read('assets/evidence/delivery-v0.35.0.json'));

function checkEvidence(){
 const filmRenderer=read('marketing/scripts/render-dashboard-story.py');
 assert.doesNotMatch(filmRenderer,/\b(?:19|20)\d{2}\b/,'recording dates stay in evidence, never in homepage film labels');
 for(const [name,doc] of [['land',land],['delivery',delivery]]){
  const text=JSON.stringify(doc);
  for(const banned of [/\/Users\//,/\/Volumes\//,/\/home\//,/\/private\/tmp/,/claude-code\.[0-9a-f]{8}/,/ghp_|github_pat_/])
   assert.ok(!banned.test(text),name+' evidence contains '+banned);
 }
 assert.equal(land.kind,'Simulated');assert.equal(delivery.kind,'Recorded');
 assert.deepEqual(land.steps.map(s=>s.exit),[0,1,0],'the run lands, fails, then lands after the fix');
 assert.ok(land.coordinator_events.filter(e=>e.event.type==='landed').length===2,'the coordinator logged two landings');
}

export async function checkSceneReplays(browser,base){
 checkEvidence();
 await checkSetupFilm(browser,base);
 const names=Object.keys(timing.scenes);
 // Markup: one element per replay, carrying the clock of timing.json.
 const page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(base+'/',{waitUntil:'networkidle'});
 const marks=await page.locator('[data-replay]').evaluateAll(els=>els.map(e=>({name:e.dataset.replay,beat:+e.dataset.beat,hold:+e.dataset.hold,once:e.hasAttribute('data-once'),steps:e.querySelectorAll('[data-step]').length})));
 assert.deepEqual(marks.map(m=>m.name).sort(),[...names].sort(),'one element per replay in timing.json');
 for(const m of marks){const t=timing.scenes[m.name];assert.equal(m.beat,t.beat,m.name+' beat');assert.equal(m.hold,t.hold,m.name+' hold');assert.equal(m.once,!!t.once,m.name+' once');assert.ok(m.steps>=1,m.name+' has steps');}
 // Cards say only what their evidence holds.
 const landText=await page.locator('[data-replay=land]').innerText();
 for(const s of land.steps)if(s.exit===0)assert.ok(landText.includes(s.output.match(/LANDED ([0-9a-f]{7})/)[1]),'land cites '+s.commit);
 assert.ok(landText.includes(land.steps[0].commit)&&landText.includes(land.steps[1].commit),'land shows the commits');
 assert.ok(landText.includes('total 2 3 gave total: 5, expected 5')&&land.steps[1].output.includes('gate: total 2 3 gave total: 5, expected 5'),'land quotes the failing gate');
 const gateCaption=page.locator('.scene-src').filter({has:page.locator('a[href$="land-gate-v0.21.0.json"]')});
 assert.match(await gateCaption.innerText(),/two scripted sessions/i,'readers can identify the scripted example');
 const deliverText=await page.locator('[data-replay=deliver]').innerText();
 for(const b of delivery.batches){assert.ok(deliverText.includes('#'+b.promoted)&&deliverText.includes(b.changes+' changes'),'deliver cites #'+b.promoted);if(b.release)assert.ok(deliverText.includes(b.release),'deliver cites '+b.release);}
 // Reduced motion: every step shows, nothing plays, no film loads.
 const hidden=await page.locator('[data-step]').evaluateAll(els=>els.filter(e=>+getComputedStyle(e).opacity<0.999).length);
 assert.equal(hidden,0,'reduced motion shows the last frame of every replay');
 const clocks=await page.evaluate(n=>n.map(x=>window.LangSpanScenes.clock(x)),names);
 assert.ok(clocks.every(c=>!c.playing),'reduced motion plays nothing on its own');
 await page.locator('#dashboard').scrollIntoViewIfNeeded();await page.waitForTimeout(500);
 assert.equal(await page.locator('[data-film] video').count(),0,'reduced motion loads no film');
 assert.ok(await page.locator('.replay-toggle').evaluateAll(b=>b.every(x=>/^Play /.test(x.getAttribute('aria-label')))),'every control offers Play');
 // Seek parity and the loop seam, per replay, with nothing else playing.
 for(const n of names.filter(x=>!timing.scenes[x].once)){
  const root=page.locator('[data-replay='+n+']');await root.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}));await page.waitForTimeout(200);
  // Chrome keeps a just-moved element in its own layer for a moment, which
  // shifts antialiasing by a few pixels; compare once the frame has settled.
  const shot=async t=>{await page.evaluate(([x,s])=>window.LangSpanScenes.renderAt(x,s),[n,t]);await page.waitForTimeout(300);return root.screenshot();};
  const shots=[];
  for(const t of timing.seek_samples_s)shots.push(await shot(t));
  for(const [i,t] of [...timing.seek_samples_s.entries()].reverse())assert.ok(shots[i].equals(await shot(t)),n+': seek to '+t+' s redraws the same pixels');
  const {loop}=await page.evaluate(x=>window.LangSpanScenes.clock(x),n);
  const ops=async t=>{await page.evaluate(([x,s])=>window.LangSpanScenes.renderAt(x,s),[n,t]);return root.locator('[data-step]').evaluateAll(els=>els.map(e=>+getComputedStyle(e).opacity));};
  assert.ok((await ops(loop-1e-6)).every(o=>o<0.01),n+': the last frame is empty, so it flows into the first');
  assert.ok((await ops(0)).every(o=>o<0.02),n+': the first frame starts empty');
 }
 await page.close();

 // Playback: only while on screen; Pause stops the clock; seeks are exact; the loop seam flows.
 const p=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'no-preference'});
 p.on('pageerror',e=>errors.push(e.message));
 await p.goto(base+'/',{waitUntil:'networkidle'});
 const clock=n=>p.evaluate(x=>window.LangSpanScenes.clock(x),n);
 await p.waitForTimeout(1200);
 assert.equal((await clock('deliver')).elapsed,0,'a replay off screen does not play');
 assert.equal(await p.locator('[data-film] video').count(),0,'the film loads only when on screen');
 await p.locator('[data-replay=deliver]').scrollIntoViewIfNeeded();await p.waitForTimeout(1500);
 const a=(await clock('deliver')).elapsed;assert.ok(a>0.8,'an on-screen replay plays: '+a);
 const deliveryScene=p.locator('li.scene').filter({has:p.locator('[data-replay=deliver]')});
 const btn=deliveryScene.getByRole('button',{name:/^Pause /});await btn.click();
 const b1=(await clock('deliver')).elapsed;await p.waitForTimeout(800);
 assert.equal((await clock('deliver')).elapsed,b1,'Pause stops the clock');
 assert.equal(await deliveryScene.getByRole('button',{name:/^Play /}).count(),1,'the control then offers Play');
 await deliveryScene.getByRole('button',{name:/^Play /}).click();await p.waitForTimeout(400);
 assert.ok((await clock('deliver')).elapsed>b1,'Play resumes');
 await p.locator('#proof').scrollIntoViewIfNeeded();await p.waitForTimeout(300);
 const c1=(await clock('deliver')).elapsed;await p.waitForTimeout(600);
 assert.equal((await clock('deliver')).elapsed,c1,'a replay scrolled away stops');
 // The K1 figure plays once, then stays still.
 await p.waitForTimeout(1500);
 const k=await clock('k1');assert.equal(k.playing,false);assert.equal(k.elapsed,k.end,'K1 plays once and stays at its last frame');
 // The film plays while on screen and pauses when scrolled away.
 await p.locator('[data-film]').scrollIntoViewIfNeeded();await p.waitForTimeout(1500);
 let f=await p.evaluate(()=>window.LangSpanScenes.film(0));assert.ok(f.loaded&&!f.paused,'shipping story plays in view');
 const video=p.locator('#dashboard [data-film] video');
 assert.ok(await video.evaluate(v=>v.loop&&v.muted&&v.playsInline),'film loops silently inline');
 assert.ok((await video.locator('source[type="video/webm"]').getAttribute('src')).endsWith('dashboard-story-desktop.webm'),'desktop asset selected');
 await p.waitForFunction(()=>Math.abs(document.querySelector('#dashboard [data-film] video').duration-21)<.1);
 await p.locator('#proof').scrollIntoViewIfNeeded();await p.waitForTimeout(400);
 f=await p.evaluate(()=>window.LangSpanScenes.film(0));assert.ok(f.paused,'the Live film pauses off screen');
 await p.close();

 // Without JavaScript every step shows and no control appears.
 const nojs=await browser.newPage({viewport:{width:390,height:844},javaScriptEnabled:false});
 await nojs.goto(base+'/',{waitUntil:'domcontentloaded'});
 assert.equal(await nojs.locator('#dashboard [data-film] video').count(),0,'no JavaScript: use honest recorded poster');
 assert.match(await nojs.locator('.dash-story img').getAttribute('alt'),/separate real events/i);
 assert.equal(await nojs.locator('.replay-toggle').count(),0);
 assert.equal(await nojs.locator('[data-step]').evaluateAll(els=>els.filter(e=>+getComputedStyle(e).opacity<0.999).length),0,'no-JS shows every step');
 await nojs.close();
 // A phone gets its own portrait cut, not a miniature desktop film.
 const phone=await browser.newPage({viewport:{width:390,height:844},reducedMotion:'no-preference'});
 await phone.goto(base+'/',{waitUntil:'domcontentloaded'});
 await phone.locator('#dashboard [data-film]').scrollIntoViewIfNeeded();
 await phone.waitForFunction(()=>{
   const v=document.querySelector('#dashboard [data-film] video');
   return v && !v.paused && v.currentTime>0.1;
 },null,{timeout:15000});
 assert.ok((await phone.locator('#dashboard [data-film] video source[type="video/webm"]').getAttribute('src')).endsWith('dashboard-story-mobile.webm'),'portrait asset selected');
 await phone.locator('#proof').scrollIntoViewIfNeeded();
 await phone.waitForTimeout(350);
 assert.ok(await phone.locator('#dashboard [data-film] video').evaluate(v=>v.paused),'mobile video pauses offscreen');
 await phone.close();
 assert.deepEqual(errors,[],'replay page errors');
 console.log('PASS replays: clock equals timing.json for '+names.length+' replays; cards match their evidence; scripted example identified; reduced motion and no-JS show the last frame; plays only on screen; Pause and Play; K1 plays once; seek parity at '+timing.seek_samples_s.join(', ')+' s; loop seam; the film loads and plays only on screen');
}
