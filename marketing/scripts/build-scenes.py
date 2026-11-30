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


# ---------- The drawn diagrams: problem cards and one checkout ----------
# Every connector, cross and arrowhead is computed from the boxes it joins, so
# a line ends on the outer edge of a box's stroke and a mark sits on its line.
# Stroke widths repeat assets/product-first.css (.stage-art and .fl-*).

class Box:
    def __init__(self, x, y, w, h, stroke, rx=8):
        self.x, self.y, self.w, self.h, self.stroke, self.rx = x, y, w, h, stroke, rx

    @property
    def cx(self): return self.x + self.w / 2

    @property
    def cy(self): return self.y + self.h / 2

    def edge(self, side):
        """The outer edge of the stroke on one side: left, right, top or bottom."""
        o = self.stroke / 2
        return {'left': self.x - o, 'right': self.x + self.w + o, 'top': self.y - o, 'bottom': self.y + self.h + o}[side]

    def rect(self, step=None):
        s = f' data-step="{step}"' if step is not None else ''
        return f'<rect{s} x="{n(self.x)}" y="{n(self.y)}" width="{n(self.w)}" height="{n(self.h)}" rx="{self.rx}"/>'


def n(v):
    """A coordinate: whole numbers stay whole, others keep two decimals."""
    return str(int(v)) if float(v).is_integer() else f'{v:.2f}'.rstrip('0')


def attr_step(step):
    return f' data-step="{step}"' if step is not None else ''


# Problem cards (viewBox 360 x 140): .d-agent rect stroke 2, .d-file rect stroke 1.5,
# .d-link stroke 2 with round caps, .d-clash stroke 3, .d-pass stroke 2.5.
LINK_CAP = 1          # half the .d-link stroke: a round cap reaches this far past the end point
CLASH = 6             # half the size of the cross
AGENTS = [Box(24, 20, 56, 36, 2), Box(24, 84, 56, 36, 2)]
CODE = Box(200, 46, 132, 48, 1.5)
JOIN = 24             # the two links meet this far before the box and run on as one line


def merge_links(step=None):
    """Two links from the agents' right edges that join and run straight into CODE's left edge."""
    end = CODE.edge('left') - LINK_CAP
    join = CODE.x - JOIN
    paths = []
    for a in AGENTS:
        x0 = a.edge('right') + LINK_CAP
        k = (join - x0) / 2
        paths.append(f'M{n(x0)} {n(a.cy)}C{n(x0 + k)} {n(a.cy)} {n(join - k / 2)} {n(CODE.cy)} {n(join)} {n(CODE.cy)}H{n(end)}')
    mid = (join + end) / 2
    return paths, mid


def cross(cx, cy, step):
    return (f'<path class="d-clash" data-step="{step}" d="M{n(cx - CLASH)} {n(cy - CLASH)}l{2 * CLASH} {2 * CLASH}'
            f'M{n(cx + CLASH)} {n(cy - CLASH)}l{-2 * CLASH} {2 * CLASH}"/>')


def svg_problem(name, body):
    return f'<svg class="stage-art diagram" viewBox="0 0 360 140" aria-hidden="true" data-replay="{name}">{body}</svg>'


def diagram_overlap():
    (p1, p2), mid = merge_links()
    body = (f'<g class="d-agent">{"".join(a.rect() for a in AGENTS)}</g><g class="d-file">{CODE.rect()}</g>'
            f'<text class="d-label" x="{n(CODE.cx)}" y="{n(CODE.cy)}" dominant-baseline="central" text-anchor="middle">the same code</text>'
            f'<path class="d-link" data-step="1" d="{p1}"/><path class="d-link" data-step="2" d="{p2}"/>' + cross(mid, CODE.cy, 3))
    return svg_problem('overlap', body)


def check(box):
    """A tick centred in a box: 22 wide, 16 tall."""
    x, y = box.cx - 11, box.cy
    return f'M{n(x)} {n(y)}l8 8 14-16'


def diagram_combined():
    (p1, p2), mid = merge_links()
    body = (f'<g class="d-agent">{"".join(a.rect() for a in AGENTS)}</g>'
            f'<path class="d-pass" data-step="1" d="{"".join(check(a) for a in AGENTS)}"/>'
            f'<path class="d-link" data-step="2" d="{p1}{p2}"/><g class="d-file" data-step="2">{CODE.rect()}</g>'
            f'<text class="d-label" data-step="2" x="{n(CODE.cx)}" y="{n(CODE.cy)}" dominant-baseline="central" text-anchor="middle">combined build</text>'
            + cross(mid, CODE.cy, 3))
    return svg_problem('combined', body)


def diagram_waiting():
    agent = Box(24, 52, 56, 36, 2)
    queue = [Box(112 + 48 * i, 28, 40, 84, 1.5, rx=6) for i in range(3)]
    release = Box(296, 52, 40, 36, 2)
    y = agent.cy
    label_y = queue[0].y + queue[0].h + 22
    body = (f'<g class="d-agent">{agent.rect()}</g>'
            f'<path class="d-link" d="M{n(agent.edge("right") + LINK_CAP)} {n(y)}H{n(queue[0].edge("left") - LINK_CAP)}"/>'
            f'<g class="d-file">{"".join(b.rect(i + 1) for i, b in enumerate(queue))}</g>'
            f'<path class="d-link d-gap" d="M{n(queue[-1].edge("right") + LINK_CAP)} {n(y)}H{n(release.edge("left") - LINK_CAP)}"/>'
            f'<g class="d-agent">{release.rect()}</g>'
            f'<text class="d-label" data-step="3" x="{n((queue[0].x + queue[-1].x + queue[-1].w) / 2)}" y="{n(label_y)}" text-anchor="middle">waiting</text>'
            f'<text class="d-label" x="{n(release.cx)}" y="{n(label_y)}" text-anchor="middle">release</text>')
    return svg_problem('waiting', body)


# One checkout (viewBox 268 x 360): .d-chipbox rect stroke 1, .fl-box rect stroke 1.5,
# .fl-core rect stroke 2, .fl-arrow path stroke 1.5 with butt caps.
HEAD_L, HEAD_W = 8, 4  # arrowhead length and half width
NOTE_DX = 10           # an arrow's label sits this far right of it


def arrow(p0, tip, c1=None, c2=None):
    """A line from p0 that ends inside a filled head whose point touches tip."""
    import math
    fx, fy = c2 if c2 else p0
    dx, dy = tip[0] - fx, tip[1] - fy
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    bx, by = tip[0] - ux * HEAD_L, tip[1] - uy * HEAD_L
    ex, ey = tip[0] - ux * (HEAD_L - 1), tip[1] - uy * (HEAD_L - 1)
    line = (f'M{n(p0[0])} {n(p0[1])}' + (f'C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} ' if c2 else 'L') + f'{n(ex)} {n(ey)}')
    head = (f'M{n(tip[0])} {n(tip[1])}L{n(bx - uy * HEAD_W)} {n(by + ux * HEAD_W)}L{n(bx + uy * HEAD_W)} {n(by - ux * HEAD_W)}z')
    return f'<path d="{line}"/><path class="fl-tip" d="{head}"/>'


def down(a, b, x=None):
    """A straight arrow from the bottom edge of box a to the top edge of box b."""
    x = a.cx if x is None else x
    return arrow((x, a.edge('bottom')), (x, b.edge('top')))


def note(text, x, y, step, cls='d-note', anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ''
    return f'<text class="{cls}"{attr_step(step)} x="{n(x)}" y="{n(y)}" dominant-baseline="central"{a}>{escape(text)}</text>'


def svg_compare(name, label, body):
    # The viewBox leaves one unit round the boxes, so no stroke is cut at the edge.
    return (f'<svg class="diagram" data-replay="{name}" viewBox="-1 0 270 360" role="img" aria-label="{escape(label)}">'
            f'<text class="fl-title" x="0" y="20">{body[0]}</text>{body[1]}</svg>')


CHIPS = [Box(0, 40, 120, 44, 1), Box(148, 40, 120, 44, 1)]


def chip_row(names):
    return (f'<g class="d-chipbox">{"".join(c.rect() for c in CHIPS)}</g>'
            + ''.join(f'<text x="{n(c.x + 16)}" y="{n(c.cy)}" dominant-baseline="central">{t}</text>' for c, t in zip(CHIPS, names)))


def two_line(box, title, sub, step):
    s = attr_step(step)
    return (f'<text class="fl-title"{s} x="{n(box.x + 16)}" y="{n(box.cy - 10)}" dominant-baseline="central">{escape(title)}</text>'
            f'<text{s} x="{n(box.x + 16)}" y="{n(box.cy + 12)}" dominant-baseline="central">{escape(sub)}</text>')


def diagram_worktrees():
    trees = [Box(0, 136, 120, 56, 1.5, rx=10), Box(148, 136, 120, 56, 1.5, rx=10)]
    merge = Box(0, 280, 268, 64, 1.5, rx=10)
    edits = ''.join(down(c, t) for c, t in zip(CHIPS, trees))
    mid_edits = (CHIPS[0].edge('bottom') + trees[0].edge('top')) / 2
    # Each copy's arrow curves into the merge box, one either side of its centre.
    merges = ''
    for t, side in zip(trees, (-1, 1)):
        p0 = (t.cx, t.edge('bottom'))
        tip = (merge.cx + side * 14, merge.edge('top'))
        merges += arrow(p0, tip, (p0[0], p0[1] + 40), (tip[0] + side * 20, tip[1] - 36))
    mid_merge = (trees[0].edge('bottom') + merge.edge('top')) / 2
    body = (chip_row(['Agent A', 'Agent B'])
            + f'<g class="fl-box">{"".join(t.rect() for t in trees)}</g>'
            + ''.join(f'<text x="{n(t.x + 16)}" y="{n(t.cy)}" dominant-baseline="central">Worktree {c}</text>' for t, c in zip(trees, 'AB'))
            + f'<g class="fl-box" data-step="2">{merge.rect()}</g>' + two_line(merge, 'Merge', 'the clash shows up here', 2)
            + f'<g class="fl-arrow" data-step="1">{edits}</g><g class="fl-arrow" data-step="2">{merges}</g>'
            + note('edits', CHIPS[0].cx + NOTE_DX, mid_edits, 1) + note('edits', CHIPS[1].cx + NOTE_DX, mid_edits, 1)
            + note('merge', merge.cx, mid_merge, 2, anchor='middle'))
    return svg_compare('worktrees', 'With a worktree per agent, agents A and B each edit their own copy, and a clash shows up when the copies merge.',
                       ('A worktree per agent', body))


def diagram_checkout():
    core = Box(0, 136, 268, 56, 2, rx=10)
    commit = Box(0, 280, 268, 64, 1.5, rx=10)
    mid_edits = (CHIPS[0].edge('bottom') + core.edge('top')) / 2
    body = (chip_row(['Agent A', 'Agent B'])
            + f'<g class="fl-box fl-core">{core.rect()}</g>' + two_line(core, 'One checkout', 'every edit seen at once', None)
            + f'<g class="fl-arrow" data-step="1">{down(CHIPS[0], core)}</g>' + note('edits', CHIPS[0].cx + NOTE_DX, mid_edits, 1)
            + f'<g class="fl-arrow fl-accent" data-step="2">{down(CHIPS[1], core)}</g>'
            + note('held', CHIPS[1].cx + NOTE_DX, mid_edits, 2, cls='d-note fl-accent-text')
            + f'<g class="fl-arrow" data-step="3">{down(core, commit)}</g>'
            + note('commit', core.cx + NOTE_DX, (core.edge('bottom') + commit.edge('top')) / 2, 3)
            + f'<g class="fl-box" data-step="3">{commit.rect()}</g>' + two_line(commit, 'Commit --mine', 'each agent commits its lines', 3))
    return svg_compare('checkout', 'With LangSpan, agents A and B edit one checkout, an overlapping write is held at the moment it would happen, '
                       'and each agent commits only its own lines.', ('One checkout, LangSpan', body))


def diagrams(html):
    for name, svg in (('overlap', diagram_overlap()), ('combined', diagram_combined()), ('waiting', diagram_waiting()),
                      ('worktrees', diagram_worktrees()), ('checkout', diagram_checkout())):
        html, k = re.subn(rf'<svg [^>]*data-replay="{name}"[^>]*>.*?</svg>', lambda m: svg, html, flags=re.S)
        assert k == 1, f'{name}: <svg data-replay="{name}"> not found once'
    return html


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
        # A row's label and result sit on the centre line of its squares.
        rows = {int(y): int(y) + int(h) / 2 for y, h in re.findall(r'class="k1-(?:miss|pass)" x="\d+" y="(\d+)" width="\d+" height="(\d+)"', body)}
        def centre(t):
            tag = re.sub(r' dominant-baseline="central"', '', t.group(0))
            y = int(float(re.search(r' y="([\d.]+)"', tag).group(1)))
            row = next((c for top, c in rows.items() if top <= y <= top + 2 * (c - top) or abs(c - y) < 1), None)
            if row is None:
                return t.group(0)
            return re.sub(r' y="[\d.]+"', f' y="{n(row)}" dominant-baseline="central"', tag, count=1)
        body = re.sub(r'<text[^>]*>', centre, body)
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
    html = clock(number_k1(number_demo(diagrams(html))))
    page.write_text(html)
    print('replays:', ', '.join(TIMING['scenes']))


if __name__ == '__main__':
    main()
