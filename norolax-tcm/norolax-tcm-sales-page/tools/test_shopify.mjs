// test_shopify.mjs: checks the Shopify port (shopify/) before it is uploaded to a duplicated theme.
//
// Run:   node tools/test_shopify.mjs [filter]      (or: npm run test:shopify)
// Needs: Playwright + Chromium, liquidjs and axe-core (npm install), Python 3 (builds the prototype to compare with).
//
// What it covers
//   Schema     every section's {% schema %} is valid for Shopify: unique ids, no blank defaults, known setting types,
//              header labels <= 50 characters, labels <= 55 and info <= 230 (the longest Shopify has accepted from this port),
//              inline rich text limited to b/i/em/strong/a, block names <= 25 characters, <= 50 blocks; the JSON
//              template keeps the docs/02 order, uses the tcm layout, hides step 18 and only sets settings that exist.
//   Liquid     every file parses; no converter markers, prototype paths or hard-coded prices are left in the theme.
//   Parity     the rendered theme (tools/render_shopify.mjs, mock product from the config) shows exactly the
//              prototype's text, step by step and in the header, footer and sticky bar, and every step sits at
//              the same place with the same height at 390 and 1440 px.
//   Commerce   prices, per-day figures and struck single-box prices come from the variants; the cart posts the
//              chosen variant id; the no-JS form posts the default variant; a sold-out pack cannot be chosen.
//   Toggles    with every real-only setting on, each hidden line renders (cutoff, gift, verify lines,
//              scarcity modes); live inventory shows only under the threshold.
//   Founder    step 6 (v9: the whole story in nine acts; 8c in v8), the hero's story, always renders (third person, no name, every photo labelled); his signature
//              stays off the storefront until it is switched on AND the name is filled in without [brackets] AND a
//              real photo is chosen; the theme editor shows it as soon as it is switched on.
//   Doctor     step 6's doctor version (docs/14) stays off the storefront until show_doctor is on AND every doctor fact is
//              filled in without [brackets] AND all eleven real photos are chosen; the founder's story shows until then.
//              The editor shows eleven empty photo slots on the live theme, act by act.
//   Preview    the SAMPLE parts (the doctor's AI stand-ins, frame 2 of the gallery, the paperwork stamps, the review
//              cards) render only while theme.role is unpublished or development AND preview_samples is ticked; on
//              the live theme (role main) not one of them renders, whatever else is switched on. Step 18 renders
//              nothing on the live theme until show_reviews_wall is ticked; real reviews come from a review app block.
//   Media      the kit photos lead until the setting asks for product images; then the product's images show, and
//              any image whose alt text says Model carries the Model tag.
//   Payment    step 5 shows the store's own enabled payment icons (shop.enabled_payment_types), one per method.
//   a11y       axe-core WCAG 2.1 A/AA at 390 and 1440 on the rendered theme; no horizontal scroll 360 to 1920.
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = require('playwright')); }
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SHOP = path.join(ROOT, 'shopify');
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'config', 'page.config.json'), 'utf8'));
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js', { paths: [ROOT] }), 'utf8');
const { Liquid } = require(require.resolve('liquidjs', { paths: [ROOT] }));

const ORDER = ['first-screen', 'problem', 'problem-mechanism', 'solution-mechanism', 'others-fall-short', 'why-effective',
  'before-after', 'proof', 'big-promise', 'usage', 'guarantee', 'offer', 'scarcity', 'reviews', 'faq', 'customer-service'];
const TYPES = new Set(['text', 'textarea', 'html', 'inline_richtext', 'richtext', 'checkbox', 'number', 'select', 'radio', 'range',
  'image_picker', 'video', 'video_url', 'url', 'header', 'paragraph', 'color', 'product', 'collection', 'page', 'link_list']);
const BANNED = [/\bcountdown\b/i, /\bhurry\b/i, /\bcure[sd]?\b/i, /\bheals?\b/i, /\bhealing\b/i, /\bfix(es|ed)?\b/i, /\brepair/i,
  /\bpermanent/i, /\bdetox/i, /\bFDA[- ]approved\b/i, /\bclinically\b/i, /\bmiracle\b/i, /\bmifang\b/i, /秘方/,
  /\bsciatica\b/i, /\barthritis\b/i, /\bherniat/i, /\bfibromyalgia\b/i, /\bneuropathy\b/i, /\bonly \d+ left\b/i, /\bselling out\b/i];
const VID = n => 50000000000 + n;            // mock variant ids from tools/render_shopify.mjs (n = boxes, +100 for style 2)
const BOXES = c => c.boxes || parseInt(c.id, 10);
const PK = CFG.offer.packs, FIRST = PK[0], LAST = PK[PK.length - 1];
const DEF = PK.find(x => x.id === CFG.offer.default_pack);
const cents = v => Math.round(parseFloat(String(v).replace(/[^0-9.]/g, '')) * 100);
const usd = c => '$' + (c / 100).toFixed(2).replace(/\.00$/, '');
const PCT = (was, price) => `Save ${Math.round((was - price) * 100 / was)}%`;   // v8: the card saving, computed from the struck price
const ATC = price => `Claim my offer · ${price}`;
const PLASTERS = c => c.plasters || BOXES(c) * 10;
// the mock store keeps the single box on sale but off the cards when no pack is a single box (render_shopify.mjs)
const HIDDEN_SINGLE = !!CFG.offer.single_box_price && !PK.some(c => BOXES(c) === 1);
const ALL = HIDDEN_SINGLE ? [{ id: '1-box', boxes: 1, price: CFG.offer.single_box_price }, ...PK] : PK;

const SCHEMA_RE = /\{%-?\s*schema\s*-?%\}([\s\S]*?)\{%-?\s*endschema\s*-?%\}/;
const sectionFiles = fs.readdirSync(path.join(SHOP, 'sections')).filter(f => f.endsWith('.liquid'));
const schemaOf = f => JSON.parse(fs.readFileSync(path.join(SHOP, 'sections', f), 'utf8').match(SCHEMA_RE)[1]);
const template = JSON.parse(fs.readFileSync(path.join(SHOP, 'templates', 'product.tcm.json'), 'utf8').replace(/^\/\*[\s\S]*?\*\//, ''));
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? (e.name.startsWith('_') ? [] : walk(path.join(d, e.name))) : [path.join(d, e.name)]);

// ---------------------------------------------------------------- harness
const tests = [], warn = [];
const test = (name, fn) => tests.push({ name, fn });
const run = (cmd, args) => { const r = spawnSync(cmd, args, { cwd: ROOT, encoding: 'utf8' }); return { code: r.status, out: (r.stdout || '') + (r.stderr || '') }; };
const render = (out, ...flags) => { const r = run('node', ['tools/render_shopify.mjs', '--out', `shopify/_preview/${out}`, ...flags]); assert.equal(r.code, 0, r.out); };

const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.png': 'image/png', '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.mp4': 'video/mp4' };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const file = path.join(ROOT, url);
  if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end('not found'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch();
async function open(file, w = 390, h = 844) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  page.errors = []; page.failed = [];
  page.on('pageerror', e => page.errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') page.errors.push('console: ' + m.text()); });
  page.on('response', r => { if (r.url().startsWith(BASE) && r.status() >= 400) page.failed.push(r.status() + ' ' + r.url()); });
  await page.route('**/cart/add.js', route => route.fulfill({ status: 200, contentType: 'application/json', body: '{"items":[]}' }));
  await page.route('**/cart', route => route.fulfill({ status: 200, contentType: 'text/html', body: '<h1>cart</h1>' }));
  await page.goto(`${BASE}/${file}`);
  await page.waitForLoadState('networkidle');
  return page;
}
const close = p => p.context().close();
// The payment icons are the one place the theme differs from the prototype on purpose: the theme draws the store's
// own icons (their names sit in <title>, not in the text), the prototype draws six with their names as SVG text.
const snapshot = p => p.evaluate(() => {
  const norm = t => t.replace(/\s+/g, ' ').trim();
  const pay = norm(document.querySelector('.buy__pay')?.innerText || '');
  const txt = t => norm(pay ? norm(t).replace(pay, '') : t);
  return {
  steps: [...document.querySelectorAll('[data-section]')].map(e => {
    const r = e.getBoundingClientRect();
    return { id: e.dataset.section, y: Math.round(r.top + scrollY), h: Math.round(r.height), text: txt(e.innerText) };
  }),
  chrome: ['.skip', '.ann', '.hdr', '.foot', '#sticky'].map(s => [s, norm(document.querySelector(s)?.textContent || '')]),
  body: txt(document.body.innerText),
  H: document.documentElement.scrollHeight, W: document.documentElement.scrollWidth,
  };
});

// ================================================================= SCHEMA + LIQUID
test('schema: every section schema is valid for Shopify', () => {
  const problems = [];
  for (const f of sectionFiles) {
    let s;
    try { s = schemaOf(f); } catch (e) { problems.push(`${f}: schema is not JSON (${e.message})`); continue; }
    if (!s.name || s.name.length > 25) problems.push(`${f}: name "${s.name}" missing or over 25 characters`);
    const check = (list, where) => {
      const ids = new Set();
      for (const st of list || []) {
        if (!TYPES.has(st.type)) problems.push(`${where}: unknown setting type ${st.type}`);
        if (st.type === 'header' && (st.content || '').length > 50) problems.push(`${where}: header "${st.content}" over 50 characters`);
        // the longest a theme upload has been accepted with (10 Dec 2026: 75-character labels and 289-character info were refused)
        if ((st.label || '').length > 55) problems.push(`${where}.${st.id}: label over 55 characters`);
        if ((st.info || '').length > 230) problems.push(`${where}.${st.id || st.content}: info over 230 characters`);
        if (['header', 'paragraph'].includes(st.type)) continue;
        if (!st.id || ids.has(st.id)) problems.push(`${where}: missing or duplicate id ${st.id}`);
        ids.add(st.id);
        if (!st.label) problems.push(`${where}.${st.id}: no label`);
        if ('default' in st && (st.default === '' || st.default === null)) problems.push(`${where}.${st.id}: blank default`);
        if (st.type === 'inline_richtext' && st.default && (/\n/.test(st.default) || /<(?!\/?(b|i|em|strong|a)\b)[^>]+>/.test(st.default)))
          problems.push(`${where}.${st.id}: inline_richtext default has tags Shopify strips`);
        if (st.type === 'select' && !st.options?.some(o => o.value === st.default)) problems.push(`${where}.${st.id}: select default not an option`);
      }
    };
    check(s.settings, f);
    for (const b of s.blocks || []) {
      if (b.type === '@app') { if (Object.keys(b).length !== 1) problems.push(`${f}: an @app block takes no name or settings`); continue; }   // an app's own block
      if (!b.name || b.name.length > 25) problems.push(`${f} block ${b.type}: name over 25 characters`);
      check(b.settings, `${f} block ${b.type}`);
    }
    if ((s.max_blocks || 0) > 50) problems.push(`${f}: max_blocks over 50`);
  }
  assert.deepEqual(problems, []);
});

test('schema: a copy line\'s id comes from its own text, so a re-port never moves text edited in the theme editor', () => {
  // Shopify stores theme-editor edits by setting id. Positional ids (t001, t002...) would shift every later line when a
  // line is added, and edited text would land on the wrong line. Section copy ids are t_ + 7 hex of the default's SHA-1.
  const problems = [];
  let n = 0;
  for (const f of sectionFiles) {
    const s = schemaOf(f);
    for (const st of s.settings || []) {
      if (/^t\d+$/.test(st.id || '')) problems.push(`${f}: positional copy id ${st.id}`);
      if (!/^t_/.test(st.id || '')) continue;
      n++;
      const want = 't_' + createHash('sha1').update(st.default ?? '', 'utf8').digest('hex').slice(0, 7);
      if (st.id !== want && !st.id.startsWith(want + '_')) problems.push(`${f}: ${st.id} does not match its default (${want})`);
    }
  }
  assert.ok(n > 200, `expected the section copy lines to use text ids, found ${n}`);
  assert.deepEqual(problems, []);
});

test('template: docs/02 order, tcm layout, step 18 guarded, only known settings and blocks', () => {
  assert.equal(template.layout, 'tcm');
  assert.deepEqual(template.order, ORDER);
  assert.ok(template.order.length <= 25, 'more than 25 sections');
  // step 18 guards itself (show_reviews_wall, or the SAMPLE preview), so the template keeps it enabled
  const rv = fs.readFileSync(path.join(SHOP, 'sections', 'tcm-18-reviews.liquid'), 'utf8').replace(SCHEMA_RE, '');
  assert.match(rv, /\{%- if section\.settings\.show_reviews_wall or tcm_preview -%\}\n[\s\S]*<section class="band reviews"[\s\S]*<\/section>\s*\{%- endif -%\}\s*$/, 'step 18 is not wrapped in its guard');
  const rs = schemaOf('tcm-18-reviews.liquid');
  assert.equal(rs.settings.find(x => x.id === 'show_reviews_wall')?.default, !!CFG.toggles.reviews_wall, 'show_reviews_wall must follow config (off until real reviews)');
  assert.ok((rs.blocks || []).some(b => b.type === '@app'), 'step 18 takes no review app block');
  for (const [key, entry] of Object.entries(template.sections)) {
    const schema = schemaOf(`${entry.type}.liquid`);
    const known = new Set((schema.settings || []).map(s => s.id));
    for (const k of Object.keys(entry.settings || {})) assert.ok(known.has(k), `${key}: unknown setting ${k}`);
    const order = entry.block_order || [];
    assert.ok(order.length <= 50, `${key}: more than 50 blocks`);
    for (const bid of order) {
      const b = entry.blocks[bid];
      const def = (schema.blocks || []).find(x => x.type === b.type);
      assert.ok(def, `${key}: block type ${b.type} not in the schema`);
      const bknown = new Set(def.settings.map(s => s.id));
      for (const k of Object.keys(b.settings)) assert.ok(bknown.has(k), `${key}/${bid}: unknown block setting ${k}`);
    }
  }
});

test('liquid: every file parses; no markers, prototype paths or hard-coded prices left', () => {
  const engine = new Liquid();
  const files = walk(SHOP).filter(f => /\.(liquid|json)$/.test(f));
  for (const f of files) {
    const src = fs.readFileSync(f, 'utf8');
    const rel = path.relative(SHOP, f);
    assert.ok(!/[⟦⟧]/.test(src), `${rel}: converter marker left`);
    assert.ok(!/(src|href|srcset)="assets\//.test(src), `${rel}: prototype asset path left`);
    if (f.endsWith('.liquid')) {
      const body = src.replace(SCHEMA_RE, '');
      assert.doesNotThrow(() => engine.parse(body.replace(/\{%-?\s*section\s+'[\w-]+'\s*-?%\}/g, '')), `${rel} does not parse`);
      for (const p of CFG.offer.packs) assert.ok(!body.includes(p.price + '<') && !body.includes(p.per_day), `${rel}: hard-coded price ${p.price}`);
    }
  }
  const layout = fs.readFileSync(path.join(SHOP, 'layout', 'tcm.liquid'), 'utf8');
  assert.match(layout, /\{\{\s*content_for_header\s*\}\}/);
  assert.match(layout, /\{\{\s*content_for_layout\s*\}\}/);
  assert.ok(!/fonts\.googleapis/.test(fs.readFileSync(path.join(SHOP, 'assets', 'tcm-page.css'), 'utf8')), 'theme CSS still imports Google Fonts');
});

test('copy: every schema default is compliant (banned words, no em or en dashes)', () => {
  const bad = [];
  for (const f of sectionFiles) {
    const s = schemaOf(f);
    const all = [...(s.settings || []), ...(s.blocks || []).flatMap(b => b.settings || [])];
    for (const st of all) {
      if (typeof st.default !== 'string') continue;
      const text = st.default.replace(/<[^>]+>/g, ' ');
      for (const re of BANNED) if (re.test(text)) bad.push(`${f}.${st.id}: ${re} in "${text.slice(0, 80)}"`);
      if (/[–—]/.test(text)) bad.push(`${f}.${st.id}: dash in "${text.slice(0, 80)}"`);
    }
  }
  assert.deepEqual(bad, []);
});

// ================================================================= PARITY with the prototype
test('parity: build the prototype and render the theme', () => {
  const b = run('python3', ['tools/build_sections.py']);
  assert.equal(b.code, 0, b.out);
  render('index.html');
});

for (const w of [390, 1440]) {
  test(`parity ${w}px: same text in every step, header, footer and sticky bar; same positions and heights`, async () => {
    const a = await open('site/index.html', w, 900), s = await open('shopify/_preview/index.html', w, 900);
    const A = await snapshot(a), S = await snapshot(s);
    assert.deepEqual(s.errors, [], 'script errors on the theme render');
    assert.deepEqual(s.failed, [], 'requests failed on the theme render');
    assert.deepEqual(S.steps.map(x => x.id), A.steps.map(x => x.id), 'steps differ');
    for (const x of A.steps) {
      const y = S.steps.find(z => z.id === x.id);
      assert.equal(y.text, x.text, `text differs in ${x.id}`);
      assert.ok(Math.abs(y.y - x.y) <= 2 && Math.abs(y.h - x.h) <= 2, `${x.id} moved: prototype y=${x.y} h=${x.h}, theme y=${y.y} h=${y.h}`);
    }
    assert.deepEqual(S.chrome, A.chrome, 'header, footer or sticky bar text differs');
    assert.equal(S.body, A.body, 'page text differs');
    assert.equal(S.H, A.H, 'page height differs');
    assert.equal(S.W, w, 'horizontal scroll');
    await close(a); await close(s);
  });
}

test('parity: every step shows the same pictures, in the same order, with the same alt text (a block with two photos keeps both)', async () => {
  // file name without folder, theme prefix or width: assets/web/photo/nx-ba-lift-after-480.webp and
  // ../assets/tcm-photo-nx-ba-lift-after-480.webp are both nx-ba-lift-after
  const pics = page => page.$$eval('[data-section] img', els => els.map(e => {
    let n = (e.getAttribute('src') || '').split('?')[0].split('/').pop().replace(/^tcm-(?=(eng|herb|hero|photo|logo|print|pattern|scene|pack|kv|font)-)/, '');   // the theme prefix, not a photo named tcm-*
    n = n.replace(/^(eng|herb|hero|photo|logo|print|pattern|scene|pack|kv|font)-/, '').replace(/(-\d+)?\.(webp|png|jpe?g|svg|gif)$/, '');
    const step = e.closest('[data-section]').dataset.section;
    // a gallery thumb in the theme carries its frame's editable alt (one setting per frame), the prototype a short label
    const thumb = step === '01-hero' && !!e.closest('button');
    return { step, n, alt: thumb ? '(thumb)' : e.getAttribute('alt') || '' };
  }));
  const a = await open('site/index.html', 1440, 900), s = await open('shopify/_preview/index.html', 1440, 900);
  const A = await pics(a), S = await pics(s);
  await close(a); await close(s);
  for (const step of [...new Set(A.map(x => x.step))]) {
    assert.deepEqual(S.filter(x => x.step === step), A.filter(x => x.step === step), `pictures differ in step ${step}`);
  }
  const cards = S.filter(x => x.step === '11-before-after' && x.n.startsWith('nx-ba-'));
  assert.equal(new Set(cards.map(x => x.n)).size, 10, 'step 11: five before/after cards need ten different photos');
});

test('liquid: a src, srcset or alt only ever sits on an image (or a media element), never on text', () => {
  const bad = [];
  for (const f of sectionFiles) {
    const body = fs.readFileSync(path.join(SHOP, 'sections', f), 'utf8').replace(SCHEMA_RE, '');
    for (const m of body.matchAll(/<([a-z][a-z0-9]*)\b[^>]*?\s(src|srcset|alt)="/g)) {
      if (!['img', 'source', 'iframe', 'video', 'audio', 'script', 'embed', 'track', 'input'].includes(m[1])) bad.push(`${f}: ${m[2]} on <${m[1]}>`);
    }
  }
  assert.deepEqual(bad, []);
});

// ================================================================= COMMERCE
test('commerce: prices, per-day figures and struck prices come from the variants', async () => {
  const p = await open('shopify/_preview/index.html', 1440, 900);
  const packs = await p.$$eval('#packs-5 .pack', els => els.map(e => ({
    title: e.querySelector('.pack__title').textContent.trim(), per: e.querySelector('.pack__per')?.textContent.trim() || null,
    now: e.querySelector('.pack__now').textContent.trim(), was: e.querySelector('.pack__was')?.textContent.replace('As single boxes ', '').trim() || null,
    flag: e.querySelector('.pack__flag')?.textContent.trim() || null, lines: [...e.querySelectorAll('.pack__lines span')].map(s => s.textContent),
    deal: e.querySelector('.pack__deal')?.textContent || null, free: e.querySelector('.pack__free')?.textContent || null,
    save: e.querySelector('.pack__save:not([hidden])')?.textContent || null, img: e.querySelector('.pack__img img').getAttribute('src'),
    variant: e.querySelector('input').dataset.variant })));
  assert.deepEqual(packs, PK.map(c => {
    const n = BOXES(c);
    // v10: no price a day on the cards; the saving in money; the pack shot for 2, 5 and 8 boxes, else the bundle shot
    return { title: `${n} book box${n > 1 ? 'es' : ''} · ${PLASTERS(c)} plasters`, per: null, now: c.price, was: c.compare_at || null, flag: c.flag || null, lines: c.lines,
      deal: c.deal || null, free: c.free_boxes ? `+${c.free_boxes} free` : null,
      save: c.compare_at ? `Save ${usd(cents(c.compare_at) - cents(c.price))}` : null,
      img: `../assets/tcm-photo-${[2, 5, 8].includes(n) ? `nx-pack-${n}` : `nx-bundle-${Math.min(n, 6)}`}-240.webp`, variant: String(VID(n)) };
  }));
  // the hidden single box keeps its regular price on sale (it is what makes "free" true) but never shows as a card
  if (HIDDEN_SINGLE) assert.equal(await p.$$eval('.pack[data-pack="1-box"]', e => e.length), 0, 'the single box showed as a card');
  assert.equal(await p.$eval('#atc', b => b.textContent.replace(/\s+/g, ' ').trim()), ATC(CFG.offer.packs.find(x => x.id === CFG.offer.default_pack).price));
  await close(p);
});

test('commerce: the cart gets the chosen variant id, then the cart page opens', async () => {
  const p = await open('shopify/_preview/index.html', 390, 844);
  let body = null;
  p.on('request', r => { if (r.url().endsWith('/cart/add.js')) body = r.postDataJSON(); });
  await p.click(`#packs-16 .pack[data-pack="${LAST.id}"]`);
  assert.equal(await p.$eval('#packs-5 .pack__radio:checked', r => r.value), LAST.id, 'step 16 choice did not sync to step 5');
  await p.click('#atc');
  await p.waitForURL('**/cart');
  assert.deepEqual(body, { items: [{ id: VID(BOXES(LAST)), quantity: 1 }] });
  await close(p);
});

test('commerce: without JavaScript the form posts the default variant to /cart/add', () => {
  const html = fs.readFileSync(path.join(SHOP, '_preview', 'index.html'), 'utf8');
  const form = html.match(/<form[^>]*id="buy-form"[^>]*>[\s\S]*?<\/form>/)[0];
  assert.match(form, /action="\/cart\/add"/);
  assert.match(form, new RegExp(`<input[^>]*name="id"[^>]*value="${VID(BOXES(DEF))}"`));
});

test('commerce: a sold-out pack cannot be chosen', async () => {
  render('soldout.html', '--unavailable', LAST.id);
  const p = await open('shopify/_preview/soldout.html', 390, 844);
  assert.deepEqual(await p.$$eval(`.pack__radio[value="${LAST.id}"]`, rs => rs.map(r => r.disabled)), [true, true]);
  await close(p);
});

// ================================================================= PATCH STYLES
test('styles: the switch lists the product styles; a style re-points the cards and the cart gets its variant', async () => {
  const p2 = ALL.map(c => cents(c.price) + 600);                         // neck or knee: every variant $6 dearer
  render('styles.html', '--style-prices', `neck-or-knee=${p2.map(c => (c / 100).toFixed(2)).join(',')}`, '--unavailable', `neck-or-knee:${LAST.id}`);
  const p = await open('shopify/_preview/styles.html', 1440, 900);
  let body = null;
  p.on('request', r => { if (r.url().endsWith('/cart/add.js')) body = r.postDataJSON(); });
  assert.deepEqual(await p.$$eval('#styles-5 .style__radio', rs => rs.map(r => [r.value, r.checked])), [['lower-back', true], ['neck-or-knee', false]]);
  assert.deepEqual(await p.$$eval('#styles-16 .style__name', e => e.map(x => x.textContent)), CFG.offer.styles.map(x => x.name));
  await p.click(`#packs-5 .pack__radio[value="${LAST.id}"]`);
  await p.click('#styles-5 .style__radio[value="neck-or-knee"]');
  const cards = await p.$$eval('#packs-16 .pack', els => els.map(e => [e.querySelector('input').dataset.variant, e.querySelector('input').disabled,
    e.querySelector('.pack__now').textContent, e.querySelector('.pack__was:not([hidden])')?.lastChild.textContent || null,
    e.querySelector('.pack__save:not([hidden])')?.textContent || null]));
  const single = p2[0];
  assert.deepEqual(cards, PK.map(c => {
    const n = BOXES(c), price = p2[ALL.indexOf(c)], was = n > 1 && single * n > price ? single * n : null;
    return [String(VID(100 + n)), c === LAST, usd(price), was ? usd(was) : null, was ? `Save ${usd(was - price)}` : null];   // v10: the saving in dollars
  }));
  assert.equal(await p.$eval('#packs-5 .pack__radio:checked', r => r.value), FIRST.id, 'sold-out pack kept selected');
  assert.equal(await p.$eval('#atc', b => b.textContent.replace(/\s+/g, ' ').trim()), ATC(usd(p2[ALL.indexOf(FIRST)])));
  await p.click('#atc');
  await p.waitForURL('**/cart');
  assert.deepEqual(body, { items: [{ id: VID(100 + BOXES(FIRST)), quantity: 1 }] });
  await close(p);
});

test('styles: a one-option product shows no switch and keeps the pack cards working', async () => {
  render('single.html', '--single-style');
  const html = fs.readFileSync(path.join(SHOP, '_preview', 'single.html'), 'utf8');
  assert.ok(!/class="styles"/.test(html), 'a style switch rendered for a one-option product');
  const p = await open('shopify/_preview/single.html', 390, 844);
  assert.deepEqual(await p.$$eval('#packs-5 .pack__title', e => e.map(x => x.textContent)), PK.map(c => { const n = BOXES(c); return `${n} book box${n > 1 ? 'es' : ''} · ${PLASTERS(c)} plasters`; }));
  assert.equal(await p.$eval('#sticky [data-bind="title"]', e => e.textContent), `${BOXES(DEF)} book box${BOXES(DEF) > 1 ? 'es' : ''}`);
  await close(p);
});

test('styles: the sticky bar and no-JS form use the pack name and default variant, not "style / pack"', async () => {
  const html = fs.readFileSync(path.join(SHOP, '_preview', 'index.html'), 'utf8');
  assert.ok(!/Lower back \/ /.test(html.replace(/<script[\s\S]*?<\/script>/g, '')), 'a combined variant title leaked into the page');
  assert.match(html.match(/<form[^>]*id="buy-form"[^>]*>[\s\S]*?<\/form>/)[0], new RegExp(`name="id"[^>]*value="${VID(BOXES(DEF))}"`));
});

// ================================================================= TOGGLES + MEDIA
test('toggles: every real-only line renders when switched on', async () => {
  render('toggles.html', '--toggles-on');
  const p = await open('shopify/_preview/toggles.html', 1440, 900);
  const text = await p.evaluate(() => document.body.innerText);
  assert.deepEqual(p.errors, []);
  assert.ok(text.includes(CFG.urgency.urgency_cutoff_line), 'shipping cutoff line missing');
  const steps = await p.$$eval('[data-section]', els => els.map(e => e.dataset.section));
  assert.ok(steps.includes('18-reviews'), 'step 18 did not render');
  const html = fs.readFileSync(path.join(SHOP, '_preview', 'toggles.html'), 'utf8');
  assert.ok(!/Liquid error/i.test(html), 'Liquid error in the toggles render');
  await close(p);
});

// v8: the Welcome Kit (gift blocks in the first-screen section, rendered by snippets/tcm-gifts.liquid) and the sample
// rating line. The kit shows on the storefront only once "Show the Welcome Kit" is ticked (real gifts, real values) or on
// a preview theme; the rating line only ever on a preview theme. The header bar names the store's first free deal.
const KIT = (CFG.offer.kit && CFG.offer.kit.gifts) || [];
const kitState = p => p.evaluate(() => {
  const T = e => (e?.textContent || '').replace(/\s+/g, ' ').trim();
  return { tiles: [...document.querySelectorAll('#kit-5 .kit__g')].map(g => ({ name: T(g.querySelector('.kit__name')), val: T(g.querySelector('.kit__val s')),
      on: g.classList.contains('is-on'), lock: T(g.querySelector('.kit__lock')), tag: T(g.querySelector('.kit__tag')), img: g.querySelector('img')?.getAttribute('src') || '' })),
    worth: T(document.querySelector('[data-kit-worth]')), sum: T(document.querySelector('[data-kit-sum]')),
    meter: [...document.querySelectorAll('#kit-5 .kit__stop .kit__at')].map(T),
    chips: [...document.querySelectorAll('#packs-5 .pack')].map(c => [...c.querySelectorAll('.pack__gift')].map(T)),
    stack: [...document.querySelectorAll('[data-stack] .stack-v__gift')].map(T), rating: T(document.querySelector('.rating')), ann: T(document.querySelector('.ann')) };
});
test('offer: the Welcome Kit and the rating line stay off the storefront until real; the switch or a preview theme shows them', async () => {
  const first = PK.find(c => c.free_boxes && c.deal);
  for (const f of ['tcm-01-05-first-screen.liquid', 'tcm-header.liquid']) {
    const st = schemaOf(f).settings.find(x => x.id === 'show_welcome_kit');
    assert.equal(st?.type, 'checkbox', `${f}: show_welcome_kit missing`);
    assert.equal(st.default, !!CFG.toggles.welcome_kit, `${f}: show_welcome_kit must follow config (off until the gifts and values are real)`);
  }
  const gb = schemaOf('tcm-01-05-first-screen.liquid').blocks.find(b => b.type === 'gift');
  assert.ok(gb, 'no "gift" block type in the first-screen section');
  for (const k of ['name', 'short', 'call', 'value', 'unlock', 'image', 'img_asset', 'alt', 'tag']) assert.ok(gb.settings.some(x => x.id === k), `gift block setting ${k} missing`);
  const fs5 = Object.values(template.sections).find(x => x.type === 'tcm-01-05-first-screen');
  assert.deepEqual((fs5.block_order || Object.keys(fs5.blocks)).map(k => fs5.blocks[k]).filter(b => b.type === 'gift').map(b => b.settings.name),
    KIT.map(g => g.name), 'the template carries one gift block per config gift, in order');
  // the live theme, default settings: no kit, no rating, the bar names the first free deal
  const readPreview = f => fs.readFileSync(path.join(SHOP, '_preview', f), 'utf8');
  const live = readPreview('index.html');
  assert.ok(!/kit__g|id="kit-5"|class="rating|Welcome Kit/.test(live.replace(/<script[\s\S]*?<\/script>/g, '')), 'a kit or rating part on the default storefront');
  const p0 = await open('shopify/_preview/index.html', 390, 844);
  const s0 = await kitState(p0);
  assert.ok(s0.ann.startsWith('The Welcome Offer') && s0.ann.includes(first.deal), `header bar: ${s0.ann}`);
  await close(p0);
  // the switch ticked on the live theme: the kit (real gifts) but never the sample rating
  render('kit-live.html', '--toggles-on');
  const p1 = await open('shopify/_preview/kit-live.html', 1440, 900);
  const s1 = await kitState(p1);
  assert.deepEqual(s1.tiles.map(t => [t.name, t.val, t.tag]), KIT.map(g => [g.name, g.value || '', 'Illustration']));
  assert.deepEqual(s1.tiles.map(t => t.img), KIT.map(g => `../assets/tcm-photo-${g.image}-240.webp`), 'a gift tile without its theme picture');
  const n = BOXES(DEF), mine = KIT.filter(g => n >= g.unlock_boxes);
  assert.deepEqual(s1.tiles.map(t => t.on), KIT.map(g => n >= g.unlock_boxes), 'tiles lit for the default pack');
  assert.deepEqual(s1.tiles.map(t => t.lock), KIT.map(g => n >= g.unlock_boxes ? '' : `Unlocks at ${g.unlock_boxes} boxes`));
  const allV = KIT.reduce((a, g) => a + (g.value ? cents(g.value) : 0), 0);
  assert.equal(s1.worth, allV ? usd(allV) : '', 'the gifts total adds up the gift values (none: no "worth up to")');
  assert.deepEqual(s1.meter, PK.map(c => `${BOXES(c)} boxes`), 'the gift meter has one stop per pack card');
  assert.deepEqual(s1.chips, PK.map(c => KIT.filter(g => BOXES(c) >= g.unlock_boxes).map(g => g.short)));
  assert.deepEqual(s1.stack, mine.map(g => `Free gift: ${g.name} ${g.value || 'Free'}`), 'step 16 lists the gifts of the default pack');
  assert.ok(s1.ann.includes('+ free gifts'), 'the header bar names the gifts once they are on');
  assert.equal(s1.rating, '', 'the sample rating line on the live theme');
  assert.deepEqual(p1.errors, []); assert.deepEqual(p1.failed, []);
  await p1.click(`#packs-5 .pack__radio[value="${LAST.id}"]`);
  assert.ok((await kitState(p1)).tiles.every(t => t.on), 'the largest pack lights every gift');
  await close(p1);
  // a preview theme: kit and the sample rating line, above the title, tagged Sample; nothing with the box unticked
  render('kit-preview.html', '--role', 'unpublished');
  render('kit-preview-off.html', '--role', 'unpublished', '--no-preview');
  const pv = readPreview('kit-preview.html');
  assert.match(pv, /class="rating"[\s\S]*?rating__tag">Sample</, 'the sample rating line is missing on the preview theme');
  assert.ok(pv.indexOf('class="rating"') < pv.indexOf('<h1'), 'the rating line sits above the title');
  assert.ok(/id="kit-5"/.test(pv) && (pv.match(/<li class="kit__g"/g) || []).length === KIT.length, 'the kit is missing on the preview theme');
  assert.ok(!/class="rating"/.test(readPreview('kit-preview-off.html')) && !/id="kit-5"/.test(readPreview('kit-preview-off.html')), 'kit or rating with preview_samples unticked');
});

// v11: step 6 is the ache, step 7 the root problem; the journey is on the story page (site/story/). The hero, his
// signature and the doctor live in step 8, in its last block (8e, #who: who brought it home).
const storyOf = html => {
  const m = html.match(/<section[^>]*data-section="06-problem"[\s\S]*?<\/section>[\s\S]*?<section[^>]*data-section="07-problem-mechanism"[\s\S]*?<\/section>/);
  return m ? m[0] : '';
};
const heroOf = html => {
  const m = html.match(/<div class="band band--indigo bridge home hero8" id="who">[\s\S]*?<\/section>/);
  return m ? m[0] : '';
};
const STEPS67 = [['problem', '痛 THE ACHE', 'Your back has run your day long enough.'], ['root', '根 THE ROOT PROBLEM', 'Why it keeps coming back.']];
const S8_PARTS = ['reveal', 'miao', 'herbs', 'why', 'who'];
const FOUNDER_NOTE = 'The photo is a dramatization: the founder is played by a model.';
const heroInfo = p => p.evaluate(() => {
  const H = document.querySelector('#who');
  const t = x => (x?.textContent || '').replace(/\s+/g, ' ').trim();
  const last = c => c.classList[c.classList.length - 1];
  return { steps: ['problem', 'root'].map(id => { const s = document.querySelector('#' + id); return [id, t(s?.querySelector('.eyebrow')), t(s?.querySelector('h2'))]; }),
    acts: document.querySelectorAll('.act, [id^="act-"], .acts').length,
    parts: [...document.querySelector('#secret').children].map(c => c.id || last(c)), end: [...H.querySelector('.wrap').children].map(last),
    h: t(H.querySelector('h3')), pts: [...H.querySelectorAll('.hero8__pts li')].map(t), text: t(H), note: t(H.querySelector('.bridge__note')),
    photo: H.querySelector('.bridge__sign:not(.bridge__sign--dr) .bridge__me img')?.getAttribute('alt'),
    figs: [...H.querySelectorAll('figure')].filter(f => f.querySelector('img') && f.querySelector('.ph__tag')).map(f => ({ tag: t(f.querySelector('.ph__tag')),
      alt: f.querySelector('img').getAttribute('alt') || '', src: f.querySelector('img').getAttribute('src') || '' })),
    imgs: [...H.querySelectorAll('figure img')].map(i => ({ src: i.getAttribute('src'), alt: i.getAttribute('alt'), loading: i.getAttribute('loading'), sizes: i.getAttribute('sizes') })),
    herbsH: t(document.querySelector('#herbs h3')) };
});
const nameOf = src => (src.match(/tcm-photo-([a-z0-9-]+?)-\d+\.webp/) || [, src])[1];
test("founder: the founder's card ends step 8 on the storefront; his signature stays off by default, and while the name has [brackets] or no photo", () => {
  render('founder-off.html');
  const html = fs.readFileSync(path.join(SHOP, '_preview', 'founder-off.html'), 'utf8');
  const plain = heroOf(html);
  assert.ok(plain && /carried it across/.test(plain) && /tcm-photo-fd-home-/.test(plain), 'the hero did not render on the storefront (Zed: "we must have the hero")');
  const story = storyOf(html);
  for (const a of ['problem', 'root']) assert.ok(story.includes(`id="${a}"`), `#${a} did not render on the storefront`);
  assert.ok(!/id="act-|class="who|bridge__sign/.test(story), 'steps 6 and 7 still carry the journey or a hero part (the story page has it)');
  assert.ok(!/bridge__sign/.test(plain), 'the signature rendered with the switch off');
  assert.ok(!/[[\]]|\{\{|⟦/.test(plain.replace(/<[^>]+>/g, '')), 'a bracket or an unrendered tag in the hero block');
  render('founder-brackets.html', '--toggles-on');
  const br = heroOf(fs.readFileSync(path.join(SHOP, '_preview', 'founder-brackets.html'), 'utf8'));
  assert.ok(br && !/bridge__sign/.test(br), 'the signature rendered on the storefront with a [bracketed] name and no photo');
  const s = schemaOf('tcm-08-solution-mechanism.liquid');
  const ids = s.settings.map(x => x.id);
  for (const k of ['show_narrator', 'opt_founder_name', 'founder_photo']) assert.ok(ids.includes(k), `setting ${k} missing`);
  for (const k of ['opt_founder_origin', 'opt_founder_home', 'opt_founder_home_short']) assert.ok(!ids.includes(k), `retired setting ${k} is back`);
  assert.equal(s.settings.find(x => x.id === 'founder_photo').type, 'image_picker');
  assert.equal(s.settings.find(x => x.id === 'show_narrator').default, false);
  assert.match(s.settings.find(x => x.id === 'show_narrator').label, /^Show 8/);
  assert.match(s.settings.find(x => x.id === 'opt_founder_name').default, /\[/, 'the name default should be a [bracketed] placeholder');
  assert.ok(!schemaOf('tcm-06-problem.liquid').settings.some(x => /founder|doctor|narrator/.test(x.id || '')), 'step 6 still carries founder or doctor settings (v10: the hero is step 8)');
});

test('founder: the theme editor shows the signature to fill in; with a real name and photo it signs the end of step 8', async () => {
  render('founder-editor.html', '--toggles-on', '--design-mode');
  const ed = heroOf(fs.readFileSync(path.join(SHOP, '_preview', 'founder-editor.html'), 'utf8'));
  assert.ok(ed && /bridge__sign/.test(ed), 'the theme editor did not show the signature');
  assert.match(ed, /bridge__empty/, 'no photo placeholder in the editor view');
  render('founder-real.html', '--toggles-on', '--founder-real');
  const html = fs.readFileSync(path.join(SHOP, '_preview', 'founder-real.html'), 'utf8');
  assert.ok(!/Liquid error/i.test(html), 'Liquid error in the founder render');
  const ch = heroOf(html);
  assert.ok(ch && /bridge__sign/.test(ch), 'the signature did not render with a real name and a photo');
  assert.ok(!ch.includes('['), 'a bracket shows in the hero block');
  assert.ok(!/bridge__empty/.test(ch), 'the placeholder shows although a photo is chosen');
  const p = await open('shopify/_preview/founder-real.html', 1440, 900);
  const info = await heroInfo(p);
  assert.deepEqual(p.errors, []);
  assert.deepEqual(info.steps, STEPS67, 'step 6: the ache; step 7: the root problem');
  assert.equal(info.acts, 0, 'no acts or story index on the sales page');
  assert.deepEqual(info.parts, S8_PARTS, 'step 8 runs the plaster, the story in four pictures, the eleven, why it works, who brought it home');
  assert.equal(info.h, 'The man who carried it across.');
  assert.equal(info.pts.length, 3, 'three bullets about the founder');
  assert.equal(info.photo, 'The founder of Norolax');
  assert.deepEqual(info.end, ['hero8__who', 'bridge__sign', 'bridge__note']);
  assert.equal(info.note, FOUNDER_NOTE);
  assert.deepEqual(info.figs.map(x => [nameOf(x.src), x.tag]), [['fd-home', 'Dramatization · Model']], 'the founder card photo or its tag changed');
  assert.match(info.figs[0].alt, /^Dramatization with a model: /);
  assert.ok(info.figs.every(x => x.src.includes('tcm-')), 'a hero image is not a theme asset');
  for (const t of ['Test Founder', 'Born in China.', 'Guizhou', 'all eleven whole'])
    assert.ok(info.text.includes(t), `"${t}" missing from the hero block`);
  assert.ok(!/[–—]/.test(info.text), 'a dash in the hero block');
  assert.ok(!/\b(Dr\.?|doctor|physician|M\.D\.|licensed)\b/i.test(info.text), 'a medical title in the founder card');
  assert.equal(info.herbsH, 'Eleven botanicals. Nothing hidden.', 'step 8 names the eleven botanicals in the brand voice');
  await close(p);
});

test('certificates: the paperwork stays off the storefront until every number is real; never a SAMPLE mark or "FDA approved"', async () => {
  const docsOf = h => (h.match(/<div[^>]*class="docs"[\s\S]*?<p class="docs__fine">[\s\S]*?<\/p>/) || [null])[0];
  const def = fs.readFileSync(path.join(SHOP, '_preview', 'index.html'), 'utf8');
  assert.equal(docsOf(def), null, 'the paperwork shows by default');
  render('certs-bracketed.html', '--toggles-on');
  assert.equal(docsOf(fs.readFileSync(path.join(SHOP, '_preview', 'certs-bracketed.html'), 'utf8')), null, 'the paperwork shows with [bracketed] numbers');
  render('certs-editor.html', '--toggles-on', '--design-mode');
  const ed = docsOf(fs.readFileSync(path.join(SHOP, '_preview', 'certs-editor.html'), 'utf8'));
  assert.ok(ed && ed.includes('['), 'the theme editor does not show the paperwork to fill in');
  render('certs-real.html', '--toggles-on', '--certs-real');
  const real = docsOf(fs.readFileSync(path.join(SHOP, '_preview', 'certs-real.html'), 'utf8'));
  assert.ok(real, 'the paperwork did not render with real numbers');
  assert.ok(!real.includes('['), 'a bracket shows in the paperwork');
  assert.ok(!/doc__stamp|>Sample</i.test(real), 'a SAMPLE mark reached the theme');
  assert.ok(!/FDA[- ]approved|\bapproved\b/i.test(real), '"approved" in the paperwork');
  assert.match(real, /not FDA approval \(21 CFR 207\.77\)/);
  for (const v of ['NDC 12345-678-90', 'FEI 1234567890', 'Test Lab Inc.']) assert.ok(real.includes(v), `${v} missing`);
  const p = await open('shopify/_preview/certs-real.html', 390, 844);
  assert.equal(await p.$$eval('.docs .doc', e => e.length), 4);
  assert.deepEqual(p.errors, []);
  await close(p);
});

// the doctor facts and the one photo step 8 shows; the licence and the disclosure are always required
// v11: the doctor's age is told on the story page; step 8 asks only for the facts it shows
const DR_KEYS = ['doctor_name', 'doctor_short', 'doctor_credential', 'doctor_city', 'doctor_years', 'doctor_quote', 'doctor_licence',
  'doctor_disclosure', 'doctor_photo_note'];
const DR_PICKERS = ['doctor_photo_hold'];
const hasDoctor = file => /id="doctor"/.test(heroOf(fs.readFileSync(path.join(SHOP, '_preview', file), 'utf8')));
test("doctor: the founder's card stays on the storefront until the doctor is real (switch on, no [brackets], his photo chosen)", () => {
  render('doctor-off.html');
  assert.ok(!hasDoctor('doctor-off.html'), 'the doctor version rendered with the switch off');
  render('doctor-brackets.html', '--doctor');
  const br = heroOf(fs.readFileSync(path.join(SHOP, '_preview', 'doctor-brackets.html'), 'utf8'));
  assert.ok(br && !/id="doctor"/.test(br) && /fd-home/.test(br), 'with [bracketed] facts the storefront must keep the founder');
  for (const k of [...DR_KEYS.map(k => `opt_${k}`), ...DR_PICKERS]) {
    render('doctor-missing.html', '--doctor-real', '--doctor-blank', k);
    assert.ok(!hasDoctor('doctor-missing.html'), `the doctor version rendered with ${k} not filled in`);
  }
  const s = schemaOf('tcm-08-solution-mechanism.liquid');
  const by = Object.fromEntries(s.settings.filter(x => x.id).map(x => [x.id, x]));
  assert.equal(by.show_doctor?.type, 'checkbox');
  assert.equal(by.show_doctor.default, false, 'show_doctor must default to off');
  assert.match(by.show_doctor.label, /^Show 8/);
  assert.ok(s.settings.some(x => x.type === 'header' && x.content === '8 · The doctor (real doctor only)'), 'no doctor header in the theme editor');
  for (const k of DR_KEYS) {
    assert.ok(by[`opt_${k}`], `setting opt_${k} missing`);
    assert.match(by[`opt_${k}`].default, /^\[.+\]$/, `opt_${k} default should be a [bracketed] placeholder`);
  }
  for (const k of DR_PICKERS) {
    assert.equal(by[k]?.type, 'image_picker', `picker ${k} missing`);
    assert.match(by[k].label, /never generated/, `picker ${k} must say the photo is never generated`);
  }
  assert.deepEqual(s.settings.filter(x => /^doctor_photo_/.test(x.id || '')).map(x => x.id), DR_PICKERS, 'step 8 asks only for the photo it shows');
});

const SAMPLE_RE = /sample|AI stand-in|data-sample|rev__stamp|doc__stamp|gal__sample/i;
const readPreview = f => fs.readFileSync(path.join(SHOP, '_preview', f), 'utf8');
test('preview: on the live theme no SAMPLE part renders, whatever is switched on; only a preview theme with the box ticked shows them', () => {
  // the live theme (role main), in every mode the tests use: not one SAMPLE word, stamp, stand-in or frame
  for (const [out, flags] of [['live-default.html', []], ['live-toggles.html', ['--toggles-on']], ['live-doctor.html', ['--doctor']],
    ['live-editor.html', ['--toggles-on', '--design-mode']], ['live-doctor-editor.html', ['--doctor', '--design-mode']], ['live-media.html', ['--media']]]) {
    render(out, ...flags);
    const h = readPreview(out).replace(/\[[^\]]*\]/g, '');   // the editor shows [bracketed] facts to fill in; those are not SAMPLE parts
    assert.ok(!SAMPLE_RE.test(h), `${out}: a SAMPLE part renders on the live theme (${(h.match(SAMPLE_RE) || [])[0]})`);
    // v8: no SAMPLE review (wall, cards, photos, the 4.8 summary) and no SAMPLE certificate picture, ever, on the live theme
    assert.ok(!/class="rvw|class="rvc|rvw__sum|doc__open|docview|tcm-photo-sample-(rv|cert)-|1,284 reviews/.test(h), `${out}: a SAMPLE review or certificate on the live theme`);
    assert.ok(!/Liquid error/i.test(h), `${out}: Liquid error`);
  }
  // a preview theme with the box unticked: the same
  render('preview-off.html', '--role', 'unpublished', '--no-preview');
  assert.ok(!SAMPLE_RE.test(readPreview('preview-off.html')), 'a SAMPLE part renders with preview_samples unticked');
  // a preview theme (unpublished or development): the doctor's stand-in in step 8, frame 2 of the gallery, the stamped paperwork and review cards
  for (const role of ['unpublished', 'development']) {
    render(`preview-${role}.html`, '--role', role);
    const h = readPreview(`preview-${role}.html`);
    const dr = heroOf(h);
    assert.ok(/id="doctor"/.test(dr), `${role}: the SAMPLE doctor does not show in step 8`);
    assert.ok(dr.includes('tcm-photo-sample-dr-hold-'), `${role}: the doctor's stand-in is missing in step 8`);
    assert.ok(!/bridge__empty/.test(dr), `${role}: an empty slot shows beside the stand-in`);
    assert.ok(!/carried it across|fd-home/.test(dr), `${role}: the founder's card shows beside the doctor`);
    assert.match(h, /class="docs"[\s\S]*doc__stamp/, `${role}: the stamped paperwork does not show`);
    assert.match(h, /id="reviews"[\s\S]*rev__stamp/, `${role}: the SAMPLE review cards do not show`);
    // v8: the four stamped document pictures (opening larger) and the review wall: summary, filters, 8 photo + 4 text reviews
    for (const k of ['gmp', 'iso', 'lab', 'ndc']) assert.match(h, new RegExp(`class="doc__open"[^>]*data-src="[^"]*tcm-photo-sample-cert-${k}-1200\\.webp`), `${role}: SAMPLE document ${k} missing`);
    for (let n = 1; n <= 8; n++) assert.ok(h.includes(`tcm-photo-sample-rv-${n}-`), `${role}: SAMPLE review photo ${n} missing`);
    assert.match(h, /class="rvw__sum"[\s\S]*4\.8 out of 5 · Based on 1,284 reviews/, `${role}: the SAMPLE rating summary does not show`);
    assert.equal((h.match(/<li class="rvc[ "]/g) || []).length, 12, `${role}: twelve SAMPLE reviews expected`);
    assert.equal((h.match(/class="rvw__chip"/g) || []).length, 5, `${role}: five review filters expected`);
    assert.ok(!/Liquid error/i.test(h), `${role}: Liquid error`);
  }
  // in the files: every section that reads tcm_preview carries the switch, and decides it from theme.role
  for (const f of sectionFiles) {
    const t = fs.readFileSync(path.join(SHOP, 'sections', f), 'utf8');
    if (!/tcm_preview/.test(t)) continue;
    assert.ok(schemaOf(f).settings.some(x => x.id === 'preview_samples' && x.default === true), `${f}: reads tcm_preview without the preview_samples setting`);
    assert.match(t, /if theme\.role == 'unpublished' or theme\.role == 'development'/, `${f}: tcm_preview not decided from theme.role`);
  }
});

test('proof (v10): a preview theme shows the SAMPLE testimonials, doctors wall and video reviews in step 8 and the customer photos in step 18, as the prototype does; the live theme shows none, nor loads their styles', async () => {
  for (const [out, flags] of [['proof-live.html', ['--toggles-on']], ['proof-live-doctor.html', ['--doctor', '--design-mode']]]) {
    render(out, ...flags);
    const live = readPreview(out);
    for (const bad of ['id="voices"', 'id="doctors"', 'id="videos"', '<video', '.mp4', 'tcm-preview.css', 'rvw__pics', 'tst__', 'drw__', 'sample-docus-', 'sample-tm-'])
      assert.ok(!live.includes(bad), `${out}: the live theme renders ${bad}`);
  }
  render('proof-preview.html', '--role', 'unpublished');
  const h = readPreview('proof-preview.html');
  assert.ok(!/Liquid error/i.test(h), 'Liquid error');
  assert.match(h, /<link rel="stylesheet" href="[^"]*tcm-preview\.css[^"]*">/, 'the preview theme does not link the SAMPLE styles');
  assert.ok(fs.existsSync(path.join(SHOP, 'assets', 'tcm-preview.css')), 'assets/tcm-preview.css missing');
  for (let n = 1; n <= 3; n++) {
    assert.ok(h.includes(`tcm-photo-sample-tm-${n}-`), `testimonial photo ${n}`);
    assert.match(h, new RegExp(`poster="[^"]*tcm-photo-sample-vid-${n}-480\\.webp[^"]*"`), `video poster ${n}`);
    assert.match(h, new RegExp(`<source src="[^"]*tcm-video-sample-vid-${n}\\.mp4[^"]*" type="video/mp4"`), `video ${n}`);
    const mp4 = path.join(SHOP, 'assets', `tcm-video-sample-vid-${n}.mp4`);
    assert.ok(fs.existsSync(mp4) && fs.statSync(mp4).size < 600 * 1024, `assets/tcm-video-sample-vid-${n}.mp4 missing or over 600 KB`);
  }
  for (let n = 1; n <= 8; n++) assert.ok(h.includes(`tcm-photo-sample-docus-${n}-`), `doctor photo ${n}`);
  for (let n = 1; n <= 4; n++) assert.ok(h.includes(`tcm-photo-sample-rvp-${n}-`), `customer photo ${n}`);
  // in the browser: the same order, words and styles as the prototype's review build
  const grab = p => p.evaluate(() => {
    const T = e => (e?.textContent || '').replace(/\s+/g, ' ').trim();
    const c = document.querySelector('#voices .tst__c'), d = document.querySelector('#doctors .drw__ph img');
    return { order: [...document.querySelector('#secret').children].map(x => x.id || x.classList[x.classList.length - 1]),
      voices: T(document.querySelector('#voices')), doctors: T(document.querySelector('#doctors')), videos: T(document.querySelector('#videos')),
      pics: [...document.querySelectorAll('#rvw .rvw__pics img')].map(i => i.alt), tst: document.querySelectorAll('#voices .tst__c').length,
      dr: document.querySelectorAll('#doctors .drw__c').length, vids: document.querySelectorAll('#videos video[preload="none"][muted], #videos video[preload="none"]').length,
      radius: c && getComputedStyle(c).borderRadius, ratio: d && getComputedStyle(d).aspectRatio, stamp: getComputedStyle(document.querySelector('#voices .rev__stamp')).textTransform,
      rails: [...document.querySelectorAll('[data-rail]')].map(r => r.getAttribute('aria-label')),
      short: [document.querySelector('#rvw')?.classList.contains('is-short'), document.querySelector('#rvw .rvw__all')?.hidden === false] };
  });
  const p = await open('shopify/_preview/proof-preview.html', 1440, 900);
  const shop = await grab(p);
  assert.deepEqual(p.errors, []);
  await close(p);
  const q = await open('site/preview-samples.html', 1440, 900);
  const proto = await grab(q);
  await close(q);
  assert.deepEqual(shop.order, ['reveal', 'voices', 'miao', 'herbs', 'why', 'who', 'doctors', 'videos']);
  assert.deepEqual([shop.tst, shop.dr, shop.vids, shop.pics.length], [3, 8, 3, 4]);
  for (const k of ['voices', 'doctors', 'videos', 'pics', 'radius', 'ratio', 'stamp', 'rails', 'short']) assert.deepEqual(shop[k], proto[k], `${k} differs from the prototype`);
  // v11: the same six swipe rows as the prototype, and the review wall opens at four with "Show all 12 reviews"
  assert.deepEqual(shop.rails, ['Testimonials', 'Doctors', 'Video reviews', 'Before and after', 'Paperwork', 'Customer photos']);
  assert.deepEqual(shop.short, [true, true]);
  assert.equal(shop.radius, '24px', 'the SAMPLE styles did not load on the preview theme');
});

test('doctor: the editor on the live theme shows the empty photo slot, never a stand-in', () => {
  render('doctor-editor.html', '--doctor', '--design-mode');
  const ed = heroOf(fs.readFileSync(path.join(SHOP, '_preview', 'doctor-editor.html'), 'utf8'));
  assert.ok(/id="doctor"/.test(ed), 'the theme editor did not show the doctor version with the switch on');
  assert.equal((ed.match(/class="bridge__empty"/g) || []).length, DR_PICKERS.length, 'the editor should show the one empty photo slot in step 8');
  assert.ok(!/sample-dr-/.test(ed), 'a stand-in shows in the live editor');
  assert.ok(!/fd-home|carried it across/.test(ed), "the founder's card shows beside the doctor in the editor");
  assert.ok(!/Liquid error/i.test(ed), 'Liquid error in the doctor editor render');
});

test("doctor: with real facts and a real photo the storefront shows the doctor at the end of step 8", async () => {
  render('doctor-real.html', '--doctor-real');
  const html = fs.readFileSync(path.join(SHOP, '_preview', 'doctor-real.html'), 'utf8');
  assert.ok(!/Liquid error/i.test(html), 'Liquid error in the doctor render');
  const ch = heroOf(html);
  assert.ok(/id="doctor"/.test(ch), 'the doctor version did not render');
  assert.ok(!/[[\]]|\{\{|⟦/.test(ch.replace(/<[^>]+>/g, '')), 'a bracket or an unrendered tag in the doctor block');
  assert.ok(!/bridge__empty|fd-home|bridge__sign"|carried it across/.test(ch), 'a placeholder or a founder part shows in the doctor block');
  const p = await open('shopify/_preview/doctor-real.html', 1440, 900);
  const info = await heroInfo(p);
  assert.deepEqual(p.errors, []);
  assert.deepEqual(info.steps, STEPS67);
  assert.deepEqual(info.parts, S8_PARTS);
  assert.equal(info.h, 'The doctor who brought it home.');
  assert.deepEqual(info.end, ['hero8__dr', 'bridge__note']);
  const dr = info.imgs.filter(x => x.src.endsWith('tcm-photo-fd-journey-800.webp'));
  assert.equal(dr.length, 1, 'the chosen doctor photo');
  assert.ok(dr.every(x => x.loading === 'lazy' && x.sizes), JSON.stringify(dr));
  assert.deepEqual(dr.map(x => x.alt), ['Dr. Person holding up one Norolax plaster'], 'the doctor photo alt does not name him');
  for (const t of ['Has treated aching backs in Austin, Texas for 22 years.', 'Learned the old outside way from the Miao masters of Guizhou.',
    "A test quote in the doctor's own words.", 'Dr. Test Person, DACM, L.Ac.', 'Licence: L.Ac., Texas, AC-0000'])
    assert.ok(info.text.includes(t), `"${t}" missing from the doctor block`);
  assert.ok(info.note.startsWith('Dr. Person is a paid adviser to Norolax.') && info.note.includes("The words above are the doctor's own, agreed in writing."), info.note);
  assert.ok(!/[–—]/.test(info.text), 'a dash in the doctor block');
  assert.equal(info.herbsH, 'Eleven botanicals. Nothing hidden.', 'step 8 keeps the brand voice in both versions');
  for (const w of [390, 1440]) {
    await p.setViewportSize({ width: w, height: 900 });
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), w, `horizontal scroll at ${w} in the doctor render`);
  }
  await close(p);
});

test('scarcity: live inventory shows only below the threshold', async () => {
  render('scarce.html', '--scarcity', 'live_inventory', '--inventory', '42');
  render('plenty.html', '--scarcity', 'live_inventory', '--inventory', String(CFG.scarcity.threshold + 1));
  const a = fs.readFileSync(path.join(SHOP, '_preview', 'scarce.html'), 'utf8');
  const b = fs.readFileSync(path.join(SHOP, '_preview', 'plenty.html'), 'utf8');
  const line = h => (h.match(/<p class="scarcity__line">([\s\S]*?)<\/p>/g) || []).join(' ').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ');
  assert.match(line(a), /\b42\b/, 'live count missing under the threshold');
  assert.equal(line(b), '', 'a scarcity line showed above the threshold');
});

test('media: product photos stay out of the gallery until the setting asks for them', async () => {
  render('images.html', '--images-only');
  const p = await open('shopify/_preview/images.html', 390, 844);
  assert.match(await p.$eval('#gal-img', i => i.getAttribute('src')), /tcm-photo-nx-use-peel-1200\.webp$/);
  const thumbs = await p.$$eval('.gal__thumb', t => t.map(b => [b.dataset.model === '1', !!b.querySelector('.gal__tag')]));
  assert.deepEqual(thumbs, [...Array(9).fill([false, false]), ...Array(3).fill([true, true])],
    'in action, six story slides, the still life and the close up, then the three of people tagged Model (v10: the knee photo is out)');
  // peel, press, wear: the two frames are theme assets behind data-src, each tagged Model
  const anim = await p.evaluate(() => ({
    on: document.querySelector('.gal__main').classList.contains('is-anim'),
    frames: [...document.querySelectorAll('.gal__frame img')].map(i => i.dataset.src),
    tags: document.querySelectorAll('.gal__frame .gal__ftag').length,
  }));
  assert.equal(anim.on, true);
  assert.ok(anim.frames.length === 2 && anim.frames.every(s => /tcm-photo-nx-use-(press|wear)-800\.webp$/.test(s)), JSON.stringify(anim.frames));
  assert.equal(anim.tags, 2);
  assert.deepEqual(p.failed, []);
  await close(p);
});

test('gallery: the story slides are theme assets; the offer slide shows only while the store sells its packs at its prices; SAMPLE frames on a preview theme only', async () => {
  const SLIDES = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets', 'photo', 'slides.json'), 'utf8')).slides;
  const live = SLIDES.filter(x => !x.sample).map(x => x.id);
  const frames = p => p.$$eval('.gal__thumb', t => t.map(b => ({ src: b.dataset.src, alt: b.dataset.alt, slide: b.dataset.slide === '1' })));
  // prices as in config: every slide, the offer one included, each with every word on it as its alt text
  const p = await open('shopify/_preview/index.html', 1440, 900);
  const f = await frames(p);
  const ids = f.filter(x => x.slide).map(x => (x.src.match(/tcm-photo-(sl-[a-z]+)-1200\.webp/) || [])[1]);
  assert.deepEqual(ids, live, 'the six live slides, in order, as theme assets');
  for (const x of f.filter(x => x.slide)) {
    const sl = SLIDES.find(y => x.src.includes(`tcm-photo-${y.id}-1200`));
    assert.equal(x.alt, sl.alt, `${sl.id}: the theme's alt is not every word on the slide`);
  }
  await p.click('.gal__thumb:nth-child(2)');
  await p.hover('.gal__main');
  await p.click('.gal__nav--next');
  assert.equal(await p.$$eval('.gal__thumb', t => t.findIndex(b => b.getAttribute('aria-pressed') === 'true')), 2, 'the arrows work in the theme');
  assert.deepEqual(p.failed, []);
  await close(p);
  // any other price or deal, in any style, or a missing pack: the slide with the old prices stays out; the rest stay
  for (const [out, flags] of [['offer-style-price.html', ['--style-prices', 'neck-or-knee=39,45,117']],
    ['offer-prices.html', ['--prices', '39,39,119']], ['offer-single.html', ['--prices', '35,39,117']]]) {
    render(out, ...flags);
    const q = await open(`shopify/_preview/${out}`, 390, 844);
    const g = await frames(q);
    assert.ok(!g.some(x => /sl-offer/.test(x.src)), `${out}: the offer slide shows prices the store does not charge`);
    assert.equal(g.filter(x => x.slide).length, live.length - 1, `${out}: the other slides stay`);
    await close(q);
  }
  // the snippet itself: the guard reads the variant metafields; no SAMPLE frame, tag or stand-in anywhere in the theme
  const snip = fs.readFileSync(path.join(SHOP, 'snippets', 'tcm-gallery.liquid'), 'utf8');
  assert.match(snip, /\{%- if tcm_offer_slide_ok -%\}<button[^>]*tcm-photo-sl-offer-1200/);
  for (const pk of CFG.offer.packs) assert.ok(snip.includes(`v.metafields.norolax.deal.value == '${pk.deal}'`), `the guard does not check "${pk.deal}"`);
  const unguarded = snip.replace(/\{%- if tcm_preview -%\}[\s\S]*?\{%- endif -%\}/g, '');
  assert.ok(!/sl-reviews|sample-dr-hold|data-sample|gal__sample/.test(unguarded), 'a SAMPLE frame in the gallery outside {%- if tcm_preview -%}');
  for (const file of walk(SHOP).filter(x => !x.includes('_preview') && !/\.(css|webp|liquid)$/.test(x))) {   // nor in the scripts or the template
    const t = fs.readFileSync(file, 'utf8');
    assert.ok(!/sl-reviews|sample-dr-hold|gal__sample"/.test(t), `${path.relative(SHOP, file)} carries a SAMPLE frame`);
  }
  // a preview theme: the doctor holding the plaster is frame 2, the reviews slide sits before the offer, each stamped SAMPLE
  render('gallery-preview.html', '--role', 'unpublished');
  const pv = await open('shopify/_preview/gallery-preview.html', 1440, 900);
  const pf = await pv.$$eval('.gal__thumb', t => t.map(b => (b.dataset.src.match(/tcm-photo-([a-z0-9-]+?)-\d+\.webp/) || [])[1]));
  assert.equal(pf[1], 'sample-dr-hold', `frame 2 is not the SAMPLE doctor: ${pf.join(', ')}`);
  assert.ok(pf.indexOf('sl-reviews') > 0 && pf.indexOf('sl-reviews') < pf.indexOf('sl-offer'), `the reviews slide is not before the offer: ${pf.join(', ')}`);
  await pv.click('.gal__thumb:nth-child(2)');
  assert.ok(await pv.$eval('.gal__main', m => m.classList.contains('is-sample') && !!m.querySelector('.gal__sample')), 'frame 2 shows without its SAMPLE stamp');
  assert.deepEqual(pv.errors, []);
  assert.deepEqual(pv.failed, []);
  await close(pv);
  // the editor: one alt text per frame, the slides' as a text area (every word on the slide)
  const schema = JSON.parse(fs.readFileSync(path.join(SHOP, 'sections', 'tcm-01-05-first-screen.liquid'), 'utf8').match(/\{% schema %\}([\s\S]*?)\{% endschema %\}/)[1]);
  const alts = schema.settings.filter(x => /^gallery_alt_\d+$/.test(x.id));
  assert.equal(alts.length, 12);   // v10: the knee photo is out
  assert.deepEqual(alts.map(x => x.type), ['text', ...Array(6).fill('textarea'), ...Array(5).fill('text')]);
  assert.match(alts[6].info, /shows only while the product sells/);
});

test('payment: step 5 shows one icon per payment method the store has switched on', async () => {
  const p = await open('shopify/_preview/index.html', 1440, 900);
  const icons = await p.$$eval('.buy__pay svg', s => s.map(x => [x.getAttribute('class'), x.querySelector('title')?.textContent]));
  assert.deepEqual(icons, ['visa', 'master', 'american_express', 'paypal', 'apple_pay', 'google_pay'].map(t => ['pay__i', t]));
  assert.ok(fs.readFileSync(path.join(SHOP, 'sections', 'tcm-01-05-first-screen.liquid'), 'utf8').includes('shop.enabled_payment_types'));
  await close(p);
});

test('media: product images replace the art in the gallery when the setting says so', async () => {
  render('media.html', '--media');
  const p = await open('shopify/_preview/media.html', 390, 844);
  const g = await p.evaluate(() => ({
    main: document.querySelector('#gal-img').getAttribute('src'), alt: document.querySelector('#gal-img').alt,
    thumbs: [...document.querySelectorAll('.gal__thumb')].map(t => t.dataset.alt),
    model: document.querySelector('.gal__main').classList.contains('is-model'),
    tags: [...document.querySelectorAll('.gal__thumb')].map(t => !!t.querySelector('.gal__tag')),
    anim: !!document.querySelector('.gal__anim') || document.querySelector('.gal__main').classList.contains('is-anim'),
  }));
  assert.equal(g.anim, false, 'product photos: no peel, press, wear frames over them');
  assert.match(g.main, /tcm-photo-nx-model-back-800/);
  assert.equal(g.alt, 'Model test image one');
  assert.deepEqual(g.thumbs, ['Model test image one', 'Test image two, no person']);
  assert.equal(g.model, true, 'the first image shows a person: Model on the main image');
  assert.deepEqual(g.tags, [true, false], 'Model tag only on the thumbnail whose alt text says Model');
  await p.click('.gal__thumb:nth-child(2)');
  assert.equal(await p.$eval('#gal-img', i => i.alt), 'Test image two, no person');
  assert.equal(await p.$eval('.gal__main', m => m.classList.contains('is-model')), false);
  await close(p);
});

// ================================================================= LAYOUT + a11y
const packOverlaps = p => p.$$eval('.pack', cards => {
  const bad = [], parts = ['.pack__radio', '.pack__img', '.pack__deal', '.pack__title', '.pack__lines', '.pack__save', '.pack__per', '.pack__now', '.pack__was', '.pack__flag'];
  const hit = (a, b) => a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5;
  for (const c of cards) {
    if (!c.offsetParent) continue;
    const box = c.getBoundingClientRect(), id = (c.closest('[id]')?.id || '') + ' ' + c.dataset.pack;
    const r = parts.map(s => [s, c.querySelector(s)]).filter(([, e]) => e).map(([s, e]) => [s, e.getBoundingClientRect()]);
    for (const [s, b] of r) if (s !== '.pack__flag' && (b.left < box.left - 0.5 || b.right > box.right + 0.5 || b.bottom > box.bottom + 0.5)) bad.push(`${id}: ${s} spills out of the card`);
    for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) if (hit(r[i][1], r[j][1])) bad.push(`${id}: ${r[i][0]} overlaps ${r[j][0]}`);
  }
  return bad;
});

test('layout: pack cards never overlap, with real prices and with long ones, 360 to 1920', async () => {
  render('longprices.html', '--prices', ALL.map((c, i) => (1299.95 + 1100 * i).toFixed(2)).join(','));
  const bad = [];
  for (const file of ['index.html', 'longprices.html']) for (const w of [360, 390, 768, 1024, 1180, 1280, 1440, 1920]) {
    const p = await open(`shopify/_preview/${file}`, w, 900);
    bad.push(...(await packOverlaps(p)).map(m => `${file} ${w}px ${m}`));
    await close(p);
  }
  assert.deepEqual(bad, []);
});

test('layout: no horizontal scroll from 360 to 1920 on the theme render', async () => {
  for (const w of [360, 390, 768, 1024, 1280, 1440, 1920]) {
    const p = await open('shopify/_preview/index.html', w, 900);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    assert.equal(sw, w, `horizontal scroll at ${w}px (${sw})`);
    await close(p);
  }
});

for (const [w, h] of [[390, 844], [1440, 900]]) {
  test(`a11y ${w}px: axe-core WCAG 2.1 A/AA on the theme render`, async () => {
    const p = await open('shopify/_preview/index.html', w, h);
    await p.addScriptTag({ content: AXE });
    const res = await p.evaluate(async () => {
      const r = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }, resultTypes: ['violations'] });
      return r.violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, nodes: v.nodes.slice(0, 3).map(n => n.target.join(' ')) }));
    });
    const bad = res.filter(v => v.impact === 'serious' || v.impact === 'critical');
    for (const v of res.filter(v => !bad.includes(v))) warn.push(`axe ${w}px ${v.impact}: ${v.id} (${v.n})`);
    assert.deepEqual(bad, [], JSON.stringify(bad, null, 2));
    await close(p);
  });
}

// ================================================================= RUN
const only = process.argv.slice(2).join(' ');
let failed = 0, ran = 0;
for (const t of tests) {
  if (only && !t.name.includes(only) && !t.name.startsWith('parity: build')) continue;
  ran++;
  const t0 = Date.now();
  try { await t.fn(); console.log(`  ok    ${t.name}  (${Date.now() - t0} ms)`); }
  catch (e) { failed++; console.log(`  FAIL  ${t.name}\n        ${String(e && e.message || e).split('\n').slice(0, 30).join('\n        ')}`); }
}
for (const w of warn) console.log(`  note  ${w}`);
console.log(`\n${ran - failed} passed, ${failed} failed`);
await browser.close();
server.close();
process.exit(failed ? 1 : 0);
