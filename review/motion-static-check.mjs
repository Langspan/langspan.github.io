// ?motion=static forces the complete still state (LangSpan.dev's motion
// reference): each public page, opened with ?motion=static by a visitor who
// allows motion, runs no CSS or Web animation, requests no animation frame,
// plays no video, and shows all its text. site-check.mjs runs it; it can also
// run alone against SITE_URL.
import {readdirSync} from 'node:fs';
import assert from 'node:assert/strict';

export const PAGES = ['index.html', 'technical.html', 'case-study.html', 'walkthrough.html', 'protocol.html', '404.html',
  ...readdirSync('guide').filter(f => f.endsWith('.html')).sort().map(f => 'guide/' + f)];

const RULE = '?motion=static must show the complete still state: guard every animation, transition, requestAnimationFrame loop and autoplaying video with the page\'s motion=static check.';

export async function checkMotionStatic(browser, base) {
  const failures = [];
  for (const path of PAGES) {
    const page = await browser.newPage({viewport: {width: 1440, height: 900}, reducedMotion: 'no-preference'});
    await page.addInitScript(() => {
      window.__frames = 0;
      const request = window.requestAnimationFrame.bind(window);
      window.requestAnimationFrame = callback => { window.__frames++; return request(callback); };
    });
    await page.goto(`${base}/${path}?motion=static`, {waitUntil: 'networkidle'});
    // Scroll the whole page once, so anything that starts on screen has had its chance.
    await page.evaluate(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += 600) {
        scrollTo(0, y);
        await new Promise(r => setTimeout(r, 100));
      }
      scrollTo(0, 0);
    });
    await page.waitForTimeout(500);
    const state = await page.evaluate(async () => {
      const running = document.getAnimations().filter(a => a.playState !== 'finished')
        .map(a => `${a.animationName || a.transitionProperty || 'Web animation'} on ${a.effect?.target?.tagName?.toLowerCase()}.${a.effect?.target?.classList?.[0] ?? ''}`);
      const before = window.__frames;
      await new Promise(r => setTimeout(r, 1000));
      const frames = window.__frames - before;
      const videos = [...document.querySelectorAll('video')].filter(v => !v.paused).length;
      const hidden = [];
      for (const e of document.querySelectorAll('body *')) {
        if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
        if (e.closest('[hidden],[aria-hidden=true],template,noscript,dialog:not([open]),details:not([open])>*:not(summary)')) continue;
        const box = e.getBoundingClientRect();
        if (!box.width || !box.height) continue;
        let opacity = 1;
        for (let x = e; x; x = x.parentElement) {
          const style = getComputedStyle(x);
          if (style.display === 'none' || style.visibility === 'hidden') { opacity = -1; break; }
          opacity *= +style.opacity;
        }
        if (opacity >= 0 && opacity < 0.01) hidden.push(e.textContent.trim().slice(0, 40));
      }
      return {running, frames, videos, hidden};
    });
    await page.close();
    const problems = [];
    if (state.running.length) problems.push(`${state.running.length} animations still running (${state.running.slice(0, 3).join(', ')})`);
    if (state.frames) problems.push(`${state.frames} animation frames requested in 1 s`);
    if (state.videos) problems.push(`${state.videos} videos playing`);
    if (state.hidden.length) problems.push(`${state.hidden.length} texts invisible (${state.hidden.slice(0, 3).join(' | ')})`);
    if (problems.length) failures.push(`  ${path}?motion=static: ${problems.join('; ')}`);
  }
  assert.ok(!failures.length, `${RULE}\n${failures.join('\n')}`);
  console.log(`PASS motion=static: ${PAGES.length} pages still and complete (no running animation, no animation frame, no playing video, no invisible text)`);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const {chromium} = await import('playwright');
  const browser = await chromium.launch({headless: true});
  try { await checkMotionStatic(browser, process.env.SITE_URL || 'http://127.0.0.1:8123'); }
  finally { await browser.close(); }
}
