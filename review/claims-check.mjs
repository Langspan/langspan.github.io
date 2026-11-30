import {readFileSync} from 'node:fs';

const evidence = JSON.parse(readFileSync(new URL('../claims/k1-figures.json', import.meta.url), 'utf8'));

function readPage(path) {
  return readFileSync(new URL('../' + path, import.meta.url), 'utf8');
}

function sumTokens(cell) {
  return cell.split(' / ').reduce((total, part) => total + Number(part), 0);
}

function round2(value) {
  return Math.round(value * 100) / 100;
}

function row(n, arm) {
  const found = evidence.worktrees.rows.find((item) => item.n === n && item.arm === arm);
  if (!found) throw new Error(`missing worktree row ${arm} at ${n}`);
  return found;
}

function perTrial(n, arm) {
  return sumTokens(row(n, arm).tokens) / 5;
}

const problems = [];

function ratio(arm, over) {
  const values = [2, 5].map((n) => perTrial(n, arm) / perTrial(n, over));
  return [round2(Math.min(...values)), round2(Math.max(...values))];
}

const taskDescriptions = ratio('langspan', 'awareness_only');
const separateClones = ratio('langspan', 'worktrees');
if (taskDescriptions[0] !== 1.25 || taskDescriptions[1] !== 1.54) {
  problems.push(`task-description token ratio recomputed to ${taskDescriptions.join(' to ')}, not 1.25 to 1.54`);
}
if (separateClones[0] !== 1.28 || separateClones[1] !== 1.43) {
  problems.push(`separate-clone token ratio recomputed to ${separateClones.join(' to ')}, not 1.28 to 1.43`);
}

for (const item of evidence.worktrees.rows) {
  const got = item.passed.split(' (')[0];
  if (got !== '0 of 5' && got !== '5 of 5') problems.push(`${item.arm} at ${item.n} passed ${got}`);
}
const langspanPasses = evidence.worktrees.rows.filter((item) => item.arm === 'langspan' && item.passed.startsWith('5 of 5')).length;
const baselineFails = evidence.worktrees.rows.filter((item) => item.arm !== 'langspan' && item.passed.startsWith('0 of 5')).length;
if (langspanPasses !== 2) problems.push(`LangSpan worktree cells are ${langspanPasses}, not 2`);
if (baselineFails !== 4) problems.push(`baseline worktree cells are ${baselineFails}, not 4`);

const shared = evidence.oneCheckout.rows.find((item) => item.arm === 'shared');
const withLangSpan = evidence.oneCheckout.rows.find((item) => item.arm === 'langspan_shared');
const oneRatio = round2(withLangSpan.tokensPerTask / shared.tokensPerTask);
if (shared.passed !== '5 of 5' || withLangSpan.passed !== '5 of 5') {
  problems.push('one-checkout pass counts are not 5 of 5 and 5 of 5');
}
if (oneRatio !== 1.79) problems.push(`one-checkout token ratio recomputed to ${oneRatio}, not 1.79`);

const oneCheckoutSentence = `In one shared checkout at ${evidence.oneCheckout.n} sessions, the build passed in ${withLangSpan.passed} with LangSpan and in ${shared.passed} without it, and LangSpan used ${oneRatio.toFixed(2)} times the tokens per accepted task.`;

const files = {
  'index.html': readPage('index.html'),
  'guide/index.html': readPage('guide/index.html'),
  'guide/concepts.html': readPage('guide/concepts.html'),
};

if (!files['index.html'].includes(oneCheckoutSentence)) {
  problems.push('the home page does not state the one-checkout result: ' + oneCheckoutSentence);
}
if (!files['guide/concepts.html'].includes(oneCheckoutSentence)) {
  problems.push('the concepts page does not state the one-checkout result');
}

const allowed = new Set([
  '0 of 5',
  '5 of 5',
  `${taskDescriptions[0].toFixed(2)} to ${taskDescriptions[1].toFixed(2)} times`,
  `${separateClones[0].toFixed(2)} to ${separateClones[1].toFixed(2)} times`,
  `${oneRatio.toFixed(2)} times`,
  `${evidence.worktrees.trials} trials`,
  '5 trials',
  '2 sessions',
  '5 sessions',
  `${evidence.oneCheckout.n} sessions`,
]);
if (langspanPasses === 2) allowed.add('10 of 10');
const worktreeMisses = evidence.worktrees.rows.filter(row => row.arm === 'worktrees' && row.passed === '0 of 5').length;
if (worktreeMisses === 2) allowed.add('0 of 10');
if (baselineFails === 4) allowed.add('0 of 20');

const figure = /\b\d+ of \d+\b|\b\d+(?:\.\d+)? to \d+(?:\.\d+)? times\b|\b\d+(?:\.\d+)? times\b|\b\d+ (?:trials|sessions)\b|\b\d+% to \d+%/g;

function regions(name, html) {
  if (name === 'index.html') {
    const ledeAt = html.indexOf('class="lede"');
    const lede = html.slice(ledeAt, html.indexOf('</p>', ledeAt));
    const meta = html.match(/<meta name="description" content="([^"]*)"/)[1];
    const how = html.slice(html.indexOf('id="how-it-works"'), html.indexOf('id="try-demo"'));
    const checkout = html.slice(html.indexOf('id="one-checkout"'), html.indexOf('id="dashboard"'));
    const proof = html.slice(html.indexOf('id="proof"'), html.indexOf('id="verified"'));
    const faqAt = html.indexOf('What did the LangSpan benchmark show');
    const faq = html.slice(faqAt, html.indexOf('</details>', faqAt));
    return [lede, meta, how, checkout, proof, faq];
  }
  if (name === 'guide/concepts.html') {
    return [html.slice(html.indexOf('id="evidence"'), html.indexOf('id="limits"'))];
  }
  return [html.slice(html.indexOf('id="evidence"'), html.indexOf('id="more"'))];
}

for (const [name, html] of Object.entries(files)) {
  for (const region of regions(name, html)) {
    if (!region) problems.push(`${name}: evidence region missing`);
    for (const found of region.match(figure) ?? []) {
      if (!allowed.has(found)) problems.push(`${name} states "${found}" with no claim the evidence supports`);
    }
  }
}

if (problems.length) {
  for (const problem of problems) console.error('claims: ' + problem);
  process.exit(1);
}
console.log('claims: held ' + allowed.size + ' figures, including the one-checkout result');
