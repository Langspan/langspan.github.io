import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync, readdirSync} from 'node:fs';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {runInNewContext} from 'node:vm';
import {mockLatestRelease} from './release-links-check.mjs';

// #65 is the acceptance source. The core snapshot is an independently fetched,
// pinned fixture, not a copy regenerated from the website's current settings.
const CURVE = [0.23, 1, 0.32, 1];
const ROOT = fileURLToPath(new URL('../', import.meta.url));
const read = name => readFileSync(resolve(ROOT, name), 'utf8');
const json = name => JSON.parse(read(name));
const stripComments = text => text.replace(/\/\*[\s\S]*?\*\//g, '');
const numbers = text => text.split(',').map(Number);
const cssCurve = 'cubic-bezier(0.23, 1, 0.32, 1)';

function checkCurves(text, name) {
  assert.doesNotMatch(text, /\bease-in(?:-out)?\b/, name + ': no acceleration-first keyword or retired token');
  for (const match of text.matchAll(/cubic-bezier\(([^)]+)\)/g))
    assert.deepEqual(numbers(match[1]), CURVE, name + ': one explicit CSS curve');
  for (const match of text.matchAll(/(?:ease\s*:|bezier\()\s*\[([\d.,\s]+)\]/g))
    assert.deepEqual(numbers(match[1]), CURVE, name + ': one explicit JavaScript curve');
}

function compiledStyles(bundle) {
  // esbuild emits each imported stylesheet as a string literal. Inspect those
  // bytes, not the vendor's unused easing registry elsewhere in the bundle.
  return [...bundle.matchAll(/\.textContent=(`(?:\\.|[^`\\])*`|"(?:\\.|[^"\\])*");document\.head\.append/g)]
    .map(match => runInNewContext(match[1], {}, {timeout: 1000}));
}

export function checkMotionSources() {
  const reference = json('review/fixtures/core-hero-pacing.json');
  assert.equal(reference.source.commit, '79e97b636ff3ec13419d333dceeeb8a7f24c86b0');
  assert.equal(reference.source.git_blob, '6db6938886df4abfe01c96eca2cf487401723be7');
  const pacing = json('marketing/motion/hero-loop/pacing.json');
  assert.deepEqual(pacing, reference.pacing, 'the complete pacing object matches the pinned core fixture');
  for (const curve of [pacing.entrance_curve, pacing.camera.ease_curve, pacing.framing.ease_curve])
    assert.deepEqual(curve, CURVE);
  const timing = json('marketing/motion/hero-loop/timing.json');
  assert.deepEqual(timing.pacing, pacing, 'generated hero timing uses current pacing');
  const product = read('assets/product-first.js');
  const embedded = JSON.parse(product.match(/const TIMING = (\{[^\n]+\});/)[1]);
  for (const [key, value] of Object.entries(embedded))
    assert.deepEqual(value, timing[key], 'embedded hero timing: ' + key);
  const scenes = json('marketing/motion/scenes/timing.json');
  assert.deepEqual(scenes.entrance_curve, CURVE);
  assert.deepEqual(scenes.exit_curve, CURVE);
  assert.ok(scenes.entrance_ms >= 200 && scenes.entrance_ms <= 280);
  assert.ok(scenes.exit_ms >= 150 && scenes.exit_ms <= 200);
  assert.ok(scenes.entrance_travel_px <= 8);
  assert.deepEqual(numbers(product.match(/const SC = \{ enter: ([\d.]+), exit: ([\d.]+), travel: ([\d.]+), threshold: ([\d.]+) \}/).slice(1).join(',')),
    [scenes.entrance_ms / 1000, scenes.exit_ms / 1000, scenes.entrance_travel_px, scenes.visible_threshold], 'scene clock matches its source');

  const sources = ['assets', 'demo-src'].flatMap(dir => readdirSync(resolve(ROOT, dir))
    .filter(name => /\.(css|js|tsx)$/.test(name) && name !== 'coordination-demo.js')
    .map(name => dir + '/' + name));
  for (const source of sources) {
    const text = stripComments(read(source));
    checkCurves(text, source);
    if (source.endsWith('.css'))
      assert.doesNotMatch(text, /(?<![\w-])ease(?:-out)?(?![\w-])/, source + ': no implicit browser easing');
  }
  const story = json('marketing/story.json');
  checkCurves(story.motion.curve, 'scene-kit motion defaults');
  assert.ok(story.motion.enterMs >= 200 && story.motion.enterMs <= 280);

  // A symmetric smoothstep can pass a banned-string scan. Sample the actual
  // canvas helper against independently inverted CSS time-axis values.
  const helper = read('assets/shared-work-canvas.js').match(/const ease = value => \{[\s\S]*?\n  \};/)[0];
  const actual = runInNewContext('const clamp = v => Math.max(0, Math.min(1, v));' + helper + '; ease', {}, {timeout: 1000});
  const expected = p => {
    let lo = 0, hi = 1;
    for (let n = 0; n < 60; n++) {
      const t = (lo + hi) / 2;
      const x = 3 * 0.23 * (1 - t) ** 2 * t + 3 * 0.32 * (1 - t) * t ** 2 + t ** 3;
      if (x < p) lo = t; else hi = t;
    }
    return 1 - (1 - (lo + hi) / 2) ** 3;
  };
  for (const p of [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1])
    assert.ok(Math.abs(actual(p) - expected(p)) < 1e-9, 'canvas follows the approved curve at ' + p);

  // Reversing time through one curve creates the opposite easing on return.
  // Sample the real accent helper: both halves must start fast and settle.
  const bezier = product.match(/const bezier = \(\[x1, y1, x2, y2\]\) => p => \{[\s\S]*?\n  \};/)[0];
  const emphasis = product.match(/const emphasisAt = e => [^;]+;/)[0];
  const accent = runInNewContext(bezier + 'const easeOut = bezier([0.23, 1, 0.32, 1]);' + emphasis + '; emphasisAt', {}, {timeout: 1000});
  assert.equal(accent(0), 0); assert.equal(accent(0.5), 1); assert.equal(accent(1), 0);
  assert.ok(accent(0.25) > 0.9 && accent(0.75) < 0.1, 'the accent settles quickly on both halves, including its return');
  assert.ok(accent(0.5) - accent(0.55) > accent(0.9) - accent(0.95), 'accent return slows down as it reaches rest');

  const bundle = read('assets/coordination-demo.js');
  const firstParty = compiledStyles(bundle).filter(css => !css.startsWith('@layer stageshow'));
  assert.equal(firstParty.length, 2, 'both first-party stylesheets are in the generated bundle');
  for (const css of firstParty) checkCurves(css, 'compiled first-party demo CSS');
  const coordination = firstParty.find(css => css.includes('--ls-motion-ease:'));
  for (const selector of [
    '.ss-roll[data-variant=fade] .ss-roll__mid',
    '.ss-roll[data-variant=fade] .ss-roll__char',
    '.ss-roll[data-variant=fade] .ss-roll__item[data-out]',
    '.ss-collapse', '.ss-collapse[data-open]',
    '.ss-collapse[data-reveal=drop]>.ss-collapse__inner>.ss-collapse__glide',
    '.ss-collapse[data-reveal=drop][data-open]>.ss-collapse__inner>.ss-collapse__glide',
  ]) assert.ok(coordination.includes('.ls-coordination ' + selector + '{'), 'compiled scoped override: ' + selector);

  const motion = json('assets/vendor/motion-14.14.0/provenance.json');
  assert.equal(createHash('sha256').update(read('assets/vendor/motion-14.14.0/motion-mini.js')).digest('hex'), motion.sha256, 'Motion vendor bytes remain pinned');
  const upstream = json('demo-src/UPSTREAM.json');
  for (const file of upstream.files)
    assert.equal(createHash('sha256').update(read('demo-src/' + file.path)).digest('hex'), file.local_sha256, 'vendored source unchanged: ' + file.path);
  console.log('Motion policy: pinned pacing, generated timing, first-party curves, compiled overrides and vendor hashes pass.');
}

// Called by the existing browser suite. CSS probes use the styles actually
// injected by the committed demo bundle, with the consumed Roll/Collapse DOM.
// The existing scene suite separately checks playback, pause and static modes.
export async function checkMotionStandard(browser, base) {
  checkMotionSources();
  const page = await browser.newPage({viewport: {width: 1440, height: 900}, reducedMotion: 'no-preference'});
  try {
    await mockLatestRelease(page);
    await page.goto(base + '/technical.html', {waitUntil: 'networkidle'});
    await page.locator('#cap-tab-edit-coordination').click();
    await page.locator('.ls-scene-button').first().waitFor({timeout: 15000});
    const applied = await page.evaluate(() => {
      const root = document.createElement('div');
      root.className = 'ls-coordination';
      root.style.cssText = 'position:absolute;left:-10000px;top:0;width:500px';
      root.innerHTML = '<span class="ss-roll" data-variant="fade"><span class="ss-roll__mid"><span class="ss-roll__item" data-out>Old label</span><span class="ss-roll__item" data-live><span class="ss-roll__char">New label</span></span></span></span><div class="ss-collapse" data-reveal="drop" data-from="above"><div class="ss-collapse__inner"><div class="ss-collapse__glide">Next request</div></div></div>';
      document.body.append(root);
      const pick = selector => {
        const el = root.querySelector(selector), css = getComputedStyle(el);
        return {transition: css.transitionProperty, duration: css.transitionDuration, curve: css.transitionTimingFunction, delay: css.transitionDelay,
          animation: css.animationName, animationDuration: css.animationDuration, animationCurve: css.animationTimingFunction, animationDelay: css.animationDelay,
          y: css.transform === 'none' ? 0 : new DOMMatrixReadOnly(css.transform).m42,
          frames: el.getAnimations().flatMap(a => a.effect.getKeyframes().map(f => ({opacity: f.opacity, transform: f.transform, filter: f.filter})))};
      };
      const result = {width: pick('.ss-roll__mid'), enter: pick('.ss-roll__char'), exit: pick('[data-out]'), closed: pick('.ss-collapse'), closedGlide: pick('.ss-collapse__glide')};
      root.querySelector('.ss-collapse').setAttribute('data-open', '');
      // A fresh element avoids reading an in-flight transition's current value.
      const open = root.querySelector('.ss-collapse').cloneNode(true);
      root.querySelector('.ss-collapse').replaceWith(open);
      result.open = pick('.ss-collapse'); result.openGlide = pick('.ss-collapse__glide');
      root.remove();
      return result;
    });
    assert.equal(applied.width.duration, '0.24s'); assert.equal(applied.width.curve, cssCurve);
    for (const [name, ms] of [['enter', '0.24s'], ['exit', '0.18s']]) {
      assert.equal(applied[name].animationDuration, ms, 'label ' + name + ' duration');
      assert.equal(applied[name].animationCurve, cssCurve, 'label ' + name + ' curve');
      assert.equal(applied[name].animationDelay, '0s');
      assert.ok(applied[name].frames.every(f => !f.transform || f.transform === 'none'), 'label ' + name + ' stays on the same path');
      assert.ok(applied[name].frames.every(f => !f.filter || f.filter === 'none'), 'no vendor blur on the label');
    }
    for (const [name, ms] of [['closed', '0.18s'], ['open', '0.24s']]) {
      assert.equal(applied[name].duration, ms + ', ' + ms, 'collapse ' + name + ' duration');
      assert.equal(applied[name].curve, cssCurve + ', ' + cssCurve);
      assert.equal(applied[name].delay, '0s, 0s');
    }
    for (const [name, ms, y] of [['closedGlide', '0.18s', -8], ['openGlide', '0.24s', 0]]) {
      assert.equal(applied[name].duration, ms); assert.equal(applied[name].curve, cssCurve);
      assert.equal(applied[name].delay, '0s'); assert.equal(applied[name].y, y, 'drop returns above, where it entered');
    }

    await page.emulateMedia({reducedMotion: 'reduce'});
    await page.goto(base + '/', {waitUntil: 'networkidle'});
    const samples = await page.evaluate(() => {
      const name = 'land', scene = document.querySelector('[data-replay=land]');
      const card = scene.querySelector('.card[data-step="0"]');
      const clock = window.LangSpanScenes.clock(name);
      const at = time => {
        window.LangSpanScenes.renderAt(name, time);
        const css = getComputedStyle(card);
        return {opacity: +css.opacity, y: css.transform === 'none' ? 0 : new DOMMatrixReadOnly(css.transform).m42};
      };
      return {enter: at(0.01), rest: at(clock.end), exit: at(clock.end + 0.04), final: at(clock.loop - 1e-6)};
    });
    assert.ok(samples.enter.y > 0 && samples.enter.y <= 8, 'card arrives from below');
    assert.equal(samples.rest.y, 0); assert.equal(samples.rest.opacity, 1);
    assert.ok(samples.exit.y > 0 && samples.exit.y <= 8 && samples.exit.opacity < 1, 'exit moves back below while fading');
    assert.equal(samples.final.y, 8); assert.ok(samples.final.opacity < 0.01, 'loop returns to the empty entrance position');
    console.log('Applied motion: committed demo CSS, label/collapse timing and reversible replay exit pass.');
  } finally {
    await page.close();
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) checkMotionSources();
