// test_story.mjs: checks the story advertorial (the prelander, docs/16) and its Shopify port.
//
// Run:   node tools/test_story.mjs [filter]          (or: npm run test:story)
//        --no-build   test the files as they are (npm run check builds and ports first)
// Needs: Playwright + Chromium and liquidjs (as the other tests), Python 3 (builds the story and the port).
//
// What it covers
//   Page       "Advertisement" is the first text on the page, then the headline, the deck and the lead picture; nine
//              chapters in order, then the offer, then the end (red-flag line, disclosure, picture credits); one h1.
//   Pictures   every picture loads (after scrolling, lazy ones too) at its real size, no request fails; every picture
//              of a person or a painting carries its honesty chip (photos.json kind: Model, Dramatization, Sample
//              photo, Illustrative scene, Illustration); the chips are small and sit inside the picture's corner.
//   Buttons    3 or 4 buttons in the story plus the sticky bar, every one to config story.sales_url, never "Buy now";
//              the ad's parameters ride along (never ?view=); the sticky bar shows on phones after the first third,
//              hides while the offer is on screen, never shows from 768 px.
//   Layout     no horizontal scroll at 360, 390, 768, 1024 and 1440; body text 17 px on phones, 19 px from 1024.
//   Copy       no banned word (docs/08), no em or en dash, "patch" never names Norolax, no per-day or per-plaster
//              price and no "best value", the red-flag line, the disclosure and the label claim word for word,
//              Chinese only inside lang="zh-Hans" and only with the characters the font subset holds.
//   Offer      the packs, prices and the offer line come from config (true numbers only), the recommended pack is on.
//   Hero       the live build shows nothing of the doctor; the doctor build shows SAMPLE chips on all eleven of his
//              photos, his facts in [brackets], and none of the founder's dramatizations.
//   Shopify    tools/port_story.py's files: the schema is valid (the same limits as test_shopify), copy ids come from
//              their text, the fixed lines stay in code, the CTA URL is one setting; the section renders with LiquidJS
//              (mock product from config) to exactly the prototype's text and height, the cards follow the variants,
//              a missing product shows no prices, the gifts phrase setting adds the gifts to the offer line.
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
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
const PHOTOS = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(ROOT, 'assets', 'photo', 'photos.json'), 'utf8')).photos.map(p => [p.name, p]));
const CJK_OK = new Set(JSON.parse(fs.readFileSync(path.join(ROOT, 'assets', 'fonts', 'fonts.json'), 'utf8')).chinese_characters);
const { Liquid } = require(require.resolve('liquidjs', { paths: [ROOT] }));

const args = process.argv.slice(2);
const FILTER = args.find(a => !a.startsWith('--'));
const SALES = CFG.story.sales_url;
const LIVE = 'site/story.html', DOCTOR = 'site/story-preview-doctor.html';
const THEME = 'shopify/_preview/story.html';
const WIDTHS = [360, 390, 768, 1024, 1440];
const BANNED = [/\bcountdown\b/i, /\bhurry\b/i, /\bcure[sd]?\b/i, /\bheals?\b/i, /\bhealing\b/i, /\bfix(es|ed)?\b/i, /\brepair/i,
  /\bpermanent/i, /\bdetox/i, /\bFDA[- ]approved\b/i, /\bapproved\b/i, /\bclinically\b/i, /\bmiracle\b/i, /\bmifang\b/i, /秘方/,
  /\bsciatica\b/i, /\barthritis\b/i, /\bherniat/i, /\bfibromyalgia\b/i, /\bneuropathy\b/i, /\bonly \d+ left\b/i, /\bselling out\b/i,
  /\brebuild/i, /\breverse/i, /\bstenosis\b/i, /guaranteed results/i, /ends today/i, /\bbuy now\b/i, /\bbest value\b/i,
  /\b(deeper|faster|stronger) than\b/i];
const RED_FLAG = 'If you have weakness in a leg, numbness around the groin, or any change in bladder or bowel control, see a doctor today.';
const DISCLOSE = 'This is an advertisement for Norolax.';
const CLAIM = 'For the temporary relief of minor aches and pains of muscles and joints.';
const CTA_LABELS = new Set(['See the Welcome Offer', 'Read about the plaster']);
const TYPES = new Set(['text', 'textarea', 'html', 'inline_richtext', 'richtext', 'checkbox', 'number', 'select', 'radio', 'range',
  'image_picker', 'video', 'video_url', 'url', 'header', 'paragraph', 'color', 'product', 'collection', 'page', 'link_list']);
const SCHEMA_RE = /\{%-?\s*schema\s*-?%\}([\s\S]*?)\{%-?\s*endschema\s*-?%\}/;
// the honesty chip each kind of picture carries (docs/06); product and still photos carry none
const CHIP = { model: /Model/, dramatization: /Dramatization/, sample: /Sample photo/, scene: /Illustrative scene/,
  painting: /Illustration/, illustration: /Illustration/ };
const FOUNDER_ONLY = ['fd-california', 'fd-young', 'fd-journey', 'fd-hero-elder', 'fd-handover', 'fd-home'];

// ---------------------------------------------------------------- harness
const tests = [], warn = [];
const test = (name, fn) => tests.push({ name, fn });
const run = (cmd, a) => { const r = spawnSync(cmd, a, { cwd: ROOT, encoding: 'utf8' }); return { code: r.status, out: (r.stdout || '') + (r.stderr || '') }; };
const must = (cmd, a) => { const r = run(cmd, a); if (r.code !== 0) { console.error(r.out); process.exit(1); } return r.out; };

if (!args.includes('--no-build')) {
  must('python3', ['tools/build_sections.py', '--page', 'story']);
  must('python3', ['tools/build_sections.py', '--page', 'story', '--on', 'doctor', '--out', DOCTOR]);
  if (!fs.existsSync(path.join(SHOP, 'sections'))) must('python3', ['tools/port_shopify.py']);
  must('python3', ['tools/port_story.py']);
}
for (const f of [LIVE, DOCTOR, 'shopify/sections/tcm-story.liquid']) assert.ok(fs.existsSync(path.join(ROOT, f)), `${f} missing: run npm run build:story && npm run port:story`);
const liveHtml = fs.readFileSync(path.join(ROOT, LIVE), 'utf8');
const doctorHtml = fs.readFileSync(path.join(ROOT, DOCTOR), 'utf8');
const liquidSrc = fs.readFileSync(path.join(SHOP, 'sections', 'tcm-story.liquid'), 'utf8');
const schema = JSON.parse(liquidSrc.match(SCHEMA_RE)[1]);
const liquidBody = liquidSrc.replace(SCHEMA_RE, '');

// ---------------------------------------------------------------- the Liquid render (mock store from config)
const cents = v => Math.round(parseFloat(String(v).replace(/[^0-9.]/g, '')) * 100);
function mockProduct() {
  const packs = CFG.offer.packs;
  const all = (CFG.offer.single_box_price && !packs.some(p => (p.boxes || parseInt(p.id, 10)) === 1))
    ? [{ id: '1-box', boxes: 1, plasters: CFG.offer.plasters_per_box || 10, price: CFG.offer.single_box_price, hide_card: true }, ...packs] : packs;
  const styles = CFG.offer.styles || [null];
  const variants = styles.flatMap((st, s) => all.map(p => {
    const n = p.boxes || parseInt(p.id, 10);
    const meta = { plasters: { value: p.plasters }, pack_flag: { value: p.flag || '' }, boxes: { value: n } };
    if (p.free_boxes) meta.free_boxes = { value: p.free_boxes };
    if (p.deal) meta.deal = { value: p.deal };
    if (p.hide_card) meta.hide_card = { value: true };
    return { id: 50000000000 + 100 * s + n, option1: st ? st.name : `${n} boxes`, price: cents(p.price), available: true, metafields: { norolax: meta } };
  }));
  const def = packs.find(p => p.id === CFG.offer.default_pack);
  return { options: styles[0] ? ['Patch style', 'Pack'] : ['Pack'], variants, handle: CFG.product.shopify_handle,
    metafields: { norolax: { default_boxes: { value: def ? (def.boxes || parseInt(def.id, 10)) : 0 } } } };
}
async function renderTheme(out, settingsOver = {}, { product = mockProduct() } = {}) {
  const engine = new Liquid({ strictFilters: true, ownPropertyOnly: false });
  const money = v => '$' + (Number(v) / 100).toFixed(2);
  engine.registerFilter('asset_url', n => `../assets/${n}`);
  engine.registerFilter('money', money);
  engine.registerFilter('money_without_trailing_zeros', v => money(v).replace(/\.00$/, ''));
  const settings = { ...Object.fromEntries(schema.settings.filter(s => s.id).map(s => [s.id, s.default ?? ''])), ...settingsOver };
  const all_products = product ? { [product.handle]: product } : {};
  const html = await engine.parseAndRender(liquidBody, { section: { id: 'story', settings }, all_products });
  const wrapped = `<${schema.tag || 'div'} id="shopify-section-template--story__story" class="shopify-section ${schema.class || ''}">${html}</${schema.tag || 'div'}>`;
  const layout = fs.readFileSync(path.join(SHOP, 'layout', 'tcm-story.liquid'), 'utf8');
  const page = await engine.parseAndRender(layout, { content_for_layout: wrapped, content_for_header: '', page_title: CFG.story.story_title,
    page_description: CFG.story.story_description, canonical_url: 'https://norolax.com/pages/story', shop: { name: 'Norolax' }, request: { locale: { iso_code: 'en' } } });
  fs.mkdirSync(path.join(SHOP, '_preview'), { recursive: true });
  fs.writeFileSync(path.join(ROOT, out), page);
  return page;
}

// ---------------------------------------------------------------- server + browser
const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.png': 'image/png', '.ico': 'image/x-icon', '.woff2': 'font/woff2' };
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
async function open(file, w = 390, h = 844, query = '') {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  page.errors = []; page.failed = [];
  page.on('pageerror', e => page.errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') page.errors.push('console: ' + m.text()); });
  page.on('response', r => { if (r.url().startsWith(BASE) && r.status() >= 400) page.failed.push(r.status() + ' ' + r.url()); });
  page.on('requestfailed', r => { if (r.url().startsWith(BASE)) page.failed.push('failed ' + r.url()); });
  await page.goto(`${BASE}/${file}${query}`);
  await page.waitForLoadState('networkidle');
  await page.evaluate(() => document.fonts.ready);
  return page;
}
const close = p => p.context().close();
async function scrollThrough(page) {
  await page.evaluate(async () => {
    const step = innerHeight * 0.8;
    for (let y = 0; y < document.documentElement.scrollHeight; y += step) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); }
    scrollTo(0, document.documentElement.scrollHeight);
    await new Promise(r => setTimeout(r, 200));
  });
  await page.waitForLoadState('networkidle');
  await page.evaluate(() => Promise.all([...document.images].map(i => i.complete ? null : new Promise(r => { i.onload = i.onerror = r; }))));
}
const norm = t => t.replace(/\s+/g, ' ').trim();
const visibleText = html => norm(html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<template[\s\S]*?<\/template>|<!--[\s\S]*?-->/g, ' ')
  .replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>'));
const bodyOf = html => html.slice(html.indexOf('<body'), html.lastIndexOf('</body>'));
const alts = html => [...html.matchAll(/\salt="([^"]*)"/g)].map(m => m[1]);

// ================================================================= THE PAGE
for (const [label, file] of [['live', LIVE], ['doctor', DOCTOR]]) {
  test(`${label}: "Advertisement" is the first text, then the headline, the deck and the lead picture`, async () => {
    const p = await open(file);
    const r = await p.evaluate(() => {
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const seen = [];
      for (let n; (n = walker.nextNode());) {
        if (!n.textContent.trim() || n.parentElement.closest('script,template,.skip')) continue;
        const range = document.createRange(); range.selectNodeContents(n);
        const b = range.getBoundingClientRect();
        const cs = getComputedStyle(n.parentElement);
        if (b.width && b.height && cs.visibility !== 'hidden' && b.bottom > 0 && b.right > 0) { seen.push({ t: n.textContent.trim(), y: b.top + scrollY }); }
        if (seen.length > 3) break;
      }
      const top = s => { const e = document.querySelector(s); return e ? e.getBoundingClientRect().top + scrollY : null; };
      return { seen, ad: top('.adlabel'), h1: top('h1'), deck: top('.lead__deck'), img: top('.lead__fig img'), h1n: document.querySelectorAll('h1').length,
        firstEl: document.body.firstElementChild?.className, minY: Math.min(...seen.map(s => s.y)) };
    });
    assert.equal(r.seen[0].t.toLowerCase(), 'advertisement', `first visible text is "${r.seen[0].t}"`);
    assert.equal(r.seen[0].y, r.minY, 'something sits above the Advertisement label');
    assert.equal(r.firstEl, 'adlabel', 'the Advertisement label is not the first element of the page');
    assert.ok(r.ad < r.h1 && r.h1 < r.deck && r.deck < r.img, `order: label ${r.ad}, h1 ${r.h1}, deck ${r.deck}, lead picture ${r.img}`);
    assert.equal(r.h1n, 1, 'one h1');
    assert.deepEqual(p.errors, []);
    await close(p);
  });

  test(`${label}: nine chapters in order, then the offer, then the end (red flag, disclosure, picture credits)`, async () => {
    const p = await open(file);
    const r = await p.evaluate(() => {
      const order = [...document.querySelectorAll('[data-chapter], #offer, footer.end, .redflag, .disclose')].map(e => e.dataset.chapter ?? (e.id || e.className));
      const toc = [...document.querySelectorAll('.toc a')].map(a => a.getAttribute('href'));
      return { order, toc, missing: toc.filter(h => !document.querySelector(h)), h2: document.querySelectorAll('.chap h2.chap__t').length,
        credits: document.querySelector('.disclose')?.innerText || '' };
    });
    assert.deepEqual(r.order, ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'offer', 'end', 'redflag', 'disclose']);
    assert.equal(r.toc.length, 9); assert.deepEqual(r.missing, []);
    assert.ok(r.h2 >= 9, `chapter titles: ${r.h2}`);
    assert.match(r.credits, /About the pictures/);
    await close(p);
  });

  test(`${label}: every picture loads at its real size, no request fails`, async () => {
    const p = await open(file);
    await scrollThrough(p);
    const bad = await p.evaluate(() => [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.currentSrc || i.src));
    const noSize = await p.evaluate(() => [...document.images].filter(i => !i.getAttribute('width') || !i.getAttribute('height') || !i.hasAttribute('alt')).map(i => i.src));
    assert.deepEqual(bad, []); assert.deepEqual(noSize, [], 'img without width, height or alt');
    assert.deepEqual(p.failed, []); assert.deepEqual(p.errors, []);
    await close(p);
  });

  test(`${label}: every picture of a person or a painting carries its honesty chip, small, inside the picture`, async () => {
    const p = await open(file);
    await scrollThrough(p);
    const figs = await p.evaluate(() => [...document.images].map(i => {
      const m = (i.getAttribute('src') || '').match(/photo\/([a-z0-9-]+?)-\d+\.webp/);
      const ph = i.closest('.ph');
      const tag = ph?.querySelector('.ph__tag');
      const r = i.getBoundingClientRect(), t = tag?.getBoundingClientRect();
      return { name: m?.[1], tag: tag?.textContent.trim() || '', sample: !!tag?.classList.contains('ph__tag--sample'), dataSample: i.hasAttribute('data-sample'),
        img: { x: r.left, y: r.top, w: r.width, h: r.height }, chip: t ? { x: t.left, y: t.top, w: t.width, h: t.height } : null };
    }).filter(f => f.name));
    const problems = [];
    for (const f of figs) {
      const kind = PHOTOS[f.name]?.kind;
      if (!kind) { problems.push(`${f.name}: not in photos.json`); continue; }
      const want = CHIP[kind];
      if (want && !want.test(f.tag)) problems.push(`${f.name} (${kind}): chip "${f.tag}"`);
      if (PHOTOS[f.name].person && !/Model|Sample|Dramatization|scene/.test(f.tag)) problems.push(`${f.name}: a person with no Model chip`);
      if (f.dataSample !== f.sample || (kind === 'sample') !== f.sample) problems.push(`${f.name}: SAMPLE chip mismatch`);
      if (f.chip) {
        const { img, chip } = f;
        if (chip.h > 30 || chip.w > img.w * 0.7 || chip.w * chip.h > img.w * img.h * 0.1) problems.push(`${f.name}: chip ${Math.round(chip.w)}x${Math.round(chip.h)} too big for ${Math.round(img.w)}x${Math.round(img.h)}`);
        if (chip.x < img.x - 1 || chip.y < img.y - 1 || chip.x + chip.w > img.x + img.w + 1 || chip.y + chip.h > img.y + img.h + 1) problems.push(`${f.name}: chip outside the picture`);
      }
    }
    assert.deepEqual(problems, []);
    await close(p);
  });
}

test('live: no horizontal scroll at 360, 390, 768, 1024 and 1440; body text 17 px on phones, 19 px from 1024', async () => {
  for (const w of WIDTHS) {
    for (const file of [LIVE, DOCTOR]) {
      const p = await open(file, w, 900);
      const r = await p.evaluate(() => {
        const ps = [...document.querySelectorAll('.chap .wrap > p:not([class]), .lede, .box__list li, .offer p.lede')];
        return { sw: document.documentElement.scrollWidth, iw: innerWidth, min: Math.min(...ps.map(e => parseFloat(getComputedStyle(e).fontSize))), n: ps.length };
      });
      assert.ok(r.sw <= r.iw, `${file} at ${w}: scrollWidth ${r.sw}`);
      assert.ok(r.n > 20, 'body paragraphs not found');
      assert.ok(r.min >= (w >= 1024 ? 19 : 17), `${file} at ${w}: body text ${r.min}px`);
      await close(p);
    }
  }
});

// ================================================================= BUTTONS
test('buttons: 3 or 4 in the story plus the sticky bar, every one to story.sales_url, labels never "Buy now"', async () => {
  const p = await open(LIVE);
  const ctas = await p.evaluate(() => [...document.querySelectorAll('a[data-cta]')].map(a => ({ id: a.dataset.cta, href: a.getAttribute('href'), text: a.textContent.trim() })));
  const story = ctas.filter(c => c.id !== 'story-sticky');
  assert.ok(story.length >= 3 && story.length <= 4, `${story.length} buttons in the story`);
  assert.ok(ctas.some(c => c.id === 'story-sticky'), 'no sticky bar button');
  for (const c of ctas) { assert.equal(c.href, SALES, `${c.id} goes to ${c.href}`); assert.ok(CTA_LABELS.has(c.text), `${c.id}: label "${c.text}"`); }
  const other = await p.evaluate(() => [...document.querySelectorAll('a[href]:not([data-cta])')].map(a => a.getAttribute('href')).filter(h => !/^(#|mailto:)/.test(h)));
  assert.deepEqual(other, [], 'links that leave the story without going to the sales page');
  await close(p);
});

test('buttons: the ad\'s parameters ride along to the sales page, ?view= never does', async () => {
  const p = await open(LIVE, 390, 844, '?utm_source=meta&utm_campaign=story&fbclid=abc123&view=tcm-story');
  const hrefs = await p.evaluate(() => [...document.querySelectorAll('a[data-cta]')].map(a => a.getAttribute('href')));
  for (const h of hrefs) {
    const u = new URL(h, 'https://norolax.com');
    assert.equal(u.pathname, new URL(SALES, 'https://norolax.com').pathname);
    assert.equal(u.searchParams.get('utm_source'), 'meta'); assert.equal(u.searchParams.get('fbclid'), 'abc123');
    assert.ok(!u.searchParams.has('view'), `view carried: ${h}`);
  }
  await close(p);
});

test('sticky bar: phones only, after the first third, hidden while the offer is on screen', async () => {
  const p = await open(LIVE);
  const state = () => p.evaluate(() => { const b = document.getElementById('sticky'); const r = b.getBoundingClientRect();
    return { shown: b.classList.contains('is-shown'), aria: b.getAttribute('aria-hidden'), onScreen: r.top < innerHeight - 10 && getComputedStyle(b).visibility === 'visible', tab: b.querySelector('a').tabIndex }; });
  let s = await state();
  assert.ok(!s.shown && s.aria === 'true' && !s.onScreen && s.tab === -1, 'sticky bar shows on arrival');
  await p.evaluate(() => scrollTo(0, (document.documentElement.scrollHeight - innerHeight) * 0.5)); await p.waitForTimeout(400);
  s = await state();
  assert.ok(s.shown && s.aria === 'false' && s.onScreen && s.tab === 0, 'sticky bar does not show past the first third');
  await p.evaluate(() => document.getElementById('offer').scrollIntoView({ block: 'center' })); await p.waitForTimeout(400);
  s = await state();
  assert.ok(!s.shown && !s.onScreen, 'sticky bar stays on while the offer is on screen');
  await close(p);
  const d = await open(LIVE, 1440, 900);
  await d.evaluate(() => scrollTo(0, (document.documentElement.scrollHeight - innerHeight) * 0.5)); await d.waitForTimeout(300);
  assert.equal(await d.evaluate(() => getComputedStyle(document.getElementById('sticky')).display), 'none', 'sticky bar shows on desktop');
  await close(d);
});

// ================================================================= COPY
for (const [label, html] of [['live', liveHtml], ['doctor', doctorHtml]]) {
  test(`copy (${label}): no banned word, no em or en dash, no per-day price, "patch" never names Norolax`, () => {
    const text = visibleText(bodyOf(html));
    const all = [text, ...alts(html), html.match(/<title>([^<]*)/)[1], ...[...html.matchAll(/<meta [^>]*content="([^"]*)"/g)].map(m => m[1])].join(' \n ');
    const bad = BANNED.filter(re => re.test(all)).map(String);
    assert.deepEqual(bad, []);
    assert.ok(!/[–—]/.test(all), `dash in: ${(all.match(/.{30}[–—].{30}/) || [''])[0]}`);
    assert.ok(!/\$\s?\d[\d.,]*\s*(a|per|\/)\s*(day|plaster)/i.test(all), 'a per-day or per-plaster price (docs/08: the bigger packs cost more per plaster)');
    for (const m of all.matchAll(/.{0,40}\bpatch(es)?\b.{0,20}/gi)) assert.match(m[0], /not a patch|drugstore patch|store patch|thin patch/i, `"patch" in: ${m[0]}`);
    assert.ok(text.includes(RED_FLAG), 'red-flag line missing');
    assert.ok(text.includes(DISCLOSE), 'disclosure missing');
    assert.ok(text.includes(CLAIM), 'label claim missing');
    assert.ok(text.indexOf(RED_FLAG) > text.indexOf(CLAIM), 'the red-flag line comes before the offer');
    assert.ok(text.includes('gāoyào') && !/\b(a|the|our|one) (Norolax )?patch\b/i.test(text), 'the plaster is a gāoyào, never a patch');
  });

  test(`copy (${label}): Chinese only inside lang="zh-Hans", only characters the font subset holds`, async () => {
    const p = await open(label === 'live' ? LIVE : DOCTOR);
    const r = await p.evaluate(() => {
      const out = [], walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n; (n = walker.nextNode());) {
        const cjk = n.textContent.match(/[\u3400-\u9fff]/g);
        if (!cjk) continue;
        const lang = n.parentElement.closest('[lang]')?.getAttribute('lang');
        out.push({ chars: cjk.join(''), lang });
      }
      return out;
    });
    assert.ok(r.length > 10);
    for (const x of r) {
      assert.equal(x.lang, 'zh-Hans', `${x.chars} not tagged zh-Hans`);
      for (const c of x.chars) assert.ok(CJK_OK.has(c), `${c} is not in the font subset (assets/fonts/fonts.json)`);
    }
    await close(p);
  });
}

test('copy: the head carries the config title, description and robots; story.css uses tokens only', () => {
  assert.ok(liveHtml.includes(`<title>${CFG.story.story_title}</title>`));
  assert.match(liveHtml, new RegExp(`<meta name="robots" content="${CFG.story.story_robots}">`));
  assert.match(liveHtml, /<meta property="og:type" content="article">/);
  assert.match(liveHtml, /<html lang="en">/);
  const css = fs.readFileSync(path.join(ROOT, 'site', 'story.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
  assert.ok(!/#[0-9a-f]{3,8}\b|\brgba?\(|\bhsla?\(/i.test(css), 'site/story.css has a raw colour (tokens only, docs/05)');
  assert.ok(!/font-family:(?!\s*var\()/.test(css), 'site/story.css names a font outside the tokens');
});

// ================================================================= OFFER
test('offer: the packs, prices, flag and offer line come from config; the recommended pack is on', async () => {
  const p = await open(LIVE);
  const r = await p.evaluate(() => ({
    line: document.querySelector('.welcome__line')?.textContent.trim(),
    cards: [...document.querySelectorAll('.pk')].map(c => ({ on: c.classList.contains('pk--on'), deal: c.querySelector('.pk__deal').textContent.trim(),
      now: c.querySelector('.pk__now').textContent.trim(), was: c.querySelector('.pk__was s')?.textContent.trim() || '', flag: c.querySelector('.pk__flag')?.textContent.trim() || '',
      meta: c.querySelector('.pk__meta').textContent.trim() })),
    claimBefore: document.querySelector('.claim').compareDocumentPosition(document.querySelector('.welcome')) & Node.DOCUMENT_POSITION_FOLLOWING,
    promise: document.querySelector('.promise')?.innerText || '',
  }));
  const packs = CFG.offer.packs, deals = packs.filter(x => x.free_boxes);
  const words = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  const maxFree = Math.max(...deals.map(x => x.free_boxes));
  assert.equal(r.line, `From ${deals[0].deal}: up to ${words[maxFree]} book boxes free.`, 'the offer line (gifts only while toggles.welcome_kit is on)');
  assert.equal(r.cards.length, packs.length);
  packs.forEach((x, i) => {
    const c = r.cards[i];
    assert.equal(c.deal, x.deal); assert.equal(c.now, x.price); assert.equal(c.was, x.compare_at || '');
    assert.equal(c.on, x.id === CFG.offer.default_pack, `${x.id}: pk--on`);
    assert.equal(c.flag, x.flag || ''); assert.equal(c.meta, `${x.boxes} book boxes · ${x.plasters} plasters`);
  });
  assert.ok(r.claimBefore, 'the relief claim comes before the offer');
  assert.ok(r.promise.includes(CFG.guarantee.guarantee_name) && r.promise.includes(CFG.guarantee.guarantee_text), 'the guarantee is missing');
  await close(p);
});

// ================================================================= HERO
test('hero: the live build shows nothing of the doctor', () => {
  const text = visibleText(bodyOf(liveHtml));
  assert.ok(!/sample-dr-|data-sample|Sample photo/.test(liveHtml), 'doctor SAMPLE photo in the live story');
  assert.ok(!/\[[^\]]*\]/.test(text), `a [bracketed] placeholder in the live story: ${(text.match(/.{20}\[[^\]]*\].{10}/) || [''])[0]}`);
  assert.ok(!/\bDr\.|doctor's own|licen[cs]e:/i.test(text), 'doctor wording in the live story');
  for (const n of ['fd-california', 'fd-journey', 'fd-home']) assert.ok(liveHtml.includes(`${n}-800.webp`), `founder picture ${n} missing`);
});

test('hero: the doctor build shows SAMPLE chips on his eleven photos, bracketed facts, none of the founder\'s dramatizations', () => {
  const samples = [...doctorHtml.matchAll(/<img data-sample[^>]*photo\/(sample-dr-[a-z]+)-800\.webp[\s\S]*?<span class="ph__tag ph__tag--sample">Sample photo( · replace)?<\/span>/g)].map(m => m[1]);
  assert.equal(new Set(samples).size, 11, `SAMPLE photos with a chip: ${samples.join(', ')}`);
  const text = visibleText(bodyOf(doctorHtml));
  assert.ok((text.match(/\[[^\]]+\]/g) || []).length >= 5, 'the doctor facts are not in [brackets]');
  for (const n of FOUNDER_ONLY) assert.ok(!doctorHtml.includes(`${n}-`), `founder dramatization ${n} in the doctor build`);
  assert.ok(text.includes(RED_FLAG) && text.includes(DISCLOSE));
});

// ================================================================= SHOPIFY
test('shopify: the schema is valid (test_shopify\'s limits) and copy ids come from their text', () => {
  const problems = [];
  if (!schema.name || schema.name.length > 25) problems.push(`name "${schema.name}"`);
  const ids = new Set();
  let copy = 0;
  for (const st of schema.settings) {
    if (!TYPES.has(st.type)) problems.push(`unknown type ${st.type}`);
    if (st.type === 'header' && (st.content || '').length > 50) problems.push(`header "${st.content}" over 50`);
    if ((st.label || '').length > 55) problems.push(`${st.id}: label over 55`);
    if ((st.info || '').length > 230) problems.push(`${st.id}: info over 230`);
    if (st.type === 'header') continue;
    if (!st.id || ids.has(st.id)) problems.push(`missing or duplicate id ${st.id}`);
    ids.add(st.id);
    if ('default' in st && (st.default === '' || st.default === null)) problems.push(`${st.id}: blank default`);
    if (st.type === 'inline_richtext' && (/\n/.test(st.default) || /<(?!\/?(b|i|em|strong|a)\b)[^>]+>/.test(st.default))) problems.push(`${st.id}: inline_richtext with tags Shopify strips`);
    if (/^t_/.test(st.id)) {
      copy++;
      const want = 't_' + createHash('sha1').update(st.default ?? '', 'utf8').digest('hex').slice(0, 7);
      if (st.id !== want) problems.push(`${st.id} does not match its default (${want})`);
      const text = String(st.default).replace(/<[^>]+>/g, ' ');
      for (const re of BANNED) if (re.test(text)) problems.push(`${st.id}: ${re}`);
      if (/[–—]/.test(text)) problems.push(`${st.id}: dash`);
    }
  }
  assert.ok(copy > 150, `copy settings: ${copy}`);
  assert.equal(schema.settings.find(s => s.id === 'sales_url')?.default, SALES);
  assert.equal(schema.settings.find(s => s.id === 'product_handle')?.default, CFG.product.shopify_handle);
  assert.ok(!('default' in (schema.settings.find(s => s.id === 'gifts_phrase') || { default: 1 })), 'gifts_phrase must start empty (no gift until it is real)');
  assert.deepEqual(problems, []);
});

test('shopify: the fixed lines stay in code, every button reads one setting, no doctor, no prototype path, every file parses', () => {
  const defaults = schema.settings.map(s => String(s.default || '')).join('\n');
  for (const line of ['Advertisement', RED_FLAG, DISCLOSE, CLAIM]) {
    assert.ok(liquidBody.includes(line), `fixed line not in the section code: ${line}`);
    assert.ok(!defaults.includes(line), `fixed line is an editable setting: ${line}`);
  }
  for (const chip of ['Illustration', 'Dramatization · Model', 'Model']) assert.ok(liquidBody.includes(`<span class="ph__tag">${chip}</span>`), `chip ${chip} not in code`);
  const ctas = [...liquidBody.matchAll(/<a [^>]*data-cta="[^"]+"[^>]*>/g)].map(m => m[0]);
  assert.ok(ctas.length >= 4);
  for (const a of ctas) assert.match(a, /href="\{\{ section\.settings\.sales_url \| escape \}\}"/);
  assert.ok(!/sample-dr-|data-sample|data-toggle|data-photo|\[Doctor|doctor_/.test(liquidSrc), 'doctor or build markers in the theme section');
  assert.ok(!/[⟦⟧]/.test(liquidSrc) && !/(src|href|srcset)="assets\//.test(liquidSrc), 'converter marker or prototype path left');
  for (const p of CFG.offer.packs) assert.ok(!liquidBody.includes(p.price + '<') && !liquidBody.includes(p.per_day), `hard-coded price ${p.price}`);
  const engine = new Liquid();
  for (const f of ['sections/tcm-story.liquid', 'layout/tcm-story.liquid']) {
    const src = fs.readFileSync(path.join(SHOP, f), 'utf8').replace(SCHEMA_RE, '');
    assert.doesNotThrow(() => engine.parse(src), `${f} does not parse`);
  }
  const layout = fs.readFileSync(path.join(SHOP, 'layout', 'tcm-story.liquid'), 'utf8');
  for (const re of [/\{\{\s*content_for_header\s*\}\}/, /\{\{\s*content_for_layout\s*\}\}/, /'tcm-story\.css' \| asset_url/, /'tcm-story\.js' \| asset_url/, /name="robots"/])
    assert.match(layout, re);
  const tpl = JSON.parse(fs.readFileSync(path.join(SHOP, 'templates', 'page.tcm-story.json'), 'utf8'));
  assert.equal(tpl.layout, 'tcm-story'); assert.equal(tpl.sections[tpl.order[0]].type, 'tcm-story');
  for (const m of liquidSrc.matchAll(/'(tcm-(?:photo|logo|font)-[^']+)' \| asset_url/g)) assert.ok(fs.existsSync(path.join(SHOP, 'assets', m[1])), `theme asset ${m[1]} missing`);
  const man = JSON.parse(fs.readFileSync(path.join(ROOT, 'shopify-manifest.json'), 'utf8'));
  for (const f of ['sections/tcm-story.liquid', 'layout/tcm-story.liquid', 'templates/page.tcm-story.json', 'assets/tcm-story.css', 'assets/tcm-story.js'])
    assert.ok(man.files.includes(f), `${f} not in shopify-manifest.json`);
});

test('shopify: the rendered theme shows exactly the prototype\'s text, at the same height (390 and 1440)', async () => {
  await renderTheme(THEME);
  for (const w of [390, 1440]) {
    const a = await open(LIVE, w, 900), b = await open(THEME, w, 900);
    await scrollThrough(a); await scrollThrough(b);
    const snap = p => p.evaluate(() => ({
      text: document.body.innerText.replace(/\s+/g, ' ').trim(),
      H: document.documentElement.scrollHeight, W: document.documentElement.scrollWidth,
      marks: [...document.querySelectorAll('[data-chapter], #offer, footer.end')].map(e => Math.round(e.getBoundingClientRect().top + scrollY)),
      broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.src),
    }));
    const [x, y] = [await snap(a), await snap(b)];
    if (x.text !== y.text) {
      let i = 0; while (x.text[i] === y.text[i]) i++;
      assert.fail(`text differs at ${w}: prototype "…${x.text.slice(Math.max(0, i - 60), i + 60)}…" theme "…${y.text.slice(Math.max(0, i - 60), i + 60)}…"`);
    }
    assert.deepEqual(y.broken, [], 'broken pictures in the theme');
    assert.ok(y.W <= w, `theme scrolls sideways at ${w}`);
    assert.ok(Math.abs(x.H - y.H) <= 2, `height at ${w}: prototype ${x.H}, theme ${y.H}`);
    x.marks.forEach((m, i) => assert.ok(Math.abs(m - y.marks[i]) <= 2, `section ${i} at ${w}: prototype ${m}, theme ${y.marks[i]}`));
    assert.deepEqual(b.failed, []); assert.deepEqual(b.errors, []);
    await close(a); await close(b);
  }
});

test('shopify: the cards follow the variants; a missing product shows no prices; the gifts phrase joins the offer line', async () => {
  // prices from the variants, not the config: change one variant price and the card follows
  const prod = mockProduct();
  const five = prod.variants.find(v => v.metafields.norolax.boxes.value === 5 && v.option1 === prod.variants[0].option1);
  five.price = 12345;
  let html = await renderTheme('shopify/_preview/story-prices.html', {}, { product: prod });
  assert.match(html, /<span class="pk__now">\$123\.45<\/span>/);
  assert.match(html, /<li class="pk pk--on">[\s\S]*?Buy 3, Get 2 Free/, 'the default pack (norolax.default_boxes) is not on');
  // a product handle that is not in the store: the story renders, the cards and the offer line do not
  html = await renderTheme('shopify/_preview/story-noproduct.html', { product_handle: 'no-such-product' }, { product: null });
  assert.ok(!/class="packs"|welcome__line|\$\d/.test(html), 'prices or cards without a product');
  assert.ok(html.includes(RED_FLAG) && html.includes('Advertisement'));
  // the gifts, once real (the same words the prototype computes with the kit on)
  const kit = run('python3', ['tools/build_sections.py', '--page', 'story', '--on', 'welcome_kit', '--out', path.join(os.tmpdir(), 'story-kit.html')]);
  assert.equal(kit.code, 0, kit.out);
  const protoLine = fs.readFileSync(path.join(os.tmpdir(), 'story-kit.html'), 'utf8').match(/<p class="welcome__line">([^<]*)<\/p>/)[1];
  const phrase = protoLine.split(', plus ')[1]?.replace(/\.$/, '');
  assert.ok(phrase, `the kit build names no gifts: ${protoLine}`);
  html = await renderTheme('shopify/_preview/story-gifts.html', { gifts_phrase: phrase });
  assert.equal(html.match(/<p class="welcome__line">([^<]*)<\/p>/)[1], protoLine);
  // a changed button setting moves every button
  html = await renderTheme('shopify/_preview/story-url.html', { sales_url: '/products/test-handle?view=tcm' });
  const hrefs = [...html.matchAll(/<a [^>]*data-cta="[^"]+"[^>]*>/g)].map(m => m[0].match(/href="([^"]+)"/)[1]);
  assert.ok(hrefs.length >= 4 && hrefs.every(h => h === '/products/test-handle?view=tcm'), `buttons: ${hrefs.join(', ')}`);
  await renderTheme(THEME);
});

// ---------------------------------------------------------------- run
let pass = 0, fail = 0;
for (const t of tests) {
  if (FILTER && !t.name.includes(FILTER)) continue;
  try { await t.fn(); pass++; console.log('  ok  ', t.name); }
  catch (e) { fail++; console.log('  FAIL', t.name, '\n       ', String(e.message || e).split('\n').slice(0, 6).join('\n        ')); }
}
await browser.close(); server.close();
for (const w of warn) console.log('  warn ', w);
console.log(`\ntest_story: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
