/* Home page and guide interactions: the phone menu, the copy buttons
   and the play button. Without JavaScript the menu still opens, the commands
   stay selectable and the video keeps its own controls. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  document.documentElement.classList.remove('no-js');

  const menu = $('.mobile-nav');
  menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => { menu.open = false; }));
  document.addEventListener('pointerdown', e => { if (menu.open && !menu.contains(e.target)) menu.open = false; });
  menu.addEventListener('keydown', e => { if (e.key === 'Escape') { menu.open = false; menu.querySelector('summary').focus(); } });
  document.querySelectorAll('[data-play]').forEach(b => {
    const video = document.getElementById(b.dataset.play);
    b.hidden = false;
    b.addEventListener('click', () => { if (video.paused) video.play(); else video.pause(); });
    ['play', 'pause', 'ended'].forEach(e => video.addEventListener(e, () => { b.textContent = video.paused ? 'Play the recording' : 'Pause the recording'; }));
  });
  document.querySelectorAll('[data-copy]').forEach(b => {
    b.hidden = false;
    b.addEventListener('click', async () => {
      const value = document.getElementById(b.dataset.copy), status = $('[data-copy-status]');
      try { await navigator.clipboard.writeText(value.textContent.trim()); b.textContent = 'Copied'; status.textContent = 'Command copied.'; }
      catch { const r = document.createRange(); r.selectNodeContents(value); getSelection().removeAllRanges(); getSelection().addRange(r); b.textContent = 'Selected'; status.textContent = 'Command selected. Copy it with your keyboard.'; }
      setTimeout(() => { b.textContent = 'Copy'; }, 1600);
    });
  });
})();
