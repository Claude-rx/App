// test_page.mjs: behaviour, accessibility, compliance and build tests for the Norolax TCM sales page.
//
// Run:   node tools/test_page.mjs            (or: npm test)
// Needs: Playwright with Chromium (local devDependency or a global install found through NODE_PATH),
//        axe-core (npm install), Python 3 for the build checks.
//
// What it covers
//   Founder    the hero (the founder's journey) is on the live page right after the answer in step 8 (v8): third person,
//              no name, every photo labelled; only his signature (name, real portrait, own words) is real-only and
//              shows in the review build (npm run build:preview).
//   Doctor     the 8c doctor version (docs/14) is a SAMPLE behind toggles.doctor: bracketed facts, nine SAMPLE-stamped
//              stand-in photos, only in site/preview-doctor.html; the live page keeps the founder; real facts fill in cleanly.
//   Story      steps 6 to 8 tell the past in classical paintings (all tagged Illustration, no "Model"), with the
//              two sayings, the three causes, the five-stop history, three mountain herbs and their sources; v8: the root
//              problem plate, four routes, the plaster as the answer, the herbs as tradition, "not a patch".
//   Build      default build resolves every placeholder; a toggles-on build renders every real-only block,
//              [VERIFY] blocks never render, no <template> survives, and qa_check passes on both.
//   Structure  19 steps in docs/02 order (18 hidden), one h1, exactly two CTAs, no other buy links.
//   Packs      step 5 and step 16 stay in sync both ways (click and arrow keys); Add to cart label,
//              sticky bar and the live region follow.
//   Cart       prototype confirms on screen; Shopify mode posts the right variant to /cart/add.js and
//              redirects; a failed add re-enables the button and explains.
//   Sticky     hidden, inert and aria-hidden on load; shown only once Add to cart is above the screen;
//              hidden again while it is visible; its button returns to step 5 and focuses the pack.
//   Gallery    thumbnails swap the image, alt, fit and aria-pressed.
//   FAQ        18 questions, the big objections first, the first open, Enter toggles.
//   Keyboard   skip link first, visible focus on every control, anchors resolve.
//   Layout     no horizontal scroll at 360 to 1440; steps 1 to 5 above the fold at 1440x900.
//   Content    banned words, dashes, retired name, red-flag line in steps 10, 14, 19, Chinese text tagged zh.
//   Assets     every image loads; nothing below the first screen loads eagerly; first-screen weight budget.
//   a11y       axe-core WCAG 2.1 A/AA at 390 and 1440: serious and critical violations fail.
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = require('playwright')); }

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = path.join(ROOT, 'site');
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'config', 'page.config.json'), 'utf8'));
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js', { paths: [ROOT] }), 'utf8');

const ORDER = ['01-hero', '02-headline', '03-summary', '04-benefits', '05-cta-offer', '06-problem', '07-problem-mechanism',
  '08-solution-mechanism', '09-others-fall-short', '10-why-effective', '11-before-after', '12-proof', '13-big-promise',
  '14-usage', '15-guarantee', '16-offer', '17-scarcity', '18-reviews', '19-faq', '20-customer-service'];
const EXPECTED = ORDER.filter(s => s !== '18-reviews' || CFG.toggles.reviews_wall);
const BANNED = [/\bcountdown\b/i, /\bhurry\b/i, /\bcure[sd]?\b/i, /\bheals?\b/i, /\bhealing\b/i, /\bfix(es|ed)?\b/i, /\brepair/i,
  /\bpermanent/i, /\bdetox/i, /\bFDA[- ]approved\b/i, /\bapproved\b/i, /\bclinically\b/i, /\bmiracle\b/i, /\bmifang\b/i, /秘方/,
  /\bsciatica\b/i, /\barthritis\b/i, /\bherniat/i, /\bfibromyalgia\b/i, /\bneuropathy\b/i, /\bonly \d+ left\b/i, /\bselling out\b/i];
const RED_FLAG = /numbness around the groin/i;
const PACKS = CFG.offer.packs.map(p => {
  const n = p.boxes || parseInt(p.id, 10);
  return { id: p.id, price: p.price, title: `${n} book box${n > 1 ? 'es' : ''}`, n, deal: p.deal, free: p.free_boxes || 0,
    was: p.compare_at || null, img: p.image || `nx-bundle-${n}` };
});
const money = s => Number(String(s).replace(/[^\d.]/g, ''));
const byId = id => PACKS.find(p => p.id === id);
const DEFAULT = byId(CFG.offer.default_pack);
const STYLES = CFG.offer.styles || [];
const STYLE0 = STYLES.find(x => x.id === CFG.offer.default_style);

// ---------------------------------------------------------------- tiny harness
const results = [];
const tests = [];
const test = (name, fn) => tests.push({ name, fn });
const warn = [];

// ---------------------------------------------------------------- static server for site/ (follows the assets symlinks)
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.ico': 'image/x-icon', '.json': 'application/json',
  '.woff2': 'font/woff2', '.mp4': 'video/mp4' };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const file = path.join(SITE, url === '/' ? 'index.html' : url);
  if (!file.startsWith(SITE) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end('not found'); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;

function py(args) {
  const r = spawnSync('python3', args, { cwd: ROOT, encoding: 'utf8' });
  return { code: r.status, out: (r.stdout || '') + (r.stderr || '') };
}

// ---------------------------------------------------------------- browser helpers
const browser = await chromium.launch();
async function open(w = 390, h = 844, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce', ...opts });
  const page = await ctx.newPage();
  page.errors = [];
  page.failed = [];
  page.on('pageerror', e => page.errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') page.errors.push('console: ' + m.text()); });
  page.on('requestfailed', r => { if (r.url().startsWith(BASE)) page.failed.push(r.url()); });
  if (opts.init) await page.addInitScript(opts.init);
  await page.goto(`${BASE}/${opts.file || 'index.html'}`);
  await page.waitForLoadState('load');
  return page;
}
const close = p => p.context().close();
const stickyState = p => p.evaluate(() => {
  const s = document.querySelector('#sticky');
  return { shown: s.classList.contains('is-shown'), inert: s.inert, aria: s.getAttribute('aria-hidden'),
    vis: getComputedStyle(s).visibility, body: document.body.classList.contains('has-sticky') };
});
const atcLabel = p => p.$eval('#atc', b => b.textContent.replace(/\s+/g, ' ').trim());
const ATC = price => `Claim my offer · ${price}`;           // v8: the step 5 button names the offer, then the price
const checked = (p, group) => p.$eval(`#${group} .pack__radio:checked`, r => r.value);
async function scrollAtc(p, mode) {
  // mode: 'above' = Add to cart fully above the screen, 'partly' = its top edge still visible, 'top' = page top
  await p.evaluate(m => {
    const a = document.querySelector('#atc');
    const r = a.getBoundingClientRect();
    const top = r.top + scrollY, bottom = r.bottom + scrollY;
    window.scrollTo(0, m === 'above' ? bottom + 40 : m === 'partly' ? top - innerHeight + 20 : 0);
  }, mode);
  await p.waitForTimeout(250);
}

// ================================================================= BUILD
test('build: default config resolves every placeholder and keeps 19 steps', () => {
  const r = py(['tools/build_sections.py']);
  assert.equal(r.code, 0, r.out);
  assert.match(r.out, /unresolved: none/, r.out);
  const html = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  assert.ok(!html.includes('<template'), 'a <template data-toggle> survived the build');
  assert.ok(!/\{\{|\}\}/.test(html.replace(/<script[\s\S]*?<\/script>/g, '')), 'mustache markers left in the page');
  // toggled-off, real-only blocks are absent from the build (not hidden with CSS)
  assert.ok(!html.includes('boxes left in our US warehouse'), 'live inventory line rendered while scarcity is off');
  assert.ok(!html.includes(CFG.urgency.urgency_cutoff_line), 'shipping cutoff rendered while cutoff is off');
  // the browser gets public offer data only, never the internal config notes
  for (const leak of ['needs_confirmation', '"_rule"', '"_note"', 'native speaker', CFG.proof.quality_report_line])
    assert.ok(!html.includes(leak), `internal config leaked into the page: "${leak}"`);
  const q = py(['tools/qa_check.py', 'site/index.html']);
  assert.equal(q.code, 0, q.out);
});

test('build: every real-only block renders when its toggle is on; [VERIFY] blocks never render', () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'nx-'));
  const cfg = structuredClone(CFG);
  for (const k of Object.keys(cfg.toggles)) cfg.toggles[k] = true;
  cfg.urgency.cutoff_enabled = true;
  cfg.urgency.offer_end_date = '2026-12-31';
  cfg.urgency.offer_end_line = 'Launch price until 31 December';
  cfg.scarcity.mode = 'live_inventory';
  const cfgPath = path.join(tmp, 'toggles-on.json');
  fs.writeFileSync(cfgPath, JSON.stringify(cfg));
  const out = path.join(SITE, '_test-toggles.html');
  try {
    const r = py(['tools/build_sections.py', '--config', cfgPath, '--out', out]);
    assert.equal(r.code, 0, r.out);
    const html = fs.readFileSync(out, 'utf8');
    assert.ok(!html.includes('<template'), 'a <template data-toggle> survived the toggles-on build');
    assert.ok(html.includes('data-section="18-reviews"'), 'reviews step missing with reviews_wall on');
    assert.ok(html.includes(cfg.urgency.urgency_cutoff_line), 'cutoff line missing with cutoff on');
    assert.ok(html.includes('Launch price until 31 December'), 'offer end line missing');
    assert.ok(html.includes('YOUR FREE WELCOME KIT') && cfg.offer.kit.gifts.every(g => html.includes(g.name)), 'the Welcome Kit is missing with welcome_kit on');
    assert.ok(html.includes('boxes left in our US warehouse'), 'live inventory line missing');
    assert.ok(!html.includes('Every box comes from Qiandongnan'), 'origin-only line still shown in live_inventory mode');
    // [VERIFY] blocks: take a text run from each verify template in the sources and make sure it never ships
    const src = fs.readdirSync(path.join(SITE, 'sections')).map(f => fs.readFileSync(path.join(SITE, 'sections', f), 'utf8')).join('\n');
    const verify = [...src.matchAll(/<template data-toggle="verify[a-z_0-9]*">([\s\S]*?)<\/template>/g)];
    assert.ok(verify.length >= 2, 'expected the [VERIFY] templates in the sources');   // v3: unwritten book, placement card
    for (const m of verify) {
      const words = m[1].replace(/<[^>]+>/g, ' ').replace(/\{[^}]+\}/g, ' ').replace(/\s+/g, ' ').trim();
      const probe = words.split(' ').slice(0, 6).join(' ');
      if (probe.length < 12) continue;
      assert.ok(!html.includes(probe), `[VERIFY] text rendered: "${probe}"`);
      assert.ok(!fs.readFileSync(path.join(SITE, 'index.html'), 'utf8').includes(probe), `[VERIFY] text in default build: "${probe}"`);
    }
    const q = py(['tools/qa_check.py', out, '--config', cfgPath]);
    assert.match(q.out, /sections 20\/20/, q.out);
    // banned words / dashes / CTAs still clean with everything on (placeholders like [batch] are expected)
    assert.ok(!/ERROR (banned|CTAs|section order|\d+ (em|en) dash)/.test(q.out), q.out);
  } finally {
    fs.rmSync(out, { force: true });
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

// v9 (Zed, 10 Dec 2026: "the whole story from Act 0 to the final act… shown in the 6th page with images"): step 6 tells
// the whole story in nine acts, each with its own picture. The hero is the founder on the live page (a model, no name,
// signature real-only) and the doctor in the SAMPLE build (toggles.doctor, docs/14).
const ACTS = ['act-0', 'act-1', 'act-2', 'act-3', 'act-4', 'act-5', 'act-6', 'act-7', 'act-8'];
const ACT_KEYS = ['ACT 0 · 痛 THE ACHE', 'ACT 1 · 根 THE ROOT PROBLEM', 'ACT 2 · 问 THE QUESTION', 'ACT 3 · 通 THE ROOT SOLUTION · 苗医外治',
  'ACT 4 · 路 THE JOURNEY · 寻根 BACK TO THE ROOTS', 'ACT 5 · 山 THE MOUNTAIN · 山中采药', 'ACT 6 · 传 THREE THOUSAND YEARS · 师徒相传',
  'ACT 7 · 新 THE SHIFT · 古方新制', 'FINAL ACT · 家 HOME'];
const heads = (two, four) => ['How long has your back been running your day?', 'Why it keeps coming back.', two,
  'The other way. The one they never wrote down.', four, 'Some of the eleven take years to reach.', 'Never written down. Handed down.',
  'The same eleven botanicals. A new way to wear them.', 'Home again, with the old way in his hands.'];
const FOUNDER_HEADS = heads('Born in China. A life in California.', 'Someone had to carry it across.');
const DOCTOR_HEADS = heads('A California doctor with roots in China.', 'A California doctor went back for the secret.');
// every tagged picture of the founder's story, in page order: the past painted (Illustration), the present photographed
const HERO_FIGS = [['pb-back', 'Illustration'], ['fd-california', 'Dramatization · Model'], ['fd-young', 'Dramatization · Models'],
  ['pt-mountain', 'Illustration'], ['st-flight', 'Dramatization'], ['fd-route-map', 'Illustration'], ['fd-journey', 'Dramatization · Model'],
  ['fd-hero-elder', 'Dramatization · Models'], ['st-gather', 'Dramatization · Model'], ['pt-sanqi', 'Illustration'], ['pt-duzhong', 'Illustration'],
  ['pt-xuejie', 'Illustration'], ['pt-transmit', 'Illustration'], ['pt-grind', 'Illustration'], ['pt-cook', 'Illustration'], ['pt-press', 'Illustration'],
  ['st-then-now', 'Dramatization'], ['fd-handover', 'Dramatization · Models'], ['fd-home', 'Dramatization · Model']];
const HERO_NOTE = 'The journey photos are dramatizations: the founder and the people in the story are played by models. The paintings in this step are illustrations.';
const storyInfo = p => p.evaluate(() => {
  const P = document.querySelector('#problem');
  const t = x => (x?.textContent || '').replace(/\s+/g, ' ').trim();
  const last = c => c.classList[c.classList.length - 1];
  return {
    nav: [...P.querySelectorAll('.acts a')].map(a => a.getAttribute('href')), acts: [...P.querySelectorAll('.act')].map(a => a.id),
    keys: [...P.querySelectorAll('.act')].map(a => t(a.querySelector('.eyebrow'))), heads: [...P.querySelectorAll('.act')].map(a => t(a.querySelector('h2, h3'))),
    pictured: [...P.querySelectorAll('.act')].map(a => a.querySelectorAll('img').length), text: t(P), inner: P.innerText,
    hasDoctor: !!P.querySelector('#act-1 #doctor'), empty: !!P.querySelector('.bridge__empty'),
    pins: [...P.querySelectorAll('.bridge__lab')].map(x => x.textContent.trim()),
    kept: P.querySelectorAll('.turn__col:not(.turn__col--new) li').length, made: P.querySelectorAll('.turn__col--new li').length,
    end: [...P.querySelector('#act-8 .wrap').children].map(last), note: t(P.querySelector('#act-8 .bridge__note')),
    figs: [...P.querySelectorAll('figure')].filter(f => f.querySelector('img') && f.querySelector('.ph__tag')).map(f => ({
      src: f.querySelector('img').getAttribute('src'), alt: f.querySelector('img').getAttribute('alt') || '', tag: t(f.querySelector('.ph__tag')),
      sample: f.querySelector('img').hasAttribute('data-sample') })),
    imgs: [...P.querySelectorAll('img')].map(i => ({ src: i.getAttribute('src'), alt: i.getAttribute('alt'), loading: i.loading, ok: i.complete,
      sample: i.hasAttribute('data-sample'), tag: t(i.parentElement.querySelector('.ph__tag')) })),
    masters: t(P.querySelector('#act-5 .who--herbs .who__k')), herbsH: t(document.querySelector('#herbs h3')),
  };
});
const nameOf = src => (src.match(/photo\/([a-z-]+?)-\d+\.webp$/) || [, src])[1];
test('founder: the whole story is on the live page in nine acts, the hero labelled and nameless; only his signature is real-only', async () => {
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  assert.ok(live.includes('id="act-8"') && live.includes('Someone had to'), 'the hero is missing from the live story (Zed, 10 Dec 2026: "we must have the hero")');
  assert.ok(!live.includes('bridge__sign'), "the founder's signature is in the live build with toggles.narrator off");
  assert.equal(CFG.toggles.narrator, false, "toggles.narrator must stay off until the founder's real name and photo exist");
  const r = py(['tools/build_sections.py', '--on', 'narrator', '--out', 'site/preview-founder.html']);
  assert.equal(r.code, 0, r.out);
  const bad = py(['tools/build_sections.py', '--on', 'narrator']);
  assert.notEqual(bad.code, 0, '--on without its own --out must refuse to overwrite site/index.html');
  assert.ok(!fs.readFileSync(path.join(SITE, 'index.html'), 'utf8').includes('bridge__sign'), 'site/index.html was overwritten');
  for (const [file, signed] of [['index.html', false], ['preview-founder.html', true]]) {
    const p = await open(1440, 900, { file });
    const info = await storyInfo(p);
    assert.deepEqual(p.errors, []);
    assert.deepEqual(info.acts, ACTS, `${file}: the nine acts are not all there, in order`);
    assert.deepEqual(info.nav, ACTS.map(a => '#' + a), `${file}: the story index must link every act`);
    assert.deepEqual(info.keys, ACT_KEYS);
    assert.deepEqual(info.heads, FOUNDER_HEADS);
    assert.ok(info.pictured.every(n => n >= 1), `${file}: every act is shown with a picture (${info.pictured})`);
    assert.ok(!info.hasDoctor, `${file}: the doctor shows on the founder's page`);
    assert.deepEqual(info.pins, ['贵州 GUIZHOU', 'CALIFORNIA']);
    assert.ok(info.text.includes('Born in China.') && info.text.includes('A life in California') && info.text.includes('Our founder went back to the Miao mountains of Guizhou'), `${file}: the journey lost its facts`);
    assert.deepEqual([info.kept, info.made], [3, 3], `${file}: the old way made new needs three kept and three new`);
    assert.deepEqual(info.figs.map(x => [nameOf(x.src), x.tag]), HERO_FIGS, `${file}: the pictures of the story or their tags changed`);
    for (const x of info.figs) {
      if (/^Dramatization with/.test(x.alt)) assert.match(x.tag, /^Dramatization · Models?$/, `a person played by a model without the Model tag: ${x.src}`);
      if (/Model/.test(x.tag)) assert.match(x.alt, /^Dramatization with (a model|models)/, `a Model photo whose alt does not say so: ${x.src}`);
      if (/\/pt-/.test(x.src)) assert.match(x.alt, /^A classical Chinese/, `a painting whose alt does not say what it is: ${x.src}`);
    }
    assert.deepEqual(info.end, ['bridge__intro', 'wide', ...(signed ? ['bridge__sign'] : []), 'bridge__note', 'story__end']);
    assert.equal(info.note, HERO_NOTE);
    if (signed) assert.ok(info.empty, 'no photo set: the placeholder card must show (the portrait is never generated)');
    else {
      assert.ok(!/[[\]{}]/.test(info.text), 'a bracket or placeholder shows in the live story');
      assert.ok(!info.text.includes(CFG.founder.founder_name.replace(/[[\]]/g, '')), 'the founder is named before his signature is real');
    }
    assert.ok(info.imgs.every(x => x.alt !== null && (x.loading === 'lazy' || x.alt === '')), 'an image without alt, or a picture that is not lazy');
    assert.ok(!/[–—]/.test(info.text), 'a dash in the story');
    for (const re of BANNED) assert.ok(!re.test(info.text), `banned word in the story: ${re}`);
    assert.ok(!/\b(Dr\.?|doctor|physician|M\.D\.|licensed)\b/i.test(info.text), 'a medical title in the founder story');
    assert.equal(info.herbsH, 'The secret was never a hidden ingredient.', 'step 8 tells the eleven botanicals in the brand voice');
    for (const w of [390, 1440]) {
      await p.setViewportSize({ width: w, height: 900 });
      const sw = await p.evaluate(() => document.documentElement.scrollWidth);
      assert.equal(sw, w, `horizontal scroll at ${w} in ${file}`);
    }
    await close(p);
  }
});

const DR_PHOTOS = ['clinic', 'roots', 'elders', 'journey', 'hero', 'herbs', 'maker', 'hold', 'home', 'apply', 'portrait'];
test('doctor: the doctor version of the story is a sample behind toggles.doctor; the live page keeps the founder', async () => {
  assert.equal(CFG.toggles.doctor, false, 'toggles.doctor must stay off until a real, licensed doctor has signed off (docs/14)');
  for (const [k, v] of Object.entries(CFG.doctor).filter(([k]) => k.startsWith('doctor_') && !k.startsWith('doctor_photo_') || k === 'doctor_photo_note'))
    assert.match(v, /^\[.+\]$/, `config doctor.${k} must stay a [bracketed] placeholder until the real doctor sends it`);
  assert.deepEqual(Object.keys(CFG.doctor).filter(k => k.startsWith('doctor_photo_') && k !== 'doctor_photo_note').map(k => k.slice(13)).sort(), [...DR_PHOTOS].sort(),
    'config.doctor must list the eleven photo slots');
  for (const k of DR_PHOTOS) assert.equal(CFG.doctor[`doctor_photo_${k}`], '', `doctor_photo_${k} must stay empty until a real photo exists`);
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  for (const bad of ['id="doctor"', 'sample-dr-', 'data-sample', 'Sample photo', 'ph__tag--sample', 'A California doctor', 'What the masters showed', 'WHAT THE MASTERS SHOWED'])
    assert.ok(!live.includes(bad), `the live build carries the doctor sample: ${bad}`);
  const r = py(['tools/build_sections.py', '--on', 'doctor', '--out', 'site/preview-doctor.html']);
  assert.equal(r.code, 0, r.out);
  const q = py(['tools/qa_check.py', 'site/preview-doctor.html']);
  assert.match(q.out, /^0 error\(s\)/m, q.out);
  const p = await open(1440, 900, { file: 'preview-doctor.html' });
  await p.evaluate(async () => { for (const i of document.querySelectorAll('#problem img')) i.loading = 'eager';
    await Promise.all([...document.querySelectorAll('#problem img')].map(i => i.decode().catch(() => 0))); });
  const info = await storyInfo(p);
  assert.deepEqual(p.errors, []);
  assert.deepEqual(info.acts, ACTS);
  assert.deepEqual(info.keys, ACT_KEYS);
  assert.deepEqual(info.heads, DOCTOR_HEADS);
  assert.ok(info.pictured.every(n => n >= 1), `every act is shown with a picture (${info.pictured})`);
  assert.ok(info.hasDoctor, 'the doctor is missing from act 1 of the preview');
  assert.deepEqual([info.kept, info.made], [3, 3], 'the doctor version shares the old way made new');
  assert.ok(!/Born in China|Founder of Norolax|Someone had to|Our founder|OUR FOUNDER/.test(info.text), 'a founder part shows in the doctor version');
  assert.ok(!info.imgs.some(x => /\/fd-(?!route-map)/.test(x.src)), 'a founder photo shows in the doctor version');
  assert.ok(/born and raised in California/.test(info.text) && info.text.includes(`at ${CFG.doctor.doctor_age}`), 'the Chinese-American story lost its facts');
  assert.equal(info.masters, 'WHAT THE MASTERS SHOWED HIM', 'act 5: what the masters showed the doctor');
  assert.equal(info.herbsH, 'The secret was never a hidden ingredient.', 'step 8 keeps the brand voice in both versions');
  assert.deepEqual(info.end, ['bridge__intro', 'duo', 'bridge__sign--dr', 'bridge__note', 'story__end']);
  const dr = info.imgs.filter(x => x.sample);
  assert.equal(dr.length, DR_PHOTOS.length, 'eleven doctor photos across the acts');
  assert.deepEqual(dr.map(x => x.src.match(/sample-dr-([a-z]+)-/)[1]), ['clinic', 'roots', 'elders', 'journey', 'master', 'herbs', 'maker', 'hold', 'home', 'apply', 'portrait'],
    'the doctor photos are not in story order');
  for (const x of dr) {
    assert.match(x.src, /^assets\/web\/photo\/sample-dr-[a-z]+-\d+\.webp$/, `not a stamped sample: ${x.src}`);
    assert.equal(x.tag, 'Sample photo · replace', `a sample without its tag: ${x.src}`);
    assert.match(x.alt, /^Sample photo, an AI stand-in for the real doctor: /, `a sample whose alt does not say so: ${x.src}`);
    assert.ok(x.ok, `a sample did not load: ${x.src}`);
  }
  for (const k of ['doctor_name', 'doctor_short', 'doctor_credential', 'doctor_city', 'doctor_roots', 'doctor_age', 'doctor_years', 'doctor_trip_date', 'doctor_trip_length', 'doctor_quote', 'doctor_licence', 'doctor_disclosure', 'doctor_photo_note'])
    assert.ok(info.text.includes(CFG.doctor[k]), `placeholder ${k} does not show in the preview`);
  assert.ok(info.note.startsWith(CFG.doctor.doctor_disclosure) && info.note.endsWith('The paintings in this step are illustrations.'), info.note);
  assert.ok(!/[–—]/.test(info.text), 'a dash in the doctor story');
  for (const re of BANNED) assert.ok(!re.test(info.text), `banned word in the doctor story: ${re}`);
  for (const w of [390, 1440]) {
    await p.setViewportSize({ width: w, height: 900 });
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), w, `horizontal scroll at ${w} in preview-doctor.html`);
  }
  await close(p);
});
test('doctor: with real facts and photos the doctor version shows them, with no sample left', async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'nx-dr-'));
  const cfg = structuredClone(CFG);
  cfg.toggles.doctor = true;
  Object.assign(cfg.doctor, { doctor_name: 'Dr. Test Person', doctor_short: 'Dr. Person', doctor_credential: 'DACM, L.Ac.', doctor_city: 'Austin, Texas',
    doctor_roots: 'Guangdong', doctor_age: '40',
    doctor_years: '22', doctor_trip_date: 'May 2026', doctor_trip_length: 'Three weeks', doctor_quote: 'A test quote in the doctor\'s own words.',
    doctor_licence: 'L.Ac., Texas, AC-0000', doctor_disclosure: 'Dr. Person is a paid adviser to Norolax.', doctor_photo_note: 'Photos from the trip.' });
  const REAL = 'assets/web/photo/fd-hero-elder-800.webp';
  for (const k of DR_PHOTOS) cfg.doctor[`doctor_photo_${k}`] = REAL;
  const cfgPath = path.join(tmp, 'doctor.json');
  fs.writeFileSync(cfgPath, JSON.stringify(cfg));
  const out = path.join(SITE, '_test-doctor.html');
  try {
    const r = py(['tools/build_sections.py', '--config', cfgPath, '--out', out]);
    assert.equal(r.code, 0, r.out);
    const html = fs.readFileSync(out, 'utf8');
    const story = html.slice(html.indexOf('data-section="06-problem"'), html.indexOf('data-section="07-'));
    for (const bad of ['sample-dr-', 'data-sample', 'Sample photo', '[', '{'])
      assert.ok(!story.includes(bad), `the filled-in doctor story still carries "${bad}"`);
    const p = await open(1440, 900, { file: '_test-doctor.html' });
    const info = await storyInfo(p);
    assert.ok(info.hasDoctor && info.end.includes('bridge__sign--dr'));
    const dr = info.imgs.filter(x => x.src === REAL);
    assert.equal(dr.length, DR_PHOTOS.length, 'eleven real doctor photos');
    assert.ok(dr.every(x => !x.sample && !x.tag), JSON.stringify(dr));
    for (const alt of ['Dr. Person holding up one Norolax plaster', 'Dr. Test Person, DACM, L.Ac.', 'Dr. Person with the eleven botanicals and a Norolax plaster'])
      assert.ok(dr.some(x => x.alt === alt), `the alt does not name the doctor: ${alt}`);
    for (const line of ['Dr. Test Person, DACM, L.Ac., has treated aching backs in Austin, Texas for 22 years. Then, at 40, his own lower back began to ache',
      'Dr. Person was born and raised in California, in a family from Guangdong.', 'So Dr. Person flew to the Miao mountains of Guizhou. Three weeks in the mountains',
      'Dr. Person with a Miao master healer in Guizhou, May 2026.', 'Dr. Person found the maker who still keeps the eleven botanicals whole.',
      'Home in Austin, Texas, with the old outside way', 'Licence: L.Ac., Texas, AC-0000'])
      assert.ok(info.text.includes(line), `did not fill in: ${line}`);
    assert.ok(info.note.startsWith('Dr. Person is a paid adviser to Norolax.'), info.note);
    await close(p);
  } finally {
    fs.rmSync(out, { force: true });
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test('story: step 6 tells the root problem, the root solution and the journey in acts; 7 why the usual fixes fall short; 8 the plaster; the past painted, with sources', async () => {
  const p = await open(1440, 900);
  const info = await p.evaluate(() => {
    const fig = f => ({ img: f.querySelector('img')?.getAttribute('src') || '', alt: f.querySelector('img')?.getAttribute('alt') || '', tag: f.querySelector('.ph__tag')?.textContent.trim() || '' });
    const s8 = document.querySelector('#secret');
    const txt = sel => [...document.querySelectorAll(sel)].map(x => x.textContent.replace(/\s+/g, ' ').trim());
    return {
      plate: fig(document.querySelector('#act-0 figure')),
      painted: [...document.querySelectorAll('#problem figure, #root figure')].filter(f => /\/pt-/.test(f.querySelector('img')?.getAttribute('src') || '')).map(fig),
      parts: [...s8.children].map(c => c.classList[c.classList.length - 1]),
      sayings: [...document.querySelectorAll('.saying')].map(x => [x.querySelector('[lang="zh-Hans"]')?.textContent.trim(), x.querySelector('b')?.textContent.trim()]),
      causes: txt('#root .cause__k'), routes: txt('#root .route__h'), why: txt('#root .route__why'),
      pains: txt('#problem .pains b'), toll: txt('#problem .toll__list li'), h6: txt('#problem h2')[0],
      loop: txt('#act-1 .loop__k'), loopEnd: txt('#act-1 .loop__end')[0], ask: txt('#act-2 .ask')[0],
      ways: txt('#problem .ways__list h4'), waysEnd: txt('#problem .ways__end')[0],
      gather: fig(document.querySelector('#act-5 .mount__ph')), shift: fig(document.querySelector('#act-7 .wide')),
      reveal: { h: txt('#secret .reveal h2, #secret .reveal h3')[0], img: s8.querySelector('.reveal img')?.getAttribute('src') || '', name: txt('#secret .reveal__name')[0] },
      herbs: txt('#herbs .herb__use'), cool: document.querySelectorAll('#herbs .cool__item').length,
      herbNote: txt('#herbs .note'), inStep10: !!document.querySelector('#plaster #herbs, #plaster .herbgrid'),
      history: [...document.querySelectorAll('#problem .age__line li')].map(li => (li.querySelector('.age__n')?.textContent || li.querySelector('.age__k').textContent).trim()),
      rares: txt('#act-5 .rare__en'), craft: document.querySelectorAll('#act-6 .craft__i').length,
      srcs: txt('#root .src, #problem .age .src, #problem .mount .src'),
      zh: [...document.querySelectorAll('.saying__cn, .cause__cn, .rare__cn, .reveal__cn, .herb__cn, .acts__cn, .story__cn')].every(x => x.closest('[lang="zh-Hans"]')),
      xs: [...document.querySelectorAll('#others .xs__card')].map(c => ({ k: c.querySelector('.xs__k').textContent.replace(/\s+/g, ' ').trim(),
        facts: [...c.querySelectorAll('.xs__facts b')].map(b => b.textContent.trim()), cap: c.querySelector('.xs__cap')?.textContent.trim() })),
      h9: txt('#others h2')[0], cmp: txt('#others .cmp tbody th'), label: txt('#plaster .layer__label')[0] || '',
      patch: [6, 7, 8, 9, 10, 11, 13, 14].map(n => document.querySelector(`[data-section^="${String(n).padStart(2, '0')}-"]`)?.textContent || '').join(' ').replace(/\s+/g, ' '),
    };
  });
  assert.deepEqual(p.errors, []);
  // act 0: the root problem itself, no figure in pain (v8): the anatomical plate, tagged Illustration; the body, then the life
  assert.match(info.plate.img, /\/pb-back-\d+\.webp$/, 'act 0 must show the root problem plate, not a person in pain');
  assert.equal(info.plate.tag, 'Illustration');
  assert.match(info.plate.alt, /^An anatomical drawing of the lower back/);
  assert.match(info.h6, /\?$/, 'step 6 asks its question');
  assert.deepEqual(info.pains, ['The morning.', 'The drive.', 'The grandkids.', 'The night.']);
  assert.equal(info.toll.length, 5, 'what it takes from you: five lines');
  // act 1: the root problem, a circle; act 2: the question; act 3: the root solution, the outside way
  assert.deepEqual(info.loop, ['TIGHT', 'STIFF', 'GUARDED', 'STUCK']);
  assert.match(info.loopEnd, /^That is the root problem: one spot, tight and tired, all day long\./);
  assert.equal(info.ask, 'What did they know that we had forgotten?');
  assert.equal(info.ways.length, 3, 'three ways the outside way meets the root');
  assert.match(info.waysEnd, /^One spot, all day\. The root solution for the root problem\./);
  // act 5: how hard the herbs are to reach; act 7: the shift, the old paste and the plaster in its real shape
  assert.match(info.gather.img, /\/st-gather-\d+\.webp$/);
  assert.equal(info.gather.tag, 'Dramatization · Model');
  assert.match(info.shift.img, /\/st-then-now-\d+\.webp$/);
  assert.match(info.shift.alt, /a wide indigo cloud with scalloped edges/, 'act 7 shows the plaster in its real shape: say so');
  // the past is painted: every pt-* picture in steps 6 and 7 is tagged Illustration; no "Model" tag
  // v9: act 5 opens on a photograph of the old way of gathering (st-gather, Dramatization · Model) in place of the pt-gather painting
  assert.equal(info.painted.length, 9, 'the number of paintings in steps 6 and 7 changed');
  for (const f of info.painted) {
    assert.equal(f.tag, 'Illustration', `a painting without its Illustration tag: ${f.img}`);
    assert.match(f.alt, /^A classical (Chinese|channel)/, `a painting whose alt does not say what it is: ${f.img}`);
  }
  // step 7: why what you tried cannot reach it, then the outside way
  assert.deepEqual(info.causes, ['LONG SITTING', 'COLD AND DAMP', 'STRAIN']);
  assert.deepEqual(info.routes, ['A PILL · THE LONG WAY ROUND', 'A HEATING PAD · TIED TO A CHAIR', 'A THIN DRUGSTORE PATCH · HALF A DAY', 'THE OUTSIDE WAY · ON THE SPOT']);
  assert.equal(info.why.length, 4);
  assert.ok(/8 to 12 hours/.test(info.why[2]) && /typically/.test(info.why[2]), 'the drugstore patch wear time is what its label typically says, nothing more');
  // step 8: the answer (the plaster), the eleven botanicals as tradition, why the outside way works; the story moved to step 6
  assert.deepEqual(info.parts, ['reveal', 'herbs', 'why']);
  assert.match(info.reveal.img, /\/nx-still-duo-\d+\.webp$/, '8a opens on the plaster itself');
  assert.equal(info.reveal.h, 'A gāoyào: the old outside way, made to wear.');
  assert.match(info.reveal.name, /gāoyào · the Chinese herbal plaster\. Not a patch\./);
  assert.ok(!info.inStep10, 'the eleven botanicals stay in step 8');
  assert.equal(info.herbs.length, 8, 'eight herbs, each with its tradition');
  for (const h of info.herbs) assert.match(h, /^In (Chinese|Miao folk|the folk) medicine|^In the folk medicine of southern China/, `a herb line is not told as tradition: ${h}`);
  assert.equal(info.cool, 3);
  assert.ok(info.herbNote.some(n => n.startsWith('In the US, camphor and menthol are the active ingredients.')), 'the US actives line');
  assert.ok(info.herbNote.some(n => /told as tradition/.test(n) && /not a claim/.test(n)), 'the tradition note');
  assert.deepEqual(info.sayings.map(x => x[0].replace(/\s/g, '')), ['外治之理即内治之理', '千年苗医万年苗药', '通则不痛痛则不通']);
  assert.ok(info.sayings.every(x => /^".+"$/.test(x[1])), 'a saying without its English in quotes');
  assert.deepEqual(info.history, ['3,000+', '2,000+', '1864', '2008', 'TODAY']);
  assert.deepEqual(info.rares, ['Notoginseng', 'Eucommia bark', "Dragon's blood"]);
  assert.equal(info.craft, 3);
  assert.equal(info.srcs.length, 3, 'step 7, the history and the mountain each end with their sources');
  assert.ok(info.srcs.every(t => /^(Sources:|The lines in quotes are from)/.test(t)), 'a sources line lost its lead');
  assert.ok(info.zh, 'Chinese text not tagged zh-Hans');
  // step 9: not a patch, a gāoyào: the cross-section, what is inside one plaster, the table
  assert.match(info.h9, /\?$/, 'step 9 asks its question');
  assert.equal(info.xs.length, 2);
  assert.match(info.xs[0].k, /^A THIN DRUGSTORE PATCH$/);
  assert.match(info.xs[1].k, /THE 24-HOUR HERB LAYER/);
  assert.deepEqual(info.xs[1].facts, ['11', '3', 'Qiandongnan', '17 × 25 cm', 'Up to 24 h']);
  assert.ok(info.xs.every(x => x.cap === 'Illustration, not to scale.'), 'the cross-section is a drawing: say so');
  assert.deepEqual(info.cmp, ['What is in it', 'How long one lasts', 'Nothing to swallow', 'No power or reheating', 'Wear it while you move', 'Covers the whole lower back', 'A tradition behind it']);
  assert.match(info.label, /Camphor and menthol are the active ingredients, for the temporary relief of minor aches and pains of muscles and joints\./, 'step 10 carries the label line');
  // never "patch" for ours (docs/08 v8): in steps 6 to 14 the word only names other products, or says ours is not one
  for (const m of info.patch.matchAll(/[^.]{0,40}\bpatch(es)?\b/gi))
    assert.match(m[0], /drugstore patch|not a patch/i, `"patch" used for our plaster: ...${m[0]}`);
  assert.ok(!/\b(deeper|faster|stronger) than\b/i.test(info.patch), 'a comparison claim we cannot test');
  await close(p);
});

// ================================================================= STRUCTURE
test('structure: steps in order, one h1, two CTAs, no other buy buttons or cart links', async () => {
  const p = await open(1440, 900);
  const s = await p.$$eval('[data-section]', els => els.map(e => e.dataset.section));
  assert.deepEqual(s, EXPECTED);
  assert.equal(await p.$$eval('h1', e => e.length), 1);
  assert.deepEqual(await p.$$eval('[data-cta]', e => e.map(x => x.dataset.cta)), ['primary', 'sticky']);
  const buyish = await p.$$eval('a, button, input[type=submit]', els => els
    .filter(e => /add to cart|claim my offer|buy now|order now|checkout|get yours|shop now/i.test(e.textContent || e.value || ''))
    .map(e => e.id || e.className));
  // v8: the sticky bar says "Claim my offer" too; it is the second of the two calls to action, and it only scrolls to step 5
  assert.deepEqual(buyish, ['atc', 'mf-btn sticky__btn'], 'only the step-5 button and the sticky bar may say buy');
  const cartLinks = await p.$$eval('a[href]', els => els.map(e => e.getAttribute('href')).filter(h => /\/cart|checkout/i.test(h)));
  assert.deepEqual(cartLinks, [], 'no links to the cart or checkout');
  assert.deepEqual(p.errors, []);
  await close(p);
});

// ================================================================= PACKS
test('packs: default pack checked in both selectors and shown on the button and sticky bar', async () => {
  const p = await open();
  assert.equal(await checked(p, 'packs-5'), DEFAULT.id);
  assert.equal(await checked(p, 'packs-16'), DEFAULT.id);
  assert.equal(await atcLabel(p), ATC(DEFAULT.price));
  assert.equal(await p.$eval('#sticky [data-bind="title"]', e => e.textContent), DEFAULT.title);
  assert.equal(await p.$eval('#sticky [data-bind="price"]', e => e.textContent), DEFAULT.price);
  assert.equal(await p.$$eval('.pack.is-on', e => e.length), 2);
  await close(p);
});

test('packs: choosing in step 5 updates step 16, the button, the sticky bar and the live region', async () => {
  const p = await open();
  const target = PACKS[PACKS.length - 1];
  const events = await p.evaluateHandle(() => { const a = []; document.addEventListener('nx:pack', e => a.push(e.detail.id)); return a; });
  await p.click(`#packs-5 .pack__radio[value="${target.id}"]`);
  assert.equal(await checked(p, 'packs-16'), target.id);
  assert.equal(await atcLabel(p), ATC(target.price));
  assert.equal(await p.$eval('#sticky [data-bind="title"]', e => e.textContent), target.title);
  assert.equal(await p.$eval('[data-bind-sr]', e => e.textContent), `${target.title}, ${target.price}`);
  assert.deepEqual(await p.$$eval('.pack.is-on .pack__radio', e => e.map(x => x.value)), [target.id, target.id]);
  assert.deepEqual(await events.jsonValue(), [target.id]);
  await close(p);
});

test('packs: choosing in step 16 updates step 5', async () => {
  const p = await open();
  const target = PACKS[0];
  await p.locator(`#packs-16 .pack__radio[value="${target.id}"]`).scrollIntoViewIfNeeded();
  await p.click(`#packs-16 .pack__radio[value="${target.id}"]`);
  assert.equal(await checked(p, 'packs-5'), target.id);
  assert.equal(await atcLabel(p), ATC(target.price));
  await close(p);
});

test('packs: arrow keys move the choice and stay in sync', async () => {
  const p = await open();
  await p.focus(`#packs-5 .pack__radio[value="${DEFAULT.id}"]`);
  await p.keyboard.press('ArrowRight');
  const next = PACKS[PACKS.findIndex(x => x.id === DEFAULT.id) + 1];
  assert.equal(await checked(p, 'packs-5'), next.id);
  assert.equal(await checked(p, 'packs-16'), next.id);
  assert.equal(await atcLabel(p), ATC(next.price));
  await close(p);
});

// ================================================================= PATCH STYLE
const styleOf = (p, sid) => p.$eval(`#styles-${sid} .style__radio:checked`, r => r.value);
test('styles: default style checked in both switches; a choice in step 5 or 16 syncs the other', async () => {
  const p = await open();
  assert.deepEqual(await p.$$eval('#styles-5 .style__name', e => e.map(x => x.textContent)), STYLES.map(x => x.name));
  assert.equal(await styleOf(p, '5'), STYLE0.id);
  assert.equal(await styleOf(p, '16'), STYLE0.id);
  const other = STYLES.find(x => x.id !== STYLE0.id);
  await p.click(`#styles-5 .style__radio[value="${other.id}"]`);
  assert.equal(await styleOf(p, '16'), other.id);
  assert.deepEqual(await p.$$eval('.style.is-on .style__radio', e => e.map(x => x.value)), [other.id, other.id]);
  assert.equal(await checked(p, 'packs-5'), DEFAULT.id, 'changing style must keep the pack');
  await p.locator(`#styles-16 .style__radio[value="${STYLE0.id}"]`).scrollIntoViewIfNeeded();
  await p.click(`#styles-16 .style__radio[value="${STYLE0.id}"]`);
  assert.equal(await styleOf(p, '5'), STYLE0.id);
  await p.focus(`#styles-5 .style__radio[value="${STYLE0.id}"]`);
  await p.keyboard.press('ArrowRight');
  assert.equal(await styleOf(p, '5'), other.id);
  assert.equal(await styleOf(p, '16'), other.id);
  await p.click('#atc');
  assert.equal(await p.evaluate(() => window.NX_LAST_ADD.style), other.id);
  await close(p);
});

test('styles (Shopify): a style re-points every card (variant, price, struck price, saving, per-day, sold out) and the cart', async () => {
  const [a, b] = STYLES;
  const ids = PACKS.map(x => x.id);
  const row = (base, soldLast) => Object.fromEntries(PACKS.map((x, i) => {
    const price = money(x.price) + base, was = x.was ? money(x.was) + base * x.n : null;
    return [x.id, { variant: (base ? 20 : 10) + i + 1, available: !(soldLast && i === PACKS.length - 1), price: `$${price}`,
      was: was ? `$${was}` : null, save: was ? `$${was - price}` : null, per: `$${(price / (x.n * 10)).toFixed(2)} a day` }];
  }));
  const table = [{ id: a.id, name: a.name, packs: row(0, false) }, { id: b.id, name: b.name, packs: row(6, true) }];
  const variants = Object.fromEntries(ids.map((id, i) => [id, 11 + i]));
  const p = await open(1440, 900, { init: `window.NX_SHOPIFY = ${JSON.stringify({ variants, styles: table, after_add: '/cart' })};` });
  let body = null;
  await p.route('**/cart/add.js', async r => { body = JSON.parse(r.request().postData()); await r.fulfill({ status: 200, contentType: 'application/json', body: '{"items":[]}' }); });
  await p.route('**/cart', r => r.fulfill({ status: 200, contentType: 'text/html', body: '<title>Cart</title>cart' }));
  const last = ids[ids.length - 1];
  await p.click(`#packs-5 .pack__radio[value="${last}"]`);
  await p.click(`#styles-5 .style__radio[value="${b.id}"]`);
  const cards = sid => p.$$eval(`#packs-${sid} .pack`, els => els.map(e => ({
    variant: e.querySelector('input').dataset.variant, disabled: e.querySelector('input').disabled,
    now: e.querySelector('.pack__now').textContent, per: e.querySelector('.pack__per').textContent,
    was: e.querySelector('.pack__was:not([hidden])')?.lastChild.textContent || null,
    save: e.querySelector('.pack__save:not([hidden])')?.textContent || null })));
  const want = Object.values(table[1].packs).map(x => ({ variant: String(x.variant), disabled: !x.available, now: x.price, per: x.per,
    was: x.was, save: x.was ? `Save ${Math.round((money(x.was) - money(x.price)) * 100 / money(x.was))}%` : null }));
  assert.deepEqual(await cards('5'), want);
  assert.deepEqual(await cards('16'), want);
  assert.equal(await checked(p, 'packs-5'), ids[0], 'a sold-out pack must hand the choice to the first one in stock');
  assert.equal(await atcLabel(p), ATC(table[1].packs[ids[0]].price));
  assert.equal(await p.$eval('.stack-v__total [data-bind="save"]', e => e.textContent), table[1].packs[ids[0]].save || '');
  await Promise.all([p.waitForURL('**/cart'), p.click('#atc')]);
  assert.deepEqual(body, { items: [{ id: table[1].packs[ids[0]].variant, quantity: 1 }] });
  await close(p);
});

test('offer: each card shows its bundle photo, the deal, the free boxes and the saving; step 16 follows the choice', async () => {
  const p = await open(1440, 900);
  for (const sid of ['5', '16']) {
    const got = await p.$$eval(`#packs-${sid} .pack`, els => els.map(e => ({
      id: e.dataset.pack, img: e.querySelector('.pack__img img').getAttribute('src'),
      deal: e.querySelector('.pack__deal')?.textContent || null, free: e.querySelector('.pack__free')?.textContent || null,
      save: e.querySelector('.pack__save')?.textContent || null })));
    assert.deepEqual(got, PACKS.map(x => ({ id: x.id, img: `assets/web/photo/${x.img}-240.webp`, deal: x.deal || null,
      free: x.free ? `+${x.free} free` : null, save: x.was ? `Save ${Math.round((money(x.was) - money(x.price)) * 100 / money(x.was))}%` : null })));
  }
  const art = () => p.$eval('[data-section="16-offer"] [data-bind-img]', i => ({ src: i.getAttribute('src'), alt: i.alt, srcset: i.srcset }));
  assert.equal((await art()).src, `assets/web/photo/${DEFAULT.img}-1200.webp`);
  const other = PACKS.find(x => x.id !== DEFAULT.id);
  await p.click(`#packs-5 .pack__radio[value="${other.id}"]`);
  const after = await art();
  assert.equal(after.src, `assets/web/photo/${other.img}-1200.webp`);
  assert.ok(after.srcset.split(',').every(x => x.includes(other.img)), after.srcset);
  assert.match(after.alt, new RegExp(`^${other.n} Norolax book box`));
  // the value stack: without the kit its total is the boxes at the single-box price, and the saving is the free boxes
  assert.equal(await p.$eval('[data-stack] [data-bind="boxval"]', e => e.textContent), other.was || other.price);
  assert.equal(await p.$eval('.stack-v__total [data-bind="total"]', e => e.textContent), other.was || '');
  assert.equal(await p.$eval('.stack-v__total [data-bind="save"]', e => e.textContent), other.was ? `$${money(other.was) - money(other.price)}` : '');
  assert.equal(await p.$$eval('.stack-v__gift', e => e.length), 0, 'gift rows in the stack while the kit is off');
  assert.equal(await p.$eval('.stack-v__total [data-bind="price"]', e => e.textContent), other.price);
  // every deal that says free is backed by a struck single-box price (FTC 16 CFR 251: the free box needs a real regular price)
  for (const x of PACKS.filter(y => y.free)) {
    assert.ok(x.was, `${x.id}: a free offer needs the single-box price`);
    assert.equal(money(x.was), money(CFG.offer.single_box_price) * x.n, `${x.id}: struck price must be ${x.n} single boxes`);
  }
  assert.deepEqual(p.errors, []);
  await close(p);
});

// v8: the Welcome Offer. The free Welcome Kit and the rating line are samples until real (toggles.welcome_kit, sample builds);
// the live page names the deal and the saving it can back, and nothing else.
const KIT = (CFG.offer.kit && CFG.offer.kit.gifts) || [];
const pctOf = x => x.was ? `${Math.round((money(x.was) - money(x.price)) * 100 / money(x.was))}%` : '';
test('offer (live): no Welcome Kit and no rating; the bar names the first free deal; the checks back every saving', async () => {
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  for (const bad of ['id="kit-5"', 'kit__g', 'class="rating', 'Welcome Kit', 'data-kit-', '1,284'])
    assert.ok(!live.includes(bad), `the live page carries a sample offer part: ${bad}`);
  const p = await open(390, 844);
  const first = PACKS.find(x => x.free);
  const bar = await p.$eval('.ann', e => e.textContent.replace(/\s+/g, ' ').trim());
  assert.ok(bar.startsWith('The Welcome Offer') && bar.includes(first.deal), `announcement bar: ${bar}`);
  assert.ok(!/button|href/.test(await p.$eval('.ann', e => e.innerHTML)), 'the announcement bar is text only');
  for (const sid of ['05-cta-offer', '16-offer'])
    assert.deepEqual(await p.$$eval(`[data-section="${sid}"] .buy__legend`, e => e.map(x => x.textContent)), ['CHOOSE YOUR PLASTER', 'CHOOSE YOUR WELCOME OFFER'], sid);
  assert.deepEqual(await p.$$eval('#packs-5 .pack', els => els.map(e => e.querySelector('.pack__flag')?.textContent || '')),
    CFG.offer.packs.map(x => x.flag || ''), 'the live flags come from config ("Most gifts" waits for the kit)');
  for (const f of CFG.offer.packs.map(x => x.flag).filter(Boolean)) assert.ok(!/most popular|best value|best seller/i.test(f), `a flag we cannot back: ${f}`);
  const checks = () => p.$$eval('.buy__checks li:not([hidden])', e => e.map(x => x.textContent.replace(/\s+/g, ' ').trim()));
  assert.deepEqual(await checks(), [`Save ${pctOf(DEFAULT)} vs single boxes`,
    `${CFG.guarantee.guarantee_name}: ${CFG.guarantee.guarantee_days} nights on your own back, or your money back`, CFG.offer.shipping_line]);
  await close(p);
});

test('offer (kit): the Welcome Kit lights up by pack (click, keys, step 16), with chips, a live sum and the value stack', async () => {
  const out = path.join(SITE, '_test-kit.html');
  const r = py(['tools/build_sections.py', '--on', 'sample', '--out', out]);
  assert.equal(r.code, 0, r.out);
  try {
    const p = await open(1440, 900, { file: '_test-kit.html' });
    const val = g => money(g.value), plus = gs => gs.some(g => String(g.value).includes('+')) ? '+' : '';
    const mine = n => KIT.filter(g => n >= g.unlock_boxes);
    const usd = v => `$${v.toLocaleString('en-US')}`;
    const state = () => p.evaluate(() => {
      const T = e => (e?.textContent || '').replace(/\s+/g, ' ').trim();
      return {
        tiles: [...document.querySelectorAll('#kit-5 .kit__g')].map(g => ({ name: T(g.querySelector('.kit__name')), on: g.classList.contains('is-on'),
          lock: T(g.querySelector('.kit__lock')), tag: T(g.querySelector('.kit__tag')), val: T(g.querySelector('.kit__val s')) })),
        sum: T(document.querySelector('[data-kit-sum]')), now: T(document.querySelector('[data-kit-now]')),
        chips: Object.fromEntries([...document.querySelectorAll('#packs-5 .pack')].map(c => [c.dataset.pack, [...c.querySelectorAll('.pack__gift')].map(T)])),
        stack: [...document.querySelectorAll('[data-stack] .stack-v__gift')].map(T),
        total: T(document.querySelector('.stack-v__total [data-bind="total"]')), save: T(document.querySelector('.stack-v__total [data-bind="save"]')),
        flag6: T(document.querySelector('#packs-5 .pack:last-child .pack__flag')) };
    });
    const expect = async (x, how) => {
      const st = await state(), gs = mine(x.n);
      assert.deepEqual(st.tiles.map(t => t.on), KIT.map(g => x.n >= g.unlock_boxes), `${how}: lit tiles`);
      assert.deepEqual(st.tiles.map(t => t.lock), KIT.map(g => x.n >= g.unlock_boxes ? '' : `With ${g.unlock_boxes} boxes`), `${how}: lock labels`);
      const worth = `${usd(gs.reduce((a, g) => a + val(g), 0))}${plus(gs)}`;
      assert.equal(st.sum, `With this offer: ${gs.length} free gift${gs.length > 1 ? 's' : ''} worth ${worth}`, `${how}: the live sum`);
      assert.equal(st.now, `${gs.length} free gift${gs.length > 1 ? 's' : ''} worth ${worth}`, `${how}: the check under the button`);
      assert.deepEqual(st.stack, gs.map(g => `Free gift: ${g.name} ${g.value}`), `${how}: step 16 gift rows`);
      const total = money(x.was) + gs.reduce((a, g) => a + val(g), 0);
      assert.equal(st.total, `${usd(total)}${plus(gs)}`, `${how}: value stack total`);
      assert.equal(st.save, `${usd(total - money(x.price))}${plus(gs)}`, `${how}: value stack saving`);
      assert.equal(await atcLabel(p), ATC(x.price), `${how}: button`);
      assert.equal(await p.$eval('[data-bind="pct"]', e => e.textContent), pctOf(x), `${how}: the percentage check`);
    };
    const st0 = await state();
    assert.deepEqual(st0.tiles.map(t => t.name), KIT.map(g => g.name));
    assert.deepEqual(st0.tiles.map(t => t.val), KIT.map(g => g.value));
    assert.ok(st0.tiles.every(t => t.tag === 'Illustration'), 'every gift picture is tagged Illustration until real photos exist');
    assert.deepEqual(st0.chips, Object.fromEntries(PACKS.map(x => [x.id, mine(x.n).map(g => g.short)])), 'each card lists its own gifts');
    assert.equal(st0.flag6, CFG.offer.packs[CFG.offer.packs.length - 1].kit_flag || CFG.offer.packs[CFG.offer.packs.length - 1].flag);
    const all = KIT.reduce((a, g) => a + val(g), 0);
    assert.equal(await p.$eval('[data-kit-worth]', e => e.textContent), usd(all), 'the kit total is computed from the gift values');
    assert.deepEqual(await p.$eval('#kit-5', k => ({ role: k.getAttribute('role'), label: document.getElementById(k.getAttribute('aria-labelledby'))?.textContent.trim(),
      live: k.querySelector('[data-kit-sum]').getAttribute('aria-live') })), { role: 'group', label: `YOUR FREE WELCOME KIT Worth up to ${usd(all)}`, live: 'polite' });
    await expect(DEFAULT, 'default');
    await p.focus(`#packs-5 .pack__radio[value="${DEFAULT.id}"]`);
    await p.keyboard.press('ArrowRight');
    await expect(PACKS[PACKS.indexOf(DEFAULT) + 1], 'arrow key');
    const small = PACKS[0];
    await p.locator(`#packs-16 .pack__radio[value="${small.id}"]`).scrollIntoViewIfNeeded();
    await p.click(`#packs-16 .pack__radio[value="${small.id}"]`);
    await expect(small, 'step 16');
    // the sample rating line sits above the title, tagged, only here
    const rating = await p.$eval('.rating', e => ({ text: e.textContent.replace(/\s+/g, ' ').trim(), tag: e.querySelector('.rating__tag')?.textContent,
      before: !!(e.compareDocumentPosition(document.querySelector('h1')) & Node.DOCUMENT_POSITION_FOLLOWING) }));
    assert.equal(rating.tag, 'Sample');
    assert.ok(rating.before, 'the rating line sits above the title');
    assert.ok(/4\.8/.test(rating.text), rating.text);
    assert.ok((await p.$eval('.ann', e => e.textContent)).includes('+ a free Welcome Kit'));
    assert.deepEqual(p.failed, []);
    assert.deepEqual(p.errors, []);
    await close(p);
    const q = py(['tools/qa_check.py', out, '--on', 'sample']);
    assert.ok(!/ERROR (banned|CTAs|section order|\d+ (em|en) dash)/.test(q.out), q.out);
  } finally {
    fs.rmSync(out, { force: true });
  }
});

// ================================================================= CART
test('cart (prototype): Add to cart confirms the pack on screen without leaving the page', async () => {
  const p = await open();
  await p.click('#atc');
  assert.equal(await p.$eval('#buy-note', e => e.textContent), `Prototype: ${STYLE0.name}, ${DEFAULT.title} (${DEFAULT.price}) would go to the cart.`);
  assert.equal(await p.evaluate(() => window.NX_LAST_ADD && window.NX_LAST_ADD.id), DEFAULT.id);
  assert.ok(await p.$eval('#buy-note', e => e.getAttribute('aria-live') === 'polite' || e.getAttribute('role') === 'status'), '#buy-note must be a live region');
  assert.equal(new URL(p.url()).pathname, '/index.html');
  await close(p);
});

test('cart (Shopify): posts the chosen variant to /cart/add.js, then goes to the cart', async () => {
  const variants = Object.fromEntries(PACKS.map((x, i) => [x.id, 4000 + i]));
  const p = await open(390, 844, { init: `window.NX_SHOPIFY = ${JSON.stringify({ variants, after_add: '/cart' })};` });
  let body = null;
  await p.route('**/cart/add.js', async r => { body = JSON.parse(r.request().postData()); await r.fulfill({ status: 200, contentType: 'application/json', body: '{"items":[]}' }); });
  await p.route('**/cart', r => r.fulfill({ status: 200, contentType: 'text/html', body: '<title>Cart</title>cart' }));
  const target = PACKS[PACKS.length - 1];
  await p.click(`#packs-5 .pack__radio[value="${target.id}"]`);
  await Promise.all([p.waitForURL('**/cart'), p.click('#atc')]);
  assert.deepEqual(body, { items: [{ id: variants[target.id], quantity: 1 }] });
  await close(p);
});

test('cart (Shopify): a failed add re-enables the button and explains', async () => {
  const p = await open(390, 844, { init: `window.NX_SHOPIFY = ${JSON.stringify({ variants: Object.fromEntries(PACKS.map((x, i) => [x.id, i + 1])) })};` });
  await p.route('**/cart/add.js', r => r.fulfill({ status: 422, contentType: 'application/json', body: '{"description":"sold out"}' }));
  await p.click('#atc');
  await p.waitForFunction(() => /Something went wrong/.test(document.querySelector('#buy-note').textContent));
  assert.equal(await p.$eval('#atc', b => b.disabled), false);
  assert.equal(await p.$eval('#atc', b => b.getAttribute('aria-busy')), null);
  assert.equal(new URL(p.url()).pathname, '/index.html');
  await close(p);
});

// ================================================================= STICKY BAR
for (const [w, h] of [[390, 844], [1440, 900]]) {
  test(`sticky bar ${w}px: hidden on load, shown past Add to cart, hidden while it is visible, returns to step 5`, async () => {
    const p = await open(w, h);
    await p.waitForTimeout(150);
    let s = await stickyState(p);
    assert.deepEqual(s, { shown: false, inert: true, aria: 'true', vis: 'hidden', body: false }, 'on load');
    // inert: the hidden button cannot take focus
    await p.$eval('[data-cta="sticky"]', b => b.focus());
    assert.equal(await p.evaluate(() => document.activeElement && document.activeElement.dataset.cta), undefined);

    await scrollAtc(p, 'partly');
    assert.equal((await stickyState(p)).shown, false, 'Add to cart partly visible');
    await scrollAtc(p, 'above');
    s = await stickyState(p);
    assert.deepEqual(s, { shown: true, inert: false, aria: 'false', vis: 'visible', body: true }, 'past Add to cart');
    await scrollAtc(p, 'partly');
    assert.equal((await stickyState(p)).shown, false, 'back over Add to cart');

    // far down the page, then use the sticky button
    await p.evaluate(() => window.scrollTo(0, document.querySelector('[data-section="19-faq"]').getBoundingClientRect().top + scrollY));
    await p.waitForTimeout(250);
    assert.equal((await stickyState(p)).shown, true, 'at the FAQ');
    const bar = await p.$eval('#sticky', e => e.getBoundingClientRect().height);
    assert.ok(bar >= 56 && bar <= 140, `sticky height ${bar}`);
    await p.click('[data-cta="sticky"]');
    await p.waitForFunction(() => document.activeElement && document.activeElement.matches('#packs-5 .pack__radio:checked'));
    const atc = await p.$eval('#atc', b => { const r = b.getBoundingClientRect(); return { top: r.top, bottom: r.bottom }; });
    assert.ok(atc.top >= 0 && atc.bottom <= h, `Add to cart on screen after the sticky button (${JSON.stringify(atc)})`);
    await p.waitForTimeout(250);
    assert.equal((await stickyState(p)).shown, false, 'hidden again once Add to cart is visible');
    assert.deepEqual(p.errors, []);
    await close(p);
  });
}

// ================================================================= GALLERY
const SLIDES = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets', 'photo', 'slides.json'), 'utf8')).slides;
// the live gallery, in order: in action, the six story slides (not the SAMPLE reviews slide), then the photos
const GAL_LIVE = ['nx-use-peel', 'sl-product', 'sl-benefits', 'sl-history', 'sl-story', 'sl-compare', 'sl-offer', 'nx-still-duo', 'nx-macro-layer', 'nx-model-neck', 'nx-model-knee', 'nx-model-nurse', 'nx-model-couple'];
const galState = p => p.evaluate(() => {
  const m = document.querySelector('.gal__main');
  return { src: document.querySelector('#gal-img').getAttribute('src'), alt: document.querySelector('#gal-img').alt,
    contain: m.classList.contains('is-contain'), slide: m.classList.contains('is-slide'), sample: m.classList.contains('is-sample'),
    modelShown: getComputedStyle(document.querySelector('.gal__model')).display !== 'none',
    chip: getComputedStyle(document.querySelector('.gal__chip')).display !== 'none', age: getComputedStyle(document.querySelector('.gal__age')).display !== 'none',
    count: document.querySelector('.gal__count').textContent, countShown: getComputedStyle(document.querySelector('.gal__count')).display !== 'none',
    on: [...document.querySelectorAll('.gal__thumb')].findIndex(b => b.getAttribute('aria-pressed') === 'true'),
    pressed: [...document.querySelectorAll('.gal__thumb')].map(b => b.getAttribute('aria-pressed')) };
});
test('gallery: thumbnails swap image, alt, fit, the Model label, the slide state and pressed state', async () => {
  const p = await open(1440, 900);
  const thumbs = await p.$$('.gal__thumb');
  assert.deepEqual(await p.$$eval('.gal__thumb', t => t.map(b => b.dataset.src.replace(/^assets\/web\/photo\//, '').replace(/-1200\.webp$/, ''))), GAL_LIVE,
    'the live gallery: in action, six story slides, four photos');
  for (const [i, t] of thumbs.entries()) {
    await t.click();
    const d = await t.evaluate(b => ({ src: b.dataset.src, alt: b.dataset.alt, fit: b.dataset.fit, model: b.dataset.model === '1', slide: b.dataset.slide === '1',
      tag: !!b.querySelector('.gal__tag'), sample: b.dataset.sample === '1' }));
    const st = await galState(p);
    assert.equal(st.src, d.src);
    assert.equal(st.alt, d.alt);
    assert.equal(st.contain, d.fit === 'contain');
    assert.equal(st.modelShown, d.model, `"Model" shows on the main image exactly when a person is in it (thumb ${i + 1})`);
    assert.equal(d.tag, d.model, `thumb ${i + 1} carries the Model tag exactly when a person is in it`);
    assert.equal(st.slide, d.slide, `the slide state follows the thumb (thumb ${i + 1})`);
    assert.ok(!d.sample && !st.sample, 'a SAMPLE frame on the live page');
    if (d.slide) assert.ok(!st.chip && !st.age, `no chip or seal badge over a story slide (thumb ${i + 1})`);
    assert.deepEqual(st.pressed, thumbs.map((_, j) => String(j === i)));
    if (i > 0) assert.ok(st.countShown && st.count === `${i + 1} / ${thumbs.length}`, `the counter says ${st.count}`);
    const animOn = await p.$eval('.gal__main', m => m.classList.contains('is-anim'));
    const wantAnim = await t.evaluate(b => b.dataset.anim === '1');
    assert.equal(animOn, wantAnim, `peel, press, wear plays only on the "in action" thumb (thumb ${i + 1})`);
  }
  await thumbs[0].click();
  assert.match(await p.$eval('#gal-img', i => i.currentSrc), /nx-use-peel-(480|800|1200|1600)\.webp$/);
  assert.ok(await p.$eval('.gal__main', m => m.classList.contains('is-anim')), 'back on the first thumb, the animation returns');
  assert.deepEqual(p.errors, []);
  await close(p);
});
test('gallery: a square image and square thumbs at every width; from 1024 the thumbs are a rail beside the image that scrolls itself', async () => {
  for (const [w, h] of [[360, 740], [390, 844], [768, 1024], [1024, 768], [1280, 800], [1366, 768], [1440, 900]]) {
    const p = await open(w, h);
    const g = await p.evaluate(() => {
      const box = e => e.getBoundingClientRect();
      const m = box(document.querySelector('.gal__main')), s = box(document.querySelector('.gal__thumbs')), f = box(document.querySelector('.gal__thumb'));
      return { main: [m.width, m.height], thumbs: [...document.querySelectorAll('.gal__thumb')].map(b => [box(b).width, box(b).height]),
        rail: s.height > s.width, top: f.top - m.top, left: f.left - m.left, gap: m.left - f.right, docW: document.documentElement.scrollWidth };
    });
    assert.ok(Math.abs(g.main[0] - g.main[1]) < 1, `${w}x${h}: the image is square ${g.main}`);
    assert.ok(g.thumbs.every(([a, b]) => Math.abs(a - b) < 1 && a >= 44), `${w}x${h}: every thumb is square and at least 44 px ${JSON.stringify(g.thumbs)}`);
    if (w >= 1024) {
      assert.ok(g.rail && Math.abs(g.top) < 1 && g.gap > 0, `${w}x${h}: the thumbs are a rail left of the image, the first one level with its top ${JSON.stringify(g)}`);
    } else {
      assert.ok(!g.rail && Math.abs(g.left) < 1, `${w}x${h}: the thumbs are a row under the image, the first one level with its left edge ${JSON.stringify(g)}`);
    }
    assert.equal(g.docW, w);
    await close(p);
  }
  const p = await open(1440, 900);
  const y0 = await p.evaluate(() => scrollY);
  await p.hover('.gal__main');
  await p.click('.gal__nav--prev');                     // round to the last frame, far down the rail
  await p.waitForTimeout(400);
  const r = await p.evaluate(() => {
    const s = document.querySelector('.gal__thumbs'), t = document.querySelector('.gal__thumb[aria-pressed="true"]');
    const a = s.getBoundingClientRect(), b = t.getBoundingClientRect();
    return { last: t === document.querySelector('.gal__thumb:last-child'), down: s.scrollTop, inView: b.top >= a.top - 1 && b.bottom <= a.bottom + 1, y: scrollY };
  });
  assert.ok(r.last && r.down > 0 && r.inView, `the chosen thumb scrolls into view in the rail: ${JSON.stringify(r)}`);
  assert.equal(r.y, y0, 'the rail scrolls inside itself, never the page');
  assert.deepEqual(p.errors, []);
  await close(p);
});
test('gallery: arrows, a swipe and the arrow keys walk every frame; the strip follows; the page never jumps', async () => {
  const p = await open(1440, 900);
  const n = GAL_LIVE.length;
  assert.equal(await p.$eval('.gal__nav--next', b => getComputedStyle(b).opacity), '0', 'the arrows wait for a hover or a focus, off the slide words');
  await p.hover('.gal__main');
  await p.waitForTimeout(300);
  assert.equal(await p.$eval('.gal__nav--next', b => getComputedStyle(b).opacity), '1', 'the arrows show on hover');
  await p.click('.gal__nav--next');
  assert.equal((await galState(p)).on, 1);
  await p.click('.gal__nav--prev');
  await p.click('.gal__nav--prev');
  assert.equal((await galState(p)).on, n - 1, 'previous from the first frame goes round to the last');
  await p.click('.gal__nav--next');
  assert.equal((await galState(p)).on, 0, 'next from the last frame goes round to the first');
  for (const lab of await p.$$eval('.gal__nav', b => b.map(x => x.getAttribute('aria-label')))) assert.match(lab, /^(Previous|Next) image$/);
  // keys: from a focused thumb, right and left move the choice and the focus
  await p.focus('.gal__thumb');
  await p.keyboard.press('ArrowRight');
  await p.keyboard.press('ArrowRight');
  assert.equal((await galState(p)).on, 2);
  assert.equal(await p.evaluate(() => [...document.querySelectorAll('.gal__thumb')].indexOf(document.activeElement)), 2, 'the focus follows the choice');
  await p.keyboard.press('ArrowLeft');
  assert.equal((await galState(p)).on, 1);
  await close(p);
  // a phone: a sideways swipe on the image moves one frame; a mostly vertical drag does nothing; the strip scrolls, the page does not
  const q = await open(390, 844, { hasTouch: true, isMobile: true });
  const swipe = (dx, dy) => q.evaluate(([dx, dy]) => {
    const m = document.querySelector('.gal__main');
    const r = m.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    const ev = (type, cx, cy) => m.dispatchEvent(new PointerEvent(type, { pointerType: 'touch', clientX: cx, clientY: cy, bubbles: true, isPrimary: true }));
    ev('pointerdown', x, y); ev('pointerup', x + dx, y + dy);
  }, [dx, dy]);
  assert.equal(await q.$eval('.gal__nav--next', b => getComputedStyle(b).display), 'none', 'no arrows on a touch screen: swipe');
  assert.equal(await q.$eval('.gal__main', m => getComputedStyle(m).touchAction), 'pan-y', 'the page still scrolls up and down over the image');
  await swipe(-120, 10);
  assert.equal((await galState(q)).on, 1, 'a swipe to the left shows the next frame');
  await swipe(110, -8);
  assert.equal((await galState(q)).on, 0, 'a swipe to the right shows the previous frame');
  await swipe(-30, 0);
  await swipe(-60, 120);
  assert.equal((await galState(q)).on, 0, 'a short or mostly vertical drag does not move the gallery');
  const y0 = await q.evaluate(() => scrollY);
  for (let i = 0; i < n - 1; i++) await swipe(-120, 0);
  await q.waitForTimeout(400);
  const strip = await q.evaluate(() => {
    const s = document.querySelector('.gal__thumbs'), t = document.querySelector('.gal__thumb[aria-pressed="true"]');
    const a = s.getBoundingClientRect(), b = t.getBoundingClientRect();
    return { on: [...document.querySelectorAll('.gal__thumb')].indexOf(t), left: s.scrollLeft, inView: b.left >= a.left - 1 && b.right <= a.right + 1,
      overflow: s.scrollWidth > s.clientWidth, y: scrollY, docW: document.documentElement.scrollWidth };
  });
  assert.equal(strip.on, n - 1);
  assert.ok(strip.overflow && strip.left > 0 && strip.inView, `the chosen thumb scrolls into view in the strip: ${JSON.stringify(strip)}`);
  assert.equal(strip.y, y0, 'choosing a frame never scrolls the page');
  assert.equal(strip.docW, 390, 'the strip scrolls inside itself, never the page');
  assert.deepEqual(q.errors, []);
  await close(q);
});
test('slides: square, every word in the alt text, only page words, prices from config; SAMPLE frames only in review builds', async () => {
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  const crypto = await import('node:crypto');
  const G = CFG.guarantee;
  const key = JSON.stringify(CFG.offer.packs.map(p => [p.id, p.deal, p.price, p.compare_at, p.boxes, p.plasters, p.free_boxes]).concat([[CFG.offer.shipping_line, G.guarantee_name, G.guarantee_days]]));
  const hash = crypto.createHash('sha1').update(key).digest('hex').slice(0, 12);
  assert.deepEqual(SLIDES.map(x => x.id), ['sl-product', 'sl-benefits', 'sl-history', 'sl-story', 'sl-compare', 'sl-reviews', 'sl-offer']);
  for (const sl of SLIDES) {
    for (const w of [240, 480, 800, 1200, 1600]) assert.ok(fs.existsSync(path.join(ROOT, 'assets', 'web', 'photo', `${sl.id}-${w}.webp`)), `${sl.id}-${w}.webp missing: npm run slides`);
    const src = path.join(ROOT, 'assets', 'photo', 'src', `${sl.id}.jpg`);
    const jpg = fs.readFileSync(src);
    let i = 2, size = null;                                         // the JPEG frame header gives the size
    while (i < jpg.length) { const m = jpg[i + 1], len = jpg.readUInt16BE(i + 2); if (m >= 0xc0 && m <= 0xc2) { size = [jpg.readUInt16BE(i + 7), jpg.readUInt16BE(i + 5)]; break; } i += 2 + len; }
    assert.deepEqual(size, [1600, 1600], `${sl.id} is not a 1600 px square`);
    if (sl.config) assert.equal(sl.config, hash, `${sl.id} was drawn from other prices or another guarantee: run npm run slides`);
    assert.ok(!/[–—]/.test(sl.alt), `a dash on ${sl.id}`);
    for (const re of BANNED) assert.ok(!re.test(sl.alt), `banned word on ${sl.id}: ${re}`);
    assert.ok(!/FDA|approved|clinically/i.test(sl.alt), `a regulatory claim on ${sl.id}`);
    const enc = sl.alt.replace(/&/g, '&amp;').replace(/"/g, '&quot;');
    if (sl.sample) {
      assert.ok(sl.alt.startsWith('SAMPLE') && /Sample layout/.test(sl.alt) && /Sample photo/.test(sl.alt), `${sl.id} is a sample: stamped, its photo tagged, and it says so`);
      assert.ok(!live.includes(sl.id), `the SAMPLE slide ${sl.id} is on the live page`);
    } else {
      assert.ok(live.includes(`data-alt="${enc}"`), `the live gallery's alt for ${sl.id} is not every word on the slide (slides.json)`);
      assert.ok(!/\[/.test(sl.alt), `a [bracket] on the live slide ${sl.id}`);
    }
  }
  const offer = SLIDES.find(x => x.id === 'sl-offer').alt;
  for (const pk of CFG.offer.packs) for (const v of [pk.deal, pk.price, `as single boxes ${pk.compare_at}`, `${pk.boxes} book boxes, ${pk.plasters} plasters`])
    assert.ok(offer.includes(v), `the offer slide does not say "${v}"`);
  assert.ok(!/best value|best deal|save the most/i.test(offer), 'the offer slide ranks the packs');
  // every slide line comes from the page (the words, not new claims): each sentence of a live slide is on the page or is a label
  const text = live.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&#x27;|&#39;/g, "'").replace(/\s+/g, ' ');
  for (const line of ['One thick herbal layer, worn right on the ache.', 'Cool first, then a gentle warmth.', 'Wear it all day. Sleep in it.', 'On the spot, not through your stomach.',
    'Older than any pill in your cabinet.', 'Miao medicine is believed to reach back at least 3,000 years.', 'from the outside, right on the spot', 'Never written down. Handed down.', 'master to apprentice',
    'The old way, made new.', 'The formula, kept whole, in a modern plaster made in Qiandongnan.', 'Relief you wear, not swallow.', 'Why buy one box when the second is free?'])
    assert.ok(text.toLowerCase().includes(line.replace(/\.$/, '').toLowerCase()), `a slide line is not on the page: ${line}`);
  // the review build: the SAMPLE reviews slide and the doctor stand-in join the strip, tagged and stamped
  const r = py(['tools/build_sections.py', '--on', 'certificates', '--on', 'sample', '--on', 'reviews_wall', '--out', 'site/preview-samples.html']);
  assert.equal(r.code, 0, r.out);
  const q = py(['tools/qa_check.py', 'site/preview-samples.html', '--on', 'certificates', '--on', 'sample', '--on', 'reviews_wall']);
  assert.match(q.out, /^0 error\(s\)/m, q.out);
  const p = await open(1440, 900, { file: 'preview-samples.html' });
  const g = await p.$$eval('.gal__thumb', t => t.map(b => ({ id: b.dataset.src.replace(/^assets\/web\/photo\//, '').replace(/-1200\.webp$/, ''), sample: b.dataset.sample === '1',
    tag: b.querySelector('.gal__tag')?.textContent || '' })));
  // the doctor holding the plaster is frame 2, right after the plaster in action; the reviews slide sits before the offer
  assert.deepEqual(g.map(x => x.id), [GAL_LIVE[0], 'sample-dr-hold', ...GAL_LIVE.slice(1, 6), 'sl-reviews', ...GAL_LIVE.slice(6)]);
  assert.deepEqual(g.filter(x => x.sample).map(x => x.id), ['sample-dr-hold', 'sl-reviews']);
  assert.equal(g.find(x => x.id === 'sample-dr-hold').tag, 'Sample', 'the doctor stand-in thumb says Sample');
  await p.click('.gal__thumb[data-src*="sample-dr-hold"]');
  const st = await galState(p);
  assert.ok(st.sample && /^Sample photo, an AI stand-in for the real doctor/.test(st.alt), 'the doctor stand-in says SAMPLE on the main image and in its alt');
  assert.equal(await p.$eval('.gal__sample', e => getComputedStyle(e).display), 'block');
  assert.deepEqual(p.errors, []);
  await close(p);
});
test('samples: the paperwork gallery and the review wall are SAMPLE layouts in the review build, absent from the live page', async () => {
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  for (const bad of ['class="docs"', 'doc__stamp', 'doc__open', 'sample-cert-', 'rev__stamp', 'revs__sum', 'class="rvw', 'sample-rv-', 'Sample layout', 'Sample document', 'data-sample'])
    assert.ok(!live.includes(bad), `the live page carries a sample: ${bad}`);
  assert.ok(!/FDA approved|approved by the FDA/i.test(live));
  const p = await open(1440, 900, { file: 'preview-samples.html' });
  const info = await p.evaluate(() => {
    const T = e => (e?.textContent || '').replace(/\s+/g, ' ').trim(), d = document.querySelector('.docs');
    return {
      docs: d ? [...d.querySelectorAll('.doc')].map(x => ({ k: T(x.querySelector('.doc__k')), stamp: !!x.querySelector('.doc__stamp'),
        img: x.querySelector('.doc__open img')?.getAttribute('src') || '', alt: x.querySelector('.doc__open img')?.alt || '',
        big: x.querySelector('.doc__open')?.dataset.src || '', tag: T(x.querySelector('.doc__open .ph__tag')), text: T(x) })) : [],
      fac: T(d?.querySelector('.docs__fac')), fine: T(d?.querySelector('.docs__fine')),
      sum: T(document.querySelector('.rvw__sum')), avg: T(document.querySelector('.rvw__avg')),
      bars: [...document.querySelectorAll('.rvw__bars li b')].map(b => +b.textContent.replace(/,/g, '')),
      cards: [...document.querySelectorAll('#rvw .rvc')].map(c => ({ stamp: !!c.querySelector('.rev__stamp'), img: c.querySelector('img')?.getAttribute('src') || '',
        alt: c.querySelector('img')?.alt || '', tag: T(c.querySelector('.ph__tag')), stars: c.querySelector('.stars')?.getAttribute('aria-label') || '',
        t: T(c.querySelector('.rvc__t')), by: T(c.querySelector('.rvc__by')), meta: T(c.querySelector('.rvc__meta')), style: T(c.querySelector('.rvc__style')), text: T(c) })),
      vids: [...document.querySelectorAll('.vid')].map(v => ({ stamp: !!v.querySelector('.rev__stamp'), t: T(v.querySelector('.vid__t')) })),
      real: document.querySelector('#reviews-list').children.length,
      all: T(document.body) };
  });
  // 12 · four stamped document pictures, each with its caption and [bracketed] number, opening larger
  assert.deepEqual(info.docs.map(x => (x.img.match(/sample-cert-[a-z]+/) || [''])[0]), ['sample-cert-gmp', 'sample-cert-iso', 'sample-cert-lab', 'sample-cert-ndc']);
  for (const x of info.docs) {
    assert.ok(x.stamp, `${x.k}: no SAMPLE stamp`);
    assert.equal(x.tag, 'Sample document · replace', `${x.k}: the picture is not tagged`);
    assert.match(x.big, /^assets\/web\/photo\/sample-cert-[a-z]+-1200\.webp$/, `${x.k}: no larger picture to open`);
    assert.match(x.alt, /^Sample document, an AI stand-in for the real/, `${x.k}: the alt does not say it is a stand-in`);
    assert.match(x.text, /\[[^\]]+\]/, `${x.k}: its number is not a [bracketed] placeholder`);
  }
  assert.match(info.fac, /registered drug facility.*\[FEI/);
  assert.match(info.fine, /FDA registration and listing are not FDA approval \(21 CFR 207\.77\)/);
  assert.ok(!/\bapproved\b|FDA[- ]approved|FDA logo/i.test(info.all.replace(/not FDA approval/g, '')), 'the word "approved" in the samples build');
  // the viewer: a modal <dialog> with the large picture and the caption; Esc closes it and focus goes back to the document
  await p.locator('.doc__open').nth(2).click();
  const dv = await p.evaluate(() => { const d = document.querySelector('dialog.docview');
    return d && { open: d.open, modal: d.matches(':modal'), src: d.querySelector('img').getAttribute('src'), cap: d.querySelector('figcaption').textContent,
      tag: d.querySelector('.ph__tag').textContent, focus: document.activeElement === d.querySelector('.docview__close') }; });
  assert.ok(dv && dv.open && dv.modal && dv.focus, `the document viewer did not open as a modal: ${JSON.stringify(dv)}`);
  assert.equal(dv.src, 'assets/web/photo/sample-cert-lab-1200.webp');
  assert.match(dv.cap, /outside lab/); assert.equal(dv.tag, 'Sample document · replace');
  await p.keyboard.press('Escape');
  assert.equal(await p.evaluate(() => document.querySelector('dialog.docview').open), false, 'Esc did not close the viewer');
  assert.ok(await p.evaluate(() => document.activeElement === document.querySelectorAll('.doc__open')[2]), 'focus did not go back to the document');
  await p.locator('.doc__open').first().click();
  await p.locator('.docview__close').click();
  assert.equal(await p.evaluate(() => document.querySelector('dialog.docview').open), false, 'Close did not close the viewer');
  // 18 · the summary: 4.8 from bars that add up
  assert.equal(info.avg, '4.8');
  for (const re of [/4\.8 out of 5/, /Based on 1,284 reviews/, /Verified buyers only/]) assert.match(info.sum, re);
  assert.equal(info.bars.length, 5);
  assert.equal(info.bars.reduce((a, b) => a + b, 0), 1284, 'the star bars do not add up to 1,284');
  assert.equal(Math.round(info.bars.reduce((a, n, i) => a + n * (5 - i), 0) / 1284 * 10) / 10, 4.8, 'the bars do not average 4.8');
  // the cards: twelve, eight with a stamped stand-in photo, mostly five stars, one honest three
  assert.equal(info.cards.length, 12, 'twelve sample reviews');
  const ph = info.cards.filter(c => c.img);
  assert.deepEqual(ph.map(c => (c.img.match(/sample-rv-\d/) || [''])[0]), [1, 2, 3, 4, 5, 6, 7, 8].map(n => `sample-rv-${n}`));
  for (const c of ph) {
    assert.equal(c.tag, 'Sample photo · replace', `${c.t}: the photo is not tagged`);
    assert.match(c.alt, /^Sample photo, an AI stand-in for a real customer: /, `${c.t}: the alt does not say it is a stand-in`);
  }
  for (const c of info.cards) {
    assert.ok(c.stamp, `${c.t}: no SAMPLE stamp`);
    assert.match(c.stars, /^Rated [1-5] out of 5$/, `${c.t}: no star rating`);
    assert.ok(c.t.length > 10, 'a review without a headline');
    assert.match(c.by, /^[A-Z][a-z]+ [A-Z]\. \d{2} · [A-Z][A-Za-z .]+, [A-Z][A-Za-z ]+$/, `name, age, city and state: ${c.by}`);
    assert.match(c.meta, /^Verified buyer (Lower back|Neck or knee) plaster [A-Z][a-z]{2} \d{1,2}, 2026$/, `verified, plaster style and date: ${c.meta}`);
    assert.ok(!/\b(cure[sd]?|fix(es|ed)?|heal(s|ed|ing)?|gone forever|doctor said|permanent)\b/i.test(c.text), `not relief language: ${c.t}`);
    assert.ok(!/\bpatch\b/i.test(c.t) || /not a drugstore patch/i.test(c.t), `a headline calls ours a patch: ${c.t}`);
  }
  const stars = info.cards.map(c => +c.stars.match(/\d/)[0]);
  assert.ok(stars.filter(s => s === 5).length >= 8 && stars.includes(4) && stars.includes(3), `the star mix: ${stars}`);
  assert.ok(info.cards.some(c => /^Rated 3/.test(c.stars) && /smell/i.test(c.text) && /adhesive/i.test(c.text)), 'the honest three star review (the smell, the adhesive)');
  assert.equal(info.vids.length, 3, 'three video slots');
  for (const v of info.vids) assert.ok(v.stamp && v.t.length > 10 && !v.t.includes('['), `a video slot: ${JSON.stringify(v)}`);
  assert.equal(info.real, 0, 'sample text in the real review list');
  assert.ok(!/trustpilot/i.test(info.all), 'another platform named');
  assert.ok(!/[–—]/.test(info.all), 'a dash in the samples build');
  for (const re of BANNED) assert.ok(!re.test(info.cards.map(c => c.text).join(' ')), `banned word in a sample review: ${re}`);
  // the filters: each chip shows only its reviews, says how many, and All brings every one back
  const shown = () => p.$$eval('#rvw .rvc', a => a.filter(c => !c.hidden).length);
  const expect = { 'With photos': 8, '5 stars': stars.filter(s => s === 5).length,
    'Lower back': info.cards.filter(c => c.style === 'Lower back plaster').length, 'Neck or knee': info.cards.filter(c => c.style === 'Neck or knee plaster').length, All: 12 };
  assert.equal(expect['Lower back'] + expect['Neck or knee'], 12);
  for (const [name, n] of Object.entries(expect)) {
    const chip = p.locator('.rvw__chip', { hasText: name });
    await chip.click();
    assert.equal(await shown(), n, `${name}: ${n} reviews expected`);
    assert.equal(await chip.getAttribute('aria-pressed'), 'true');
    assert.equal(await p.locator('.rvw__chip[aria-pressed="true"]').count(), 1);
    assert.equal((await p.locator('.rvw__count').textContent()).trim(), `Showing ${n} reviews`);
  }
  assert.equal(await p.locator('.rvw__more').isVisible(), true, 'All did not bring the text reviews back');
  assert.deepEqual(p.errors, []);
  await close(p);
});

// ================================================================= FAQ
test('faq: 18 questions, the big objections first, the first open, Enter toggles', async () => {
  const p = await open();
  const open0 = await p.$$eval('[data-section="19-faq"] details', d => d.map(x => x.open));
  assert.equal(open0.length, 18);
  assert.deepEqual(open0, [true, ...Array(17).fill(false)]);
  const qs = await p.$$eval('[data-section="19-faq"] summary', s => s.map(x => x.textContent.trim()));
  assert.equal(qs[0], "Isn't this just another patch?");
  for (const q of ['What is a gāoyào?', 'What will I feel, and how fast?', 'Will it stay on through the night?', 'Does it smell?', 'I have sensitive skin. Can I use it?', "What if it doesn't work for me?"])
    assert.ok(qs.includes(q), `FAQ: ${q} missing`);
  const faq = await p.$eval('[data-section="19-faq"]', e => e.textContent.replace(/\s+/g, ' '));
  assert.ok(!/\b(our|this|the norolax) patch\b/i.test(faq), 'the FAQ calls ours a patch');
  assert.match(faq, /cool of the menthol comes first.*warmth of the camphor/);
  const sum = p.locator('[data-section="19-faq"] details:nth-of-type(2) summary').first();
  await sum.focus();
  await p.keyboard.press('Enter');
  assert.equal(await p.locator('[data-section="19-faq"] details').nth(1).evaluate(d => d.open), true);
  await p.keyboard.press('Enter');
  assert.equal(await p.locator('[data-section="19-faq"] details').nth(1).evaluate(d => d.open), false);
  await close(p);
});

// ================================================================= KEYBOARD
test('keyboard: skip link comes first and jumps to the content', async () => {
  const p = await open();
  await p.waitForLoadState('networkidle');        // under load the first Tab can land before the page has focus
  await p.bringToFront();
  await p.evaluate(() => { if (document.activeElement) document.activeElement.blur(); window.focus(); });
  await p.keyboard.press('Tab');
  await p.waitForFunction(() => document.activeElement && document.activeElement.getAttribute('href') === '#main', null, { timeout: 2000 }).catch(() => {});
  const a = await p.evaluate(() => { const e = document.activeElement; const r = e.getBoundingClientRect(); return { href: e.getAttribute('href'), w: r.width, h: r.height, top: r.top }; });
  assert.equal(a.href, '#main');
  assert.ok(a.w > 20 && a.h > 10 && a.top >= 0, 'skip link visible when focused');
  await p.keyboard.press('Enter');
  assert.equal(new URL(p.url()).hash, '#main');
  await close(p);
});

test('keyboard: every control shows a visible focus ring', async () => {
  const p = await open(1440, 900);
  await p.keyboard.press('Tab');   // keyboard modality, so :focus-visible applies to programmatic focus too
  const sel = ['.hdr__nav a', '.gal__thumb', '#packs-5 .pack__radio:checked', '#atc', '[data-section="19-faq"] summary', '.foot a', 'a[href^="mailto:"]'];
  for (const s of sel) {
    const ring = await p.$eval(s, el => {
      el.focus();
      const cs = getComputedStyle(el);
      const ok = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 1) || (cs.boxShadow && cs.boxShadow !== 'none');
      return { ok, focused: document.activeElement === el, outline: cs.outlineStyle + ' ' + cs.outlineWidth, shadow: cs.boxShadow };
    });
    assert.ok(ring.focused, `${s} cannot take focus`);
    assert.ok(ring.ok, `${s} has no visible focus (${ring.outline} / ${ring.shadow})`);
  }
  await scrollAtc(p, 'above');
  const st = await p.$eval('[data-cta="sticky"]', el => { el.focus(); const cs = getComputedStyle(el); return document.activeElement === el && cs.outlineStyle !== 'none'; });
  assert.ok(st, 'sticky button focus ring');
  await close(p);
});

test('links: every in-page anchor has a target; mailto and footer links are well formed', async () => {
  const p = await open();
  const missing = await p.$$eval('a[href^="#"]', as => as.map(a => a.getAttribute('href')).filter(h => h.length > 1 && !document.getElementById(h.slice(1))));
  assert.deepEqual(missing, []);
  const mail = await p.$$eval('a[href^="mailto:"]', as => as.map(a => a.getAttribute('href')));
  assert.ok(mail.length >= 1 && mail.every(m => /^mailto:[^@\s]+@[^@\s]+\.[a-z]+$/i.test(m)), mail.join(', '));
  const ext = await p.$$eval('a[target="_blank"]', as => as.filter(a => !/noopener/.test(a.rel)).map(a => a.href));
  assert.deepEqual(ext, [], 'target=_blank without rel=noopener');
  await close(p);
});

// ================================================================= LAYOUT
test('layout: no horizontal scroll from 360 to 1920', async () => {
  for (const w of [360, 390, 414, 768, 1024, 1280, 1440, 1920]) {
    const p = await open(w, 900);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    assert.equal(sw, w, `scrollWidth ${sw} at ${w}px`);
    await close(p);
  }
});

test('layout: steps 1 to 5 sit above the fold at 1440x900 and 1280x800; headline above the fold on phones', async () => {
  for (const [w, h] of [[1440, 900], [1280, 800], [1366, 768]]) {
    const p = await open(w, h);
    const b = await p.evaluate(() => ({
      steps: ['01-hero', '02-headline', '03-summary', '04-benefits', '05-cta-offer'].map(s => document.querySelector(`[data-section="${s}"]`).getBoundingClientRect().top),
      atc: document.querySelector('#atc').getBoundingClientRect().bottom,
    }));
    assert.ok(b.steps.every(t => t < h), `${w}x${h}: a step starts below the fold ${b.steps}`);
    assert.ok(b.atc <= h, `${w}x${h}: Add to cart bottom ${b.atc} below ${h}`);
    await close(p);
  }
  for (const [w, h] of [[390, 844], [360, 740]]) {
    const p = await open(w, h);
    const top = await p.$eval('[data-section="02-headline"] h1', e => e.getBoundingClientRect().top);
    assert.ok(top < h, `${w}x${h}: headline starts at ${top}`);
    await close(p);
  }
});

test('layout: body text is at least 17px on phones and 19px on desktop', async () => {
  for (const [w, min] of [[390, 17], [1440, 19]]) {
    const p = await open(w, 900);
    // body copy: ledes, prose and the FAQ answers (all 18 count, open or closed). Captions beside photos are not body copy.
    const sizes = await p.$$eval('.prose p, .lede, [data-section="19-faq"] details > p', els => els.filter(e => (e.offsetParent || e.closest('details')) && !e.closest('.atf')).map(e => parseFloat(getComputedStyle(e).fontSize)));
    assert.ok(sizes.length > 10, 'found body paragraphs');
    const small = sizes.filter(s => s < min);
    assert.deepEqual(small, [], `${w}px: body paragraphs under ${min}px`);
    await close(p);
  }
});

// ================================================================= CONTENT
test('content: rendered text is compliant (banned words, dashes, red-flag line, Chinese tagged)', async () => {
  const p = await open(1440, 900);
  const text = await p.evaluate(() => document.body.innerText);
  for (const re of BANNED) {
    const m = text.match(re);
    assert.equal(m, null, `banned "${m && m[0]}" in: ...${m ? text.slice(Math.max(0, m.index - 50), m.index + 50) : ''}...`);
  }
  assert.ok(!/[—–]/.test(text), 'em or en dash in visible text');
  for (const s of ['10-why-effective', '14-usage', '19-faq']) {
    const t = await p.$eval(`[data-section="${s}"]`, e => e.innerText);
    assert.match(t, RED_FLAG, `red-flag line missing in ${s}`);
  }
  const untagged = await p.evaluate(() => {
    const out = [];
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) {
      const n = w.currentNode;
      if (/[一-鿿]/.test(n.textContent) && !n.parentElement.closest('[lang^="zh"], script, style, template')) out.push(n.textContent.trim().slice(0, 12));
    }
    return out;
  });
  assert.deepEqual(untagged, [], 'Chinese text without lang="zh-Hans"');
  const html = await p.content();
  assert.ok(!/moodboard-do-not-publish/.test(html), 'moodboard asset referenced');
  assert.ok(!/mountain-elders\.svg/.test(html), 'mountain-elders.svg carries the retired 秘方 seal');
  assert.equal((await p.$$('img[src*="norolax-logo"]')).length >= 1, true, 'logo file used');
  await close(p);
});

// ================================================================= ASSETS
test('assets: every image loads, nothing fails, below-the-fold images are lazy', async () => {
  const p = await open(390, 844);
  // walk the page so lazy images load
  const H = await p.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < H; y += 700) { await p.evaluate(v => window.scrollTo(0, v), y); await p.waitForTimeout(60); }
  await p.waitForLoadState('networkidle');
  // rendered images only: lazy images inside a display:none layout (e.g. the desktop herb ring on phones) never load, by design
  const broken = await p.$$eval('img', imgs => imgs.filter(i => i.getClientRects().length && (!i.complete || i.naturalWidth === 0)).map(i => i.getAttribute('src')));
  assert.deepEqual(broken, []);
  assert.deepEqual(p.failed, []);
  const eager = await p.$$eval('img:not([loading="lazy"])', imgs => imgs.filter(i => !i.closest('.atf, .hdr, .ann, #sticky')).map(i => i.getAttribute('src')));
  assert.deepEqual(eager, [], 'images outside the first screen must be loading="lazy"');
  const noSize = await p.$$eval('img', imgs => imgs.filter(i => !i.closest('.atf__leaves') && !i.hasAttribute('width') && !i.classList.contains('fc') && !i.classList.contains('atf__leaves')).map(i => i.getAttribute('src')));
  if (noSize.length) warn.push(`images without width/height (layout shift risk): ${noSize.slice(0, 6).join(', ')}`);
  await close(p);
});

test('gallery: peel, press, wear frames load after the page and start the loop; never with reduced motion', async () => {
  const p = await open(390, 844, { reducedMotion: 'no-preference' });
  const before = await p.$$eval('.gal__frame img', f => f.map(i => i.getAttribute('src')));
  assert.deepEqual(before, [null, null], 'frames carry data-src only, so they cost nothing on the first screen');
  await p.waitForSelector('.gal__main.is-ready', { timeout: 10000 });
  const after = await p.$$eval('.gal__frame img', f => f.map(i => ({ src: i.currentSrc, ok: i.complete && i.naturalWidth > 0 })));
  assert.ok(after.every(f => f.ok && /nx-use-(press|wear)-/.test(f.src)), JSON.stringify(after));
  assert.equal(await p.$eval('.gal__frame--2', e => getComputedStyle(e).animationName), 'gal-f2');
  await close(p);
  const q = await open(390, 844);                                             // reduced motion (the default here)
  await q.waitForTimeout(2500);
  assert.deepEqual(await q.$$eval('.gal__frame img', f => f.map(i => i.getAttribute('src'))), [null, null], 'reduced motion: frames never fetched');
  assert.equal(await q.$eval('.gal__main', m => m.classList.contains('is-ready')), false);
  await close(q);
});

test('assets: first-screen weight on a phone stays under budget', async () => {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  const sizes = {};
  p.on('response', async r => {
    if (!r.url().startsWith(BASE)) return;
    try { sizes[r.url().slice(BASE.length)] = (await r.body()).length; } catch {}
  });
  await p.goto(`${BASE}/index.html`);
  await p.waitForLoadState('networkidle');
  // Chrome also fetches lazy images that sit below the fold but within its distance threshold (about 1250 px on a
  // fast connection; other browsers use less). Those are not the first screen: they are counted apart and reported.
  const place = await p.$$eval('img', (imgs, h) => imgs.filter(i => i.currentSrc).map(i => ({
    u: new URL(i.currentSrc).pathname, below: i.loading === 'lazy' && i.getBoundingClientRect().top >= h })), 844);
  const above = new Set(place.filter(x => !x.below).map(x => x.u));
  const below = new Set(place.filter(x => x.below && !above.has(x.u)).map(x => x.u));
  let total = 0, prefetched = 0;
  for (const [u, n] of Object.entries(sizes)) { if (below.has(new URL(u, BASE).pathname)) prefetched += n; else total += n; }
  const lcp = Object.keys(sizes).find(u => /nx-use-peel-(480|800|1200|1600)/.test(u));
  assert.ok(lcp, 'hero image requested on load');
  assert.ok(sizes[lcp] < 130 * 1024, `hero image ${sizes[lcp]} bytes`);
  assert.ok(!Object.keys(sizes).some(u => /nx-use-press|nx-use-wear/.test(u)), 'the two animation frames load after the page, not with the first screen');
  // v8 (10 Dec 2026): the gallery thumbs carry a 160 px file (srcset), so a phone at 2x no longer pulls 240 px thumbs
  assert.ok(total < 800 * 1024, `first screen ${Math.round(total / 1024)} KB (budget 800 KB, self-hosted fonts included)`);
  warn.push(`first screen on a phone at 2x: ${Math.round(total / 1024)} KB over ${Object.keys(sizes).length} same-origin files, fonts included; plus ${Math.round(prefetched / 1024)} KB of below-the-fold images Chrome fetched early`);
  await ctx.close();
});

// ================================================================= ACCESSIBILITY (axe-core)
for (const [w, h] of [[390, 844], [1440, 900]]) {
  test(`a11y ${w}px: axe-core WCAG 2.1 A/AA, no serious or critical violations`, async () => {
    const p = await open(w, h);
    const H = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < H; y += 900) { await p.evaluate(v => window.scrollTo(0, v), y); await p.waitForTimeout(40); }
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.addScriptTag({ content: AXE });
    const res = await p.evaluate(async () => {
      const r = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }, resultTypes: ['violations'] });
      return r.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help, n: v.nodes.length, nodes: v.nodes.slice(0, 4).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary || '').split('\n').slice(1, 2).join('')) }));
    });
    const bad = res.filter(v => v.impact === 'serious' || v.impact === 'critical');
    for (const v of res.filter(v => !bad.includes(v))) warn.push(`axe ${w}px ${v.impact}: ${v.id} (${v.n}) ${v.help}`);
    assert.deepEqual(bad, [], JSON.stringify(bad, null, 2));
    await close(p);
  });
}

// ================================================================= RUN
const only = process.argv.slice(2).join(' ');
let failed = 0;
for (const t of tests) {
  if (only && !t.name.includes(only)) continue;
  const t0 = Date.now();
  try {
    await t.fn();
    console.log(`  ok    ${t.name}  (${Date.now() - t0} ms)`);
  } catch (e) {
    failed++;
    console.log(`  FAIL  ${t.name}\n        ${String(e && e.message || e).split('\n').join('\n        ')}`);
  }
  results.push(t.name);
}
for (const w of warn) console.log(`  note  ${w}`);
console.log(`\n${results.length - failed} passed, ${failed} failed`);
await browser.close();
server.close();
process.exit(failed ? 1 : 0);
