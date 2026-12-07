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
//      (short Android) and 768x1024 (tablet); no network request at all and
//      no <script src> (Pangle injects window.mraid and rejects mraid.js).
//   3b. MRAID injected late, after the page loaded: the CTA still calls
//      mraid.open(url), not window.open.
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
//   2e. Cards with the versus slider: a tiny drag springs back, a real drag
//      flips the 3 scoreboard rows one by one and completes on release, a tap
//      on the photo also completes, none of it clicks out; 450 ms guard; the
//      CTA calls mraid.open; idle, the hand demos the drag but never finishes.
//   2f. Video cards: the embedded clip autoplays muted, inline and looping from
//      the copy embedded in the file (Blob URL fallback), the progress bar runs, a tap on it calls mraid.open once;
//      with reduced motion the poster frame stays.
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
      const stray = reqs.filter(u => !u.startsWith('blob:')); // blob: = the page's own embedded clip, not the network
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
    // 2e. brush-vs-spray versus slider (cards that have one)
    if (src.includes('class="vs"')) {
      const before = failures;
      const state = p => p.evaluate(() => ({ pos: Number(getComputedStyle(document.querySelector('.vs')).getPropertyValue('--pos')),
        flips: document.querySelectorAll('.score li.on').length, won: document.documentElement.classList.contains('is-won'),
        opened: window.__opened.length }));
      // drag with a pointer: a short drag springs back, a real drag flips the rows one by one and completes
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.waitForTimeout(900);
      const vb = await page.locator('.vs').boundingBox();
      const X = pct => vb.x + vb.width * pct / 100, Y = vb.y + vb.height / 2;
      let st = await state(page);
      if (Math.round(st.pos) !== 82 || st.flips) fail(dir, `start state: ${JSON.stringify(st)}`);
      await page.mouse.move(X(82), Y); await page.mouse.down(); await page.mouse.move(X(78), Y, { steps: 4 }); await page.mouse.up();
      await page.waitForTimeout(500);
      st = await state(page);
      if (st.won || Math.round(st.pos) !== 82 || st.opened) fail(dir, `a tiny drag should spring back: ${JSON.stringify(st)}`);
      await page.mouse.move(X(82), Y); await page.mouse.down();
      await page.mouse.move(X(62), Y, { steps: 8 });
      const s1 = await state(page);
      await page.mouse.move(X(42), Y, { steps: 8 });
      const s2 = await state(page);
      await page.mouse.move(X(20), Y, { steps: 8 });
      const s3 = await state(page);
      if (s1.flips !== 1 || s2.flips !== 2 || s3.flips !== 3) fail(dir, `rows should flip as the divider passes: ${s1.flips},${s2.flips},${s3.flips}`);
      if (s3.won) fail(dir, 'the switch completed before release');
      await page.mouse.up();
      await page.waitForFunction(() => document.documentElement.classList.contains('is-won'), null, { timeout: 2000, polling: 'raf' });
      await page.mouse.click(vb.x + 20, vb.y + vb.height + 120); // inside the 450 ms guard
      st = await page.evaluate(() => ({ opened: window.__opened.length, cta: document.querySelector('.offer .cta').innerText.trim(),
        toggle: getComputedStyle(document.querySelector('.auto .st'), ':after').content, stamp: getComputedStyle(document.querySelector('.stamp')).opacity,
        pos: Number(getComputedStyle(document.querySelector('.vs')).getPropertyValue('--pos')) }));
      if (st.opened) fail(dir, `dragging or the guard tap clicked out: ${st.opened}`);
      if (st.pos > .5) fail(dir, `the divider did not finish at 0: ${st.pos}`);
      if (!/ON/.test(st.toggle)) fail(dir, `Autopilot toggle not ON: ${st.toggle}`);
      await page.waitForTimeout(700);
      await page.click('.offer .cta', { force: true });
      let opened = await page.evaluate(() => window.__opened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `CTA after the switch: mraid.open calls = ${JSON.stringify(opened)}`);
      await page.waitForTimeout(800);
      await page.click('.vs', { force: true }); // after the switch the photo is a link too
      opened = await page.evaluate(() => window.__opened.length);
      if (opened !== 2) fail(dir, `tap on the photo after the switch: mraid.open calls = ${opened}`);
      if (failures === before) console.log(`  ok  drag: tiny drag springs back; rows flip 1-2-3 as the divider passes; release -> switch ("${st.cta}", Autopilot ON), no click-out; guard; CTA -> mraid.open x1; photo -> link after switch`);
      await ctx.close();
      // a plain tap on the photo (touch) also makes the switch, without clicking out
      const ctxT = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const pt = await ctxT.newPage();
      await pt.addInitScript(MOCK('default'));
      await pt.goto(url, { waitUntil: 'load' });
      await pt.waitForTimeout(900);
      const tb = await pt.locator('.vs').boundingBox();
      await pt.touchscreen.tap(tb.x + tb.width * .4, tb.y + tb.height * .4);
      await pt.waitForFunction(() => document.documentElement.classList.contains('is-won'), null, { timeout: 2000, polling: 'raf' }).catch(() => {});
      const tt = await state(pt);
      if (!tt.won || tt.flips !== 3 || tt.opened) fail(dir, `tap on the photo should switch without clicking out: ${JSON.stringify(tt)}`);
      else console.log('  ok  tap on the photo (touch) -> switch, 3 rows, no click-out');
      await ctxT.close();
      // idle: the hand demonstrates the drag, but it never completes or clicks out
      const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const p2 = await ctx2.newPage();
      await p2.addInitScript(MOCK('default'));
      await p2.goto(url, { waitUntil: 'load' });
      let minPos = 100;
      for (let i = 0; i < 20; i++) { await p2.waitForTimeout(250); minPos = Math.min(minPos, (await state(p2)).pos); }
      const idle = await p2.evaluate(() => ({ won: document.documentElement.classList.contains('is-won'), nudge: document.documentElement.classList.contains('nudge'),
        flips: document.querySelectorAll('.score li.on').length, offer: getComputedStyle(document.querySelector('.ticket')).visibility, opened: window.__opened.length }));
      if (idle.won || !idle.nudge || idle.flips || idle.opened || idle.offer !== 'visible' || minPos > 75) fail(dir, `idle versus card: ${JSON.stringify(idle)} minPos=${minPos}`);
      else console.log(`  ok  idle 5 s -> ghost drag demo (divider to ${Math.round(minPos)}%), never completes, offer + CTA on screen, no click-out`);
      await ctx2.close();
    }
    // 2f. video cards: the embedded clip autoplays muted and loops, the progress bar runs, a tap on the video clicks out once
    if (src.includes('<video')) {
      const before = failures;
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK('default'));
      await page.goto(url, { waitUntil: 'load' });
      await page.waitForTimeout(1600);
      const a = await page.evaluate(() => { const v = document.querySelector('video');
        return { paused: v.paused, muted: v.muted, loop: v.loop, inline: v.playsInline, t: v.currentTime, rs: v.readyState,
                 embedded: /^(data:video\/mp4|blob:)/.test(v.currentSrc), bar: parseFloat(document.querySelector('.bar i').style.width) || 0, opened: window.__opened.length }; });
      if (a.paused || a.t < .4 || a.rs < 2) fail(dir, `the clip is not playing: ${JSON.stringify(a)}`);
      if (!a.muted || !a.loop || !a.inline) fail(dir, `the clip must be muted, looping and inline: ${JSON.stringify(a)}`);
      if (!a.embedded) fail(dir, 'the clip should play from the copy embedded in the file');
      if (a.bar <= 0) fail(dir, 'the progress bar does not move');
      if (a.opened) fail(dir, 'the card clicked out by itself');
      await page.waitForTimeout(3200); // past the 3.8 s end: it loops
      const b = await page.evaluate(() => { const v = document.querySelector('video'); return { paused: v.paused, t: v.currentTime }; });
      if (b.paused) fail(dir, `the clip stopped instead of looping: ${JSON.stringify(b)}`);
      await page.touchscreen.tap(195, 420);
      const opened = await page.evaluate(() => window.__opened);
      if (opened.length !== 1 || opened[0] !== landing) fail(dir, `tap on the video: mraid.open calls = ${JSON.stringify(opened)}`);
      if (failures === before) console.log(`  ok  video: autoplays muted inline from the embedded clip (t=${a.t.toFixed(2)} s), progress bar ${a.bar.toFixed(0)}%, loops, tap -> mraid.open x1`);
      await ctx.close();
      // scripts blocked (a sandboxed preview): the clip still autoplays and loops from the file
      const ctx3 = await browser.newContext({ viewport: { width: 390, height: 844 }, javaScriptEnabled: false });
      const p3 = await ctx3.newPage();
      await p3.goto(url, { waitUntil: 'load' });
      await p3.waitForTimeout(1600);
      const shot1 = await p3.screenshot({ clip: { x: 0, y: 300, width: 390, height: 200 } });
      await p3.waitForTimeout(700);
      const shot2 = await p3.screenshot({ clip: { x: 0, y: 300, width: 390, height: 200 } });
      if (shot1.equals(shot2)) fail(dir, 'with scripts blocked the clip does not play');
      else console.log('  ok  scripts blocked -> the clip still autoplays from the file');
      await ctx3.close();
      // video blocked (a viewer whose policy refuses media, with or without scripts): the looping image underneath plays instead
      for (const [label, js, csp] of [['video blocked', true, "media-src 'none'"], ['video + scripts blocked', false, "media-src 'none'; script-src 'none'"]]) {
        const c4 = await browser.newContext({ viewport: { width: 390, height: 844 }, javaScriptEnabled: js });
        const p4 = await c4.newPage();
        await p4.route('https://card.test/', r => r.fulfill({ body: fs.readFileSync(file), contentType: 'text/html', headers: { 'content-security-policy': csp } }));
        await p4.goto('https://card.test/', { waitUntil: 'load' });
        await p4.waitForTimeout(1600);
        const s1 = await p4.screenshot({ clip: { x: 0, y: 300, width: 390, height: 200 } });
        await p4.waitForTimeout(700);
        const s2 = await p4.screenshot({ clip: { x: 0, y: 300, width: 390, height: 200 } });
        if (s1.equals(s2)) fail(dir, `${label}: nothing moves, the fallback loop is not showing`);
        else console.log(`  ok  ${label} -> the looping image fallback plays`);
        await c4.close();
      }
      // reduced motion: the clip does not start, the poster frame and CTA stay
      const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
      const p2 = await ctx2.newPage();
      await p2.addInitScript(MOCK('default'));
      await p2.goto(url, { waitUntil: 'load' });
      await p2.waitForTimeout(800);
      const c = await p2.evaluate(() => ({ src: document.querySelector('video').getAttribute('src'),
        poster: getComputedStyle(document.querySelector('.vid .poster')).display, anim: getComputedStyle(document.querySelector('.vid .anim')).display }));
      if (c.src || c.poster === 'none' || c.anim !== 'none') fail(dir, `reduced motion should keep the poster: ${JSON.stringify(c)}`);
      else console.log('  ok  reduced motion -> no autoplay, poster frame + CTA');
      await ctx2.close();
    }
    // 2g. what the card shows when it plays, it shows with motion off too (reduced motion, viewers that pause
    //     animation), and the offer is on screen within 0.5 s: no content waits behind an entrance animation
    {
      const VISIBLE = () => {
        const op = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const cs = getComputedStyle(e);
          if (cs.display === 'none' || cs.visibility === 'hidden') return 0; o *= parseFloat(cs.opacity); } return o; };
        const els = [...document.querySelectorAll('main h1, main h2, main p, main li, main button, main q, main small, main .tag')]
          .filter(e => !e.closest('[aria-hidden="true"],[data-deco],[data-parked],[data-noclick] ~ *,.sheet,.prize,.win,.reveal'));
        return els.map(e => op(e) > .5);
      };
      const shots = {};
      for (const [k, rm, wait] of [['play', 'no-preference', 4000], ['still', 'reduce', 300]]) {
        const c5 = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: rm });
        const p5 = await c5.newPage();
        await p5.addInitScript(MOCK('default'));
        await p5.goto(url, { waitUntil: 'load' });
        await p5.waitForTimeout(wait);
        shots[k] = await p5.evaluate(VISIBLE);
        await c5.close();
      }
      const lost = shots.play.map((v, i) => v && !shots.still[i] ? i : -1).filter(i => i >= 0);
      if (lost.length) fail(dir, `with motion off, ${lost.length} text element(s) that show during playback stay invisible (indexes ${lost.join(',')})`);
      else console.log(`  ok  motion off -> every text element that plays is on screen (${shots.play.filter(Boolean).length})`);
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
    // 3b. MRAID injected after load (no mraid.js tag in the file)
    {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
      const page = await ctx.newPage();
      await page.addInitScript(MOCK(null));
      await page.goto(url, { waitUntil: 'load' });
      if (/<script[^>]*\bsrc=|mraid\.js/.test(src)) fail(dir, 'the file references an external script (Pangle rejects mraid.js)');
      await page.evaluate(() => { window.mraid = { getState: () => 'default', addEventListener() {}, open: u => window.__opened.push(u) }; });
      await page.waitForTimeout(800);
      await page.tap(':not([data-parked]) > .cta', { force: true });
      const r = await page.evaluate(() => ({ m: window.__opened, w: window.__winopened }));
      if (r.m.length !== 1 || r.m[0] !== landing || r.w.length) fail(dir, `late MRAID: mraid.open ${JSON.stringify(r.m)}, window.open ${JSON.stringify(r.w)}`);
      else console.log('  ok  no mraid.js tag; MRAID injected late -> CTA calls mraid.open x1');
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
        else if (state !== 'base') { await page.evaluate(fn => window[fn](), state); await page.waitForTimeout(400); } // a card's own still hook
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
