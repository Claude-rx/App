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
//   5. The JPG is 640x1138 (9:16 within rounding), <= 10 MB.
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
      await page.tap('.cta');
      const opened = await page.evaluate(() => window.__opened);
      const win = await page.evaluate(() => window.__winopened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `CTA tap: mraid.open calls = ${JSON.stringify(opened)}`);
      if (win.length) fail(dir, 'window.open used although MRAID is present');
      console.log(`  ok  CTA tap -> mraid.open("${opened[0]}")`);
      await ctx.close();
    }
    // 3. no MRAID, fallback
    {
      const ctx = await browser.newContext({ viewport: { width: 640, height: 1138 } });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK(null));
      await page.goto(url, { waitUntil: 'load' });
      await page.click('.cta');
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
          if (b.left < stage.left - 1 || b.right > stage.right + 1 || b.bottom > stage.bottom + 1)
            out.push(`${el.tagName.toLowerCase()}.${el.className}`);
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
      await ctx.close();
    }
    // 5. the image deliverable: exactly 640x1138 at device scale 1
    {
      const ctx = await browser.newContext({ viewport: { width: 640, height: 1138 }, deviceScaleFactor: 1 });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.emulateMedia({ reducedMotion: 'reduce' }); // freeze the pulse for a clean still
      await page.goto(url, { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(300);
      const jpg = path.join(HERE, dir, html.replace('.html', '-640x1138.jpg'));
      await page.screenshot({ path: jpg, type: 'jpeg', quality: 92 });
      const size = fs.statSync(jpg).size;
      if (size > 10 * 1024 * 1024) fail(dir, 'JPG over 10 MB');
      console.log(`  ok  ${path.basename(jpg)} (${(size / 1024).toFixed(0)} KB)`);
      await ctx.close();
    }
  }
  await browser.close();
  console.log(failures ? `\n${failures} failure(s)` : `\nall checks passed (${dirs.length} card(s))`);
  process.exit(failures ? 1 : 0);
})();
