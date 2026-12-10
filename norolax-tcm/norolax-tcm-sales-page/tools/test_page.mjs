// test_page.mjs: behaviour, accessibility, compliance and build tests for the Norolax TCM sales page.
//
// Run:   node tools/test_page.mjs            (or: npm test)
// Needs: Playwright with Chromium (local devDependency or a global install found through NODE_PATH),
//        axe-core (npm install), Python 3 for the build checks.
//
// What it covers
//   Founder    step 8f (the hero, the founder's journey) is on the live page as the last part of step 8: third person,
//              no name, every photo labelled; only his signature (name, real portrait, own words) is real-only and
//              shows in the review build (npm run build:preview).
//   Doctor     the 8f doctor version (docs/14) is a SAMPLE behind toggles.doctor: bracketed facts, seven SAMPLE-stamped
//              stand-in photos, only in site/preview-doctor.html; the live page keeps the founder; real facts fill in cleanly.
//   Story      steps 6 to 8 tell the past in classical paintings (all tagged Illustration, no "Model"), with the
//              three sayings, the three causes, the eight-stop history, three mountain herbs and their sources.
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
//   FAQ        14 questions, the first open, Enter toggles.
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
  const n = parseInt(p.id, 10);
  return { id: p.id, price: p.price, title: `${n} book box${n > 1 ? 'es' : ''}` };
});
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
  cfg.offer.gifts = ['test gift'];
  cfg.offer.gift_lines = 'A test gift line';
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
    assert.ok(html.includes('A test gift line'), 'gift line missing');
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

const HERO_TAGS = ['Dramatization · Models', 'Illustration', 'Dramatization · Models', 'Dramatization · Model', 'Dramatization · Model', 'Dramatization · Models', 'Dramatization · Model'];
const HERO_NOTE = 'The journey photos are dramatizations: the founder and the people in the story are played by models. The paintings in this step are illustrations.';
test('founder: the hero is on the live page, labelled and nameless; only his signature is real-only', async () => {
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  assert.ok(live.includes('id="founder"'), 'the hero chapter is missing from the live build (Zed, 10 Dec 2026: "we must have the hero")');
  assert.ok(!live.includes('bridge__sign'), "the founder's signature is in the live build with toggles.narrator off");
  assert.equal(CFG.toggles.narrator, false, "toggles.narrator must stay off until the founder's real name and photo exist");
  const r = py(['tools/build_sections.py', '--on', 'narrator', '--out', 'site/preview-founder.html']);
  assert.equal(r.code, 0, r.out);
  const bad = py(['tools/build_sections.py', '--on', 'narrator']);
  assert.notEqual(bad.code, 0, '--on without its own --out must refuse to overwrite site/index.html');
  assert.ok(!fs.readFileSync(path.join(SITE, 'index.html'), 'utf8').includes('bridge__sign'), 'site/index.html was overwritten');
  for (const [file, signed] of [['index.html', false], ['preview-founder.html', true]]) {
    const p = await open(1440, 900, { file });
    const info = await p.evaluate(() => {
      const f = document.querySelector('#founder');
      const s8 = document.querySelector('[data-section="08-solution-mechanism"]');
      return { last: s8.lastElementChild === f, next: s8.nextElementSibling?.dataset.section, text: f.innerText,
        empty: !!f.querySelector('.bridge__empty'), pins: [...f.querySelectorAll('.bridge__lab')].map(x => x.textContent.trim()),
        steps: [...f.querySelectorAll('.bridge__steps li')].map(li => li.innerText.replace(/\s+/g, ' ').trim()),
        kept: f.querySelectorAll('.turn__col:not(.turn__col--new) li').length, made: f.querySelectorAll('.turn__col--new li').length,
        figs: [...f.querySelectorAll('figure')].filter(x => x.querySelector('.ph__tag')).map(x => ({ tag: x.querySelector('.ph__tag').textContent.trim(),
          alt: x.querySelector('img')?.getAttribute('alt') || '', src: x.querySelector('img')?.getAttribute('src') || '', ph: x.classList.contains('ph') })),
        order: [...f.querySelector('.wrap').children].map(c => c.classList[c.classList.length - 1]),
        note: f.querySelector('.bridge__note')?.textContent.trim() || '',
        imgs: [...f.querySelectorAll('img')].map(i => [i.getAttribute('alt'), i.loading]) };
    });
    assert.deepEqual(p.errors, []);
    assert.ok(info.last, `${file}: the hero chapter is not the last part of step 8`);
    assert.equal(info.next, '09-others-fall-short');
    assert.deepEqual(info.pins, ['贵州 GUIZHOU', 'CALIFORNIA']);
    assert.equal(info.steps.length, 5);
    assert.ok(info.steps[0].endsWith('Born in China.') && info.steps[1].includes('A life in California'), `${file}: the journey lost its facts`);
    assert.deepEqual([info.kept, info.made], [3, 3], `${file}: the old way made new needs three kept and three new`);
    assert.deepEqual(info.figs.map(x => x.tag), HERO_TAGS);
    for (const x of info.figs.filter(x => x.ph)) {
      assert.match(x.tag, /^Dramatization · Models?$/, `a story photo without its Dramatization tag: ${x.src}`);
      assert.match(x.alt, /^Dramatization with (a model|models)/, `a story photo whose alt does not say Dramatization: ${x.src}`);
    }
    assert.match(info.figs[0].src, /fd-hero-elder/, 'the chapter must open on the hero with the elder');
    assert.deepEqual(info.order, ['bridge__intro', 'bridge__hero', 'bridge__map', 'bridge__steps', 'turn', ...(signed ? ['bridge__sign'] : []), 'bridge__note']);
    assert.equal(info.note, HERO_NOTE);
    if (signed) assert.ok(info.empty, 'no photo set: the placeholder card must show (the portrait is never generated)');
    else {
      assert.ok(!/[[\]{}]/.test(info.text), 'a bracket or placeholder shows in the live hero chapter');
      assert.ok(!info.text.includes(CFG.founder.founder_name.replace(/[[\]]/g, '')), 'the founder is named before his signature is real');
    }
    assert.ok(info.imgs.every(([alt, loading]) => alt !== null && loading === 'lazy'), 'an image without alt or not lazy');
    assert.ok(!/[–—]/.test(info.text), 'a dash in the founder chapter');
    for (const re of BANNED) assert.ok(!re.test(info.text), `banned word in the founder chapter: ${re}`);
    assert.ok(!/\b(Dr\.?|doctor|physician|M\.D\.|licensed)\b/i.test(info.text), 'a medical title in the founder chapter');
    for (const w of [390, 1440]) {
      await p.setViewportSize({ width: w, height: 900 });
      const sw = await p.evaluate(() => document.documentElement.scrollWidth);
      assert.equal(sw, w, `horizontal scroll at ${w} in ${file}`);
    }
    await close(p);
  }
});

const DR_STEPS = ['01 · THE CLINIC', '02 · THE QUESTION', '03 · GUIZHOU', '04 · QIANDONGNAN', '05 · THE NEW WAY'];
const DR_PHOTOS = ['hero', 'clinic', 'study', 'journey', 'maker', 'apply', 'portrait'];
const drInfo = p => p.evaluate(() => {
  const f = document.querySelector('#founder');
  return { text: f.textContent.replace(/\s+/g, ' '), hasDoctor: !!f.querySelector('#doctor'), h: f.querySelector('#doctor h3')?.textContent.trim() || '',
    order: [...f.querySelector('.wrap').children].map(c => c.classList[c.classList.length - 1]),
    steps: [...f.querySelectorAll('.bridge__steps li .mono')].map(x => x.textContent.trim()),
    kept: f.querySelectorAll('.turn__col:not(.turn__col--new) li').length, made: f.querySelectorAll('.turn__col--new li').length,
    imgs: [...f.querySelectorAll('figure img')].map(i => ({ src: i.getAttribute('src'), alt: i.getAttribute('alt') || '', sample: i.hasAttribute('data-sample'),
      loading: i.loading, ok: i.complete, tag: i.parentElement.querySelector('.ph__tag')?.textContent.trim() || '' })),
    note: f.querySelector('.bridge__note')?.textContent.trim() || '', map: !!f.querySelector('.bridge__map'), sign: !!f.querySelector('.bridge__sign--dr') };
});
test('doctor: the 8f doctor version is a sample behind toggles.doctor; the live page keeps the founder', async () => {
  assert.equal(CFG.toggles.doctor, false, 'toggles.doctor must stay off until a real, licensed doctor has signed off (docs/14)');
  for (const [k, v] of Object.entries(CFG.doctor).filter(([k]) => k.startsWith('doctor_') && !k.startsWith('doctor_photo_') || k === 'doctor_photo_note'))
    assert.match(v, /^\[.+\]$/, `config doctor.${k} must stay a [bracketed] placeholder until the real doctor sends it`);
  for (const k of DR_PHOTOS) assert.equal(CFG.doctor[`doctor_photo_${k}`], '', `doctor_photo_${k} must stay empty until a real photo exists`);
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  for (const bad of ['id="doctor"', 'sample-dr-', 'data-sample', 'Sample photo', 'ph__tag--sample', 'A doctor went looking'])
    assert.ok(!live.includes(bad), `the live build carries the doctor sample: ${bad}`);
  const r = py(['tools/build_sections.py', '--on', 'doctor', '--out', 'site/preview-doctor.html']);
  assert.equal(r.code, 0, r.out);
  const q = py(['tools/qa_check.py', 'site/preview-doctor.html']);
  assert.match(q.out, /^0 error\(s\)/m, q.out);
  const p = await open(1440, 900, { file: 'preview-doctor.html' });
  await p.evaluate(async () => { for (const i of document.querySelectorAll('#founder img')) i.loading = 'eager';
    await Promise.all([...document.querySelectorAll('#founder img')].map(i => i.decode().catch(() => 0))); });
  const info = await drInfo(p);
  assert.deepEqual(p.errors, []);
  assert.ok(info.hasDoctor, 'the doctor intro is missing from the preview');
  assert.equal(info.h, 'A doctor went looking for the secret.');
  assert.deepEqual(info.order, ['bridge__intro', 'bridge__hero', 'bridge__steps', 'turn', 'bridge__sign--dr', 'bridge__note']);
  assert.deepEqual(info.steps, DR_STEPS);
  assert.deepEqual([info.kept, info.made], [3, 3], 'the doctor version shares the old way made new');
  assert.ok(!info.map && !/Born in China|California|Founder of Norolax/.test(info.text), 'a founder part shows in the doctor version');
  assert.equal(info.imgs.length, 7, 'seven doctor photos: hero, five steps, portrait');
  for (const x of info.imgs) {
    assert.ok(x.sample && /^assets\/web\/photo\/sample-dr-[a-z]+-\d+\.webp$/.test(x.src), `not a stamped sample: ${x.src}`);
    assert.equal(x.tag, 'Sample photo · replace', `a sample without its tag: ${x.src}`);
    assert.match(x.alt, /^Sample photo, an AI stand-in for the real doctor: /, `a sample whose alt does not say so: ${x.src}`);
    assert.ok(x.ok, `a sample did not load: ${x.src}`);
  }
  for (const k of ['doctor_name', 'doctor_short', 'doctor_credential', 'doctor_city', 'doctor_years', 'doctor_trip_date', 'doctor_trip_length', 'doctor_quote', 'doctor_licence', 'doctor_disclosure', 'doctor_photo_note'])
    assert.ok(info.text.includes(CFG.doctor[k]), `placeholder ${k} does not show in the preview`);
  assert.ok(info.note.startsWith(CFG.doctor.doctor_disclosure) && info.note.endsWith('The paintings in this step are illustrations.'), info.note);
  assert.ok(!/[–—]/.test(info.text), 'a dash in the doctor chapter');
  for (const re of BANNED) assert.ok(!re.test(info.text), `banned word in the doctor chapter: ${re}`);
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
    doctor_years: '22', doctor_trip_date: 'May 2026', doctor_trip_length: 'Three weeks', doctor_quote: 'A test quote in the doctor\'s own words.',
    doctor_licence: 'L.Ac., Texas, AC-0000', doctor_disclosure: 'Dr. Person is a paid adviser to Norolax.', doctor_photo_note: 'Photos from the trip.' });
  for (const k of DR_PHOTOS) cfg.doctor[`doctor_photo_${k}`] = 'assets/web/photo/fd-hero-elder-800.webp';
  const cfgPath = path.join(tmp, 'doctor.json');
  fs.writeFileSync(cfgPath, JSON.stringify(cfg));
  const out = path.join(SITE, '_test-doctor.html');
  try {
    const r = py(['tools/build_sections.py', '--config', cfgPath, '--out', out]);
    assert.equal(r.code, 0, r.out);
    const html = fs.readFileSync(out, 'utf8');
    for (const bad of ['sample-dr-', 'data-sample', 'Sample photo', '[', '{']) {
      const f = html.slice(html.indexOf('id="founder"'), html.indexOf('data-section="09-others-fall-short"'));
      assert.ok(!f.includes(bad), `the filled-in doctor chapter still carries "${bad}"`);
    }
    const p = await open(1440, 900, { file: '_test-doctor.html' });
    const info = await drInfo(p);
    assert.ok(info.hasDoctor && info.sign);
    assert.equal(info.imgs.length, 7);
    assert.ok(info.imgs.every(x => !x.sample && !x.tag && x.src === 'assets/web/photo/fd-hero-elder-800.webp'), JSON.stringify(info.imgs));
    assert.ok(info.imgs.some(x => x.alt === 'Dr. Test Person, DACM, L.Ac.'), 'the portrait alt names the doctor');
    assert.ok(info.text.includes('Dr. Test Person, DACM, L.Ac., has treated aching backs in Austin, Texas for 22 years.'), 'the intro did not fill in');
    assert.ok(info.text.includes('Licence: L.Ac., Texas, AC-0000'), 'the licence line did not fill in');
    assert.ok(info.note.startsWith('Dr. Person is a paid adviser to Norolax.'), info.note);
    await close(p);
  } finally {
    fs.rmSync(out, { force: true });
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test('story: steps 6 to 8 tell the past in classical paintings, with sources, and no Western model', async () => {
  const p = await open(1440, 900);
  const info = await p.evaluate(() => {
    const figs = sel => [...document.querySelectorAll(`${sel} figure`)].map(f => ({ img: f.querySelector('img')?.getAttribute('src') || '',
      alt: f.querySelector('img')?.getAttribute('alt') || '', tag: f.querySelector('.ph__tag')?.textContent.trim() || '' }));
    const s8 = document.querySelector('#secret');
    return {
      s6: figs('#problem'), s7: figs('#root'),
      s8: [...s8.children].filter(c => c.id !== 'founder').flatMap(c => [...c.querySelectorAll('figure')]).map(f => ({ img: f.querySelector('img')?.getAttribute('src') || '',
        alt: f.querySelector('img')?.getAttribute('alt') || '', tag: f.querySelector('.ph__tag')?.textContent.trim() || '' })),
      parts: [...s8.children].map(c => c.classList[c.classList.length - 1]),
      sayings: [...document.querySelectorAll('.saying')].map(x => [x.querySelector('[lang="zh-Hans"]')?.textContent.trim(), x.querySelector('b')?.textContent.trim()]),
      causes: [...document.querySelectorAll('#root .cause__k')].map(x => x.textContent.trim()),
      history: [...document.querySelectorAll('.age__line li')].map(li => (li.querySelector('.age__n')?.textContent || li.querySelector('.age__k').textContent).trim()),
      rares: [...document.querySelectorAll('.rare__en')].map(x => x.textContent.trim()),
      craft: document.querySelectorAll('.master .craft__i').length,
      srcs: [...document.querySelectorAll('#root .src, #secret .age .src, #secret .mount .src')].map(x => x.textContent.trim()),
      zh: [...document.querySelectorAll('.saying__cn, .cause__cn, .rare__cn')].every(x => x.closest('[lang="zh-Hans"]')),
    };
  });
  assert.deepEqual(p.errors, []);
  // the past is painted: every picture in steps 6, 7 and 8a to 8d is a pt-* painting tagged Illustration; no "Model" tag
  const painted = [...info.s6, ...info.s7, ...info.s8];
  assert.equal(painted.length, 1 + 1 + 1 + 1 + 3 + 1 + 3, 'the number of paintings in steps 6 to 8 changed');
  for (const f of painted) {
    assert.match(f.img, /\/pt-[a-z]+-\d+\.webp$/, `not a painting: ${f.img}`);
    assert.equal(f.tag, 'Illustration', `a painting without its Illustration tag: ${f.img}`);
    assert.match(f.alt, /^A classical (Chinese|channel)/, `a painting whose alt does not say what it is: ${f.img}`);
  }
  assert.deepEqual(info.parts, ['place', 'age', 'mount', 'master', 'why', 'bridge']);
  assert.deepEqual(info.sayings.map(x => x[0].replace(/\s/g, '')), ['久坐伤肉', '通则不痛痛则不通', '千年苗医万年苗药']);
  assert.ok(info.sayings.every(x => /^".+"$/.test(x[1])), 'a saying without its English in quotes');
  assert.deepEqual(info.causes, ['LONG SITTING', 'COLD AND DAMP', 'STRAIN']);
  assert.deepEqual(info.history, ['3,000+', '2,000+', '168 BCE', '祖传', '1864', '2008', '2016', 'TODAY']);
  assert.deepEqual(info.rares, ['Notoginseng', 'Eucommia bark', "Dragon's blood"]);
  assert.equal(info.craft, 3);
  assert.equal(info.srcs.length, 3, 'steps 7, 8b and 8c each end with their sources');
  assert.ok(info.srcs.every(t => /^(Sources:|The lines in quotes are from)/.test(t)), 'a sources line lost its lead');
  assert.ok(info.zh, 'Chinese text not tagged zh-Hans');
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
    .filter(e => /add to cart|buy now|order now|checkout|get yours|shop now/i.test(e.textContent || e.value || ''))
    .map(e => e.id || e.className));
  assert.deepEqual(buyish, ['atc'], 'only the step-5 Add to cart may say buy');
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
  assert.equal(await atcLabel(p), `Add to cart · ${DEFAULT.price}`);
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
  assert.equal(await atcLabel(p), `Add to cart · ${target.price}`);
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
  assert.equal(await atcLabel(p), `Add to cart · ${target.price}`);
  await close(p);
});

test('packs: arrow keys move the choice and stay in sync', async () => {
  const p = await open();
  await p.focus(`#packs-5 .pack__radio[value="${DEFAULT.id}"]`);
  await p.keyboard.press('ArrowRight');
  const next = PACKS[PACKS.findIndex(x => x.id === DEFAULT.id) + 1];
  assert.equal(await checked(p, 'packs-5'), next.id);
  assert.equal(await checked(p, 'packs-16'), next.id);
  assert.equal(await atcLabel(p), `Add to cart · ${next.price}`);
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

test('styles (Shopify): a style re-points every card (variant, price, struck price, per-day, sold out) and the cart', async () => {
  const [a, b] = STYLES;
  const table = [
    { id: a.id, name: a.name, packs: { '1-box': { variant: 11, available: true, price: '$39', was: null, per: '$3.90 a day' },
      '2-box': { variant: 12, available: true, price: '$69', was: '$78', per: '$3.45 a day' }, '3-box': { variant: 13, available: true, price: '$89', was: '$117', per: '$2.97 a day' } } },
    { id: b.id, name: b.name, packs: { '1-box': { variant: 21, available: true, price: '$45', was: null, per: '$4.50 a day' },
      '2-box': { variant: 22, available: true, price: '$79', was: '$90', per: '$3.95 a day' }, '3-box': { variant: 23, available: false, price: '$99', was: '$135', per: '$3.30 a day' } } },
  ];
  const p = await open(1440, 900, { init: `window.NX_SHOPIFY = ${JSON.stringify({ variants: { '1-box': 11, '2-box': 12, '3-box': 13 }, styles: table, after_add: '/cart' })};` });
  let body = null;
  await p.route('**/cart/add.js', async r => { body = JSON.parse(r.request().postData()); await r.fulfill({ status: 200, contentType: 'application/json', body: '{"items":[]}' }); });
  await p.route('**/cart', r => r.fulfill({ status: 200, contentType: 'text/html', body: '<title>Cart</title>cart' }));
  await p.click(`#packs-5 .pack__radio[value="3-box"]`);
  await p.click(`#styles-5 .style__radio[value="${b.id}"]`);
  const cards = sid => p.$$eval(`#packs-${sid} .pack`, els => els.map(e => ({
    variant: e.querySelector('input').dataset.variant, disabled: e.querySelector('input').disabled,
    now: e.querySelector('.pack__now').textContent, per: e.querySelector('.pack__per').textContent,
    was: e.querySelector('.pack__was:not([hidden])')?.lastChild.textContent || null })));
  const want = Object.values(table[1].packs).map(x => ({ variant: String(x.variant), disabled: !x.available, now: x.price, per: x.per, was: x.was }));
  assert.deepEqual(await cards('5'), want);
  assert.deepEqual(await cards('16'), want);
  assert.equal(await checked(p, 'packs-5'), '1-box', 'a sold-out pack must hand the choice to the first one in stock');
  assert.equal(await atcLabel(p), 'Add to cart · $45');
  await p.click(`#packs-5 .pack__radio[value="2-box"]`);
  await Promise.all([p.waitForURL('**/cart'), p.click('#atc')]);
  assert.deepEqual(body, { items: [{ id: 22, quantity: 1 }] });
  await close(p);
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
  const p = await open(390, 844, { init: `window.NX_SHOPIFY = { variants: { '1-box': 1, '2-box': 2, '3-box': 3 } };` });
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
test('gallery: thumbnails swap image, alt, fit, the Model label and pressed state', async () => {
  const p = await open(1440, 900);
  const thumbs = await p.$$('.gal__thumb');
  assert.equal(thumbs.length, 5);
  for (const [i, t] of thumbs.entries()) {
    await t.click();
    const d = await t.evaluate(b => ({ src: b.dataset.src, alt: b.dataset.alt, fit: b.dataset.fit, model: b.dataset.model === '1', tag: !!b.querySelector('.gal__tag') }));
    const st = await p.evaluate(() => ({
      src: document.querySelector('#gal-img').getAttribute('src'), alt: document.querySelector('#gal-img').alt,
      contain: document.querySelector('.gal__main').classList.contains('is-contain'),
      modelShown: getComputedStyle(document.querySelector('.gal__model')).display !== 'none',
      pressed: [...document.querySelectorAll('.gal__thumb')].map(b => b.getAttribute('aria-pressed')),
      loaded: document.querySelector('#gal-img').complete,
    }));
    assert.equal(st.src, d.src);
    assert.equal(st.alt, d.alt);
    assert.equal(st.contain, d.fit === 'contain');
    assert.equal(st.modelShown, d.model, `"Model" shows on the main image exactly when a person is in it (thumb ${i + 1})`);
    assert.equal(d.tag, d.model, `thumb ${i + 1} carries the Model tag exactly when a person is in it`);
    assert.deepEqual(st.pressed, [0, 1, 2, 3, 4].map(j => String(j === i)));
    const animOn = await p.$eval('.gal__main', m => m.classList.contains('is-anim'));
    const wantAnim = await t.evaluate(b => b.dataset.anim === '1');
    assert.equal(animOn, wantAnim, `peel, press, wear plays only on the "in action" thumb (thumb ${i + 1})`);
  }
  await thumbs[0].click();
  assert.match(await p.$eval('#gal-img', i => i.currentSrc), /nx-use-peel-(480|800|1200|1600)\.webp$/);
  assert.ok(await p.$eval('.gal__main', m => m.classList.contains('is-anim')), 'back on the first thumb, the animation returns');
  await close(p);
});

// ================================================================= FAQ
test('faq: 15 questions, the first open, Enter toggles', async () => {
  const p = await open();
  const open0 = await p.$$eval('[data-section="19-faq"] details', d => d.map(x => x.open));
  assert.equal(open0.length, 15);
  assert.deepEqual(open0, [true, ...Array(14).fill(false)]);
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
    // body copy: ledes, prose and the FAQ answers (all 15 count, open or closed). Captions beside photos are not body copy.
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
