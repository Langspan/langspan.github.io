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
const ship=JSON.parse(read('assets/evidence/ship-v0.35.0.json'));

function checkEvidence(){
 for(const [name,doc] of [['land',land],['delivery',delivery],['ship',ship]]){
  const text=JSON.stringify(doc);
  for(const banned of [/\/Users\//,/\/Volumes\//,/\/home\//,/\/private\/tmp/,/claude-code\.[0-9a-f]{8}/,/ghp_|github_pat_/])
   assert.ok(!banned.test(text),name+' evidence contains '+banned);
 }
 assert.equal(land.kind,'Simulated');assert.equal(delivery.kind,'Recorded');assert.equal(ship.kind,'Recorded');
 // Held, passed, shipped: every number on the panels is recomputed from the frozen GitHub record.
 const passed=ship.checks.filter(c=>c.conclusion==='success');
 assert.equal(ship.summary.jobs_passed,passed.length);assert.equal(ship.summary.jobs_failed,0);
 assert.ok(passed.every(c=>c.completed_at<=ship.release.published_at),'every check passed before the release was published');
 assert.equal(ship.summary.changes,+ship.pull_request.title.match(/land (\d+) change/)[1]);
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
 // Held, passed, shipped plays while on screen and stops when scrolled away.
 await p.locator('[data-replay=ship]').scrollIntoViewIfNeeded();await p.waitForTimeout(1500);
 const s1=(await clock('ship')).elapsed;assert.ok(s1>0.8,'ship plays on screen: '+s1);
 await p.locator('#proof').scrollIntoViewIfNeeded();await p.waitForTimeout(300);
 const s2=(await clock('ship')).elapsed;await p.waitForTimeout(600);
 assert.equal((await clock('ship')).elapsed,s2,'ship stops off screen');
 await p.close();

 // Without JavaScript every step shows and no control appears.
 const nojs=await browser.newPage({viewport:{width:390,height:844},javaScriptEnabled:false});
 await nojs.goto(base+'/',{waitUntil:'domcontentloaded'});
 assert.equal(await nojs.locator('#dashboard video').count(),0,'the dashboard section loads no film');
 assert.match(await nojs.locator('.ship-held img').getAttribute('alt'),/commit held/i);
 assert.equal(await nojs.locator('.replay-toggle').count(),0);
 assert.equal(await nojs.locator('[data-step]').evaluateAll(els=>els.filter(e=>+getComputedStyle(e).opacity<0.999).length),0,'no-JS shows every step');
 await nojs.close();
 // Held, passed, shipped quotes its record and reads on a phone.
 const phone=await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'});
 await phone.goto(base+'/',{waitUntil:'networkidle'});
 const shipText=await phone.locator('[data-replay=ship]').innerText();
 for(const want of [ship.summary.jobs_passed+' of '+ship.summary.jobs_passed+' jobs passed',ship.release.tag,ship.summary.changes+' changes','#'+ship.pull_request.number,
   Math.round((Date.parse(ship.release.published_at)-Date.parse(ship.summary.last_check_completed_at))/60000)+' minutes after its last check passed'])
  assert.ok(shipText.includes(want),'ship shows: '+want);
 assert.equal((shipText.match(/Recorded/g)||[]).length,3,'each moment is labelled Recorded');
 assert.ok(await phone.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'ship fits a phone');
 await phone.close();
 assert.deepEqual(errors,[],'replay page errors');
 console.log('PASS replays: clock equals timing.json for '+names.length+' replays; cards match their evidence; scripted example identified; reduced motion and no-JS show the last frame; plays only on screen; Pause and Play; K1 plays once; seek parity at '+timing.seek_samples_s.join(', ')+' s; loop seam; the film loads and plays only on screen');
}
