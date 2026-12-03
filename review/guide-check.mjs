// The documentation guide must survive changes to the shared home page CSS.
//   SITE_URL=http://127.0.0.1:8125 node review/guide-check.mjs
// Every guide page at 1440 and 390, light and dark: no page overflow, no
// overlapping index cards, a spaced section nav with the current page marked,
// previous/next links in reading order, working in-page contents links, unique
// ids, a Copy button per command block, no console errors and no WCAG A/AA
// violations.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {chromium} from 'playwright';
const axe=readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'),'utf8');
const base=process.env.SITE_URL||'http://127.0.0.1:8125';
const PAGES=['index.html','quickstart.html','how-to.html','concepts.html','reference.html'];
const browser=await chromium.launch({headless:true});
try{
 for(const width of [1440,390])for(const colorScheme of ['light','dark'])for(const [i,page] of PAGES.entries()){
  const ctx=await browser.newContext({viewport:{width,height:900},colorScheme});
  const p=await ctx.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  await p.goto(base+'/guide/'+page,{waitUntil:'networkidle'});
  const at=page+' '+width+'/'+colorScheme;
  const r=await p.evaluate(()=>{
   const box=e=>e.getBoundingClientRect();
   const cards=[...document.querySelectorAll('.guide-card')].map(box);
   let overlaps=0;for(let a=0;a<cards.length;a++)for(let b=a+1;b<cards.length;b++){const x=cards[a],y=cards[b];if(x.left<y.right-1&&y.left<x.right-1&&x.top<y.bottom-1&&y.top<x.bottom-1)overlaps++;}
   const navLinks=[...document.querySelectorAll('.guide-nav a')];
   const gaps=navLinks.slice(1).map((a,k)=>box(a).left-box(navLinks[k]).right);
   const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
   const toc=[...document.querySelectorAll('.guide-toc a')].map(a=>a.getAttribute('href').slice(1));
   return {overflow:document.documentElement.scrollWidth-innerWidth,overlaps,cards:cards.length,
    nav:navLinks.length,current:navLinks.filter(a=>a.getAttribute('aria-current')==='page').map(a=>a.getAttribute('href')),
    minGap:gaps.length?Math.min(...gaps):0,dupIds:ids.filter((x,k)=>ids.indexOf(x)!==k),
    tocMissing:toc.filter(id=>!document.getElementById(id)),
    prev:document.querySelector('.guide-prev')?.getAttribute('href')??null,next:document.querySelector('.guide-next')?.getAttribute('href')??null,
    commands:document.querySelectorAll('pre[data-command]').length,copies:document.querySelectorAll('.guide-copy').length,
    footer:document.querySelector('footer')?.textContent.match(/Written for LangSpan (\d+\.\d+\.\d+)/)?.[1]??null};
  });
  assert.ok(r.overflow<=1,'page overflow '+at+' '+r.overflow);
  if(page==='index.html'){assert.equal(r.cards,4,'four index cards');assert.equal(r.overlaps,0,'index cards overlap '+at);}
  assert.equal(r.nav,5,'section nav '+at);
  assert.deepEqual(r.current,[i===0?'./':page],'current page marked '+at);
  assert.ok(r.minGap>=2,'section nav links are spaced '+at+' '+r.minGap);
  assert.deepEqual(r.dupIds,[],'unique ids '+at);
  assert.deepEqual(r.tocMissing,[],'contents links resolve '+at);
  assert.equal(r.prev,i===0?null:(i===1?'./':PAGES[i-1]),'previous link '+at);
  assert.equal(r.next,i===PAGES.length-1?null:PAGES[i+1],'next link '+at);
  assert.equal(r.copies,r.commands,'a Copy button per command '+at);
  assert.match(r.footer??'',/^\d+\.\d+\.\d+$/,'footer names a release '+at);
  await p.addScriptTag({content:axe});
  const report=await p.evaluate(()=>axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}}));
  assert.deepEqual(report.violations.map(v=>v.id+' '+v.nodes.map(n=>n.target).join(' ')),[],'WCAG '+at);
  assert.deepEqual(errors,[],'errors '+at);
  await ctx.close();
 }
 const nojs=await browser.newPage({viewport:{width:390,height:844},javaScriptEnabled:false});
 await nojs.goto(base+'/guide/quickstart.html',{waitUntil:'domcontentloaded'});
 assert.equal(await nojs.locator('.guide-copy').count(),0,'no-JS: commands stay plain selectable text');
 await nojs.close();
 console.log('PASS guide: 5 pages at 1440/390 light/dark, no overlap or overflow, section nav, contents, previous/next, unique ids, copy buttons, WCAG A/AA, no-JS');
}finally{await browser.close();}
