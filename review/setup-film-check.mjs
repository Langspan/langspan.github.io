import assert from 'node:assert/strict';

// Observe the actual video surface, not only its containing section.
async function observePlayer(page, visible) {
  const video = page.locator('.setup-film video');
  await video.evaluate((element, onScreen) => {
    const target = onScreen ? element : document.querySelector('h1');
    target.scrollIntoView({block: 'center', behavior: 'instant'});
    return new Promise(resolve => {
      const observer = new IntersectionObserver(([entry]) => {
        if ((entry.intersectionRatio >= 0.2) !== onScreen) return;
        observer.disconnect();
        requestAnimationFrame(resolve);
      }, {threshold: [0, 0.2]});
      observer.observe(element);
    });
  }, visible);
  return video;
}

export async function checkSetupFilm(browser, base) {
  for (const mode of ['normal', 'reduced', 'static']) {
    const page = await browser.newPage({
      viewport: {width: 1280, height: 800},
      reducedMotion: mode === 'reduced' ? 'reduce' : 'no-preference',
      colorScheme: 'light',
    });
    try {
      await page.goto(base + (mode === 'static' ? '/?motion=static' : '/'), {waitUntil: 'load'});
      const film = page.locator('.setup-film');
      const video = await observePlayer(page, false);
      const toggle = film.locator('[data-setup-toggle]');
      assert.equal(await toggle.isVisible(), true, 'a visible pause/play control');
      assert.ok(await video.evaluate(v => v.paused && v.currentTime === 0), 'setup waits offscreen');
      assert.equal(await video.evaluate(v => v.controls), false, 'no oversized native overlay');
      assert.ok(await video.evaluate(v => v.muted && v.playsInline && v.loop), 'muted inline loop');

      await observePlayer(page, true);
      if (mode === 'normal') {
        await page.waitForFunction(() => {
          const v = document.querySelector('.setup-film video');
          return v && !v.paused && v.currentTime > 0.1;
        }, null, {timeout: 15000});
        assert.equal(await toggle.getAttribute('aria-label'), 'Pause setup walkthrough');
        await observePlayer(page, false);
        assert.ok(await video.evaluate(v => v.paused), 'autoplay pauses offscreen');
        await observePlayer(page, true);
        await page.waitForFunction(() => !document.querySelector('.setup-film video').paused);

        await toggle.click();
        assert.ok(await video.evaluate(v => v.paused), 'manual Pause works');
        await observePlayer(page, false);
        await observePlayer(page, true);
        assert.ok(await video.evaluate(v => v.paused), 'manual Pause persists across scrolling');
        assert.equal(await toggle.getAttribute('aria-label'), 'Play setup walkthrough');
        await toggle.click();
        await page.waitForFunction(() => !document.querySelector('.setup-film video').paused);

        // This film loops without replacing itself with a poster/end card.
        await page.waitForFunction(() => {
          const v = document.querySelector('.setup-film video');
          return v && Number.isFinite(v.duration) && v.duration > 0;
        });
        await video.evaluate(v => { v.currentTime = Math.max(0, v.duration - 0.3); });
        await page.waitForFunction(() => {
          const v = document.querySelector('.setup-film video');
          return !v.paused && v.currentTime < 2;
        }, null, {timeout: 5000});
        assert.equal(await film.getAttribute('data-complete'), null, 'loop does not replace the film');
      } else {
        assert.ok(await video.evaluate(v => v.paused && v.currentTime === 0), mode + ' never autoplays');
        assert.equal(await toggle.getAttribute('aria-label'), 'Play setup walkthrough');
        await toggle.click();
        await page.waitForFunction(() => !document.querySelector('.setup-film video').paused);
        await toggle.click();
        assert.ok(await video.evaluate(v => v.paused), 'manual Pause works with ' + mode);
      }

      assert.equal(await film.getByRole('button', {name: /Replay setup/}).count(), 0);
      assert.equal(await film.getByRole('link', {name: 'See LangSpan Live'}).getAttribute('href'), '#dashboard');
      assert.equal(await video.locator('track[kind="captions"][srclang="en"]').count(), 1);
    } finally {
      await page.close();
    }
  }
  console.log('PASS setup film: muted in-view autoplay; pause offscreen; user Pause persists; seamless loop; reduced-motion and static wait for manual Play');
}
