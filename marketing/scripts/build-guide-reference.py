#!/usr/bin/env python3
"""Generate the tables of guide/reference.html from LangSpan.dev's own docs.

    python3 marketing/scripts/build-guide-reference.py --core PATH/TO/LangSpan.dev

Sources, both in the product repository:
  - docs/reference/cli.md: the command groups (one table per "## " section
    whose table has a Command column), the global options, the environment
    variables and the exit codes.
  - docs/tables/mcp-tools/<tool>.txt: one file per MCP tool, the source
    scripts/gen-docs.py renders into the table in docs/usage/mcp.md. That
    rendered table is read too and must agree with the files exactly.

The output replaces everything between <!-- BEGIN REFERENCE --> and
<!-- END REFERENCE --> inside <main>. On the first run, when the markers are
missing, it replaces the old hand-copied block, from the first <h2> after the
page's intro to the GUIDE:PAGER block. Run build-guide-chrome.py afterwards
to refresh the "On this page" list. Standard library only; any parse that
finds nothing, or a count that disagrees with its source, exits non-zero.
"""
import argparse
import html
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / 'guide' / 'reference.html'
CLI = 'docs/reference/cli.md'
MCP_PAGE = 'docs/usage/mcp.md'
TOOLS_DIR = 'docs/tables/mcp-tools'
BLOB = 'https://github.com/Langspan/LangSpan.dev/blob/main/'
BEGIN, END = '<!-- BEGIN REFERENCE -->', '<!-- END REFERENCE -->'


class Unusable(Exception):
    pass


# ---- inline Markdown -------------------------------------------------------

INLINE = re.compile(
    r'(?P<code>`+)(?P<code_body>.+?)(?P=code)'
    r'|\[(?P<text>[^\]]+)\]\((?P<href>[^)\s]+)\)'
    r'|\*\*(?P<strong>.+?)\*\*'
    r'|(?<![\w*])\*(?P<em>[^*\s][^*]*?)\*(?![\w*])'
    r'|(?<![\w_])_(?P<em2>[^_\s][^_]*?)_(?![\w_])')


def esc(text):
    return html.escape(text, quote=True)


def resolve(href, source):
    """A link in `source` (a repository path) as an absolute URL."""
    if re.match(r'[a-z][a-z0-9+.-]*:', href):
        return href
    if href.startswith('#'):
        return BLOB + source + href
    path, _, anchor = href.partition('#')
    target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
    if target.startswith('..'):
        raise Unusable(f'{source}: link {href!r} leaves the repository')
    return BLOB + target + (f'#{anchor}' if anchor else '')


def code_html(body):
    # A <wbr> after each "/" lets a long path break at its separators only.
    return '<code>' + esc(body.strip()).replace('/', '/<wbr>') + '</code>'


def inline(text, source, links):
    out, pos = [], 0
    for m in INLINE.finditer(text):
        out.append(esc(text[pos:m.start()]))
        if m.group('code'):
            out.append(code_html(m.group('code_body')))
        elif m.group('href'):
            url = resolve(m.group('href'), source)
            links.append(url)
            out.append(f'<a href="{esc(url)}">{inline(m.group("text"), source, links)}</a>')
        elif m.group('strong'):
            out.append(f'<strong>{inline(m.group("strong"), source, links)}</strong>')
        else:
            out.append(f'<em>{inline(m.group("em") or m.group("em2"), source, links)}</em>')
        pos = m.end()
    out.append(esc(text[pos:]))
    return ''.join(out)


# ---- Markdown structure ----------------------------------------------------

def cells(line):
    """Split a table row on | outside code spans."""
    line = line.strip()
    if not (line.startswith('|') and line.endswith('|')):
        raise Unusable(f'not a table row: {line!r}')
    parts, cur, in_code = [], [], False
    for ch in line[1:-1]:
        if ch == '`':
            in_code = not in_code
        if ch == '|' and not in_code:
            parts.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    parts.append(''.join(cur).strip())
    return parts


def sections(text):
    """[(heading, [blocks])] for each "## " section; a block is
    ('table', header, rows), ('para', text) or ('code', text)."""
    out, lines, i = [], text.splitlines(), 0
    current = None
    while i < len(lines):
        line = lines[i]
        if line.startswith('## '):
            current = (line[3:].strip(), [])
            out.append(current)
            i += 1
        elif current is None or not line.strip() or line.startswith('<!--'):
            i += 1
        elif line.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'):
                j += 1
            current[1].append(('code', '\n'.join(lines[i + 1:j])))
            i = j + 1
        elif line.startswith('|'):
            j = i
            while j < len(lines) and lines[j].startswith('|'):
                j += 1
            block = lines[i:j]
            if len(block) < 3 or not re.fullmatch(r'\|(\s*:?-+:?\s*\|)+', block[1].replace(' ', '')):
                raise Unusable(f'malformed table under {current[0]!r}: {block[0]!r}')
            header = cells(block[0])
            rows = [cells(r) for r in block[2:]]
            for r in rows:
                if len(r) != len(header):
                    raise Unusable(f'row with {len(r)} cells under a {len(header)}-column header: {r!r}')
            current[1].append(('table', header, rows))
            i = j
        else:
            j = i
            while j < len(lines) and lines[j].strip() and not lines[j].startswith(('|', '```', '## ')):
                j += 1
            current[1].append(('para', ' '.join(l.strip() for l in lines[i:j])))
            i = j
    return out


def slug(text):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    if not s:
        raise Unusable(f'no id from {text!r}')
    return s


def commands(cell):
    """The commands of one cell: one code span, or several joined by commas."""
    if not re.fullmatch(r'`[^`]+`(, `[^`]+`)*', cell):
        raise Unusable(f'command cell is not `langspan ...` code spans: {cell!r}')
    return re.findall(r'`[^`]+`', cell)


def command_slug(cell):
    """`langspan check run WORKSPACE --name NAME` -> check-run."""
    cell = commands(cell)[0]
    if cell == '`langspan`':
        return 'langspan'
    m = re.fullmatch(r'`langspan ([^`]+)`', cell)
    if not m:
        raise Unusable(f'command cell is not one `langspan ...` code span: {cell!r}')
    words = []
    for w in m.group(1).split():
        if not re.fullmatch(r'[a-z][a-z0-9-]*', w):
            break
        words.append(w)
    if not words:
        raise Unusable(f'no command name in {cell!r}')
    return slug(' '.join(words))


def command_html(cell):
    """Neither the name (`langspan check run`) nor an argument (`--name`) wraps
    inside itself; the line may break between arguments."""
    if len(commands(cell)) > 1:
        return ', '.join(command_html(c) for c in commands(cell))
    cell = cell.replace('\\|', '|')
    command_slug(cell)  # validates the cell
    words = cell.strip('`').split()
    k = 1
    for w in words[1:]:
        if not re.fullmatch(r'[a-z][a-z0-9-]*', w):
            break
        k += 1
    name, rest = ' '.join(words[:k]), ' '.join(words[k:])
    return (f'<code><span class="cmd-name">{esc(name)}</span>'
            + ''.join(f' <span class="cmd-arg">{esc(w)}</span>' for w in rest.split()) + '</code>')


# ---- HTML ------------------------------------------------------------------

def table(caption, header, rows, classes='ref'):
    """rows: [(row_id, [cell_html, ...])]; the first cell is a row header."""
    head = ''.join(f'<th scope="col">{esc(h)}</th>' for h in header)
    body = []
    for rid, row in rows:
        first = f'<th scope="row">{row[0]}</th>'
        rest = ''.join(f'<td data-label="{esc(h)}">{c}</td>' for h, c in zip(header[1:], row[1:]))
        body.append(f'<tr id="{esc(rid)}">{first}{rest}</tr>')
    return (f'<table class="{classes}"><caption class="sr-only">{esc(caption)}</caption>'
            f'<thead><tr>{head}</tr></thead><tbody>\n' + '\n'.join(body) + '\n</tbody></table>')


def build(core):
    counts, links, ids = {}, [], set()

    def claim(i):
        if i in ids:
            raise Unusable(f'duplicate id {i!r}')
        ids.add(i)
        return i

    cli_text = (core / CLI).read_text(encoding='utf-8')
    secs = sections(cli_text)
    if not secs:
        raise Unusable(f'{CLI}: no "## " sections')
    by_name = {}
    groups = []
    for name, blocks in secs:
        tables = [b for b in blocks if b[0] == 'table']
        if tables and tables[0][1][0] == 'Command':
            groups.append((name, blocks))
        else:
            by_name[name] = blocks

    # Every `| \`langspan ...` row in the file must land in one group table.
    stated = len(re.findall(r'^\| `langspan[ `]', cli_text, flags=re.M))

    def paras(blocks):
        return ''.join(f'<p>{inline(b[1], CLI, links)}</p>\n' for b in blocks if b[0] == 'para')

    def one_table(blocks, want, where):
        tabs = [b for b in blocks if b[0] == 'table']
        if len(tabs) != 1 or tabs[0][1] != want:
            raise Unusable(f'{CLI} "{where}": expected one table {want}, found {[t[1] for t in tabs]}')
        if not tabs[0][2]:
            raise Unusable(f'{CLI} "{where}": the table has no rows')
        return tabs[0][2]

    def section(prefix):
        hits = [k for k in by_name if k.startswith(prefix)]
        if len(hits) != 1:
            raise Unusable(f'{CLI}: expected one section starting {prefix!r}, found {hits}')
        return by_name[hits[0]]

    out = []
    # Commands.
    out.append('<h2 id="commands">Commands</h2>')
    out.append('<p>Grouped by task, as in the product\'s command reference. '
               'Each row links the guide in the product repository that has the options and examples; '
               '<code>langspan COMMAND --help</code> prints the full usage.</p>')
    total = 0
    counts['groups'] = []
    seen_cmd = set()
    for name, blocks in groups:
        tabs = [t for t in blocks if t[0] == 'table']
        two = len(tabs) == 1 and tabs[0][1] == ['Command', 'What it does']
        head = ['Command', 'What it does'] if two else ['Command', 'What it does', 'Guide']
        rows = one_table(blocks, head, name)
        gid = claim(slug(name))
        rendered = []
        for cmd, what, *guide in rows:
            rid, k = 'cmd-' + command_slug(cmd), 2
            base = rid
            while rid in seen_cmd:
                rid, k = f'{base}-{k}', k + 1
            seen_cmd.add(rid)
            rid = claim(rid)
            rendered.append((rid, [command_html(cmd), inline(what, CLI, links)] + [inline(g, CLI, links) for g in guide]))
        out.append(f'<h3 id="{gid}">{esc(name)}</h3>')
        out.append(paras(blocks).rstrip('\n'))
        out.append(table(f'Commands: {name}', head, rendered, 'ref ref-cmd'))
        counts['groups'].append((name, len(rows)))
        total += len(rows)
    if total == 0 or total != stated:
        raise Unusable(f'{CLI}: rendered {total} command rows, the file has {stated} `langspan` rows')
    counts['commands'] = total

    # Global options.
    blocks = section('Global options')
    rows = one_table(blocks, ['Option or rule', 'Meaning'], 'Global options')
    out.append('<h2 id="global-options">Global options</h2>')
    for b in blocks:
        if b[0] == 'code':
            out.append(f'<p>Every command has this shape: <code>{esc(b[1].strip())}</code></p>')
    out.append(paras(blocks).rstrip('\n'))
    rendered = [(claim('opt-' + slug(re.sub(r'`', '', o).split()[0] if o.startswith('`') else o)),
                 [inline(o, CLI, links), inline(m, CLI, links)]) for o, m in rows]
    out.append(table('Global options and conventions', ['Option or rule', 'Meaning'], rendered))
    counts['options'] = len(rows)

    # Environment variables.
    blocks = section('Environment variables')
    rows = one_table(blocks, ['Variable', 'Effect'], 'Environment variables')
    out.append('<h2 id="environment-variables">Environment variables</h2>')
    rendered = [(claim('env-' + slug(re.findall(r'`([^`]+)`', v)[0])), [inline(v, CLI, links), inline(e, CLI, links)])
                for v, e in rows]
    out.append(table('Environment variables', ['Variable', 'Effect'], rendered))
    out.append(paras(blocks).rstrip('\n'))
    counts['env'] = len(rows)

    # Exit codes.
    blocks = section('Output and exit codes')
    rows = one_table(blocks, ['Exit code', 'Meaning'], 'Output and exit codes')
    if [r[0] for r in rows] != [str(n) for n in range(len(rows))]:
        raise Unusable(f'{CLI}: exit codes are not 0..{len(rows) - 1} in order: {[r[0] for r in rows]}')
    out.append('<h2 id="exit-codes">Exit codes</h2>')
    ps = [b for b in blocks if b[0] == 'para']
    out.append(''.join(f'<p>{inline(b[1], CLI, links)}</p>\n' for b in ps[:1]).rstrip('\n'))
    rendered = [(claim(f'exit-{c}'), [esc(c), inline(m, CLI, links)]) for c, m in rows]
    out.append(table('Exit codes', ['Exit code', 'Meaning'], rendered, 'ref ref-exit'))
    out.append(''.join(f'<p>{inline(b[1], CLI, links)}</p>\n' for b in ps[1:]).rstrip('\n'))
    counts['exit'] = len(rows)

    # MCP tools: the per-tool files, checked against the rendered table.
    tool_dir = core / TOOLS_DIR
    tools = {}
    for f in sorted(os.listdir(tool_dir)):
        if f.endswith('.txt'):
            cell = (tool_dir / f).read_text(encoding='utf-8').strip()
            if not cell or '\n' in cell:
                raise Unusable(f'{TOOLS_DIR}/{f}: not one non-empty line')
            tools[f[:-4]] = cell
    mcp_text = (core / MCP_PAGE).read_text(encoding='utf-8')
    m = re.search(r'<!-- generated by scripts/gen-docs\.py[^>]*-->\n(.*?)<!-- end generated -->', mcp_text, flags=re.S)
    if not m:
        raise Unusable(f'{MCP_PAGE}: no generated tool table')
    lines = [l for l in m.group(1).splitlines() if l.startswith('|')]
    page_rows = {cells(l)[0].strip('`'): cells(l)[1] for l in lines[2:]}
    if not tools or page_rows != tools:
        diff = set(tools) ^ set(page_rows)
        raise Unusable(f'{TOOLS_DIR} ({len(tools)}) and the table in {MCP_PAGE} ({len(page_rows)}) disagree: '
                       f'{sorted(diff) or "same names, different text"}')
    out.append('<h2 id="mcp-tools">MCP tools</h2>')
    out.append(f'<p>To serve these {len(tools)} tools to a host, run <code>langspan mcp</code>. '
               f'A hooked host can list fewer with <code>--tools hooked</code>; the '
               f'<a href="{BLOB}{MCP_PAGE}">MCP usage page</a> covers that, each tool\'s inputs and the rules every call follows, '
               f'and the <a href="{BLOB}docs/protocol/README.md">protocol page</a> the wire contract.</p>')
    rendered = [(claim(f'mcp-{name}'), [f'<code>{esc(name)}</code>', inline(cell, MCP_PAGE, links)])
                for name, cell in tools.items()]
    out.append(table('MCP tools', ['Tool', 'What it does'], rendered, 'ref ref-mcp'))
    counts['mcp'] = len(tools)

    # Every relative link must name a file that exists in the product repository.
    missing = sorted({u for u in links if u.startswith(BLOB)
                      and not (core / u[len(BLOB):].split('#')[0]).exists()})
    if missing:
        raise Unusable(f'links to files missing from {core}: {missing}')
    return '\n'.join(o for o in out if o), counts


def version(core):
    text = (core / 'Cargo.toml').read_text(encoding='utf-8')
    m = re.search(r'^\[workspace\.package\][^\[]*?^version\s*=\s*"([^"]+)"', text, flags=re.M | re.S) \
        or re.search(r'^\[package\][^\[]*?^version\s*=\s*"([^"]+)"', text, flags=re.M | re.S)
    if not m:
        raise Unusable(f'{core}/Cargo.toml: no package version')
    return m.group(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--core', required=True, type=Path, help='path to a LangSpan.dev checkout')
    args = ap.parse_args()
    core = args.core.resolve()
    try:
        commit = subprocess.run(['git', '-C', str(core), 'rev-parse', '--short', 'HEAD'],
                                check=True, capture_output=True, text=True).stdout.strip()
        ver = version(core)
        body, counts = build(core)
    except (Unusable, OSError, subprocess.CalledProcessError) as e:
        sys.exit(f'build-guide-reference: {e}')

    scope = (f'<p class="scope">Generated from LangSpan.dev <code>docs/reference/cli.md</code> and the MCP tool table '
             f'of release {esc(ver)}.</p>')
    block = f'{BEGIN}\n{scope}\n{body}\n{END}'

    page = PAGE.read_text(encoding='utf-8')
    if BEGIN in page and END in page:
        page = re.sub(re.escape(BEGIN) + r'.*?' + re.escape(END), lambda _: block, page, count=1, flags=re.S)
    else:
        # First run: replace the hand-copied block, from the first <h2> or
        # <p> after the page's intro paragraph to the pager.
        start = page.find('<h2 id="commands">')
        end = page.find('<!-- GUIDE:PAGER -->')
        if start < 0 or end < start:
            sys.exit('build-guide-reference: no markers and no old block to replace in guide/reference.html')
        page = page[:start] + block + '\n\n' + page[end:]
    PAGE.write_text(page, encoding='utf-8')

    print(f'{PAGE.relative_to(ROOT)}: {counts["commands"]} commands in {len(counts["groups"])} groups, '
          f'{counts["options"]} global options, {counts["env"]} environment variables, '
          f'{counts["exit"]} exit codes, {counts["mcp"]} MCP tools; source {commit}, release {ver}')
    for name, n in counts['groups']:
        print(f'  {n:3d}  {name}')


if __name__ == '__main__':
    main()
