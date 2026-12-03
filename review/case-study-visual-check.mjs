// Inspect the research figures at desktop and phone sizes in both site themes.
import assert from 'node:assert/strict';
import {mkdirSync, readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {chromium} from 'playwright';

const chromiumBrowser = await chromium.launch({headless:true});
const axeSource = readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8');
const root = process.env.SITE_URL || 'http://127.0.0.1:8125';
mkdirSync('review-output', {recursive:true});
try {
  for (const width of [1440, 390]) {
    for (const colorScheme of ['light', 'dark']) {
      const context = await chromiumBrowser.newContext({
        viewport:{width,height:900}, colorScheme, reducedMotion:'reduce'
      });
      const page = await context.newPage();
      await page.goto(root + '/case-study.html', {waitUntil:'networkidle'});
      assert.equal(
        await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 2),
        false, 'horizontal overflow at ' + width + ' ' + colorScheme
      );
      assert.equal(await page.locator('#trace-evidence .study-trace-step').count(), 4);
      assert.equal(await page.locator('#delivery-signals .study-time-item').count(), 3);
      assert.equal(await page.locator('#delivery-signals .study-ci-key li').count(), 4);
      const geometry = await page.locator('.study-trace-meter,.study-time-track,.study-ci-strip')
        .evaluateAll(items => items.map(el => {
          const r = el.getBoundingClientRect(), parent = el.parentElement.getBoundingClientRect();
          return {width:r.width, contained:r.left >= parent.left - 1 && r.right <= parent.right + 1};
        }));
      assert.ok(geometry.every(item => item.width > 0 && item.contained), 'visuals must fit');
      await page.addScriptTag({content:axeSource});
      for (const id of ['trace-evidence', 'delivery-signals']) {
        const audit = await page.evaluate(selector => axe.run(document.getElementById(selector), {
          runOnly:{type:'tag', values:['wcag2a','wcag2aa','wcag21aa']}
        }), id);
        assert.deepEqual(audit.violations.map(x => x.id), [], 'accessibility ' + id + ' ' + width);
      }
      if ((width === 1440 && colorScheme === 'light') || (width === 390 && colorScheme === 'dark')) {
        await page.locator('#trace-evidence').screenshot({
          path:'review-output/study-two-trace-' + width + '-' + colorScheme + '.png', animations:'disabled'
        });
        await page.locator('#delivery-signals').screenshot({
          path:'review-output/study-two-signals-' + width + '-' + colorScheme + '.png', animations:'disabled'
        });
      }
      await context.close();
    }
  }
  console.log('PASS study-two figures at desktop/phone, light/dark with no overflow or accessibility violations');
} finally {
  await chromiumBrowser.close();
}
