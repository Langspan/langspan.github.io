import assert from 'node:assert/strict';

// Wait for a real viewport update before checking what the native player did.
async function observePlayer(page, visible) {
  const video = page.locator('.setup-film video');
  await video.evaluate((element, onScreen) => {
    const target = onScreen ? element : document.querySelector('h1');
    target.scrollIntoView({block: 'center', behavior: 'instant'});
    return new Promise(resolve => {
      const observer = new IntersectionObserver(([entry]) => {
        if ((entry.intersectionRatio >= 0.2) !== onScreen) return;
        observer.disconnect();
        requestAnimationFrame(() => resolve());
      }, {threshold: 0.2});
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
      assert.ok(await video.evaluate(v => v.paused && v.currentTime === 0), 'setup waits off screen');
      await observePlayer(page, true);
      if (mode === 'normal') {
        await page.waitForFunction(() => document.querySelector('.setup-film video').currentTime > 0);
        await observePlayer(page, false);
        assert.ok(await video.evaluate(v => v.paused), 'setup pauses off screen');
        await observePlayer(page, true);
        await page.waitForFunction(() => !document.querySelector('.setup-film video').paused);
        await video.evaluate(v => v.pause());
        await observePlayer(page, false);
        await observePlayer(page, true);
        assert.ok(await video.evaluate(v => v.paused), 'scrolling back respects a viewer pause');
      } else {
        assert.ok(await video.evaluate(v => v.paused && v.currentTime === 0), mode + ' waits for Play');
      }

      const setupPoster = await video.getAttribute('poster');
      await video.evaluate(v => v.play());
      await page.waitForFunction(() => Number.isFinite(document.querySelector('.setup-film video').duration));
      // Let the real media end and dispatch its native events.
      await video.evaluate(v => { v.currentTime = v.duration - 0.2; });
      await page.locator('.setup-film[data-complete]').waitFor();
      const dashboardPoster = await film.getAttribute('data-dashboard-image');
      assert.ok((await video.getAttribute('poster')).endsWith(dashboardPoster.replace('{theme}', 'light')));
      assert.ok(await film.locator('[data-dashboard-credit]').isVisible());
      assert.equal(await film.getByRole('link', {name: 'Explore dashboard'}).getAttribute('href'), '#dashboard');
      await film.getByRole('button', {name: 'Replay setup'}).click();
      await page.waitForFunction(() => {
        const v = document.querySelector('.setup-film video');
        return !v.paused && v.currentTime > 0 && v.currentTime < 3;
      });
      assert.ok((await video.getAttribute('poster')).endsWith(setupPoster));
      assert.ok(await film.locator('[data-setup-credit]').isVisible());
      assert.ok(await film.getByRole('button', {name: 'Replay setup'}).isHidden());
    } finally {
      await page.close();
    }
  }
  console.log('PASS setup recording: viewport playback, viewer pause, static and reduced-motion manual play, dashboard end frame and replay');
}
