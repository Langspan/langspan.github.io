import assert from 'node:assert/strict';
import {chromium} from 'playwright';

// Objective acceptance criteria for this site's approved design.
// Hallmark and Taste provide additional editorial suggestions, but their
// generic "no eyebrow / no captions / hero button" rules conflict with the
// approved product category, source provenance and install switcher.
const browser = await chromium.launch({headless:true});
try {
 for(const [width,height] of [[1440,900],[390,844],[320,640]]) {
  const page = await browser.newPage({viewport:{width,height},reducedMotion:'reduce'});
  await page.goto('http://127.0.0.1:8124/?motion=static',{waitUntil:'networkidle'});
  const layout = await page.evaluate(() => {
   const bounds = selector => {
    const el=document.querySelector(selector);
    if(!el)return null;
    const r=el.getBoundingClientRect();
    return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height};
   };
   return {
    overflow:document.documentElement.scrollWidth-innerWidth,
    hero:bounds('#top'),heroCanvas:bounds('#edit-coordination'),
    onboarding:bounds('#onboarding'),dashboard:bounds('#dashboard'),
    firstDashboardScreen:bounds('#dashboard .screen:first-child'),
    evidenceLinks:document.querySelectorAll('#dashboard .dash-story-sources a').length,
    tapTargets:[...document.querySelectorAll('.golink,.scene-src a,.setup-links a,.story-links a,.hosts td a,.brand')]
     .filter(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return s.visibility!=='hidden'&&s.display!=='none'&&r.width>0})
     .map(e=>({text:e.textContent.trim().slice(0,45),height:e.getBoundingClientRect().height})),
    contrast:(()=>{
      const el=document.querySelector('#proof .k1-limits a'),section=document.querySelector('#proof');
      const channel=x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4};
      const lum=s=>{const rgb=s.match(/\d+(?:\.\d+)?/g).slice(0,3).map(Number);return .2126*channel(rgb[0])+.7152*channel(rgb[1])+.0722*channel(rgb[2])};
      const a=lum(getComputedStyle(el).color),b=lum(getComputedStyle(section).backgroundColor);
      return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    })()
   };
  });
  assert.ok(layout.overflow<=2,`horizontal overflow at ${width}: ${layout.overflow}px`);
  assert.equal(layout.evidenceLinks,4,'four independent evidence sources remain linked');
  assert.ok(layout.contrast>=4.5,`proof links need 4.5:1 contrast (got ${layout.contrast})`);
  if(width===1440){
   assert.ok(Math.abs(layout.hero.height-height)<=2,`desktop hero is not one viewport: ${layout.hero.height}`);
   assert.ok(layout.heroCanvas.bottom<=layout.hero.bottom+1,'recorded Live view is clipped below the hero');
   assert.ok(layout.onboarding.height<=height+2,`setup exceeds one viewport: ${layout.onboarding.height}`);
   assert.ok(layout.dashboard.height<=height*2+2,`dashboard exceeds two viewports: ${layout.dashboard.height}`);
   assert.ok(layout.firstDashboardScreen.height<=height-140,
     'first dashboard screen group leaves no room for section spacing');
  }else{
   for(const t of layout.tapTargets){
    // Running prose links are excluded; standalone navigation / evidence links
    // need a full 44px touch surface.
    assert.ok(t.height>=43.5,`tap target at ${width} is ${t.height}px: ${t.text}`);
   }
  }
  await page.close();
 }
 console.log('PASS visual acceptance: hero and dashboard fit, evidence is linked, contrast >=4.5:1, mobile taps >=44px, no horizontal overflow');
}finally{await browser.close();}
