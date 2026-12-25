import assert from 'node:assert/strict';
import {mockLatestRelease} from './release-links-check.mjs';
// Home page: the README's order, headline and install line.
const ORDER=['top','see-it','same-file','finished','questions','start'];
// The questions that decide whether somebody installs; docs/faq.md has the rest.
const QUESTIONS=['I already give each agent its own worktree. Why would I need this?', 'Can’t Claude Code do this by itself?', 'I already have CI and pull requests. What’s left for LangSpan?', 'What if two agents want the same file?', 'Where do the copies live, and what about my .env files?', 'Does my code leave my machine?', 'What does it cost?', 'How do I get rid of it?'];
// What the two agents said, word for word.
const SAID=['“The other session is renaming fetch_user to load_user, so I’ll check where that stands before I write the import.”','“LangSpan flagged another session adding a newest-users page that may call fetch_user. I’ll check for that page and any new references before finishing.”'];
const DOCS='https://github.com/Langspan/LangSpan.dev/blob/main/docs/';
const TAG='v0.16.1';
const overflow=p=>p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2);
// Visible text smaller than 11 px.
const smallText=p=>p.evaluate(()=>{const out=[],w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(w.nextNode()){const el=w.currentNode.parentElement;if(!w.currentNode.textContent.trim()||!el||el.closest('.sr-only,[hidden],template'))continue;const r=el.getBoundingClientRect(),cs=getComputedStyle(el);if(!r.width||!r.height||cs.visibility==='hidden')continue;if(parseFloat(cs.fontSize)<11)out.push(el.className+' '+cs.fontSize);}return out;});
export async function checkProductFirst(browser,base,out,axe){
 for(const width of [1440,1280,768,390,358]){
  for(const colorScheme of ['light','dark']){
   const context=await browser.newContext({viewport:{width,height:width>=768?900:844},colorScheme,permissions:['clipboard-read','clipboard-write'],reducedMotion:'reduce'});
   const p=await context.newPage(),errors=[];
   p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
   await mockLatestRelease(p,TAG);
   await p.goto(base+'/?motion=static',{waitUntil:'networkidle'});
   assert.equal((await p.locator('h1').innerText()).replace(/\s+/g,' ').trim(),'Keep your AI coding tools. Get them working together.');
   // Regression: desktop copy must use the page width, not the five-column
   // slot that wrapped the approved hero into seven lines on iPad.
   const h1box=await p.locator('#hero-title').boundingBox();
   if(width>=1024){
     assert.ok(h1box.width>width*.72,'hero headline uses full width at '+width);
     assert.ok(h1box.height<210,'hero headline must not push the three ideas out of view at '+width);
   }
   assert.deepEqual(await p.locator('main > section').evaluateAll(s=>s.map(x=>x.id)),ORDER);
   assert.equal(await p.locator('#top .btn').count(),0,'the install line is the only primary hero action');
   assert.equal(await overflow(p),false,'overflow '+width+' '+colorScheme);
   assert.deepEqual(await smallText(p),[],'text under 11 px at '+width+' '+colorScheme);
   assert.equal(await p.locator('[data-release-version]').first().textContent(),TAG);
   // The three ideas come first, then the install line, all inside the hero.
   assert.deepEqual(await p.locator('#top .ideas h2').allTextContents(),['You keep your tools.','Your agents know about each other.','Finished work goes in by itself, if you want that.']);
   const ideas=await p.locator('#top .ideas').boundingBox(),heroBox=await p.locator('#top').boundingBox(),heroLine=await p.locator('#top .install-line').boundingBox();
   assert.ok(ideas.y+ideas.height<=heroLine.y,'the ideas come before the install line at '+width);
   assert.ok(heroLine.y+heroLine.height<=heroBox.y+heroBox.height+1,'the install line stays inside the hero at '+width);
   // Keep dated filler and replay labels out of the live scenes.
   const visible=(await p.locator('main > section').allInnerTexts()).join(' ');
   assert.ok(!/\b20\d\d\b|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d|\bas of\b|recorded|replay/i.test(visible),'no dates and no as-of/recorded labels');
   const body=await p.locator('main').innerText();
   assert.ok(!/pending|recording needed|coming soon|coming in the next release/i.test(body),'no placeholder wording');
   assert.deepEqual(await p.locator('#top .ideas a').evaluateAll(a=>a.map(x=>[x.textContent,x.getAttribute('href')])),[['Claude Code',DOCS+'hosts/claude-code.md'],['Codex',DOCS+'hosts/codex.md'],['Grok Build',DOCS+'hosts/grok-build.md'],['Antigravity',DOCS+'hosts/antigravity.md']]);
   assert.deepEqual((await p.locator('#see-it blockquote').allInnerTexts()).map(t=>t.trim()),SAID);
   assert.equal(await p.locator('main video').count(),1);
   // The question before the first push, whole, and the way to say no.
   assert.match(await p.locator('#finished pre').innerText(),/^Push to main of .+\?\nCheck before each push: .+\nRepository: .+\nFrom then on, finished work that passes goes there by itself\.$/);
   assert.match(await p.locator('#finished').innerText(),/langspan line off/);
   for(const v of await p.locator('main video').all()){assert.equal(await v.getAttribute('preload'),'none');assert.ok(await v.evaluate(x=>x.paused),'recordings never autoplay');}
   assert.deepEqual(await p.locator('#questions .faq h3').allTextContents(),QUESTIONS);
   assert.equal(await p.locator('#questions a[href="https://github.com/Langspan/LangSpan.dev/blob/main/docs/faq.md"]').count(),1,'the questions link to the full list');
   assert.equal(await p.locator('.mobile-nav').isVisible(),width<=900);
   if(width<=900){
    const menu=p.locator('.mobile-nav');
    await menu.locator('summary').click();
    const links=menu.locator('nav a:visible');
    const destinations=await links.evaluateAll(items=>items.map(link=>link.getAttribute('href')));
    assert.deepEqual(destinations,['#see-it','guide/','https://github.com/Langspan/LangSpan.dev']);
    const bounds=await menu.locator('nav').boundingBox();
    assert.ok(bounds.x>=0&&bounds.x+bounds.width<=width+1);
    await links.first().focus();
    await p.keyboard.press('Escape');
    assert.equal(await menu.getAttribute('open'),null);
   }
   if(colorScheme==='light'){
    // The install choices are visible without opening a disclosure.
    const BREW='brew install langspan/tap/langspan && langspan setup',NPM='npm install -g langspan && langspan setup',SCRIPT='curl -fsSL https://github.com/Langspan/LangSpan.dev/releases/latest/download/install.sh | sh',RELEASES='https://github.com/Langspan/LangSpan.dev/releases/latest';
    const copies=async(id,cmd)=>{await p.locator('[data-copy='+id+']').click();assert.equal(await p.evaluate(()=>navigator.clipboard.readText()),cmd,'copy '+id);};
    const install=p.locator('#start .install-list');
    assert.deepEqual(await install.locator('dt').allInnerTexts(),['Install script','Homebrew','npm','Manual install'],'install order');
    for(const [id,cmd] of [['install-step',SCRIPT],['install-brew',BREW],['install-npm',NPM]]){
     assert.ok(await install.locator('#'+id).isVisible(),id+' shows without a click');await copies(id,cmd);
    }
    assert.equal(await install.locator('a[href="'+RELEASES+'"]').count(),1,'manual install links to releases');
    // The button plays and pauses the recording.
    const play=p.locator('[data-play]');
    assert.equal(await play.innerText(),'Play the recording');await play.click();
    await p.waitForFunction(()=>document.getElementById('recording').currentTime>.1);
    assert.equal(await play.innerText(),'Pause the recording');await play.click();
    await p.waitForFunction(()=>document.getElementById('recording').paused&&document.querySelector('[data-play]').textContent==='Play the recording');
    // The hero shows the same line, whole.
    const line=p.locator('#top .install-line');
    assert.equal(await line.count(),1);await copies('hero-shell',SCRIPT);
    assert.ok(await line.locator('code').evaluate(e=>e.scrollWidth<=e.clientWidth+1),'the install line is not cut off at '+width);
    await p.addScriptTag({content:axe});const report=await p.evaluate(()=>axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}}));
    assert.deepEqual(report.violations.map(x=>({id:x.id,nodes:x.nodes.map(n=>n.target)})),[],'homepage accessibility '+width);
   }
   if(width===1440||width===390)await p.screenshot({path:out+'/'+width+'-'+colorScheme+'-home-full.png',fullPage:true});
   assert.deepEqual(errors,[],'homepage errors '+width+' '+colorScheme);await context.close();
  }
 }
 const nojs=await browser.newPage({viewport:{width:390,height:844},javaScriptEnabled:false});
 await nojs.goto(base+'/',{waitUntil:'domcontentloaded'});
 assert.equal(await nojs.locator('[data-copy]:visible,[data-play]:visible').count(),0);
 assert.deepEqual(await nojs.locator('#hero-shell, #start .install-list code[id]').allInnerTexts(),['curl -fsSL https://github.com/Langspan/LangSpan.dev/releases/latest/download/install.sh | sh','curl -fsSL https://github.com/Langspan/LangSpan.dev/releases/latest/download/install.sh | sh','brew install langspan/tap/langspan && langspan setup','npm install -g langspan && langspan setup'],'no-JS shows every install command');
 await nojs.close();
 console.log('PASS home page: section order, headline, ideas and install line; five widths, light and dark; no overflow, text at least 11 px, no dates, accessibility, phone menu, copy and play buttons, no-JS');
}
