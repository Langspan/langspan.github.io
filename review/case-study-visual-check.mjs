// The companion field report must read well on desktop and phone, in both themes.
import assert from 'node:assert/strict';
import {mkdirSync,readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {chromium} from 'playwright';
const browser=await chromium.launch({headless:true});
const axe=readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'),'utf8');
const base=process.env.SITE_URL||'http://127.0.0.1:8125';
mkdirSync('review-output',{recursive:true});
try {
 for(const width of [1440,768,390,320]){
  for(const colorScheme of ['light','dark']){
   const ctx=await browser.newContext({viewport:{width,height:900},colorScheme,reducedMotion:'reduce'});
   const p=await ctx.newPage();const errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.goto(base+'/case-study.html',{waitUntil:'networkidle'});
   assert.deepEqual(errors,[],'no page errors');
   assert.equal(await p.locator('h1').count(),1);
   assert.ok(await p.getByRole('heading',{name:'50 agent changes. Can we follow them into a release?'}).isVisible());
   const bounds = await p.evaluate(() => {
     const scrollWidth=document.documentElement.scrollWidth, viewport=innerWidth;
     const offending=[...document.body.querySelectorAll('*')].map(el=>{
       const r=el.getBoundingClientRect();
       return {tag:el.tagName,cl:typeof el.className==='string'?el.className:'',right:Math.round(r.right),left:Math.round(r.left),width:Math.round(r.width)};
     }).filter(r=>r.right>viewport+2||r.left<-2).sort((a,b)=>b.right-a.right).slice(0,12);
     return {scrollWidth,viewport,offending};
   });
   assert.ok(bounds.scrollWidth<=bounds.viewport+2,'no page overflow '+width+'/'+colorScheme+' '+JSON.stringify(bounds));
   assert.equal(await p.locator('#trace-evidence .study-trace-step').count(),4);
   assert.equal(await p.locator('#delivery-signals .case-ci-legend li').count(),4);
   assert.equal(await p.locator('.case-time-chart .study-time-item').count(),3);
   assert.equal(await p.locator('[data-receipt-event]').count(),4);
   assert.equal(await p.locator('[data-receipt-replay]').isVisible(),false,'reduced motion disables auto playback');
   assert.equal(await p.locator('[data-receipt]').getAttribute('data-playing'),'false');
   const bars=await p.locator('.case-trace-meter,.case-time-range,.case-ci-strip,.case-hold-bar').evaluateAll(els=>
     els.map(el=>{const b=el.getBoundingClientRect(),pa=el.parentElement.getBoundingClientRect();return {width:b.width,fit:b.left>=pa.left-1&&b.right<=pa.right+1};}));
   assert.equal(bars.length,8,'every data mark measured');
   assert.ok(bars.every(b=>b.width>0&&b.fit),'data marks stay in figure');
   await p.addScriptTag({content:axe});
   for(const sel of ['#case-receipt','#trace-evidence','#delivery-signals']){
     const result=await p.evaluate(selector=>axe.run(document.querySelector(selector),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}}),sel);
     assert.deepEqual(result.violations.map(v=>v.id),[],'WCAG '+sel+' '+width+'/'+colorScheme);
   }
   if((width===1440&&colorScheme==='light')||(width===390&&colorScheme==='dark')){
     for(const [id,selector] of [['hero','.case-intro'],['receipt','#case-receipt'],
      ['hold','.case-hold'],['trace','#trace-evidence'],['checks','#delivery-signals'],
      ['time','.case-time'],['next','.case-next']]){
       await p.locator(selector).screenshot({path:'review-output/case-'+id+'-'+width+'-'+colorScheme+'.png',animations:'disabled'});
     }
   }
   await ctx.close();
  }
 }
 const page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'no-preference'});
 await page.goto(base+'/case-study.html?motion=static',{waitUntil:'networkidle'});
 assert.equal(await page.locator('[data-receipt-replay]').isVisible(),false,'static URL disables playback');
 await page.goto(base+'/case-study.html',{waitUntil:'networkidle'});
 await page.locator('[data-receipt]').scrollIntoViewIfNeeded();
 await page.waitForTimeout(150);
 await page.evaluate(()=>window.LangSpanCaseStudy.renderAt(1.8));
 assert.equal(await page.locator('[data-receipt-event][data-lit=true]').count(),3,'deterministic seek exposes three milestones');
 await page.evaluate(()=>window.LangSpanCaseStudy.finish());
 assert.equal(await page.locator('[data-receipt]').getAttribute('data-playing'),'false');
 const noJS=await browser.newPage({viewport:{width:390,height:900},javaScriptEnabled:false});
 await noJS.goto(base+'/case-study.html',{waitUntil:'domcontentloaded'});
 assert.equal(await noJS.locator('[data-receipt-event]').count(),4,'no-JS receipt retained');
 assert.equal(await noJS.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2),false,'no-JS phone fit');
 await noJS.close();await page.close();
 console.log('PASS companion case study: 320/390/768/1440 light/dark, receipt seek, no-JS, static mode and research figure WCAG checks');
} finally {await browser.close();}
