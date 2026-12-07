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
//   2c. Cards with a wheel: it idles, SPIN starts a game spin without clicking
//      out, it lands on the prize segment (5 of 5 parallel spins), the prize
//      rises behind a 450 ms guard, the prize CTA calls mraid.open, and an
//      idle card waits for the player with a nudge (or auto-spins if data-auto-spin).
//   2d. Cards with the spray game: each bottle tap presses the pump, puffs mist
//      and reveals an ingredient without clicking out; 3 sprays clear the cloud
//      and unlock the bonus behind a 450 ms guard; the CTA calls mraid.open.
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
      await page.tap('h1', { force: true });
      await page.tap('h1', { force: true }); // double tap, must be ignored
      const opened = await page.evaluate(() => window.__opened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `headline tap: mraid.open calls = ${JSON.stringify(opened)}`);
      const stray = reqs.filter(u => !/\/mraid\.js$/.test(u));
      if (stray.length) fail(dir, `external requests: ${stray.join(', ')}`);
      console.log(`  ok  loading->ready, headline tap -> mraid.open x${opened.length}`);
      await ctx.close();
    }
    // 2. default state, CTA tap
    {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.waitForTimeout(800);
      await page.tap(':not([data-parked]) > .cta', { force: true });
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
    // 2c. spin-to-win wheel (cards that have one)
    if (src.includes('class="wheel"')) {
      const segUnderPin = () => {
        const m = new DOMMatrix(getComputedStyle(document.querySelector('.wheel-rot')).transform);
        const a = ((Math.atan2(m.b, m.a) * 180 / Math.PI) % 360 + 360) % 360;
        return Math.floor(((360 - a) % 360) / 60);
      };
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.waitForTimeout(700);
      const before = failures;
      const a0 = await page.evaluate(() => getComputedStyle(document.querySelector('.wheel-rot')).transform);
      await page.waitForTimeout(300);
      const a1 = await page.evaluate(() => getComputedStyle(document.querySelector('.wheel-rot')).transform);
      if (a0 === a1) fail(dir, 'the wheel does not idle-rotate');
      const t0 = Date.now();
      await page.tap('.wheel-btn', { force: true });
      await page.waitForTimeout(400);
      let st = await page.evaluate(() => ({ spinning: document.documentElement.classList.contains('is-spinning'), opened: window.__opened.length }));
      if (!st.spinning) fail(dir, 'tapping SPIN did not start the spin');
      if (st.opened) fail(dir, 'tapping SPIN clicked out (it must not)');
      await page.tap('.wheel', { force: true }); // a second tap mid-spin: ignored
      await page.waitForFunction(() => document.documentElement.classList.contains('is-won'), null, { timeout: 8000 });
      const spinMs = Date.now() - t0;
      st = await page.evaluate(s => ({ seg: eval(s)(), confetti: document.querySelectorAll('.confetti i').length,
                                       opened: window.__opened.length,
                                       banner: getComputedStyle(document.querySelector('.banner')).animationName }), `(${segUnderPin})`);
      if (st.seg !== 0) fail(dir, `the wheel stopped on segment ${st.seg}, not the 2 FREE bottles prize`);
      if (!st.confetti) fail(dir, 'no confetti on the win');
      if (st.opened) fail(dir, `the spin clicked out by itself: ${st.opened}`);
      await page.waitForFunction(() => document.documentElement.classList.contains('is-prize'), null, { timeout: 3000, polling: 'raf' });
      await page.tap('.result .res-row', { force: true }); // inside the 450 ms guard
      if (await page.evaluate(() => window.__opened.length)) fail(dir, 'accidental tap as the prize rose clicked out');
      await page.waitForTimeout(700);
      await page.tap('.result .cta', { force: true });
      const opened = await page.evaluate(() => window.__opened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `prize CTA: mraid.open calls = ${JSON.stringify(opened)}`);
      if (failures === before) console.log(`  ok  wheel idles; tap SPIN -> game spin (${(spinMs / 1000).toFixed(1)} s) lands on 2 FREE bottles, YOU WIN + confetti, no click-out; guard; prize CTA -> mraid.open x1`);
      await ctx.close();
      // always a win: 5 players, 5 spins
      const ctx3 = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const pages = await Promise.all([0, 1, 2, 3, 4].map(async () => {
        const p = await ctx3.newPage(); await p.addInitScript(MOCK('default'));
        await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(300 + Math.random() * 900);
        await p.tap('.wheel-btn', { force: true }); return p; }));
      const segs = await Promise.all(pages.map(async p => {
        await p.waitForFunction(() => document.documentElement.classList.contains('is-won'), null, { timeout: 9000 });
        return p.evaluate(s => eval(s)(), `(${segUnderPin})`); }));
      if (segs.some(x => x !== 0)) fail(dir, `not every spin won: segments ${segs}`);
      else console.log(`  ok  5 of 5 spins won (segments ${segs.join(',')})`);
      await ctx3.close();
      // idle: the player is invited, never auto-spun (unless the card sets data-auto-spin)
      const auto = Number((src.match(/data-auto-spin="(\d+)"/) || [, '0'])[1]);
      const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const p2 = await ctx2.newPage();
      await p2.addInitScript(MOCK('default'));
      await p2.goto(url, { waitUntil: 'load' });
      await p2.waitForTimeout(auto ? auto + 4500 : 5000);
      const idle = await p2.evaluate(() => ({ spin: document.documentElement.getAttribute('data-spin'),
        won: document.documentElement.classList.contains('is-won'), nudge: document.documentElement.classList.contains('nudge'),
        opened: window.__opened.length }));
      if (idle.opened) fail(dir, 'an idle card clicked out');
      else if (auto && (idle.spin !== 'auto' || !idle.won)) fail(dir, `idle auto-spin: ${JSON.stringify(idle)}`);
      else if (!auto && (idle.spin || !idle.nudge)) fail(dir, `idle card should wait for the player and nudge: ${JSON.stringify(idle)}`);
      else console.log(auto ? `  ok  idle ${auto / 1000} s -> spins by itself, no click-out` : '  ok  idle 5 s -> waits for the player (wobble nudge), no auto-spin, no click-out');
      await ctx2.close();
    }
    // 2d. tap-to-spray product game (cards that have one)
    if (src.includes('class="scene"')) {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.waitForTimeout(900);
      const before = failures;
      const box = await page.locator('.bottle').boundingBox();
      const tapBottle = () => page.touchscreen.tap(box.x + box.width / 2, box.y + box.height * .35);
      await tapBottle();
      await page.waitForTimeout(90);
      let st = await page.evaluate(() => ({ n: document.documentElement.dataset.sprays, pressing: document.documentElement.classList.contains('pressing'),
        mist: document.querySelectorAll('.mist i').length, slots: document.querySelectorAll('.slots li.on').length, opened: window.__opened.length }));
      if (st.n !== '1' || st.slots !== 1) fail(dir, `first spray did not register: ${JSON.stringify(st)}`);
      if (!st.pressing) fail(dir, 'the pump head did not press down');
      if (!st.mist) fail(dir, 'no mist puff on spray');
      if (st.opened) fail(dir, 'spraying clicked out (it must not)');
      await page.waitForTimeout(400); await tapBottle();
      await page.waitForTimeout(400); await tapBottle();
      await page.waitForFunction(() => document.documentElement.classList.contains('is-won'), null, { timeout: 2000, polling: 'raf' });
      await page.tap('.offer-card', { force: true }); // inside the 450 ms guard
      st = await page.evaluate(() => ({ slots: document.querySelectorAll('.slots li.on').length, opened: window.__opened.length,
        cloud: getComputedStyle(document.querySelector('.cloud')).opacity,
        bonus: getComputedStyle(document.querySelector('.bonus .b-won')).display, cta: document.querySelector('.offer .cta').innerText.trim() }));
      if (st.slots !== 3) fail(dir, `ingredients revealed: ${st.slots}/3`);
      if (st.bonus === 'none') fail(dir, 'the bonus did not unlock');
      if (st.opened) fail(dir, 'accidental tap as the bonus unlocked clicked out');
      await page.waitForTimeout(700);
      if (Number(await page.evaluate(() => getComputedStyle(document.querySelector('.cloud')).opacity)) > .05) fail(dir, 'the bad-breath cloud did not clear');
      await tapBottle(); // spraying after the win is still just a spray
      if (await page.evaluate(() => window.__opened.length)) fail(dir, 'a 4th spray clicked out');
      await page.tap('.offer .cta', { force: true });
      const opened = await page.evaluate(() => window.__opened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `CTA after the game: mraid.open calls = ${JSON.stringify(opened)}`);
      if (failures === before) console.log(`  ok  3 taps on the bottle -> pump press, mist, 3 ingredients, cloud cleared, bonus unlocked ("${st.cta}"), no click-out; guard; CTA -> mraid.open x1`);
      await ctx.close();
      const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const p2 = await ctx2.newPage();
      await p2.addInitScript(MOCK('default'));
      await p2.goto(url, { waitUntil: 'load' });
      await p2.waitForTimeout(4000);
      const idle = await p2.evaluate(() => ({ n: document.documentElement.dataset.sprays || null, nudge: document.documentElement.classList.contains('nudge'),
        offer: getComputedStyle(document.querySelector('.offer-card')).visibility, opened: window.__opened.length }));
      if (idle.n || !idle.nudge || idle.offer !== 'visible' || idle.opened) fail(dir, `idle spray card: ${JSON.stringify(idle)}`);
      else console.log('  ok  idle 4 s -> waits for the player (bottle wiggles), offer + CTA already on screen, no click-out');
      await ctx2.close();
    }
    // 3. no MRAID, fallback
    {
      const ctx = await browser.newContext({ viewport: { width: 640, height: 1138 } });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK(null));
      await page.goto(url, { waitUntil: 'load' });
      await page.click(':not([data-parked]) > .cta', { force: true });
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
          if (el.closest('.confetti')) return; // falls through the edges by design
          if (el.closest('[data-deco]')) return; // decorative / rotating layers (their frame is checked instead)
          const parked = el.closest('[data-parked]');
          if (parked && getComputedStyle(parked).visibility === 'hidden') return; // parked off-screen until revealed
          if (b.left < stage.left - 1 || b.right > stage.right + 1 || b.bottom > stage.bottom + 1)
            out.push(`${el.tagName.toLowerCase()}.${typeof el.className === 'string' ? el.className : ''}`);
          if (!(el instanceof SVGElement) && el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== 'hidden' && el.children.length === 0)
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
      if (failures === before) console.log(`  ok  ${vp.width}x${vp.height} fits` + (r.photoH !== null ? ` (photo ${Math.round(r.photoH)}px of ${Math.round(r.stageH)}px)` : ''));
      if (vp.width === 390) await page.screenshot({ path: path.join(HERE, dir, 'preview-390x844.png') });
      if (src.includes('window.hsxReveal')) {
        await page.evaluate(() => window.hsxReveal());
        await page.waitForTimeout(4600);
        const bad = await page.evaluate(() => {
          const s = document.querySelector('.stage').getBoundingClientRect(), out = [];
          document.querySelectorAll('[data-parked] *').forEach(el => { const b = el.getBoundingClientRect();
            if (b.width && (b.top < s.top - 1 || b.bottom > s.bottom + 1 || b.left < s.left - 1 || b.right > s.right + 1))
              out.push(typeof el.className === 'string' ? el.className : el.tagName); });
          return out; });
        if (bad.length) fail(dir, `${vp.width}x${vp.height} revealed panel overflow: ${[...new Set(bad)].join(', ')}`);
        else console.log(`  ok  ${vp.width}x${vp.height} revealed panel fits`);
        if (vp.width === 390) await page.screenshot({ path: path.join(HERE, dir, 'preview-390x844-revealed.png') });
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
      // <meta name="hsx:stills" content="base,reveal:gifts">: the first state is the main JPG,
      // the others get a -<name> suffix. "reveal" runs the card's own window.hsxReveal().
      const stills = (src.match(/name="hsx:stills" content="([^"]+)"/) || [, 'base'])[1].split(',');
      for (let k = 0; k < stills.length; k++) {
        const [state, name] = stills[k].split(':');
        const suffix = k === 0 ? '-640x1138.jpg' : `-640x1138-${name || state}.jpg`;
        if (state === 'reveal') { await page.evaluate(() => window.hsxReveal()); await page.waitForTimeout(2400); }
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
