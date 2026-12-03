#!/usr/bin/env python3
"""Write the shared chrome of the documentation pages in guide/.

Run from the repository root after editing any guide page:

    python3 marketing/scripts/build-guide-chrome.py --version 0.39.0

It rewrites, between GUIDE markers on every page:
  - the site header (the home page's navigation, with Docs current);
  - the documentation section nav (Overview, Quickstart, How-to guides,
    Concepts, Reference), with aria-current on this page;
  - an "On this page" list built from the page's h2 headings (pages with
    three or more);
  - previous and next links in reading order;
  - the footer, naming the LangSpan release the pages were written for.

It also gives every SVG marker a page-unique id (diagrams used to repeat
id="a" and id="h"), makes each diagram a focusable scroll region for narrow
screens, and links assets/guide.js. Page content stays hand-written.
"""
import argparse
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGES = [
    ('index.html', 'Overview'),
    ('quickstart.html', 'Quickstart'),
    ('how-to.html', 'How-to guides'),
    ('concepts.html', 'Concepts'),
    ('reference.html', 'Reference'),
]
BLOCKS = ('HEADER', 'NAV', 'TOC', 'PAGER', 'FOOTER')


def block(name, body):
    return f'<!-- GUIDE:{name} -->\n{body}\n<!-- /GUIDE:{name} -->'


def strip_blocks(html):
    for name in BLOCKS:
        html = re.sub(rf'\n?<!-- GUIDE:{name} -->.*?<!-- /GUIDE:{name} -->\n?', '\n', html, flags=re.S)
    return html


def header():
    return block('HEADER', '''<header class="nav"><div class="wrap top-header">
  <a class="skip" href="#main">Skip to content</a>
  <a class="brand" href="../" aria-label="LangSpan home"><img class="lk-light" src="../assets/brand/langspan-lockup-light.svg" width="144" height="40" alt="LangSpan"><img class="lk-dark" src="../assets/brand/langspan-lockup-dark.svg" width="144" height="40" alt="LangSpan"></a>
  <nav class="nav-links" aria-label="Main navigation"><a href="../#how-it-works">How it works</a><a href="../#proof">Evidence</a><a href="../case-study.html">Case study</a><a href="./" aria-current="page">Docs</a><a href="https://github.com/Langspan/LangSpan.dev">GitHub</a></nav>
  <details class="mobile-nav"><summary>Menu</summary><nav aria-label="Explore LangSpan"><a href="../#how-it-works">How it works</a><a href="../#proof">Evidence</a><a href="../case-study.html">Case study</a><a href="./" aria-current="page">Docs</a><a href="https://github.com/Langspan/LangSpan.dev">GitHub</a></nav></details>
  <a class="btn nav-cta" href="../#start"><span class="wide-only">Install LangSpan</span><span class="narrow-only">Install</span></a>
</div></header>''')


def section_nav(current):
    links = ''.join(
        f'<a href="{"./" if f == "index.html" else f}"{" aria-current=\"page\"" if f == current else ""}>{escape(t)}</a>'
        for f, t in PAGES)
    return block('NAV', f'<nav class="guide-nav" aria-label="Documentation">{links}</nav>')


def toc(html):
    heads = re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', html, flags=re.S)
    if len(heads) < 3:
        return ''
    items = ''.join(f'<li><a href="#{i}">{re.sub(r"<[^>]+>", "", t).strip()}</a></li>' for i, t in heads)
    return block('TOC', f'<nav class="guide-toc" aria-labelledby="toc-title"><h2 id="toc-title" class="guide-toc-title">On this page</h2><ol>{items}</ol></nav>')


def pager(i):
    parts = []
    if i > 0:
        f, t = PAGES[i - 1]
        parts.append(f'<a class="guide-prev" href="{"./" if f == "index.html" else f}" rel="prev"><span>Previous</span>{escape(t)}</a>')
    if i < len(PAGES) - 1:
        f, t = PAGES[i + 1]
        parts.append(f'<a class="guide-next" href="{f}" rel="next"><span>Next</span>{escape(t)}</a>')
    return block('PAGER', f'<nav class="guide-pager" aria-label="Previous and next page">{"".join(parts)}</nav>')


def footer(version):
    return block('FOOTER', f'''<footer class="footer">
  <div class="wrap footer-row">
    <a href="../" aria-label="LangSpan home"><img class="lk-light" src="../assets/brand/langspan-lockup-light.svg" width="118" height="33" alt="LangSpan" loading="lazy"><img class="lk-dark" src="../assets/brand/langspan-lockup-dark.svg" width="118" height="33" alt="LangSpan" loading="lazy"></a>
    <span>Written for LangSpan {escape(version)}. <a href="https://github.com/Langspan/LangSpan.dev/releases">Release notes</a></span>
    <nav aria-label="Footer"><a href="./">Documentation</a><a href="https://github.com/Langspan/LangSpan.dev">Source</a><a href="https://github.com/Langspan/LangSpan.dev/blob/main/docs/protocol/README.md">Protocol</a><a href="https://github.com/Langspan/LangSpan.dev/blob/main/docs/security/threat-model.md">Security</a><span>Apache-2.0</span></nav>
  </div>
</footer>''')


def unique_markers(html, page):
    stem = page.removesuffix('.html')
    out, n = [], 0
    for part in re.split(r'(<svg\b.*?</svg>)', html, flags=re.S):
        if part.startswith('<svg'):
            n += 1
            ids = re.findall(r'<marker id="([^"]+)"', part)
            for mid in ids:
                new = mid if mid.startswith(f'{stem}-d') else f'{stem}-d{n}-{mid}'
                part = part.replace(f'<marker id="{mid}"', f'<marker id="{new}"').replace(f'url(#{mid})', f'url(#{new})')
        out.append(part)
    return ''.join(out)


def build(page, i, version):
    path = ROOT / 'guide' / page
    html = strip_blocks(path.read_text())
    # Legacy chrome from before these markers existed.
    html = re.sub(r'<a class="skip" href="#main">Skip to content</a>\n<div class="topbar">.*?</div>\n', '', html, flags=re.S)
    html = re.sub(r'\s*<p class="crumb">.*?</p>', '', html, flags=re.S)
    html = re.sub(r'<footer class="footer">.*?</footer>\n?', '', html, flags=re.S)
    html = re.sub(r'\n{3,}', '\n\n', html)
    html = html.replace('<body data-guide>\n', '<body data-guide>\n' + header() + '\n', 1)
    html = html.replace('<main id="main" class="wrap guide">', '<main id="main" class="wrap guide">\n' + section_nav(page), 1)
    t = toc(html)
    if t:
        anchor = re.search(r'</dl>\n', html) or re.search(r'</h1>\n', html)
        html = html[:anchor.end()] + t + '\n' + html[anchor.end():]
    html = html.replace('</main>', pager(i) + '\n</main>', 1)
    html = html.replace('</body>', footer(version) + '\n</body>', 1)
    html = unique_markers(html, page)
    html = re.sub(r'<figure class="diagram">', '<figure class="diagram" tabindex="0">', html)
    if 'guide.js' not in html:
        html = html.replace('</head>', '  <script src="../assets/guide.js" defer></script>\n</head>', 1)
    path.write_text(html)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--version', required=True, help='LangSpan release the pages describe, e.g. 0.39.0')
    args = ap.parse_args()
    for i, (page, _) in enumerate(PAGES):
        build(page, i, args.version)
    print('wrote chrome for', len(PAGES), 'guide pages')


if __name__ == '__main__':
    main()
