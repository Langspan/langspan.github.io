/* LangSpan case-study receipt: four public GitHub events, not a live dashboard.
   Clock: marketing/motion/case-study/receipt-clock.json. Static HTML contains
   every event. One finite 3.6 s reconstruction; never loop or imply scale. */
(() => {
  const stage = document.querySelector('[data-receipt]');
  if (!stage) return;
  const CLOCK = Object.freeze({"durationMs":3600,"beatsMs":[0,900,1800,2700]});
  const events = [...stage.querySelectorAll('[data-receipt-event]')];
  const replay = stage.querySelector('[data-receipt-replay]');
  const noMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches ||
    new URLSearchParams(window.location.search).get('motion') === 'static';
  let frame = 0;
  let begun = 0;
  let observed = false;

  function renderAt(tSeconds) {
    const ms = Math.max(0, Math.min(CLOCK.durationMs, tSeconds * 1000));
    stage.dataset.playing = ms < CLOCK.durationMs ? 'true' : 'false';
    events.forEach((el, i) => { el.dataset.lit = String(ms >= CLOCK.beatsMs[i]); });
  }
  function finish() {
    cancelAnimationFrame(frame);
    frame = 0;
    stage.dataset.playing = 'false';
    events.forEach(el => { el.dataset.lit = 'true'; });
    if (replay) replay.disabled = false;
  }
  function tick(now) {
    if (document.hidden || noMotion) { finish(); return; }
    if (!begun) begun = now;
    const elapsed = Math.max(0, now - begun);
    renderAt(elapsed / 1000);
    if (elapsed >= CLOCK.durationMs) finish();
    else frame = requestAnimationFrame(tick);
  }
  function play() {
    if (noMotion) { finish(); return; }
    cancelAnimationFrame(frame);
    begun = 0;
    renderAt(0);
    if (replay) replay.disabled = true;
    frame = requestAnimationFrame(tick);
  }
  window.LangSpanCaseStudy = Object.freeze({
    renderAt: t => { cancelAnimationFrame(frame); frame = 0; begun = 0; renderAt(t); },
    finish,
    timing: CLOCK
  });
  if (replay && !noMotion) {
    replay.hidden = false;
    replay.addEventListener('click', play);
  }
  finish();
  if (!noMotion && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      if (observed || !entries.some(x => x.isIntersecting && x.intersectionRatio >= 0.35)) return;
      observed = true;
      observer.disconnect();
      play();
    }, {threshold:0.35});
    observer.observe(stage);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden && frame) finish(); });
})();