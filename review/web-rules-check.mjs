// The site's interaction rules, from LangSpan.dev's engineering standard
// (interaction design) and its web-design-engineering skill: zoom stays on,
// motion runs only for visitors who allow it, no ease-in, no transition: all,
// and hover styles only where hover exists. Reads the tracked HTML and CSS of
// the site and its demo sources; prints one block per broken rule and exits 1.
// The planted cases below run first, so a check that stopped finding anything
// fails too. tools/assemble-site.sh runs it before every deploy and pull request.
import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';

export const RULES = {
  zoom: 'Never disable zoom: a viewport meta may not set user-scalable=no or maximum-scale=1. Remove them from the content attribute.',
  motion: 'Motion only for visitors who allow it: put each animation and transition inside @media (prefers-reduced-motion: no-preference) { ... }.',
  easeIn: 'Never ease in: enter and exit on cubic-bezier(0.23, 1, 0.32, 1) (or ease-out) instead of ease-in.',
  transitionAll: 'No transition: all: name the properties that change, for example transition: opacity 200ms, transform 200ms.',
  hover: 'Hover only where it exists: put each :hover rule inside @media (hover: hover) { ... }, so touch screens never keep a stuck hover.',
};

const SCANNED = /^(?:[^/]+\.html|guide\/.+\.html|assets\/.+\.(?:css|html)|demo-src\/[^/]+\.css)$/;
// Byte-for-byte copies of something else, which a fix here would falsify.
const EXEMPT = new Map([
  ['assets/product/langspan-live-v0.2.0.html', 'the v0.2.0 binary\'s own dashboard response; review/capture-dashboard-v02.mjs pins its sha256'],
]);

function stripComments(css) {
  return css.replace(/\/\*[\s\S]*?\*\//g, m => m.replace(/[^\n]/g, ' '));
}

// Each declaration with the preludes of the blocks around it, innermost last.
export function declarations(css) {
  const text = stripComments(css);
  const out = [], stack = [];
  let start = 0, depth = 0, quote = '';
  const line = at => text.slice(0, at).split('\n').length;
  const flush = end => {
    const raw = text.slice(start, end);
    const colon = raw.indexOf(':');
    if (stack.length && colon > 0 && !stack.at(-1).startsWith('@')) {
      const at = start + raw.length - raw.trimStart().length;
      out.push({prop: raw.slice(0, colon).trim().toLowerCase(), value: raw.slice(colon + 1).trim(), context: [...stack], line: line(at)});
    }
  };
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quote) { if (c === '\\') i++; else if (c === quote) quote = ''; continue; }
    if (c === '"' || c === "'") quote = c;
    else if (c === '(') depth++;
    else if (c === ')') depth--;
    else if (depth > 0) continue;
    else if (c === '{') { stack.push(text.slice(start, i).trim().replace(/\s+/g, ' ')); start = i + 1; }
    else if (c === ';') { flush(i); start = i + 1; }
    else if (c === '}') { flush(i); stack.pop(); start = i + 1; }
  }
  return out;
}

const compact = s => s.toLowerCase().replace(/\s+/g, '');
const media = (context, feature) => context.some(p => p.startsWith('@media') && compact(p).includes(feature));
const stopped = value => /^(none|initial|unset|0m?s)(\s*!important)?$/i.test(value.trim())
  || /^(0|0?\.0*\d*)(ms)(\s*!important)?$/i.test(value.trim()) && parseFloat(value) <= 1;
const MOTION = new Set(['transition', 'transition-duration', 'animation', 'animation-name', 'animation-duration']);
const EASE_IN = /(?<![\w-])ease-in(?![\w-])/i;
const NOT_A_PROPERTY = /^(-?[\d.]+m?s|ease|ease-in|ease-out|ease-in-out|linear|step-start|step-end|(cubic-bezier|steps|linear|var)\(.*\)|!important|allow-discrete|normal)$/i;

function splitTop(value) {
  const parts = []; let depth = 0, from = 0;
  for (let i = 0; i < value.length; i++) {
    if (value[i] === '(') depth++;
    else if (value[i] === ')') depth--;
    else if (value[i] === ',' && depth === 0) { parts.push(value.slice(from, i)); from = i + 1; }
  }
  return [...parts, value.slice(from)].map(p => p.trim()).filter(Boolean);
}

function tokens(item) {
  const out = []; let depth = 0, cur = '';
  for (const c of item) {
    if (c === '(') depth++;
    if (c === ')') depth--;
    if (/\s/.test(c) && depth === 0) { if (cur) out.push(cur); cur = ''; } else cur += c;
  }
  return cur ? [...out, cur] : out;
}

export function cssViolations(css, where) {
  const found = [];
  for (const d of declarations(css)) {
    const at = `${where}:${d.line}`;
    const keyframes = d.context.some(p => /^@(-webkit-)?keyframes/i.test(p));
    if (EASE_IN.test(d.value)) found.push(['easeIn', `${at}: ${d.prop}: ${d.value}`]);
    if (keyframes) continue;
    if (MOTION.has(d.prop) && !stopped(d.value)
        && !media(d.context, 'prefers-reduced-motion:no-preference') && !media(d.context, 'prefers-reduced-motion:reduce'))
      found.push(['motion', `${at}: ${d.context.at(-1)} { ${d.prop}: ${d.value} }`]);
    if (d.prop === 'transition-property' && splitTop(d.value).some(p => p.toLowerCase() === 'all'))
      found.push(['transitionAll', `${at}: ${d.prop}: ${d.value}`]);
    if (d.prop === 'transition' && !stopped(d.value)
        && splitTop(d.value).some(item => tokens(item).every(t => NOT_A_PROPERTY.test(t)) || /^all$/i.test(tokens(item)[0])))
      found.push(['transitionAll', `${at}: ${d.prop}: ${d.value}`]);
  }
  const rules = new Map();
  for (const d of declarations(css)) {
    const selector = d.context.at(-1);
    if (/:hover\b/i.test(selector) && !media(d.context, 'hover:hover')) rules.set(`${selector}@${d.line}`, [d.line, selector]);
  }
  for (const [line, selector] of new Set(rules.values())) found.push(['hover', `${where}:${line}: ${selector}`]);
  return found;
}

export function htmlViolations(html, where) {
  const found = [];
  const lineOf = at => html.slice(0, at).split('\n').length;
  for (const m of html.matchAll(/<meta\b[^>]*>/gi)) {
    const tag = m[0];
    if (!/name\s*=\s*["']?viewport/i.test(tag)) continue;
    const content = compact((tag.match(/content\s*=\s*("[^"]*"|'[^']*')/i) || ['', ''])[1]);
    if (/user-scalable=(no|0)\b/.test(content) || /maximum-scale=1(\.0*)?(?![\d.])/.test(content))
      found.push(['zoom', `${where}:${lineOf(m.index)}: ${tag}`]);
  }
  for (const m of html.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>/gi)) {
    const offset = lineOf(m.index) - 1;
    for (const [rule, text] of cssViolations(m[1], where))
      found.push([rule, text.replace(/^([^:]+):(\d+)/, (_, f, n) => `${f}:${Number(n) + offset}`)]);
  }
  for (const m of html.matchAll(/\sstyle\s*=\s*("([^"]*)"|'([^']*)')/gi)) {
    for (const [rule, text] of cssViolations(`x{${m[2] ?? m[3]}}`, where))
      found.push([rule, text.replace(/^([^:]+):\d+/, `$1:${lineOf(m.index)}`).replace(': x {', ': style="').replace(/ }$/, '"')]);
  }
  return found;
}

export function check(files) {
  const found = [];
  for (const [path, text] of files)
    found.push(...(path.endsWith('.css') ? cssViolations(text, path) : htmlViolations(text, path)));
  return found;
}

export function report(found) {
  const lines = [];
  for (const rule of Object.keys(RULES)) {
    const hits = found.filter(([r]) => r === rule).map(([, text]) => text);
    if (hits.length) lines.push(RULES[rule], ...hits.map(h => '  ' + h));
  }
  return lines.join('\n');
}

const PLANTED = [
  ['zoom', 'a.html', '<meta name="viewport" content="width=device-width, user-scalable=no">'],
  ['zoom', 'a.html', "<meta name='viewport' content='width=device-width,maximum-scale=1.0'>"],
  ['motion', 'a.css', '.a{transition:opacity 200ms cubic-bezier(0.23,1,0.32,1)}'],
  ['motion', 'a.css', '@media (min-width:600px){.a{animation:spin 1s linear infinite}}'],
  ['motion', 'a.html', '<style>.a{animation-name:spin}</style>'],
  ['motion', 'a.html', '<p style="transition:opacity 1s">'],
  ['easeIn', 'a.css', '@media (prefers-reduced-motion:no-preference){.a{transition:opacity 200ms ease-in}}'],
  ['easeIn', 'a.css', '.a{animation-timing-function:EASE-IN}'],
  ['transitionAll', 'a.css', '@media (prefers-reduced-motion:no-preference){.a{transition:all 200ms}}'],
  ['transitionAll', 'a.css', '@media (prefers-reduced-motion:no-preference){.a{transition:200ms ease-out}}'],
  ['transitionAll', 'a.css', '.a{transition-property:opacity,all}'],
  ['hover', 'a.css', '.a:hover{color:red}'],
  ['hover', 'a.css', '@media (hover:none){.a:hover{color:red}}'],
];
const CLEAN = [
  ['a.html', '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=5">'],
  ['a.css', '@media (prefers-reduced-motion: no-preference){.a{transition:opacity 200ms ease-in-out,transform 200ms var(--ease-in)}}'],
  ['a.css', '@media (prefers-reduced-motion:reduce){*{animation:none!important;transition-duration:.01ms!important}}'],
  ['a.css', '.a{transition:none;animation:none}@keyframes spin{from{transform:none}to{transform:rotate(1turn)}}'],
  ['a.css', '@media (hover: hover) and (pointer: fine){.a:hover{color:red}}.b{background:url("data:image/svg+xml;a{b}")}'],
];

export function selfTest() {
  const wrong = [];
  for (const [rule, path, text] of PLANTED) {
    const found = check([[path, text]]);
    if (found.length !== 1 || found[0][0] !== rule) wrong.push(`planted ${rule} in ${text} found ${JSON.stringify(found)}`);
  }
  for (const [path, text] of CLEAN) {
    const found = check([[path, text]]);
    if (found.length) wrong.push(`clean ${text} found ${JSON.stringify(found)}`);
  }
  return wrong;
}

function tracked() {
  return execFileSync('git', ['ls-files', '-z'], {encoding: 'utf8'}).split('\0').filter(p => SCANNED.test(p) && !EXEMPT.has(p));
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const wrong = selfTest();
  if (wrong.length) {
    console.error('web-rules-check: its own planted cases failed, so it cannot be trusted:\n' + wrong.join('\n'));
    process.exit(2);
  }
  const files = tracked();
  const found = check(files.map(p => [p, readFileSync(p, 'utf8')]));
  if (found.length) {
    console.error(report(found));
    process.exit(1);
  }
  console.log(`web-rules-check: ${files.length} files follow the zoom, motion, easing, transition and hover rules`);
}
