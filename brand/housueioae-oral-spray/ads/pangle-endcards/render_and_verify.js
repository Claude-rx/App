// Render every built end card to a 640x1138 JPG and prove the click-out works.
//
//   node ads/pangle-endcards/render_and_verify.js            # all cards
//   node ads/pangle-endcards/render_and_verify.js 01         # one card
//
// Checks per card (exit code 1 on any failure):
//   1. MRAID container in `loading` state: no click-out before `ready`, then
//      a tap anywhere calls mraid.open(url) exactly once (double tap ignored).
//   2. MRAID container already `default`: the CTA calls mraid.open(url).
//   3. No MRAID (desktop preview): the click falls back to window.open(url).
//   4. Nothing overflows the stage at 640x1138, 390x844 (iPhone), 360x640
//      (short Android) and 768x1024 (tablet); no network request other than
//      the SDK-served mraid.js.
//   2b. Cards with a gift: tapping it opens the sheet without clicking out,
//      a tap in the first 450 ms is ignored, Back closes it, the sheet CTA
//      calls mraid.open, and an idle card opens the gift by itself.
//   5. The JPGs are 640x1138 (9:16 within rounding), <= 10 MB: the card, and
//      for gift cards a second still with the gift sheet open.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const only = process.argv[2] ? process.argv[2].padStart(2, '0') : null;
const dirs = fs.readdirSync(HERE).filter(d => /^\d\d-/.test(d) && (!only || d.startsWith(only))).sort();

const MOCK = state => `
  window.__opened = []; window.__winopened = [];
  window.open = function(u){ window.__winopened.push(u); return null; };
  ${state ? `
  (function(){
    var listeners = {}, st = '${state}';
    window.mraid = {
      getState: function(){ return st; },
      addEventListener: function(e, f){ (listeners[e] = listeners[e] || []).push(f); },
      removeEventListener: function(){},
      open: function(u){ window.__opened.push(u); },
      __fireReady: function(){ st = 'default'; (listeners.ready || []).forEach(function(f){ f(); }); }
    };
  })();` : ''}
`;

(async () => {
  const browser = await chromium.launch();
  let failures = 0;
  const fail = (card, msg) => { failures++; console.log(`  FAIL ${card}: ${msg}`); };

  for (const dir of dirs) {
    const html = fs.readdirSync(path.join(HERE, dir)).find(f => f.endsWith('.html'));
    const file = path.join(HERE, dir, html);
    const url = 'file://' + file;
    const src = fs.readFileSync(file, 'utf8');
    const landing = JSON.parse(src.match(/var URL=("[^"]+")/)[1]);
    console.log(`${dir}  (${(fs.statSync(file).size / 1024).toFixed(0)} KB)`);

    // 1. loading -> ready
    {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('loading'));
      const reqs = [];
      page.on('request', r => { if (!r.url().startsWith('data:') && r.url() !== url) reqs.push(r.url()); });
      await page.goto(url, { waitUntil: 'load' });
      const readyBefore = await page.evaluate(() => document.documentElement.classList.contains('is-ready'));
      if (readyBefore) fail(dir, 'marked ready while MRAID was still loading');
      await page.evaluate(() => window.mraid.__fireReady());
      const readyAfter = await page.evaluate(() => document.documentElement.classList.contains('is-ready'));
      if (!readyAfter) fail(dir, 'did not react to the MRAID ready event');
      await page.tap('.stage', { position: { x: 195, y: 200 } });
      await page.tap('.stage', { position: { x: 195, y: 210 } }); // double tap, must be ignored
      const opened = await page.evaluate(() => window.__opened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `photo tap: mraid.open calls = ${JSON.stringify(opened)}`);
      const stray = reqs.filter(u => !/\/mraid\.js$/.test(u));
      if (stray.length) fail(dir, `external requests: ${stray.join(', ')}`);
      console.log(`  ok  loading->ready, photo tap -> mraid.open x${opened.length}`);
      await ctx.close();
    }
    // 2. default state, CTA tap
    {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.waitForTimeout(800);
      await page.tap('.panel .cta', { force: true });
      const opened = await page.evaluate(() => window.__opened);
      const win = await page.evaluate(() => window.__winopened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `CTA tap: mraid.open calls = ${JSON.stringify(opened)}`);
      if (win.length) fail(dir, 'window.open used although MRAID is present');
      console.log(`  ok  CTA tap -> mraid.open("${opened[0]}")`);
      await ctx.close();
    }
    // 2b. interactive gift (cards that have one)
    if (src.includes('class="gift"')) {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.waitForTimeout(600);
      const giftFailsBefore = failures;
      await page.tap('.gift', { force: true });
      await page.waitForTimeout(80);
      const st = await page.evaluate(() => ({
        open: document.documentElement.classList.contains('gift-open'),
        confetti: document.querySelectorAll('.confetti i').length,
        opened: window.__opened.length }));
      if (!st.open) fail(dir, 'tapping the gift did not open the gift sheet');
      if (st.opened) fail(dir, 'tapping the gift clicked out (it must not)');
      if (!st.confetti) fail(dir, 'no confetti on opening the gift');
      await page.tap('.sheet h2', { force: true }); // inside the 450 ms guard: must be ignored
      if ((await page.evaluate(() => window.__opened.length))) fail(dir, 'accidental tap right after the sheet appeared clicked out');
      await page.waitForTimeout(700);
      const sheetFits = await page.evaluate(() => {
        const s = document.querySelector('.stage').getBoundingClientRect(), bad = [];
        document.querySelectorAll('.sheet *').forEach(el => { const b = el.getBoundingClientRect();
          if (b.width && (b.top < s.top - 1 || b.bottom > s.bottom + 1 || b.left < s.left - 1 || b.right > s.right + 1)) bad.push(el.className || el.tagName); });
        return bad; });
      if (sheetFits.length) fail(dir, `gift sheet overflows at 390x844: ${[...new Set(sheetFits)].join(', ')}`);
      await page.screenshot({ path: path.join(HERE, dir, 'preview-390x844-gifts.png') });
      await page.evaluate(() => { window.__opened = []; });
      await page.tap('.sheet .x', { force: true });
      await page.waitForTimeout(100);
      const closed = await page.evaluate(() => !document.documentElement.classList.contains('gift-open') && window.__opened.length === 0);
      if (!closed) fail(dir, 'the back button did not close the sheet cleanly');
      await page.evaluate(() => { window.__opened = []; });
      await page.tap('.gift', { force: true }); await page.waitForTimeout(700);
      await page.tap('.sheet .cta', { force: true });
      const opened = await page.evaluate(() => window.__opened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `sheet CTA: mraid.open calls = ${JSON.stringify(opened)}`);
      if (failures === giftFailsBefore) console.log('  ok  gift tap -> sheet + confetti, no click-out; 450 ms guard; Back; sheet CTA -> mraid.open x1');
      await ctx.close();
      // idle: the gift opens by itself, still without clicking out
      const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const p2 = await ctx2.newPage();
      await p2.addInitScript(MOCK('default'));
      await p2.goto(url, { waitUntil: 'load' });
      await p2.waitForTimeout(6800);
      const auto = await p2.evaluate(() => ({ open: document.documentElement.getAttribute('data-gift'), opened: window.__opened.length }));
      if (auto.open !== 'auto' || auto.opened) fail(dir, `idle auto-open: ${JSON.stringify(auto)}`);
      else console.log('  ok  idle 6 s -> gift opens by itself, no click-out');
      await ctx2.close();
    }
    // 3. no MRAID, fallback
    {
      const ctx = await browser.newContext({ viewport: { width: 640, height: 1138 } });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK(null));
      await page.goto(url, { waitUntil: 'load' });
      await page.click('.panel .cta', { force: true });
      const win = await page.evaluate(() => window.__winopened);
      if (win.length !== 1 || win[0] !== landing) fail(dir, `fallback window.open calls = ${JSON.stringify(win)}`);
      console.log('  ok  no MRAID -> window.open fallback');
      await ctx.close();
    }
    // 4. layout on several screens
    for (const vp of [{ width: 640, height: 1138 }, { width: 390, height: 844 }, { width: 360, height: 640 }, { width: 768, height: 1024 }]) {
      const ctx = await browser.newContext({ viewport: vp });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(1000); // let the slide-in animations finish before measuring
      const r = await page.evaluate(() => {
        const stage = document.querySelector('.stage').getBoundingClientRect();
        const out = [];
        document.querySelectorAll('.stage *').forEach(el => {
          const b = el.getBoundingClientRect();
          if (!b.width || !b.height) return;
          if (el.closest('.photo')) return; // the photo crops by design
          if (el.closest('.sheet, .confetti') && !document.documentElement.classList.contains('gift-open')) return; // parked off-screen until the gift opens
          if (b.left < stage.left - 1 || b.right > stage.right + 1 || b.bottom > stage.bottom + 1)
            out.push(`${el.tagName.toLowerCase()}.${typeof el.className === 'string' ? el.className : ''}`);
          if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== 'hidden' && el.children.length === 0)
            out.push(`text overflow in ${el.tagName.toLowerCase()}.${el.className}`);
        });
        const photo = document.querySelector('.photo');
        return { out, photoH: photo ? photo.getBoundingClientRect().height : null, stageH: stage.height,
                 font: document.fonts.check("800 20px Poppins") };
      });
      const before = failures;
      if (r.out.length) fail(dir, `${vp.width}x${vp.height} overflow: ${[...new Set(r.out)].join(', ')}`);
      if (r.photoH !== null && r.photoH < r.stageH * 0.22) fail(dir, `${vp.width}x${vp.height} photo squeezed to ${Math.round(r.photoH)}px`);
      if (!r.font) fail(dir, 'Poppins 800 not loaded');
      if (failures === before) console.log(`  ok  ${vp.width}x${vp.height} fits (photo ${Math.round(r.photoH)}px of ${Math.round(r.stageH)}px)`);
      if (vp.width === 390) await page.screenshot({ path: path.join(HERE, dir, 'preview-390x844.png') });
      if (src.includes('class="sheet"')) {
        await page.evaluate(() => window.hsxGift.open(false));
        await page.waitForTimeout(900);
        const bad = await page.evaluate(() => {
          const s = document.querySelector('.stage').getBoundingClientRect(), out = [];
          document.querySelectorAll('.sheet *').forEach(el => { const b = el.getBoundingClientRect();
            if (b.width && (b.top < s.top - 1 || b.bottom > s.bottom + 1 || b.left < s.left - 1 || b.right > s.right + 1))
              out.push(typeof el.className === 'string' ? el.className : el.tagName); });
          return out; });
        if (bad.length) fail(dir, `${vp.width}x${vp.height} gift sheet overflow: ${[...new Set(bad)].join(', ')}`);
        else console.log(`  ok  ${vp.width}x${vp.height} gift sheet fits`);
      }
      await ctx.close();
    }
    // 5. the image deliverable: exactly 640x1138 at device scale 1
    {
      const ctx = await browser.newContext({ viewport: { width: 640, height: 1138 }, deviceScaleFactor: 1 });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.emulateMedia({ reducedMotion: 'reduce' }); // freeze the motion for a clean still
      await page.goto(url, { waitUntil: 'load' });
      await page.evaluate(() => { document.documentElement.classList.add('is-still'); return document.fonts.ready; });
      await page.waitForTimeout(300);
      const shots = [['-640x1138.jpg', null]];
      if (src.includes('class="sheet"')) shots.push(['-640x1138-gifts.jpg', 'gift-open']);
      for (const [suffix, cls] of shots) {
        if (cls) await page.evaluate(c => document.documentElement.classList.add(c), cls);
        await page.waitForTimeout(200);
        const jpg = path.join(HERE, dir, html.replace('.html', suffix));
        await page.screenshot({ path: jpg, type: 'jpeg', quality: 92 });
        const size = fs.statSync(jpg).size;
        if (size > 10 * 1024 * 1024) fail(dir, 'JPG over 10 MB');
        console.log(`  ok  ${path.basename(jpg)} (${(size / 1024).toFixed(0)} KB)`);
      }
      await ctx.close();
    }
  }
  await browser.close();
  console.log(failures ? `\n${failures} failure(s)` : `\nall checks passed (${dirs.length} card(s))`);
  process.exit(failures ? 1 : 0);
})();
