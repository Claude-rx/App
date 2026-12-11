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
const saving = x => x.was ? `$${(money(x.was) - money(x.price)).toLocaleString('en-US')}` : '';   // v10: "Save $78" on the cards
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
    assert.ok(html.includes('UNLOCK YOUR FREE GIFTS') && cfg.offer.kit.gifts.every(g => html.includes(g.name)), 'the free gifts are missing with welcome_kit on');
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

// v11 (Zed, 11 Dec 2026: "the sales page need to be shorter… the funnel will be story page > sales page > checkout page…
// keep the structure… just a short recap and more benefit and emotion and social proof"): step 6 is the ache, step 7 the
// root problem (the loop), step 8 the root solution in short: the plaster, the story in four pictures (the journey itself
// is on the story page, site/story/), the eleven, why it works, and who brought it home (8e): the founder on the live page
// (a model, no name, signature real-only) and the doctor in the SAMPLE build (toggles.doctor, docs/14).
const STEPS67 = [['problem', '痛 THE ACHE', 'Your back has run your day long enough.'], ['root', '根 THE ROOT PROBLEM', 'Why it keeps coming back.']];
const S8_PARTS = ['reveal', 'miao', 'herbs', 'why', 'who'];
const FOUNDER_NOTE = 'The photo is a dramatization: the founder is played by a model.';
const heroInfo = p => p.evaluate(() => {
  const H = document.querySelector('#who');
  const t = x => (x?.textContent || '').replace(/\s+/g, ' ').trim();
  const last = c => c.classList[c.classList.length - 1];
  return {
    steps: ['problem', 'root'].map(id => { const s = document.querySelector('#' + id); return [id, t(s?.querySelector('.eyebrow')), t(s?.querySelector('h2')), s ? s.querySelectorAll('img').length : 0]; }),
    acts: document.querySelectorAll('.act, [id^="act-"], .acts').length,
    heroInStep6: !!document.querySelector('#problem :is(.who, #doctor, .bridge, .bridge__sign), #root :is(.who, #doctor, .bridge, .bridge__sign)'),
    secret: !!document.querySelector('.hdr__nav a[href="#secret"]') && !!document.querySelector('#secret[data-section="08-solution-mechanism"]'),
    miao: !!document.querySelector('.foot a[href="#miao"]') && !!document.querySelector('#secret #miao'),
    parts: [...document.querySelector('#secret').children].map(c => c.id || last(c)),
    end: [...H.querySelector('.wrap').children].map(last), h: t(H.querySelector('h3')), pts: [...H.querySelectorAll('.hero8__pts li')].map(t),
    note: t(H.querySelector('.bridge__note')), text: t(H), hasDoctor: !!H.querySelector('#doctor'), empty: !!H.querySelector('.bridge__empty'),
    figs: [...H.querySelectorAll('figure')].filter(f => f.querySelector('img:not([alt=""])')).map(f => ({ src: f.querySelector('img').getAttribute('src'),
      alt: f.querySelector('img').getAttribute('alt') || '', tag: t(f.querySelector('.ph__tag')), sample: f.querySelector('img').hasAttribute('data-sample'),
      ok: f.querySelector('img').complete && f.querySelector('img').naturalWidth > 0 })),
    imgs: [...document.querySelectorAll('#problem img, #who img')].map(i => ({ src: i.getAttribute('src'), alt: i.getAttribute('alt'), loading: i.dataset.lz || i.loading })),
    herbsH: t(document.querySelector('#herbs h3')),
  };
});
const nameOf = src => (src.match(/photo\/([a-z0-9-]+?)-\d+\.webp$/) || [, src])[1];
const eager = p => p.evaluate(async () => { for (const i of document.querySelectorAll('#who img')) { i.dataset.lz = i.loading; i.loading = 'eager'; }
  await Promise.all([...document.querySelectorAll('#who img')].map(i => i.decode().catch(() => 0))); });
test('founder: steps 6 and 7 are the ache and the root problem; step 8 ends with who brought it home, the hero labelled and nameless; only his signature is real-only', async () => {
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  assert.ok(live.includes('id="who"') && live.includes('carried it across'), 'the hero is missing from the live page (Zed, 10 Dec 2026: "we must have the hero")');
  assert.ok(!live.includes('bridge__sign'), "the founder's signature is in the live build with toggles.narrator off");
  assert.equal(CFG.toggles.narrator, false, "toggles.narrator must stay off until the founder's real name and photo exist");
  const r = py(['tools/build_sections.py', '--on', 'narrator', '--out', 'site/preview-founder.html']);
  assert.equal(r.code, 0, r.out);
  const bad = py(['tools/build_sections.py', '--on', 'narrator']);
  assert.notEqual(bad.code, 0, '--on without its own --out must refuse to overwrite site/index.html');
  assert.ok(!fs.readFileSync(path.join(SITE, 'index.html'), 'utf8').includes('bridge__sign'), 'site/index.html was overwritten');
  for (const [file, signed] of [['index.html', false], ['preview-founder.html', true]]) {
    const p = await open(1440, 900, { file });
    await eager(p);
    const info = await heroInfo(p);
    assert.deepEqual(p.errors, []);
    assert.deepEqual(info.steps.map(x => x.slice(0, 3)), STEPS67, `${file}: step 6 is the ache, step 7 the root problem (v11)`);
    assert.ok(info.steps.every(x => x[3] >= 1), `${file}: steps 6 and 7 each show a picture (${info.steps.map(x => x[3])})`);
    assert.equal(info.acts, 0, `${file}: no acts or story index on the sales page (the journey is on the story page)`);
    assert.ok(!info.heroInStep6, `${file}: a hero part is left in step 6`);
    assert.ok(info.secret, `${file}: the header's "The secret" lands on step 8, the root solution`);
    assert.ok(info.miao, `${file}: the footer's "The Miao" lands on the story in four pictures in step 8`);
    assert.deepEqual(info.parts, S8_PARTS, `${file}: step 8 runs the plaster, the story in four pictures, the eleven, why it works, who brought it home`);
    assert.ok(!info.hasDoctor, `${file}: the doctor shows on the founder's page`);
    assert.equal(info.h, 'The man who carried it across.');
    assert.equal(info.pts.length, 3, `${file}: three bullets about the founder`);
    assert.ok(info.pts[0].startsWith('Born in China.') && info.pts[1].includes('Guizhou') && info.pts[2].includes('all eleven whole'), info.pts.join(' | '));
    assert.deepEqual(info.end, ['hero8__who', ...(signed ? ['bridge__sign'] : []), 'bridge__note']);
    assert.equal(info.note, FOUNDER_NOTE);
    const ph = info.figs.filter(x => /\/fd-home-/.test(x.src));
    assert.equal(ph.length, 1, 'the founder card shows him at home with the plaster');
    assert.equal(ph[0].tag, 'Dramatization · Model');
    assert.match(ph[0].alt, /^Dramatization with a model: /);
    assert.match(ph[0].alt, /wide and rounded, with a dome at the top and bottom and a lobe at each end/, 'the plaster in its real shape: say so');
    assert.ok(ph[0].ok, 'the founder photo did not load');
    if (signed) assert.ok(info.empty, 'no photo set: the placeholder card must show (the portrait is never generated)');
    else {
      assert.ok(!/[[\]{}]/.test(info.text), 'a bracket or placeholder shows in the live hero block');
      assert.ok(!info.text.includes(CFG.founder.founder_name.replace(/[[\]]/g, '')), 'the founder is named before his signature is real');
    }
    assert.ok(info.imgs.every(x => x.alt !== null && (x.loading === 'lazy' || x.alt === '')), 'an image without alt, or a picture that is not lazy');
    assert.ok(!/[–—]/.test(info.text), 'a dash in the hero block');
    for (const re of BANNED) assert.ok(!re.test(info.text), `banned word in the hero block: ${re}`);
    assert.ok(!/\b(Dr\.?|doctor|physician|M\.D\.|licensed)\b/i.test(info.text), 'a medical title in the founder card');
    assert.equal(info.herbsH, 'Eleven botanicals. Nothing hidden.', 'step 8 names the eleven botanicals in the brand voice');
    for (const w of [390, 1440]) {
      await p.setViewportSize({ width: w, height: 900 });
      const sw = await p.evaluate(() => document.documentElement.scrollWidth);
      assert.equal(sw, w, `horizontal scroll at ${w} in ${file}`);
    }
    await close(p);
  }
});

const DR_PHOTOS = ['clinic', 'roots', 'elders', 'journey', 'hero', 'herbs', 'maker', 'hold', 'home', 'apply', 'portrait'];
// v11: the doctor's age and his trip are told on the story page; step 8 keeps two lines, his words and his licence
const DR_SHOWN = ['doctor_name', 'doctor_credential', 'doctor_city', 'doctor_years', 'doctor_quote', 'doctor_licence', 'doctor_disclosure', 'doctor_photo_note'];
test('doctor: the doctor in step 8 is a sample behind toggles.doctor; the live page keeps the founder', async () => {
  assert.equal(CFG.toggles.doctor, false, 'toggles.doctor must stay off until a real, licensed doctor has signed off (docs/14)');
  for (const [k, v] of Object.entries(CFG.doctor).filter(([k]) => k.startsWith('doctor_') && !k.startsWith('doctor_photo_') || k === 'doctor_photo_note'))
    assert.match(v, /^\[.+\]$/, `config doctor.${k} must stay a [bracketed] placeholder until the real doctor sends it`);
  assert.deepEqual(Object.keys(CFG.doctor).filter(k => k.startsWith('doctor_photo_') && k !== 'doctor_photo_note').map(k => k.slice(13)).sort(), [...DR_PHOTOS].sort(),
    'config.doctor keeps the eleven photo slots of docs/14 (the story page and the shoot)');
  for (const k of DR_PHOTOS) assert.equal(CFG.doctor[`doctor_photo_${k}`], '', `doctor_photo_${k} must stay empty until a real photo exists`);
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  for (const bad of ['id="doctor"', 'sample-dr-', 'data-sample', 'Sample photo', 'ph__tag--sample', 'A California doctor', 'THE DOCTOR'])
    assert.ok(!live.includes(bad), `the live build carries the doctor sample: ${bad}`);
  const r = py(['tools/build_sections.py', '--on', 'doctor', '--out', 'site/preview-doctor.html']);
  assert.equal(r.code, 0, r.out);
  const q = py(['tools/qa_check.py', 'site/preview-doctor.html']);
  assert.match(q.out, /^0 error\(s\)/m, q.out);
  const p = await open(1440, 900, { file: 'preview-doctor.html' });
  await eager(p);
  const info = await heroInfo(p);
  assert.deepEqual(p.errors, []);
  assert.deepEqual(info.steps.map(x => x.slice(0, 3)), STEPS67);
  assert.deepEqual(info.parts, S8_PARTS);
  assert.ok(info.hasDoctor, 'the doctor is missing from step 8 of the preview');
  assert.equal(info.h, 'The doctor who brought it home.');
  assert.equal(info.pts.length, 2, 'two bullets about the doctor (v11: the rest of his story is on the story page)');
  assert.deepEqual(info.end, ['hero8__dr', 'bridge__note']);
  assert.ok(!/Born in China|carried it across|Our founder|OUR FOUNDER/.test(info.text), 'a founder part shows in the doctor version');
  assert.ok(!info.imgs.some(x => /\/fd-/.test(x.src)), 'a founder photo shows in the doctor version');
  const dr = info.figs.filter(x => x.sample);
  assert.deepEqual(dr.map(x => nameOf(x.src)), ['sample-dr-hold'], 'one doctor photo in step 8: holding the plaster');
  for (const x of dr) {
    assert.match(x.src, /^assets\/web\/photo\/sample-dr-hold-\d+\.webp$/, `not a stamped sample: ${x.src}`);
    assert.equal(x.tag, 'Sample photo · replace', `a sample without its tag: ${x.src}`);
    assert.match(x.alt, /^Sample photo, an AI stand-in for the real doctor: /, `a sample whose alt does not say so: ${x.src}`);
    assert.match(x.alt, /wide and rounded, with a dome at the top and bottom and a lobe at each end/, 'the plaster in its real shape: say so');
    assert.ok(x.ok, `a sample did not load: ${x.src}`);
  }
  for (const k of DR_SHOWN) assert.ok(info.text.includes(CFG.doctor[k]), `placeholder ${k} does not show in the preview`);
  assert.ok(info.note.startsWith(CFG.doctor.doctor_disclosure) && info.note.endsWith(CFG.doctor.doctor_photo_note), info.note);
  assert.ok(!/[–—]/.test(info.text), 'a dash in the doctor block');
  for (const re of BANNED) assert.ok(!re.test(info.text), `banned word in the doctor block: ${re}`);
  assert.ok(!/\bapproved\b/i.test(info.text), 'a doctor never "approves" (docs/08)');
  for (const w of [390, 1440]) {
    await p.setViewportSize({ width: w, height: 900 });
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), w, `horizontal scroll at ${w} in preview-doctor.html`);
  }
  await close(p);
});
test('doctor: with real facts and a real photo the doctor block shows them, with no sample left', async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'nx-dr-'));
  const cfg = structuredClone(CFG);
  cfg.toggles.doctor = true;
  Object.assign(cfg.doctor, { doctor_name: 'Dr. Test Person', doctor_short: 'Dr. Person', doctor_credential: 'DACM, L.Ac.', doctor_city: 'Austin, Texas',
    doctor_roots: 'Guangdong', doctor_age: '40',
    doctor_years: '22', doctor_trip_date: 'May 2026', doctor_trip_length: 'Three weeks', doctor_quote: 'A test quote in the doctor\'s own words.',
    doctor_licence: 'L.Ac., Texas, AC-0000', doctor_disclosure: 'Dr. Person is a paid adviser to Norolax.', doctor_photo_note: 'Photos from the clinic.' });
  const REAL = 'assets/web/photo/fd-hero-elder-800.webp';
  for (const k of DR_PHOTOS) cfg.doctor[`doctor_photo_${k}`] = REAL;
  const cfgPath = path.join(tmp, 'doctor.json');
  fs.writeFileSync(cfgPath, JSON.stringify(cfg));
  const out = path.join(SITE, '_test-doctor.html');
  try {
    const r = py(['tools/build_sections.py', '--config', cfgPath, '--out', out]);
    assert.equal(r.code, 0, r.out);
    const html = fs.readFileSync(out, 'utf8');
    const block = html.slice(html.indexOf('id="who"'), html.indexOf('data-section="09-'));
    for (const bad of ['sample-dr-', 'data-sample', 'Sample photo', '[', '{'])
      assert.ok(!block.includes(bad), `the filled-in doctor block still carries "${bad}"`);
    const p = await open(1440, 900, { file: '_test-doctor.html' });
    await eager(p);
    const info = await heroInfo(p);
    assert.ok(info.hasDoctor && info.end[0] === 'hero8__dr');
    const dr = info.figs.filter(x => x.src === REAL);
    assert.equal(dr.length, 1, 'one real doctor photo');
    assert.ok(dr.every(x => !x.sample && !x.tag), JSON.stringify(dr));
    assert.equal(dr[0].alt, 'Dr. Person holding up one Norolax plaster', 'the alt does not name the doctor');
    for (const line of ['Has treated aching backs in Austin, Texas for 22 years.', 'Learned the old outside way from the Miao masters of Guizhou.',
      '"A test quote in the doctor\'s own words."', 'Dr. Test Person, DACM, L.Ac.', 'Licence: L.Ac., Texas, AC-0000'])
      assert.ok(info.text.includes(line), `did not fill in: ${line}`);
    assert.equal(info.note, "Dr. Person is a paid adviser to Norolax. The words above are the doctor's own, agreed in writing. Photos from the clinic.");
    await close(p);
  } finally {
    fs.rmSync(out, { force: true });
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test('recap (v11): 6 the ache, 7 the root problem, 8 the plaster, the story in four pictures, the eleven, why it works; 9 not a patch; 10 what it gives you back; every picture tagged', async () => {
  const p = await open(1440, 900);
  const info = await p.evaluate(() => {
    const T = x => (x?.textContent || '').replace(/\s+/g, ' ').trim();
    const fig = f => ({ img: f?.querySelector('img')?.getAttribute('src') || '', alt: f?.querySelector('img')?.getAttribute('alt') || '', tag: T(f?.querySelector('.ph__tag')) });
    const s8 = document.querySelector('#secret');
    const txt = sel => [...document.querySelectorAll(sel)].map(T);
    return {
      plate: fig(document.querySelector('#problem figure')),
      painted: [...document.querySelectorAll('#problem figure, #root figure, #miao figure')].filter(f => /\/(pt|tcm|rp|pb)-/.test(f.querySelector('img')?.getAttribute('src') || '')).map(fig),
      parts: [...s8.children].map(c => c.id || c.classList[c.classList.length - 1]),
      sayings: [...document.querySelectorAll('.saying')].map(x => [T(x.querySelector('[lang="zh-Hans"]')), T(x.querySelector('b'))]),
      pains: txt('#problem .pains b'), toll: txt('#problem .toll__list li'), h6: txt('#problem h2')[0],
      loop: txt('#root .cycle__k'), loopEnd: txt('#root .loop__end')[0],
      recap: [...document.querySelectorAll('#miao .recap__i')].map(li => ({ ...fig(li.querySelector('figure')), k: T(li.querySelector('.recap__k')), t: T(li.querySelector('.recap__t')) })),
      reveal: { h: txt('#secret .reveal h2, #secret .reveal h3')[0], img: s8.querySelector('.reveal img')?.getAttribute('src') || '', name: txt('#secret .reveal__name')[0] },
      herbs: txt('#herbs .herb:not(.herb--cool) .herb__use'), names: txt('#herbs .herb__en'), cool: document.querySelectorAll('#herbs .herb--cool').length,
      dots: [...document.querySelectorAll('#herbs .herb__dot')].map(i => i.getAttribute('alt') || ''),
      herbNote: txt('#herbs .note'), inStep10: !!document.querySelector('#plaster #herbs, #plaster .herbgrid'),
      why: document.querySelectorAll('#secret .why .why__row > li').length,
      zh: [...document.querySelectorAll('.saying__cn, .reveal__cn, .herb__cn, .herbs__cn')].every(x => x.closest('[lang="zh-Hans"]')),
      xs: [...document.querySelectorAll('#others .xs__card')].map(c => ({ k: T(c.querySelector('.xs__k')),
        facts: [...c.querySelectorAll('.xs__facts b')].map(T), cap: T(c.querySelector('.xs__cap')) })),
      h9: txt('#others h2')[0], fault: txt('#others .fault-line')[0] || '', cmp: txt('#others .cmp tbody th'), label: txt('#plaster .layer__label')[0] || '',
      gains: [...document.querySelectorAll('#plaster .gain')].map(g => ({ ...fig(g.querySelector('figure')), h: T(g.querySelector('.gain__h')), p: T(g.querySelector('.gain__p')) })),
      patch: [6, 7, 8, 9, 10, 11, 13, 14].map(n => document.querySelector(`[data-section^="${String(n).padStart(2, '0')}-"]`)?.textContent || '').join(' ').replace(/\s+/g, ' '),
    };
  });
  assert.deepEqual(p.errors, []);
  // 6 · the ache: the root problem itself, no figure in pain (v8): the anatomical plate, tagged Illustration; then the life
  assert.match(info.plate.img, /\/pb-back-\d+\.webp$/, 'step 6 must show the anatomical plate, not a person in pain');
  assert.equal(info.plate.tag, 'Illustration');
  assert.match(info.plate.alt, /^An anatomical drawing of the lower back/);
  assert.equal(info.h6, 'Your back has run your day long enough.');
  assert.deepEqual(info.pains, ['The morning.', 'The drive.', 'The grandkids.', 'The night.']);
  assert.equal(info.toll.length, 5, 'what it takes from you: five lines');
  // 7 · the root problem: a circle of four drawings, the old saying, the root in one line
  assert.deepEqual(info.loop, ['TIGHT', 'STIFF', 'GUARDED', 'STUCK']);
  assert.match(info.loopEnd, /^That is the root problem: one spot, tight and tired, all day long\./);
  assert.deepEqual(info.sayings.map(x => x[0].replace(/\s/g, '')), ['通则不痛痛则不通']);
  assert.ok(info.sayings.every(x => /^".+"$/.test(x[1])), 'a saying without its English in quotes');
  // the classical pictures (the plate, the loop, the recap's painting and the old way) are all tagged Illustration
  assert.equal(info.painted.length, 4, 'the classical pictures in steps 6 to 8: the plate, the loop, handed down, cooked');
  for (const f of info.painted) {
    assert.equal(f.tag, 'Illustration', `a classical picture without its Illustration tag: ${f.img}`);
    if (/\/pt-/.test(f.img)) assert.match(f.alt, /^A classical (Chinese|channel)/, `a painting whose alt does not say what it is: ${f.img}`);
  }
  // 8 · the plaster first, then the story in four pictures (a recap: the journey is on the story page), the eleven, why
  assert.deepEqual(info.parts, S8_PARTS);
  assert.match(info.reveal.img, /\/nx-still-duo-\d+\.webp$/, '8a opens on the plaster itself');
  assert.equal(info.reveal.h, 'A gāoyào: the old outside way, made to wear.');
  assert.match(info.reveal.name, /gāoyào · the Chinese herbal plaster\. Not a patch\./);
  assert.deepEqual(info.recap.map(x => nameOf(x.img)), ['st-gather', 'pt-transmit', 'tcm-gaoyao-old', 'nx-macro-layer']);
  assert.deepEqual(info.recap.map(x => x.k), ['山 THE MOUNTAIN', '传 HANDED DOWN', '膏 COOKED', '今 NOW, READY TO WEAR']);
  assert.deepEqual(info.recap.map(x => x.tag), ['Dramatization · Model', 'Illustration', 'Illustration', '']);
  for (const x of info.recap) {
    assert.ok(x.alt.length > 20, `a recap picture without a real alt: ${x.img}`);
    assert.ok(x.t && x.t.split(' ').length <= 16, `a recap line is short: ${x.t}`);
  }
  assert.ok(!info.inStep10, 'the eleven botanicals stay in step 8');
  assert.equal(info.names.length, 11, 'all eleven on the page, by name');
  assert.ok(info.dots.length === 11 && info.dots.every(a => a.length > 10), 'each botanical shows its dried herb, with an alt');
  assert.equal(info.herbs.length, 8, 'eight herbs, each with its tradition');
  for (const h of info.herbs) assert.match(h, /^In (Chinese|Miao folk|the folk) medicine|^In the folk medicine of southern China/, `a herb line is not told as tradition: ${h}`);
  assert.equal(info.cool, 3);
  assert.ok(info.herbNote.some(n => n.startsWith('In the US, camphor and menthol are the active ingredients.')), 'the US actives line');
  assert.ok(info.herbNote.some(n => /told as tradition/.test(n) && /not as a claim|not a claim/.test(n)), 'the tradition note');
  assert.equal(info.why, 3, 'why it works: three points');
  assert.ok(info.zh, 'Chinese text not tagged zh-Hans');
  // 9 · not a patch, a gāoyào: not your fault, the cross-section, the table
  assert.match(info.h9, /\?$/, 'step 9 asks its question');
  assert.match(info.fault, /^Not your fault\./);
  assert.equal(info.xs.length, 2);
  assert.match(info.xs[0].k, /^A THIN DRUGSTORE PATCH$/);
  assert.match(info.xs[1].k, /THE 24-HOUR HERB LAYER/);
  assert.deepEqual(info.xs[1].facts, ['11', 'Thick', '17 × 25 cm', 'Up to 24 h']);
  assert.ok(info.xs.every(x => x.cap === 'Illustration, not to scale.'), 'the cross-section is a drawing: say so');
  assert.deepEqual(info.cmp, ['What is in it', 'How long one lasts', 'Nothing to swallow', 'No power or reheating', 'Wear it while you move', 'Covers the whole lower back', 'A tradition behind it']);
  // 10 · what one plaster gives you back: six photographs of a life with it, each a model, a short head and one line
  assert.deepEqual(info.gains.map(g => g.h), ['Right on the ache.', 'All day. All night.', 'Under whatever you wear.', 'Nothing to swallow.', 'You feel it working.', 'Easy to put on.']);
  for (const g of info.gains) {
    assert.equal(g.tag, 'Model', `a benefit photo without its Model tag: ${g.img}`);
    assert.ok(g.alt.length > 20 && g.p.split(' ').length <= 12, `${g.h}: alt or line: ${g.alt} | ${g.p}`);
  }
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
    now: e.querySelector('.pack__now').textContent, per: e.querySelector('.pack__per')?.textContent || null,
    was: e.querySelector('.pack__was:not([hidden])')?.lastChild.textContent || null,
    save: e.querySelector('.pack__save:not([hidden])')?.textContent || null })));
  // v10: no price a day on the cards (it differs by pack); the saving in money ("Save $78")
  const want = Object.values(table[1].packs).map(x => ({ variant: String(x.variant), disabled: !x.available, now: x.price, per: null,
    was: x.was, save: x.save ? `Save ${x.save}` : null }));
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
      free: x.free ? `+${x.free} free` : null, save: x.was ? `Save ${saving(x)}` : null })));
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
const usdOf = v => `$${v.toLocaleString('en-US')}`;
test('offer (live): no Welcome Kit and no rating; the bar names the first free deal; the checks back every saving', async () => {
  const live = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  for (const bad of ['id="kit-5"', 'kit__g', 'kit__meter', 'class="rating', 'Welcome Kit', 'free gifts', 'ebook', 'Mystery gift', 'data-kit-', '1,284'])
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
  assert.deepEqual(await checks(), [`You save ${saving(DEFAULT)} vs single boxes`,
    `${CFG.guarantee.guarantee_name}: ${CFG.guarantee.guarantee_days} nights on your own back, or your money back`, CFG.offer.shipping_line]);
  await close(p);
});

test('offer (gifts): the gift meter fills by pack and the gifts unlock (click, keys, step 16), with chips, the line and the value stack', async () => {
  const out = path.join(SITE, '_test-kit.html');
  const r = py(['tools/build_sections.py', '--on', 'sample', '--out', out]);
  assert.equal(r.code, 0, r.out);
  try {
    const p = await open(1440, 900, { file: '_test-kit.html' });
    const val = g => money(g.value || ''), plus = gs => gs.some(g => String(g.value || '').includes('+')) ? '+' : '';
    const GIFTS = [...KIT].sort((a, b) => a.unlock_boxes - b.unlock_boxes);
    const mine = n => GIFTS.filter(g => n >= g.unlock_boxes);
    const and = xs => xs.length < 2 ? (xs[0] || '') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`;
    const line = n => {           // the same words as build_sections.py kit_line and page.js kitLine
      const got = mine(n).map(g => g.call), next = GIFTS.find(g => n < g.unlock_boxes);
      if (!got.length) return `Choose ${next.unlock_boxes} boxes to unlock ${next.call}.`;
      return next ? `You unlocked ${and(got)}. Choose ${next.unlock_boxes} boxes to add ${next.call}.` : `You unlocked ${and(got)}.`;
    };
    const state = () => p.evaluate(() => {
      const T = e => (e?.textContent || '').replace(/\s+/g, ' ').trim();
      const m = document.querySelector('#kit-5 .kit__meter');
      return {
        tiles: [...document.querySelectorAll('#kit-5 .kit__g')].map(g => ({ name: T(g.querySelector('.kit__name')), on: g.classList.contains('is-on'),
          lock: T(g.querySelector('.kit__lock')), tag: T(g.querySelector('.kit__tag')), val: T(g.querySelector('.kit__val s')), free: T(g.querySelector('.kit__val b')) })),
        stops: [...m.querySelectorAll('.kit__stop')].map(li => ({ at: T(li.querySelector('.kit__at')), get: T(li.querySelector('.kit__get')), on: li.classList.contains('is-on') })),
        fill: getComputedStyle(m).getPropertyValue('--fill').trim(),
        sum: T(document.querySelector('[data-kit-sum]')), now: T(document.querySelector('[data-kit-now]')),
        chips: Object.fromEntries([...document.querySelectorAll('#packs-5 .pack')].map(c => [c.dataset.pack, [...c.querySelectorAll('.pack__gift')].map(T)])),
        stack: [...document.querySelectorAll('[data-stack] .stack-v__gift')].map(T),
        total: T(document.querySelector('.stack-v__total [data-bind="total"]')), save: T(document.querySelector('.stack-v__total [data-bind="save"]')),
        check: T(document.querySelector('.buy__checks [data-bind="save"]')),
        flag6: T(document.querySelector('#packs-5 .pack:last-child .pack__flag')) };
    });
    const expect = async (x, how) => {
      const st = await state(), gs = mine(x.n), at = PACKS.indexOf(x);
      assert.deepEqual(st.tiles.map(t => t.on), KIT.map(g => x.n >= g.unlock_boxes), `${how}: lit tiles`);
      assert.deepEqual(st.tiles.map(t => t.lock), KIT.map(g => x.n >= g.unlock_boxes ? '' : `Unlocks at ${g.unlock_boxes} boxes`), `${how}: lock labels`);
      assert.deepEqual(st.stops.map(s => s.on), PACKS.map((_, i) => i <= at), `${how}: the meter's stops`);
      assert.equal(Number(st.fill), +(at / (PACKS.length - 1)).toFixed(3), `${how}: the meter's fill`);
      assert.equal(st.sum, line(x.n), `${how}: the line under the meter`);
      assert.equal(st.now, and(gs.map(g => g.call)), `${how}: the check under the button`);
      assert.deepEqual(st.stack, gs.map(g => `Free gift: ${g.name} ${g.value || 'Free'}`), `${how}: step 16 gift rows`);
      const total = money(x.was) + gs.reduce((a, g) => a + val(g), 0);
      assert.equal(st.total, `${usdOf(total)}${plus(gs)}`, `${how}: value stack total`);
      assert.equal(st.save, `${usdOf(total - money(x.price))}${plus(gs)}`, `${how}: value stack saving`);
      assert.equal(st.check, saving(x), `${how}: the saving check under the button`);
      assert.equal(await atcLabel(p), ATC(x.price), `${how}: button`);
    };
    const st0 = await state();
    assert.deepEqual(st0.tiles.map(t => t.name), KIT.map(g => g.name));
    assert.deepEqual(st0.tiles.map(t => t.val), KIT.map(g => g.value || ''), 'a struck "worth" only where config has a real value');
    assert.ok(st0.tiles.every(t => t.free === 'Free'), 'every gift says Free');
    assert.ok(st0.tiles.every(t => t.tag === 'Illustration'), 'every gift picture is tagged Illustration until real photos exist');
    assert.deepEqual(st0.stops.map(s => [s.at, s.get]), PACKS.map(x => {
      const k = mine(x.n).length;
      return [`${x.n} boxes`, `${x.free ? `${x.free} free` : 'no box free'}${k ? ` + ${k} gift${k > 1 ? 's' : ''}` : ''}`];
    }), 'one meter stop per pack: boxes, free boxes and gifts');
    assert.deepEqual(st0.chips, Object.fromEntries(PACKS.map(x => [x.id, mine(x.n).map(g => g.short)])), 'each card lists its own gifts');
    assert.equal(st0.flag6, CFG.offer.packs[CFG.offer.packs.length - 1].kit_flag || CFG.offer.packs[CFG.offer.packs.length - 1].flag);
    const all = KIT.reduce((a, g) => a + val(g), 0);
    if (all) assert.equal(await p.$eval('[data-kit-worth]', e => e.textContent), usdOf(all), 'the gifts total is computed from their values');
    else assert.equal(await p.$$eval('[data-kit-worth]', e => e.length), 0, 'no "worth up to" without real values');
    assert.deepEqual(await p.$eval('#kit-5', k => ({ role: k.getAttribute('role'), label: document.getElementById(k.getAttribute('aria-labelledby'))?.textContent.trim(),
      live: k.querySelector('[data-kit-sum]').getAttribute('aria-live') })), { role: 'group', label: `UNLOCK YOUR FREE GIFTS${all ? ` Worth up to ${usdOf(all)}` : ''}`, live: 'polite' });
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
    assert.ok((await p.$eval('.ann', e => e.textContent)).includes('+ free gifts'));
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
const GAL_LIVE = ['nx-use-peel', 'sl-product', 'sl-benefits', 'sl-history', 'sl-story', 'sl-compare', 'sl-offer', 'nx-still-duo', 'nx-macro-layer', 'nx-model-neck', 'nx-model-nurse', 'nx-model-couple'];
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
  // every slide line comes from the funnel's own words (not new claims): each sentence of a live slide is on the sales page,
  // or (v11, the funnel is story page > sales page > checkout) on the story page that leads to it, or is a label
  const story = fs.readFileSync(path.join(SITE, 'story.html'), 'utf8');
  const text = (live + ' ' + story).replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&#x27;|&#39;/g, "'").replace(/\s+/g, ' ');
  for (const line of ['One thick herbal layer, worn right on the ache.', 'Cool first, then a gentle warmth.', 'Wear it all day. Sleep in it.', 'On the spot, not through your stomach.',
    'Older than any pill in your cabinet.', 'Miao medicine is believed to reach back at least 3,000 years.', 'from the outside, right on the spot', 'Never written down. Handed down.', 'master to apprentice',
    'The old way, made new.', 'A black paste from an iron wok, warmed by the fire before every use.', 'The formula, kept whole, in a modern plaster made in Qiandongnan.', 'Relief you wear, not swallow.', 'Why buy one box when the second is free?'])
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
      docs: d ? [...d.querySelectorAll('.doc')].map(x => ({ k: T(x.querySelector('.doc__k')), stamp: !!x.querySelector('.doc__stamp'), stampText: T(x.querySelector('.doc__stamp')),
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
    assert.equal(x.tag, '', `${x.k}: a second tag over the picture (v10: one small badge per document)`);
    assert.equal(x.stampText, 'Sample', `${x.k}: the stamp does not read Sample`);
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
  assert.match(dv.cap, /outside lab/); assert.equal(dv.tag, 'Sample');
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

test('proof (v10): SAMPLE reviews in three places, three formats, and the US doctors wall; never on the live page', async () => {
  // Zed (11 Dec 2026): reviews "at least 3 times on the page… after the introduction of the product, also after the authority
  // figure… testimonial, video reviews, then Amazon or Trustpilot reviews style"; "used by hundreds of doctors in USA… put a
  // sample on that… a small element with sample on it". Review builds and the preview theme only.
  for (const file of ['index.html', 'preview-founder.html', 'preview-doctor.html']) {
    const html = fs.readFileSync(path.join(SITE, file), 'utf8');
    for (const bad of ['id="voices"', 'id="doctors"', 'id="videos"', 'tst__', 'drw__', 'rvw__pics', 'sample-tm-', 'sample-docus-', 'sample-vid-', 'sample-rvp-', '.mp4', '<video', 'samples.bundle.css'])
      assert.ok(!html.includes(bad), `${file} carries a sample proof block: ${bad}`);
  }
  const bundle = fs.readFileSync(path.join(SITE, 'page.bundle.css'), 'utf8');
  for (const c of ['.tst__', '.drw__', '.rvw__', '.rvc', '.vid__', '.rev__stamp', '.stars'])
    assert.ok(!bundle.includes(c), `the live CSS bundle carries a SAMPLE-only style: ${c}`);
  assert.match(fs.readFileSync(path.join(SITE, 'preview-samples.html'), 'utf8'), /<link rel="stylesheet" href="samples\.bundle\.css">/);
  const p = await open(1440, 900, { file: 'preview-samples.html' });
  await p.evaluate(async () => { for (const i of document.querySelectorAll('#voices img, #doctors img, .rvw__pics img')) { i.dataset.lz = i.getAttribute('loading'); i.loading = 'eager'; }
    await Promise.all([...document.querySelectorAll('#voices img, #doctors img, .rvw__pics img')].map(i => i.decode().catch(() => 0))); });
  const info = await p.evaluate(() => {
    const T = e => (e?.textContent || '').replace(/\s+/g, ' ').trim(), S = document.querySelector('#secret');
    const img = i => ({ src: i.getAttribute('src'), alt: i.getAttribute('alt') || '', ok: i.complete && i.naturalWidth > 0, lazy: i.dataset.lz || i.getAttribute('loading') });
    return {
      order: [...S.children].map(c => c.id || c.classList[c.classList.length - 1]),
      tst: [...document.querySelectorAll('#voices .tst__c')].map(c => ({ stamp: T(c.querySelector('.rev__stamp')), ...img(c.querySelector('img')),
        stars: c.querySelector('.stars')?.getAttribute('aria-label'), q: T(c.querySelector('.tst__q')), pts: [...c.querySelectorAll('.tst__pts li')].map(T),
        by: T(c.querySelector('.tst__by')), ver: T(c.querySelector('.tst__ver')), text: T(c) })),
      tstH: T(document.querySelector('#voices h3')),
      drH: T(document.querySelector('#doctors h3')), drPts: [...document.querySelectorAll('#doctors .drw__pts li')].map(T),
      dr: [...document.querySelectorAll('#doctors .drw__c')].map(c => ({ ...img(c.querySelector('img')), tag: T(c.querySelector('.ph__tag')),
        n: T(c.querySelector('.drw__n')), s: T(c.querySelector('.drw__s')), w: T(c.querySelector('.drw__w')) })),
      drText: T(document.querySelector('#doctors')),
      vids: [...document.querySelectorAll('#videos .vid')].map(c => { const v = c.querySelector('video');
        return { stamp: T(c.querySelector('.rev__stamp')), poster: v?.getAttribute('poster'), src: v?.querySelector('source')?.getAttribute('src'),
          type: v?.querySelector('source')?.getAttribute('type'), muted: v?.muted, loop: v?.loop, inline: v?.hasAttribute('playsinline'),
          preload: v?.getAttribute('preload'), auto: v?.hasAttribute('autoplay'), label: v?.getAttribute('aria-label') || '',
          btn: c.querySelector('button.vid__play')?.getAttribute('aria-label'), t: T(c.querySelector('.vid__t')), by: T(c.querySelector('.rev__by')) }; }),
      vidsIn18: document.querySelectorAll('#reviews .vid').length,
      pics: [...document.querySelectorAll('#rvw .rvw__pics img')].map(i => ({ ...img(i), tag: T(i.parentElement.querySelector('.ph__tag')) })),
      picsBefore: !!document.querySelector('#rvw .rvw__sum + .rvw__pics + .rvw__tools'),
      badge: (() => { const b = document.querySelector('#voices .rev__stamp'), t = document.querySelector('#doctors .ph__tag--sample');
        const g = e => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return { bg: s.backgroundColor, color: s.color, tt: s.textTransform, fs: s.fontSize, w: r.width, h: r.height, rot: s.transform }; };
        return { stamp: g(b), tag: g(t), doc: g(document.querySelector('.doc__stamp')), gal: g(document.querySelector('.gal__sample')),
          card: document.querySelector('#voices .tst__c').getBoundingClientRect().width }; })(),
      all: T(document.querySelector('#voices')) + ' ' + T(document.querySelector('#doctors')) + ' ' + T(document.querySelector('#videos')) + ' ' + T(document.querySelector('.rvw__pics')),
    };
  });
  // three places: testimonials right after the plaster (8a); the doctors wall then the videos right after the doctor (8e); step 18
  assert.deepEqual(info.order, ['reveal', 'voices', 'miao', 'herbs', 'why', 'who', 'doctors', 'videos']);
  // 1 · testimonials: a big stamped photo, their line, three quick points, a name, age, city and state
  assert.equal(info.tst.length, 3);
  assert.match(info.tstH, /^One plaster\. Their mornings back\.$/);
  info.tst.forEach((c, i) => {
    assert.equal(c.stamp, 'Sample');
    assert.ok(c.src.startsWith(`assets/web/photo/sample-tm-${i + 1}-`) && c.ok && c.lazy === 'lazy', `testimonial ${i + 1} photo: ${c.src}`);
    assert.match(c.alt, /^Sample photo, an AI stand-in for a real customer: /);
    assert.equal(c.stars, 'Rated 5 out of 5');
    assert.match(c.q, /^"[^"]{12,70}"$/, `a short line in their words: ${c.q}`);
    assert.equal(c.pts.length, 3, 'three quick points');
    for (const x of c.pts) assert.ok(x.split(' ').length <= 9, `a point is a short line: ${x}`);
    assert.match(c.by, /^[A-Z][a-z]+ [A-Z]\. \d{2} · [A-Z][A-Za-z .]+, [A-Z][A-Za-z ]+$/, c.by);
    assert.equal(c.ver, 'Verified buyer');
  });
  // 2 · the doctors wall: eight stamped stand-ins, bracketed names and count, a field and a city each; never "approved"
  assert.equal(info.drH, 'Used by [N] doctors in the USA.');
  assert.equal(info.drPts.length, 3);
  assert.equal(info.dr.length, 8);
  info.dr.forEach((d, i) => {
    assert.ok(d.src.startsWith(`assets/web/photo/sample-docus-${i + 1}-`) && d.ok && d.lazy === 'lazy', `doctor ${i + 1} photo: ${d.src}`);
    assert.match(d.alt, /^Sample photo, an AI stand-in for a real doctor: /);
    assert.equal(d.tag, 'Sample');
    assert.match(d.n, /^Dr\. \[Last name\], (MD|DO|DC|DPT)$/);
    assert.ok(d.s.length > 5 && d.w === '[City, State]', `${d.n}: ${d.s} ${d.w}`);
  });
  assert.ok(!/\bapprov|endorse|certif/i.test(info.drText), 'the doctors wall says "approved", "endorsed" or "certified"');
  // 3 · video reviews (moved from step 18): muted 9:16 loops, nothing loaded before, a stamped poster, a play button
  assert.equal(info.vidsIn18, 0, 'the video reviews moved to step 8');
  assert.equal(info.vids.length, 3);
  info.vids.forEach((v, i) => {
    assert.equal(v.stamp, 'Sample');
    assert.equal(v.poster, `assets/web/photo/sample-vid-${i + 1}-480.webp`);
    assert.equal(v.src, `assets/video/sample-vid-${i + 1}.mp4`);
    assert.ok(fs.existsSync(path.join(SITE, v.src)) && fs.statSync(path.join(SITE, v.src)).size < 600 * 1024, `${v.src}: missing or over 600 KB`);
    assert.ok(v.type === 'video/mp4' && v.muted && v.loop && v.inline && v.preload === 'none' && !v.auto, `video ${i + 1} attributes: ${JSON.stringify(v)}`);
    assert.match(v.label, /^Sample video, an AI stand-in for a real customer: /);
    assert.equal(v.btn, 'Play the sample video');
    assert.ok(v.t.length > 10 && !v.t.includes('['), v.t);
  });
  // step 18 · the customer-photo strip between the rating summary and the filters
  assert.ok(info.picsBefore, 'the customer photos sit between the summary and the filters');
  assert.deepEqual(info.pics.map(x => nameOf(x.src)), [1, 2, 3, 4].map(n => `sample-rvp-${n}`));
  for (const x of info.pics) {
    assert.ok(x.ok && x.tag === 'Sample', `${x.src}: not loaded or not tagged`);
    assert.match(x.alt, /^Sample photo, an AI stand-in for a real customer's photo: /);
  }
  // the SAMPLE marks are one small badge: the same colours, upright, a fraction of the card, never a sash over the picture
  const { stamp, tag, card } = info.badge;
  assert.equal(stamp.bg, tag.bg); assert.equal(stamp.color, tag.color);
  assert.equal(stamp.tt, 'uppercase'); assert.equal(tag.tt, 'uppercase');
  assert.ok(stamp.rot === 'none' && stamp.w < card / 3 && stamp.h < 28, `the stamp is not a small badge: ${JSON.stringify(stamp)}`);
  // and the same badge on the paperwork (12) and the gallery's SAMPLE frame (1): no sash left anywhere
  for (const [k, x] of Object.entries({ doc: info.badge.doc, gal: info.badge.gal }))
    assert.ok(x.bg === stamp.bg && x.color === stamp.color && x.tt === 'uppercase' && x.rot === 'none' && x.fs === stamp.fs, `${k}: not the same small badge: ${JSON.stringify(x)}`);
  assert.ok(info.badge.doc.h < 28 && info.badge.doc.w < 110, `the paperwork stamp is not small: ${JSON.stringify(info.badge.doc)}`);
  // words: relief only, no dashes, no other platform, no banned word
  assert.ok(!/[–—]/.test(info.all), 'a dash');
  assert.ok(!/trustpilot|amazon/i.test(info.all), 'another platform named');
  for (const re of BANNED) assert.ok(!re.test(info.all), `banned word in the proof blocks: ${re}`);
  assert.ok(!/\b(cure[sd]?|heal(s|ed|ing)?|pain[- ]free|gone forever|permanent)\b/i.test(info.all), 'not relief language');
  assert.deepEqual(p.errors, []);
  await close(p);
});

test('proof (v10): a video plays while on screen and pauses when it leaves; the button pauses and plays it; never by itself with reduced motion', async () => {
  const p = await open(390, 844, { file: 'preview-samples.html', reducedMotion: 'no-preference' });
  const state = () => p.$$eval('#videos .vid', a => a.map(c => ({ playing: !c.querySelector('video').paused, cls: c.classList.contains('is-playing'),
    btn: c.querySelector('.vid__play').getAttribute('aria-label') })));
  const can = await p.$eval('#videos video', v => v.canPlayType('video/mp4; codecs="avc1.42E01E"'));
  assert.deepEqual((await state()).map(x => x.playing), [false, false, false], 'a video played before it was on screen');
  await p.locator('#videos .vid').first().scrollIntoViewIfNeeded();
  if (!can) { warn.push('this Chromium cannot play H.264: the video playback test was skipped'); await close(p); return; }
  await p.waitForFunction(() => !document.querySelector('#videos video').paused, null, { timeout: 8000 });
  let s = await state();
  assert.ok(s[0].playing && s[0].cls && s[0].btn === 'Pause the sample video', `the first video did not play on screen: ${JSON.stringify(s[0])}`);
  await p.locator('#videos .vid__play').first().click({ force: true });
  await p.waitForFunction(() => document.querySelector('#videos video').paused && !document.querySelector('#videos .vid').classList.contains('is-playing'), null, { timeout: 4000 });
  s = await state();
  assert.ok(!s[0].playing && !s[0].cls && s[0].btn === 'Play the sample video', 'the button did not pause it');
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(300);
  await p.locator('#videos .vid').first().scrollIntoViewIfNeeded(); await p.waitForTimeout(600);
  assert.equal((await state())[0].playing, false, 'a pause by hand did not stick');
  await p.locator('#videos .vid__play').first().click({ force: true });
  await p.waitForFunction(() => !document.querySelector('#videos video').paused, null, { timeout: 8000 });
  await p.evaluate(() => window.scrollTo(0, 0));
  await p.waitForFunction(() => document.querySelector('#videos video').paused, null, { timeout: 4000 });
  assert.deepEqual(p.errors, []);
  await close(p);
  const r = await open(390, 844, { file: 'preview-samples.html' });          // reduced motion (the default here)
  await r.locator('#videos .vid').first().scrollIntoViewIfNeeded(); await r.waitForTimeout(800);
  assert.equal(await r.$eval('#videos video', v => v.paused), true, 'a video played by itself with reduced motion');
  await r.locator('#videos .vid__play').first().click({ force: true });
  await r.waitForFunction(() => !document.querySelector('#videos video').paused, null, { timeout: 8000 });
  await close(r);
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

test('layout: no words squeezed into an icon column (a grid or flex row never splits a line of text)', async () => {
  // v10: the step 16 deals were a two-column grid (tick | text); the bold deal and the words after it became two grid
  // items and the words fell into the 22 px tick column, one word a line. Any text run longer than 12 characters
  // that renders narrower than 80 px inside a grid or flex row is that bug.
  for (const w of [390, 1440]) {
    const p = await open(w, 900);
    const bad = await p.evaluate(() => {
      const out = [];
      for (const el of document.querySelectorAll('body *')) {
        const d = getComputedStyle(el).display;
        if (!/grid|flex/.test(d) || el.getClientRects().length === 0) continue;
        for (const n of el.childNodes) {
          if (n.nodeType !== 3 || n.textContent.trim().length <= 12) continue;
          const r = document.createRange(); r.selectNodeContents(n);
          const bw = r.getBoundingClientRect().width;
          if (bw > 0 && bw < 80) out.push(`${el.className || el.tagName}: "${n.textContent.trim().slice(0, 40)}" ${Math.round(bw)}px`);
        }
      }
      return out;
    });
    assert.deepEqual(bad, [], `squeezed text at ${w}px: ${bad.join('; ')}`);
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

test('before/after: six big pairs, no words on the pictures, three bullets each; phones swipe one big frame at a time and flip, desktop shows both halves', async () => {
  const p = await open(390, 844, { reducedMotion: 'no-preference' });
  const info = await p.$$eval('#tuesday .bax__case', cs => cs.map(c => ({
    imgs: c.querySelectorAll('.bax__f img').length,
    pts: [...c.querySelectorAll('.bax__pt')].map(x => x.textContent.trim()),
    cap: c.querySelectorAll('figcaption').length,
  })));
  assert.equal(info.length, 6, 'six pairs');
  assert.ok(info.every(c => c.imgs === 2 && c.pts.length === 3 && c.cap === 0), JSON.stringify(info));
  assert.ok(info.every(c => /^Before: /.test(c.pts[0]) && /^The plaster: /.test(c.pts[1]) && /^After: /.test(c.pts[2])), 'each bullet is named for screen readers');
  assert.match(await p.$eval('#tuesday .ba__cap', e => e.textContent), /Illustrative scenes with models, not customer results\. Relief is temporary and results vary\./);
  const row = await p.$eval('#tuesday .bax', e => ({ w: e.querySelector('.bax__pair').getBoundingClientRect().width, sw: e.scrollWidth, cw: e.clientWidth, snap: getComputedStyle(e).scrollSnapType }));
  assert.ok(row.w >= 290 && row.sw > row.cw * 4 && /x/.test(row.snap), `v11: on a phone the six pairs are one row you swipe, one big frame at a time: ${JSON.stringify(row)}`);
  const shown = c => p.$eval(`#tuesday .bax__case:nth-child(${c})`, e => [e.classList.contains('is-after'), getComputedStyle(e.querySelector('.bax__f--a')).opacity]);
  assert.deepEqual(await shown(2), [false, '0'], 'before shows first');
  await p.click('#tuesday .bax__case:nth-child(2) .bax__btn[data-v="a"]');
  await p.waitForTimeout(600);
  assert.deepEqual(await shown(2), [true, '1'], 'a tap on After shows the after picture');
  assert.equal(await p.$eval('#tuesday .bax__case:nth-child(2) .bax__btn[data-v="a"]', b => b.getAttribute('aria-pressed')), 'true');
  await p.$eval('#tuesday .bax__case:nth-child(3)', e => e.scrollIntoView({ block: 'center', behavior: 'instant' }));
  await p.waitForFunction(() => document.querySelector('#tuesday .bax__case:nth-child(3)').classList.contains('is-after'), null, { timeout: 6000 }).catch(() => {});
  assert.equal((await shown(3))[0], true, 'on screen a pair flips on its own');
  assert.equal((await shown(2))[0], true, 'a tapped pair stays where it was put');
  await close(p);
  const q = await open(390, 844);                                               // reduced motion
  await q.$eval('#tuesday .bax__case:nth-child(4)', e => e.scrollIntoView({ block: 'center', behavior: 'instant' }));
  await q.waitForTimeout(3300);
  assert.equal(await q.$eval('#tuesday .bax__case:nth-child(4)', e => e.classList.contains('is-after')), false, 'reduced motion: no flipping');
  await close(q);
  const d = await open(1440, 900);
  const halves = await d.$$eval('#tuesday .bax__case:first-child .bax__f', fs => fs.map(f => { const r = f.getBoundingClientRect(); return { w: Math.round(r.width), o: getComputedStyle(f).opacity }; }));
  assert.ok(halves.length === 2 && halves.every(h => h.w >= 160 && h.o === '1'), 'desktop: both halves side by side, ' + JSON.stringify(halves));
  const tops = await d.$$eval('#tuesday .bax__case', cs => cs.map(c => Math.round(c.getBoundingClientRect().top)));
  assert.ok(tops[0] === tops[1] && tops[1] === tops[2] && tops[3] > tops[0], `v11: three pairs to a row from 1024 (${tops})`);
  assert.equal(await d.$eval('#tuesday .bax__flip', e => getComputedStyle(e).display), 'none', 'desktop: no flip control');
  await close(d);
});

test('short page (v11): the sales page stays short; proof swipes on a phone with arrows and a count; the review wall opens at four', async () => {
  // Zed (11 Dec 2026): "the sales page need to be shorter it's too long with a lot of repeat elements in the story page".
  // v10 measured 46,011 px at 390 (51 screens) live and 63,515 px with every SAMPLE on; v11 keeps the 20 steps and tells
  // the story as a recap. The budgets keep it short: a step that grows back past them fails here.
  const LIVE_MAX = 30000, SAMPLES_MAX = 42000;
  const p = await open(390, 900);
  const live = await p.evaluate(() => document.documentElement.scrollHeight);
  assert.ok(live <= LIVE_MAX, `the live sales page is ${live}px at 390 (budget ${LIVE_MAX}; v10 was 46,011)`);
  assert.equal(await p.$$eval('[data-rail]', r => r.length), 1, 'the live page has one swipe row: the before and after');
  await close(p);
  const q = await open(390, 900, { file: 'preview-samples.html' });
  const all = await q.evaluate(() => document.documentElement.scrollHeight);
  assert.ok(all <= SAMPLES_MAX, `the review build is ${all}px at 390 (budget ${SAMPLES_MAX}; v10 was about 60,000)`);
  const rails = await q.$$eval('[data-rail]', rs => rs.map(r => { const nav = r.nextElementSibling;
    return { label: r.getAttribute('aria-label'), n: r.children.length, over: r.scrollWidth > r.clientWidth + 4, nav: !!nav && nav.classList.contains('rail__nav') && !nav.hidden,
      count: nav?.querySelector('.rail__count')?.textContent, prev: nav?.querySelector('.rail__btn--prev')?.disabled, label2: nav?.querySelector('.rail__btn--next')?.getAttribute('aria-label') }; }));
  assert.deepEqual(rails.map(r => r.label), ['Testimonials', 'Doctors', 'Video reviews', 'Before and after', 'Paperwork', 'Customer photos']);
  for (const r of rails) {
    assert.ok(r.n >= 3 && r.over && r.nav, `${r.label}: a row you swipe on a phone, with its arrows (${JSON.stringify(r)})`);
    assert.equal(r.count, `1 / ${r.n}`);
    assert.equal(r.prev, true, `${r.label}: Previous is off at the start`);
    assert.equal(r.label2, `Next: ${r.label}`);
  }
  await q.click('#tuesday .rail__btn--next');
  await q.waitForFunction(() => document.querySelector('#tuesday .rail__count').textContent === '2 / 6', null, { timeout: 3000 }).catch(() => {});
  assert.equal(await q.$eval('#tuesday .rail__count', e => e.textContent), '2 / 6', 'Next moves one card');
  assert.equal(await q.$eval('#tuesday .rail__btn--prev', b => b.disabled), false);
  const left = await q.$eval('#tuesday .bax', e => e.children[1].getBoundingClientRect().left);
  assert.ok(Math.abs(left - 20) < 3, `the next card snaps to the gutter (${left})`);
  // the review wall opens at four reviews; "Show all 12 reviews" or any filter shows them all
  const wall = () => q.evaluate(() => { const w = document.querySelector('#rvw'), b = w.querySelector('.rvw__all');
    return { short: w.classList.contains('is-short'), shown: [...w.querySelectorAll('.rvc')].filter(c => c.offsetParent).length, total: w.querySelectorAll('.rvc').length,
      btn: !!b && !b.hidden && b.offsetParent !== null, text: b?.textContent.trim(), count: w.querySelector('.rvw__count').textContent.trim(), focus: document.activeElement?.textContent.trim() }; });
  let w = await wall();
  assert.ok(w.short && w.shown === 4 && w.total === 12 && w.btn, JSON.stringify(w));
  assert.equal(w.text, 'Show all 12 reviews');
  assert.equal(w.count, 'Showing 4 of 12 reviews');
  await q.click('#rvw .rvw__all');
  w = await wall();
  assert.ok(!w.short && w.shown === 12 && !w.btn && w.count === 'Showing 12 reviews', JSON.stringify(w));
  assert.equal(w.focus, 'Six hours to my daughter\'s, and I drove it myself', 'focus moves to the first review that was hidden');
  await close(q);
  const f = await open(390, 900, { file: 'preview-samples.html' });
  await f.click('#rvw .rvw__chip[data-filter="5"]');
  assert.equal(await f.$eval('#rvw', e => e.classList.contains('is-short')), false, 'a filter shows every match, not four');
  assert.equal(await f.$eval('#rvw .rvw__all', b => b.hidden), true);
  await close(f);
  // from 1024 every row is a grid again: no arrows, nothing to swipe
  for (const width of [1024, 1440]) {
    const d = await open(width, 900, { file: 'preview-samples.html' });
    const r = await d.$$eval('[data-rail]', rs => rs.map(x => ({ l: x.getAttribute('aria-label'), over: x.scrollWidth > x.clientWidth + 4, nav: getComputedStyle(x.nextElementSibling).display })));
    assert.ok(r.every(x => !x.over && x.nav === 'none'), `${width}: a row still swipes or shows arrows: ${JSON.stringify(r)}`);
    await close(d);
  }
});

test('root problem loop: the four drawings play in turn on screen, a tap shows and holds a step; no autoplay with reduced motion', async () => {
  const state = p => p.$$eval('#root .cycle__f', f => f.map(i => i.classList.contains('is-on')).indexOf(true));
  const pressed = p => p.$$eval('#root .cycle__btn', b => b.map(x => x.getAttribute('aria-pressed')).indexOf('true'));
  const p = await open(390, 844, { reducedMotion: 'no-preference' });
  assert.equal(await p.$$eval('#root .cycle__f', f => f.length), 4, 'four drawings');
  assert.deepEqual(await p.$$eval('#root .cycle__k', k => k.map(x => x.textContent.trim())), ['TIGHT', 'STIFF', 'GUARDED', 'STUCK']);
  assert.equal(await state(p), 0, 'the first drawing shows before the loop is seen');
  await p.waitForTimeout(3800);
  assert.equal(await state(p), 0, 'off screen the loop waits');
  await p.$eval('#root .cycle', c => c.scrollIntoView({ block: 'center', behavior: 'instant' }));
  await p.waitForFunction(() => document.querySelectorAll('#root .cycle__f')[1].classList.contains('is-on'), null, { timeout: 7000 })
    .catch(() => {});
  assert.equal(await state(p), 1, 'on screen it moves to the next drawing');
  assert.equal(await pressed(p), 1, 'the matching step is pressed');
  assert.ok(await p.$eval('#root .cycle__bar', b => b.classList.contains('is-run')), 'the bar runs while it plays');
  const imgs = await p.$$eval('#root .cycle__f', f => f.map(i => i.complete && i.naturalWidth > 0));
  assert.ok(imgs.every(Boolean), 'every drawing loads: ' + JSON.stringify(imgs));
  await p.click('#root .cycle__btn[data-i="3"]');
  assert.equal(await state(p), 3, 'a tap shows that drawing');
  assert.equal(await pressed(p), 3);
  await p.waitForTimeout(4000);
  assert.equal(await state(p), 3, 'and holds it');
  assert.deepEqual(p.errors, []);
  await close(p);
  const q = await open(390, 844);                                               // reduced motion
  await q.$eval('#root .cycle', c => c.scrollIntoView({ block: 'center', behavior: 'instant' }));
  await q.waitForTimeout(3900);
  assert.equal(await state(q), 0, 'reduced motion: no autoplay');
  await q.click('#root .cycle__btn[data-i="2"]');
  assert.equal(await state(q), 2, 'reduced motion: a tap still switches the drawing');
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
