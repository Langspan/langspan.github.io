#!/usr/bin/env python3
"""Write the home page's replays below the hero into index.html.

Reads marketing/motion/scenes/timing.json (the clock) and the evidence files
it names. Run it after build-hero-timeline.py, which writes the message and
held scenes from the hero's slice. This script:

- writes the Integration scene (land) from assets/evidence/land-gate-v0.21.0.json
  and the Delivery scene (deliver) from assets/evidence/delivery-v0.21.0.json,
  between their BEGIN SCENE and END SCENE markers;
- numbers the steps of the demo output (one per line) and of the K1 figure
  (one per trial column, then the result);
- writes data-beat, data-hold and data-once onto every [data-replay] element.

Every card's text comes from its evidence file, so a scene can show only what
the run or the repository holds.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TIMING = json.loads((ROOT / 'marketing/motion/scenes/timing.json').read_text())


def card(kind, lane, col, step, verb, code=None, sub=None, row=1):
    inner = f'<span class="verb">{escape(verb)}</span>'
    if code:
        inner += f'<code class="path">{escape(code).replace("/", "/<wbr>")}</code>'
    if sub:
        inner += f'<span class="sub">{escape(sub)}</span>'
    return (f'<li class="card {kind} lane-{lane}" data-step="{step}" style="grid-row:{row};grid-column:{col}">'
            f'<span class="card-hit">{inner}</span></li>')


def lane(letter, row, kind, task, cards):
    return (f'<div class="sl-lane lane-{letter}"><span class="sl-name" style="grid-row:{row}"><i></i><span>'
            f'<span class="lane-kind">{escape(kind)}</span> <span class="lane-task">{escape(task)}</span></span></span>'
            f'<ol class="cards">{"".join(cards)}</ol></div>')


def scene(name, steps, label, lanes, source):
    return (f'<div class="scene-live" role="img" data-ui data-scene="{name}" data-replay="{name}" data-source="{source}" data-slot="scene-{name}" '
            f'data-kind="product" style="--steps:{steps}" aria-label="{escape(label)}">' + ''.join(lanes) + '</div>')


def land_scene():
    src = 'assets/evidence/land-gate-v0.21.0.json'
    run = json.loads((ROOT / src).read_text())
    a, b_fail, b_fix = run['steps']
    landed = lambda s: re.search(r'LANDED ([0-9a-f]{7})', s['output']).group(1)
    failed = re.search(r'gate: (total 2 3 gave .*)', b_fail['output']).group(1)
    assert 'Nothing was pushed' in b_fail['output'] and b_fail['exit'] == 1
    assert a['exit'] == 0 and b_fix['exit'] == 0
    lanes = [
        lane('a', 1, 'Session', a['session'], [
            card('edit', 'a', 2, 0, 'Committed', 'src/total.sh', a['commit']),
            card('saved', 'a', 3, 1, 'Gate passed', sub='on the combined tree'),
            card('saved', 'a', 4, 2, 'Landed on trunk', landed(a)),
        ]),
        lane('b', 2, 'Session', b_fail['session'], [
            card('edit', 'b', 2, 3, 'Committed', 'src/total.sh', b_fail['commit'], row=2),
            card('held', 'b', 3, 4, 'Gate failed', sub=failed, row=2),
            card('command', 'b', 4, 5, 'Nothing pushed', sub='fix, commit, land again', row=2),
            card('saved', 'b', 5, 6, 'Landed on trunk', landed(b_fix), 'after the fix, gate passed', row=2),
        ]),
    ]
    label = (f'langspan land, two example sessions. {a["session"]}: committed src/total.sh, the gate passed on the combined tree, '
             f'landed {landed(a)} on trunk. {b_fail["session"]}: committed src/total.sh, the gate failed ({failed}), nothing was pushed; '
             f'after a fix the gate passed and {landed(b_fix)} landed on trunk.')
    return scene('land', 4, label, lanes, src)


def deliver_scene():
    src = 'assets/evidence/delivery-v0.21.0.json'
    d = json.loads((ROOT / src).read_text())
    prs = {p['number']: p for p in d['pull_requests']}
    merged, released, said = [], [], []
    for i, b in enumerate(d['batches']):
        n = re.search(r'land (\d+) change', prs[b['promoted']]['title']).group(1)
        assert int(n) == b['changes']
        merged.append(card('saved', 'a', i + 2, 2 * i, 'Merged to main', f'#{b["promoted"]}', f'{n} changes from trunk'))
        if b['release']:
            released.append(card('saved', 'b', i + 2, 2 * i + 1, f'Released {b["release"]}', sub=f'#{b["release_pr"]}', row=2))
            said.append(f'#{b["promoted"]} merged {n} changes from trunk to main, then {b["release"]} released them')
        else:
            released.append(card('command', 'b', i + 2, 2 * i + 1, 'Waiting for a release', sub=f'{n} changes', row=2))
            said.append(f'#{b["promoted"]} merged {n} changes, which wait for a release')
    lanes = [lane('a', 1, 'Pull request', 'trunk to main', merged), lane('b', 2, 'Release', 'LangSpan.dev', released)]
    return scene('deliver', len(d['batches']), 'LangSpan’s own delivery: ' + '; '.join(said) + '.', lanes, src)


def number_demo(html):
    """One step per output line of the demo terminal."""
    def per_pre(m):
        n = iter(range(1000))
        body = re.sub(r'<span(?: data-step="\d+")?(?= class="t-cmd"|>)', lambda s: f'<span data-step="{next(n)}"', m.group(2))
        return m.group(1) + body + m.group(3)
    html, k = re.subn(r'(<pre data-replay="demo"[^>]*>)(.*?)(</pre>)', per_pre, html, flags=re.S)
    assert k == 1, 'demo: <pre data-replay="demo"> not found once'
    return html


def number_k1(html):
    """K1: the trials fill column by column in every row, then each result shows."""
    def per_svg(m):
        col = {}
        def rect(r):
            x = int(re.search(r'x="(\d+)"', r.group(0)).group(1))
            col.setdefault(x, len(col))
            return re.sub(r' data-step="\d+"', '', r.group(0)).replace('<rect ', f'<rect data-step="{col[x]}" ', 1)
        body = re.sub(r'<rect [^>]*class="k1-(?:miss|pass)"[^>]*/>', rect, m.group(2))
        body = re.sub(r'<text(?: data-step="\d+")?((?: class="k1-lead")? x="428")', lambda t: f'<text data-step="{len(col)}"{t.group(1)}', body)
        return m.group(1) + body + m.group(3)
    html, k = re.subn(r'(<svg [^>]*data-replay="k1"[^>]*>)(.*?)(</svg>)', per_svg, html, flags=re.S)
    assert k == 1, 'k1: <svg data-replay="k1"> not found once'
    return html


def clock(html):
    names = set()
    def attrs(m):
        name = m.group(2)
        t = TIMING['scenes'][name]
        names.add(name)
        tag = re.sub(r' data-(?:beat|hold|once)(?:="[^"]*")?', '', m.group(0))
        extra = f' data-beat="{t["beat"]}" data-hold="{t["hold"]}"' + (' data-once' if t.get('once') else '')
        return tag.replace(m.group(1), m.group(1) + extra, 1)
    html = re.sub(r'<[a-z]+(?= )[^>]*?( data-replay="([a-z0-9-]+)")[^>]*>', attrs, html)
    assert names == set(TIMING['scenes']), f'replays on the page {sorted(names)} differ from timing.json {sorted(TIMING["scenes"])}'
    return html


def main():
    page = ROOT / 'index.html'
    html = page.read_text()
    for name, block in (('land', land_scene()), ('deliver', deliver_scene())):
        html, n = re.subn(rf'(<!-- BEGIN SCENE {name} -->).*?(<!-- END SCENE {name} -->)', lambda m: m.group(1) + block + m.group(2), html, flags=re.S)
        assert n == 1, f'SCENE {name}: markers not found once in index.html'
    html = clock(number_k1(number_demo(html)))
    page.write_text(html)
    print('replays:', ', '.join(TIMING['scenes']))


if __name__ == '__main__':
    main()
