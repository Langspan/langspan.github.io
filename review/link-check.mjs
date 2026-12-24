// Static trust checks for the public pages. No dependencies and no browser.
//   node review/link-check.mjs
// 1. Every in-page anchor and every link to another page's anchor resolves to
//    an id on that page.
// 2. Every langspan.dev/...#anchor link in the repository's Markdown resolves
//    the same way.
// 3. Version text: an element whose whole text is a version (0.2.0 or v0.2.0)
//    carries data-release-version or data-release-number, so
//    assets/latest-release.js keeps it current.
// 4. Hosts: no public page names Gemini CLI.
// 5. Social card: og:image and twitter:image name the same file, and the
//    declared dimensions match the PNG and both previews describe it.
import {readFileSync,readdirSync,statSync} from 'node:fs';
import {join,posix} from 'node:path';
const root=new URL('..',import.meta.url).pathname;
const read=p=>readFileSync(join(root,p),'utf8');
const pages=['index.html','case-study.html','404.html',...readdirSync(join(root,'guide')).filter(f=>f.endsWith('.html')).sort().map(f=>'guide/'+f)];
const failures=[];
const fail=m=>failures.push(m);
const ids={};
for(const p of pages)ids[p]=new Set([...read(p).matchAll(/\sid="([^"]+)"/g)].map(m=>m[1]));
const resolves=(page,id)=>ids[page]?.has(id);
const targetPage=(from,path)=>{if(path==='')return from;const p=posix.join('/',path.startsWith('/')?'':posix.dirname(from),path).slice(1);return p===''||p.endsWith('/')?p+'index.html':p;};
for(const p of pages){
  const html=read(p);
  for(const [,href] of html.matchAll(/\shref="([^"]*#[^"]*)"/g)){
    if(/^[a-z]+:/i.test(href)&&!/^https:\/\/langspan\.dev\//.test(href))continue;
    const local=href.replace(/^https:\/\/langspan\.dev\//,'/');
    const [path,id]=local.split('#');
    if(!id)continue;
    const target=targetPage(p,path);
    if(!pages.includes(target)){fail(`${p}: ${href} points to ${target}, which is not a public page`);continue;}
    if(!resolves(target,id))fail(`${p}: ${href} has no #${id} on ${target}`);
  }
  for(const m of html.matchAll(/<([a-z]+)\b([^>]*)>\s*(v?\d+\.\d+\.\d+)\s*<\/\1>/g))
    if(!/data-release-(version|number)/.test(m[2]))fail(`${p}: version text "${m[3]}" is not marked data-release-version or data-release-number`);
  if(/gemini cli/i.test(html.replace(/<script[\s\S]*?<\/script>/g,'')))fail(`${p}: names Gemini CLI; the supported hosts are Claude Code, Codex, Grok Build and Antigravity`);
}
const markdown=[];
const walk=d=>{for(const f of readdirSync(join(root,d))){if(['.git','node_modules'].includes(f))continue;const rel=d?join(d,f):f;if(statSync(join(root,rel)).isDirectory())walk(rel);else if(f.endsWith('.md'))markdown.push(rel);}};
walk('');
for(const md of markdown)for(const [,path,id] of read(md).matchAll(/https:\/\/langspan\.dev\/((?:guide\/)?[a-z0-9-]*\.html|guide\/)?#([a-z0-9-]+)/gi)){
  const target=!path?'index.html':path.endsWith('/')?path+'index.html':path;
  if(!pages.includes(target))fail(`${md}: langspan.dev/${path||''}#${id} points to a page that does not exist`);
  else if(!resolves(target,id))fail(`${md}: langspan.dev/${path||''}#${id} has no such id`);
}
{
  const p='index.html',html=read(p),meta=n=>html.match(new RegExp(`<meta (?:property|name)="${n}" content="([^"]*)"`))?.[1];
  const og=meta('og:image'),tw=meta('twitter:image');
  if(!og||og!==tw)fail(`${p}: og:image and twitter:image must name the same card`);
  else{
  const card=new URL(og);
  if(card.origin!=='https://langspan.dev')fail(`${p}: social image must be hosted on langspan.dev`);
  else{
  const png=readFileSync(join(root,card.pathname));
  if(String(png.readUInt32BE(16))!==meta('og:image:width')||String(png.readUInt32BE(20))!==meta('og:image:height'))fail(`${p}: og:image width and height do not match ${og}`);
  const alt=meta('og:image:alt');
  if(/\bv?\d+\.\d+\.\d+\b/.test(alt||''))fail(`${p}: og:image:alt names a version; the card has none`);
  if(!alt?.trim()||alt!==meta('twitter:image:alt'))fail(`${p}: both share previews must describe the image with the same alt text`);
  }}
}
if(failures.length){console.error(failures.join('\n'));console.error(`FAIL link and trust check: ${failures.length} problem(s)`);process.exit(1);}
console.log(`PASS link and trust check: ${pages.length} pages, ${markdown.length} Markdown files`);
