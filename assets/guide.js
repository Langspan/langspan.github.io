/* Documentation pages: a Copy button on each command block (pre[data-command]).
   Without JavaScript the commands stay selectable text. */
(() => {
  const status = document.createElement('p');
  status.className = 'sr-only';
  status.setAttribute('role', 'status');
  document.body.append(status);
  for (const pre of document.querySelectorAll('.guide pre[data-command]')) {
    const box = document.createElement('div');
    box.className = 'guide-cmd';
    pre.before(box);
    box.append(pre);
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'guide-copy';
    b.textContent = 'Copy';
    b.setAttribute('aria-label', 'Copy command: ' + pre.innerText.trim().split('\n')[0]);
    b.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(pre.innerText.trim());
        b.textContent = 'Copied';
        status.textContent = 'Copied to the clipboard';
      } catch {
        const r = document.createRange();
        r.selectNodeContents(pre);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r);
        b.textContent = 'Selected';
        status.textContent = 'Selected. Copy it with your keyboard.';
      }
      setTimeout(() => { b.textContent = 'Copy'; }, 1600);
    });
    box.append(b);
  }
})();
