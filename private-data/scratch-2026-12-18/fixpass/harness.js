const fs = require('fs');
const html = fs.readFileSync(process.argv[2], 'utf8');
const m = html.match(/<script>([\s\S]*)<\/script>/);
let src = m[1];
// Stub a minimal DOM
const el = () => ({innerHTML: '', textContent: '', hidden: false, dataset: {}, clientWidth: +(process.env.W || 900), querySelector: () => null, firstChild: {innerHTML: ''}, style: {}, setAttribute(){}, focus(){}, scrollIntoView(){}, offsetWidth: 100, offsetHeight: 20});
const els = {};
global.document = {getElementById: id => (els[id] = els[id] || el()), documentElement: {dataset: {}}, addEventListener(){}, querySelector: () => null, querySelectorAll: () => [], activeElement: null, body: {}};
global.window = {addEventListener(){}, scrollTo(){}};
global.location = {hash: ''};
global.history = {pushState(){}};
global.localStorage = {getItem: () => null, setItem(){}};
global.CSS = {escape: s => s};
global.innerWidth = 1200; global.innerHeight = 800;
global.fetch = async () => { throw new Error('no fetch'); };
global.setInterval = () => 0;
src = src.replace(/if \(EMBEDDED\) render\(\);[^\n]*/, '');
const out = {};
const strip = h => h.replace(/<title>[\s\S]*?<\/title>/g, ' ').replace(/<span class="explain"[^>]*>([\s\S]*?)<\/span>/g, ' [EXPLAIN: $1] ').replace(/<text[^>]*>([\s\S]*?)<\/text>/g, ' $1 ').replace(/data-tip="([^"]*)"/g, ' [TIP: $1] >').replace(/<[^>]+>/g, ' ').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/[ \t]+/g, ' ').replace(/\s*\n\s*/g, '\n');
const extra = `
globalThis.__dump = () => {
  const o = {};
  for (const k of Object.keys(VIEWS)) { try { o[k] = VIEWS[k](); } catch (e) { o[k] = 'ERROR ' + e.stack; } }
  for (const t of ['pairs','contrast','cei','csc']) { test = t; o['scores_' + t] = scoresByTest(); }
  flipView = 'stable'; o.flips_stable = flipsHTML(); flipView = 'shift';
  for (const t of ['pairs','contrast']) { const run = frontierRun(t); for (const y of run.yardsticks) { yardPick[t] = y; o['gap_' + t + '_' + y] = gapHTML(t); } delete yardPick[t]; }
  emoReaders = 'agree'; o.emo_agree = emoDemoHTML(); emoReaders = 'split';
  for (let i = 0; i < STEPS.length; i++) { step = i; o['step_' + i] = stepperHTML(); } step = 0;
  gameShown = true; for (const p of ['even','all','lean','match']) { preset(p); o['game_' + p] = gameHTML() + gameSentence(); }
  for (const f of ['open','running','fixed']) { checkFilter = f; o['checks_' + f] = checksHTML(); } checkFilter = 'all';
  o.explain = Object.keys(EXPLAIN).map(k => k + ': ' + explain(k)).join('\\n');
  return o;
};`;
const data = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
src = src.replace('const EMBEDDED = /*DATA*/null;', 'const EMBEDDED = ' + JSON.stringify(data) + ';');
// If the file is the built copy, EMBEDDED is already filled
(0, eval)(src + extra);
const o = globalThis.__dump();
const dir = process.argv[4];
fs.mkdirSync(dir, {recursive: true});
for (const [k, v] of Object.entries(o)) fs.writeFileSync(dir + '/' + k + '.txt', strip(v));
console.log(Object.keys(o).join(' '));
