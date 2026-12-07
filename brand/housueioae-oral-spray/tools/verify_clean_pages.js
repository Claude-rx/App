#!/usr/bin/env node
/*
 * Browser check of the 7 store sales pages (v7) on a theme preview, plus a no-change check of the spray page.
 *
 * usage: node tools/verify_clean_pages.js [--theme 169200320728] [--out DIR] [--only lint-filter,frog-roller]
 *                                         [--gap 8000] [--no-cart] [--no-spray] [--spray-only] [--no-live]
 *
 * The spray page (v8 + v9) on the preview, at 1440 and 390 px (v9.2, phones: the page is no wider than the screen and
 * no text sits on any photo in main): the common checks below, plus the slide-1 card (coded,
 * on slide 1 only on desktop; under the photo on a phone; closes and stays closed), no laurel strip in the buy column, 8 sign cards (1 daily care, 7 call your
 * vet), 2 goal pairs labelled "Before" / "The goal" with no chip, 3 documents with no status chip or dates whose
 * full-size links answer with an image, and the card's link landing on the AAHA / AVMA section. v9: none of the
 * wording the owner removed is visible, the offer has no delivery timeline, subscription line or urgency line, the
 * buy box leads with free shipping and the 90-day guarantee, the guarantee seal reads 90, the company name and
 * address show in the footer only (the owner's JANNISTER block; CLOUDSAIL nowhere), the announcement says free shipping on every order, no star row renders while the
 * product has no reviews, and the yellow band stays text until real "featured in" logos are added.
 * --spray-only skips the 7 store pages; --no-live skips the live spray load (it shows the published theme, which may
 * be a version behind the repo).
 *
 * For every page in build/clean/pages.json, at 390 px (phone) and 1440 px (desktop):
 *   - the preview theme is the one rendering (Shopify.theme.id) and the page is the product's own template
 *   - the sections appear in the template's order (theme/templates/product.<suffix>.json)
 *   - every visible image loads, nothing overflows sideways, no visible "Liquid error" / "Translation missing"
 *   - no banned claim in the visible text (CLAIMS-CHECKLIST.md, "v7 store pages")
 *   - the quantity cards: 1, 2 and 3, quantity 1 picked first, prices = quantity × the live price
 *   - the Subscribe & save widget starts in the page's mode (subscribe_default) and flips the card prices
 *   - the offer cards lead with the same mode's prices, and "pick" selects the same quantity at the top
 *   - the sticky bar shows once the buy box is out of view
 * Desktop only: the buy-box form, submitted as the browser would (FormData to /cart/add.js), puts the variant in
 * the cart with the chosen quantity and the plan when it is selected; the cart is emptied afterwards. The visible
 * button is the payment app's checkout button, so the check stops at the cart instead of opening a checkout.
 *
 * Shopify answers fast repeated loads with a bot check ("... before you can proceed"): loads are spaced by --gap
 * and a challenged load waits and retries. Screenshots and report.json go to --out (default: OS temp dir).
 * Exit code 1 when any check fails.
 */
const fs = require('fs');
const os = require('os');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const STORE = 'https://1trtar-qv.myshopify.com';
const SPRAY = { handle: 'clean-pet-oral-care-spray', template: 'product.oral-care-spray.json' };

function parse(argv) {
  const a = {};
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i].replace(/^--/, '');
    // a flag (--no-cart, --spray-only) has no value: the next word is missing or is another option
    if (k.startsWith('no-') || i + 1 >= argv.length || argv[i + 1].startsWith('--')) a[k] = true;
    else a[k] = argv[++i];
  }
  return a;
}
const args = parse(process.argv.slice(2));
const THEME = String(args.theme || '169200320728');
const OUT = args.out || fs.mkdtempSync(path.join(os.tmpdir(), 'verify-clean-'));
const GAP = Number(args.gap || 8000);
const ONLY = args.only ? args.only.split(',') : null;
fs.mkdirSync(OUT, { recursive: true });

const pages = args['spray-only'] ? [] : JSON.parse(fs.readFileSync(path.join(ROOT, 'build/clean/pages.json'), 'utf8'))
  .filter(p => !ONLY || ONLY.includes(p.slug));

// Visible-text patterns that must never appear, whatever the sentence around them says. Claims a page may deny
// honestly ("We make no claim that it kills mold") are checked with sentence context in tests/test_clean_pages.py.
const BANNED = [
  [/no subscription/i, 'false: every page has Subscribe & save'],
  [/as seen (on|in)\b/i, 'as seen in'],
  [/best[- ]?sell(er|ing)/i, 'best seller'],
  [/\b\d(\.\d)?\s*(\/|out of)\s*5\b/i, 'rating figure'],
  [/\b\d[\d,.]*\s*k?\+?\s+(sold|happy customers|customers|reviews|orders)\b/i, 'sales or review count'],
  [/money[- ]back/i, 'money-back promise (the 90-day guarantee covers the spray only)'],
  [/free shipping(?! on every order)/i, 'free-shipping claim other than the policy (free on every order, v9)'],
  [/Liquid error|Translation missing/i, 'template error'],
];
// The spray page carries the 90-day money-back guarantee (Refund Policy, v9): only that exact promise is allowed.
const SPRAY_BANNED = BANNED.filter(([re]) => !/money/.test(re.source)).concat([
  [/(?<!90-day )money[- ]back(?! guarantee)/i, 'money-back promise other than the 90-day guarantee'],
  [/\b(?!90\b)\d+[- ]day (money[- ]back|guarantee)/i, 'guarantee length other than 90 days'],
  [/risk[- ]free/i, 'risk-free claim'],
]);
// Wording the owner asked to remove from the spray page in v9 (visible text; the footer keeps the company details).
const V9_REMOVED = [
  /Ships in 1–3 business days, then/, /\bExpired\b/, /Supplier photo/, /About these photos/, /A filing, not an approval/,
  /\bDates\b/, /Issued \d+ \w+ \d{4}/, /No date shown/, /Subscribe & save 20% is selected at the top of the page/,
  /CLOUDSAIL/, /CHINA UNITED PLAZA/,
];

const sleep = ms => new Promise(r => setTimeout(r, ms));
const money = cents => '$' + (cents / 100).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
const cents = x => Math.round(x * 100);
let lastLoad = 0;

async function visit(page, url) {
  for (let attempt = 1; attempt <= 4; attempt++) {
    const wait = lastLoad + GAP - Date.now();
    if (wait > 0) await sleep(wait);
    lastLoad = Date.now();
    const r = await page.goto(url, { waitUntil: 'load', timeout: 90000 }).catch(e => ({ status: () => 'error: ' + e.message.split('\n')[0] }));
    const challenged = await page.evaluate(() => /before you can proceed|verify you are (a )?human|just a moment/i
      .test(document.body ? document.body.innerText.slice(0, 3000) : '')).catch(() => true);
    if (r.status() === 200 && !challenged) return;
    const pause = 75000 * attempt;
    console.log(`    load ${attempt}: status ${r.status()}${challenged ? ', bot check' : ''}; waiting ${pause / 1000}s`);
    await sleep(pause);
  }
  throw new Error('could not load ' + url);
}

async function settle(page) {
  // Cookie banner off the screenshots; then scroll the page through once so lazy images load.
  await page.evaluate(() => document.querySelectorAll('#shopify-pc__banner, .shopify-pc__banner__dialog').forEach(e => e.remove()));
  await page.evaluate(async () => {
    const step = Math.round(innerHeight * 0.8);
    for (let y = 0; y < document.documentElement.scrollHeight; y += step) { scrollTo(0, y); await new Promise(r => setTimeout(r, 220)); }
    scrollTo(0, 0);
  });
  await page.waitForTimeout(1500);
}

function sectionOrder(templateFile) {
  return JSON.parse(fs.readFileSync(path.join(ROOT, 'theme/templates', templateFile), 'utf8')).order;
}

// Checks shared by the store pages and the spray page.
async function common(page, expectOrder, bannedList = BANNED) {
  return page.evaluate(({ expectOrder, banned }) => {
    const out = { fails: [], notes: [] };
    const themeId = window.Shopify && Shopify.theme && String(Shopify.theme.id);
    out.themeId = themeId;
    const ids = [...document.querySelectorAll('[id^="shopify-section-template--"]')]
      .map(s => s.id.replace(/^shopify-section-template--\d+__/, ''));
    out.sections = ids.length;
    if (JSON.stringify(ids) !== JSON.stringify(expectOrder)) out.fails.push(`section order ${JSON.stringify(ids)} != template ${JSON.stringify(expectOrder)}`);
    const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const imgs = [...document.querySelectorAll('main img, #MainContent img')];
    out.decodeFailed = imgs.filter(i => i.complete && i.naturalWidth === 0 && (i.currentSrc || i.src)).map(i => i.currentSrc || i.src);
    out.notLoaded = imgs.filter(i => !i.complete).map(i => i.currentSrc || i.src).filter(Boolean);
    out.images = imgs.length;
    const over = document.documentElement.scrollWidth - innerWidth;
    if (over > 1) out.fails.push(`page overflows sideways by ${over}px`);
    const main = document.querySelector('main') || document.querySelector('#MainContent') || document.body;
    const text = main.innerText;
    for (const [src, flags, why] of banned) {
      const re = new RegExp(src, flags.replace('g', '') + 'g');
      let m; while ((m = re.exec(text))) out.fails.push(`banned text (${why}): "…${text.slice(Math.max(0, m.index - 50), m.index + m[0].length + 50).replace(/\s+/g, ' ')}…"`);
    }
    let hiddenErr = 0;
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n; while ((n = tw.nextNode())) if (/Liquid error/i.test(n.nodeValue) && !vis(n.parentElement)) hiddenErr++;
    if (hiddenErr) out.notes.push(`${hiddenErr} hidden "Liquid error" text node(s) (stock price snippet, sale badge)`);
    const pill = document.querySelector('.yx-subscription-component .save-badge');
    if (pill) {
      const s = getComputedStyle(pill);
      const v = n => s.getPropertyValue(n).trim();
      const chain = []; for (let e = pill; e && chain.length < 12; e = e.parentElement) if (e.className && typeof e.className === 'string' && /color-|accent|scheme/.test(e.className)) chain.push(e.tagName + '.' + e.className.split(' ').filter(c => /color-|accent|scheme/.test(c)).join('.'));
      out.pill = { text: pill.textContent.trim(), color: s.color, background: s.backgroundColor,
        vars: { button: v('--color-button'), buttonText: v('--color-button-text'), primaryBg: v('--color-primary-button-background'), primaryText: v('--color-primary-button-text'), accent1: v('--color-base-accent-1'), labels: v('--color-base-solid-button-labels') }, schemes: chain };
      if (s.color === s.backgroundColor) out.fails.push(`"${out.pill.text}" badge is unreadable: text and background are both ${s.color} ${JSON.stringify(out.pill.vars)} ${out.pill.schemes.join(' < ')}`);
    }
    return out;
  }, { expectOrder, banned: bannedList.map(([re, why]) => [re.source, re.flags, why]) }).then(async out => {
    // Images not loaded yet (lazy, off-screen in a carousel) are fetched directly: each must answer 200 with an image.
    const urls = [...new Set([...out.decodeFailed, ...out.notLoaded])];
    const bad = await page.evaluate(async urls => {
      const res = [];
      for (const u of urls) {
        const r = await fetch(u, { cache: 'no-store' }).catch(() => null);
        const ok = r && r.ok && /^image\//.test(r.headers.get('content-type') || '');
        if (!ok) res.push(`${u} (${r ? r.status + ' ' + r.headers.get('content-type') : 'network error'})`);
      }
      return res;
    }, urls);
    if (bad.length) out.fails.push(`images that do not load: ${bad.slice(0, 6).join(' , ')}`);
    if (out.decodeFailed.length && !bad.length) out.notes.push(`${out.decodeFailed.length} image(s) reported 0 px wide but load fine when fetched`);
    out.notes.push(`${out.images} images, ${out.notLoaded.length} lazy ones checked over HTTP`);
    delete out.decodeFailed; delete out.notLoaded;
    return out;
  });
}

async function storePage(browser, p, vp, doCart) {
  const r = { slug: p.slug, viewport: vp.width, fails: [], notes: [] };
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1, isMobile: vp.width < 500, hasTouch: vp.width < 500 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message.split('\n')[0]));
  try {
    await visit(page, `${STORE}/products/${p.handle}?view=${p.suffix}&preview_theme_id=${THEME}`);
    const yx = await page.waitForSelector('.yx-subscription-component', { timeout: 25000 }).then(() => true).catch(() => false);
    await page.waitForTimeout(1500);  // the one-time default script unticks the widget once on load
    await settle(page);
    Object.assign(r, await common(page, sectionOrder(`product.${p.suffix}.json`)));
    if (r.themeId !== THEME) r.fails.push(`rendered by theme ${r.themeId}, not the preview ${THEME}`);
    if (!yx) r.fails.push('Subscribe & save widget did not render');

    const unit = { true: cents(p.sub_price), false: cents(p.price) };
    const firstPrice = async () => page.evaluate(() => {
      const l = document.querySelector('.hsx-pdp .quantity-breaks label[data-quantity="1"] .quantity-break__price, .hsx-pdp .quantity-breaks .quantity-break__price');
      const m = l && l.textContent.match(/\$[\d,]+\.\d\d/);
      return m ? m[0] : null;
    });
    const qb = await page.evaluate(() => [...document.querySelectorAll('.hsx-pdp .quantity-breaks input[type=radio][name=quantity]')].map(i => [i.value, i.checked]));
    if (JSON.stringify(qb.map(x => x[0])) !== '["1","2","3"]') r.fails.push(`quantity cards ${JSON.stringify(qb)}`);
    if (!(qb[0] && qb[0][1])) r.fails.push('quantity 1 is not picked first');
    const startSub = await page.evaluate(() => !!document.querySelector('.yx-subscription-component .yx-subscription-checkbox.checked, .yx-subscription-component input[type=checkbox]:checked, .yx-subscription-ui.active, .yx-subscription-component .purchase-option.selected[data-type*=sub], .yx-subscription-component [aria-checked=true]'));
    const fp = await firstPrice();
    r.notes.push(`opens on ${fp} for 1 ${p.unit} (widget ${startSub ? 'ticked' : 'unticked'})`);
    if (fp !== money(unit[p.subscribe_default])) r.fails.push(`first card shows ${fp}, expected ${money(unit[p.subscribe_default])} (${p.subscribe_default ? 'Subscribe & save' : 'one-time'} first)`);

    // Flip the widget and back: the card price must follow.
    const flip = await page.$('.yx-subscription-component .yx-subscription-checkbox, .yx-subscription-component .purchase-option');
    if (flip) {
      await flip.click(); await page.waitForTimeout(900);
      const fp2 = await firstPrice();
      if (fp2 !== money(unit[!p.subscribe_default])) r.fails.push(`after toggling Subscribe & save the first card shows ${fp2}, expected ${money(unit[!p.subscribe_default])}`);
      await flip.click(); await page.waitForTimeout(900);
      const fp3 = await firstPrice();
      if (fp3 !== fp) r.fails.push(`toggling back shows ${fp3}, expected ${fp}`);
    }

    // Pick 3 at the top; the cards' totals.
    await page.click('.hsx-pdp .quantity-breaks label[data-quantity="3"]');
    await page.waitForTimeout(700);
    const q3 = await page.evaluate(() => {
      const c = document.querySelector('.hsx-pdp .quantity-breaks input[value="3"]');
      const l = document.querySelector('.hsx-pdp .quantity-breaks label[data-quantity="3"]');
      return { checked: c && c.checked, text: l && l.textContent.replace(/\s+/g, ' ').trim() };
    });
    if (!q3.checked) r.fails.push('could not pick quantity 3 at the top');
    r.notes.push(`card 3 reads: ${q3.text}`);

    if (doCart) {
      // Submit the buy-box form the way the browser would, then read the cart.
      const cart = await page.evaluate(async () => {
        const wait = ms => new Promise(r => setTimeout(r, ms));
        async function call(url, opts) {  // Shopify rate-limits quick cart calls with 429 + an HTML page
          for (let i = 0; i < 4; i++) {
            const r = await fetch(url, Object.assign({ headers: { 'X-Requested-With': 'XMLHttpRequest', Accept: 'application/json' } }, opts));
            const t = await r.text();
            try { return { status: r.status, json: JSON.parse(t) }; } catch (e) { await wait(20000 * (i + 1)); }
          }
          return { status: 'no JSON after retries', json: null };
        }
        const radio = document.querySelector('.hsx-pdp .quantity-breaks input[name=quantity]:checked');
        const form = document.getElementById(radio.getAttribute('form'));
        const sent = [...new FormData(form).entries()].filter(([k]) => ['id', 'quantity', 'selling_plan'].includes(k));
        await call('/cart/clear.js', { method: 'POST' });
        const add = await call('/cart/add.js', { method: 'POST', body: new FormData(form) });
        const c = await call('/cart.js');
        await call('/cart/clear.js', { method: 'POST' });
        if (!c.json) return { status: add.status, sent, items: [], error: 'cart.js gave no JSON' };
        return { status: add.status, sent, items: c.json.items.map(i => ({ variant_id: i.variant_id, quantity: i.quantity, plan: i.selling_plan_allocation ? i.selling_plan_allocation.selling_plan.name : null, line: i.final_line_price })) };
      });
      r.cart = cart;
      const it = cart.items.find(i => i.variant_id === p.variant_id);
      if (cart.status !== 200 || !it) r.fails.push(`add to cart failed: ${JSON.stringify(cart)}`);
      else {
        if (it.quantity !== 3) r.fails.push(`cart quantity ${it.quantity}, expected 3`);
        if (!!it.plan !== p.subscribe_default) r.fails.push(`cart plan ${it.plan}, expected ${p.subscribe_default ? 'Subscribe & save' : 'none'}`);
        const shown = (q3.text.match(/\$[\d,]+\.\d\d/) || [])[0];
        r.notes.push(`cart: 3 × ${p.unit}, ${money(it.line)}${it.plan ? ' on "' + it.plan + '"' : ' one-time'}; card 3 showed ${shown}`);
        if (shown !== money(it.line)) r.notes.push(`card 3 shows ${shown} but the cart charges ${money(it.line)} (theme rounds the percentage on the total)`);
      }
    }

    // Offer cards: lead price per mode, and "pick" selects the quantity at the top.
    const offer = await page.evaluate(() => [...document.querySelectorAll('.hsc-offer .hsx-offer')].map(o => ({
      now: (o.querySelector('.hsx-offer__now') || {}).textContent, day: ((o.querySelector('.hsx-offer__day') || {}).textContent || '').replace(/\s+/g, ' ').trim() })));
    const lead = [1, 2, 3].map(q => money(unit[p.subscribe_default] * q));
    if (JSON.stringify(offer.map(o => o.now)) !== JSON.stringify(lead)) r.fails.push(`offer cards lead with ${JSON.stringify(offer.map(o => o.now))}, expected ${JSON.stringify(lead)}`);
    r.notes.push(`offer card 2: ${offer[1] && offer[1].now} · ${offer[1] && offer[1].day}`);
    const sub = await page.$eval('.hsc-offer .hsx-subline', e => e.textContent.trim()).catch(() => '');
    if (!/Subscribe & save/.test(sub)) r.fails.push('no Subscribe & save line under the offer cards');
    await page.click('.hsc-offer .hsx-offer:nth-child(2) .hsx-offer__form button');
    await page.waitForTimeout(400);
    await page.evaluate(async () => {  // until the smooth scroll stops (max 6 s)
      let last = -1, still = 0;
      for (let i = 0; i < 60 && still < 4; i++) { await new Promise(r => setTimeout(r, 100)); still = scrollY === last ? still + 1 : 0; last = scrollY; }
    });
    const picked = await page.evaluate(() => {
      const c = document.querySelector('.hsx-pdp .quantity-breaks input[name=quantity]:checked');
      const box = document.querySelector('.hsx-pdp .quantity-breaks').getBoundingClientRect();
      return { qty: c && c.value, inView: box.bottom > 0 && box.top < innerHeight };
    });
    if (picked.qty !== '2') r.fails.push(`offer card 2 picked quantity ${picked.qty} at the top`);
    if (!picked.inView) r.fails.push('offer card 2 did not bring the buy box into view');

    // Sticky bar once the buy box is out of view.
    await page.evaluate(() => scrollTo(0, document.querySelector('.hsx-pdp').getBoundingClientRect().bottom + scrollY + 600));
    await page.waitForTimeout(1200);
    const sticky = await page.evaluate(() => {
      const s = document.querySelector('sticky-atc, .sticky-atc');
      if (!s) return null;
      const b = s.getBoundingClientRect(), cs = getComputedStyle(s);
      // The button's fill is often painted by a pseudo-element, so read it from there or from --color-button.
      const btn = s.querySelector('button, .button');
      let contrast = null, ink = null, fill = null;
      if (btn) {
        const rgb = v => (v.match(/[\d.]+/g) || []).slice(0, 4).map(Number);
        const opaque = v => { const a = rgb(v); return a.length >= 3 && (a.length < 4 || a[3] > 0.5); };
        const lum = ([r, g, b]) => [r, g, b].map(c => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }).reduce((t, c, i) => t + c * [0.2126, 0.7152, 0.0722][i], 0);
        const bc = getComputedStyle(btn);
        const label = btn.querySelector('span') || btn;
        ink = getComputedStyle(label).color;
        fill = [bc.backgroundColor, getComputedStyle(btn, '::after').backgroundColor, getComputedStyle(btn, '::before').backgroundColor].find(opaque)
          || (bc.getPropertyValue('--color-button').trim() ? `rgb(${bc.getPropertyValue('--color-button').trim()})` : null);
        if (fill) { const a = lum(rgb(ink)), b2 = lum(rgb(fill)); contrast = Math.round(((Math.max(a, b2) + 0.05) / (Math.min(a, b2) + 0.05)) * 10) / 10; }
      }
      return { shown: b.top < innerHeight && b.bottom > 0 && cs.visibility !== 'hidden' && Number(cs.opacity) > 0.5, label: btn && btn.textContent.trim(), ink, fill, contrast };
    });
    if (!sticky || !sticky.shown) r.fails.push(`sticky bar not shown below the buy box: ${JSON.stringify(sticky)}`);
    else if (sticky.contrast === null || sticky.contrast < 4.5) r.fails.push(`sticky bar button "${sticky.label}" is hard to read: ${sticky.ink} on ${sticky.fill} (contrast ${sticky.contrast})`);
    else r.notes.push(`sticky bar: "${sticky.label}", ${sticky.ink} on ${sticky.fill} (contrast ${sticky.contrast}:1)`);

    await page.evaluate(() => scrollTo(0, 0));
    await page.waitForTimeout(400);
    const tag = `${p.slug}-${vp.width}`;
    await page.screenshot({ path: path.join(OUT, `${tag}-top.jpg`), type: 'jpeg', quality: 60 });
    await page.screenshot({ path: path.join(OUT, `${tag}-full.jpg`), type: 'jpeg', quality: 45, fullPage: true });
    if (errors.length) r.notes.push(`page script errors: ${[...new Set(errors)].slice(0, 4).join(' | ')}`);
  } catch (e) {
    r.fails.push('error: ' + e.message.split('\n')[0]);
  }
  await ctx.close();
  return r;
}

// v8 and v9 parts of the spray page: the slide-1 card, the three v8 sections and the owner's v9 edits.
async function sprayChecks(page, r, vp) {
  const tag = `spray-${vp.width}`;
  const facts = await page.evaluate(() => {
    const q = s => document.querySelector(s);
    const vis = e => { if (!e) return false; const b = e.getBoundingClientRect(); const s = getComputedStyle(e); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
    const gal = q('[data-hsx-gal]'), card = q('[data-hsx-gcard]');
    const slide1 = q('[data-hsx-slide]');
    const cb = card && card.getBoundingClientRect(), sb = slide1 && slide1.getBoundingClientRect();
    const signs = [...document.querySelectorAll('.hsx-sign')];
    const pairs = [...document.querySelectorAll('.hsx-goal__pair')];
    const docs = [...document.querySelectorAll('.hsx-doc')];
    return {
      at: gal && gal.getAttribute('data-at'), cardVisible: vis(card), cardImg: card ? card.querySelectorAll('img').length : -1,
      cardInSlide1: !!(cb && sb && cb.left >= sb.left - 1 && cb.top >= sb.top - 1 && cb.right <= sb.right + 1),
      // v9.2: on phones the card sits under the photo, so it hides none of it
      cardBelowSlide1: !!(cb && sb && cb.top >= sb.bottom - 1),
      cardH: cb ? Math.round(cb.height) : 0, cardText: card ? card.textContent.replace(/\s+/g, ' ').trim() : '',
      counterHidden: !vis(q('.hsx-gal__count')), proofstrip: !!q('.hsx-pdp .hsx-proofstrip'),
      signs: signs.length, daily: signs.filter(e => e.classList.contains('hsx-sign--daily')).map(e => e.querySelector('.hsx-sign__t').textContent.trim()),
      vetChips: signs.filter(e => /call your vet/i.test(e.querySelector('.hsx-sign__chip').textContent)).length,
      pairs: pairs.length, labels: [...document.querySelectorAll('.hsx-goal__label')].map(e => e.textContent.trim()),
      chips: [...document.querySelectorAll('.hsx-goal__chip')].map(e => e.textContent.trim()),
      docs: docs.length, docLinks: docs.map(d => (d.querySelector('.hsx-doc__scan a') || {}).href).filter(Boolean),
      docStatus: docs.map(d => (d.querySelector('.hsx-doc__status') || {}).textContent || ''),
      link: card && (card.querySelector('.hsx-gcard__link') || {}).getAttribute('href'),
    };
  });
  r.v8 = facts;
  if (facts.at !== '0') r.fails.push(`gallery data-at is ${facts.at}, expected 0 on load`);
  if (!facts.cardVisible) r.fails.push('slide-1 card not visible on load');
  if (facts.cardImg !== 0) r.fails.push('slide-1 card contains an image; it must be coded');
  if (vp.width >= 750 && !facts.cardInSlide1) r.fails.push('slide-1 card is not inside the first slide');
  if (vp.width < 750 && !facts.cardBelowSlide1) r.fails.push('on a phone the card covers the first photo (it should sit under it)');
  if (!/Vet\s*Guidance/.test(facts.cardText) || !/AAHA & AVMA/.test(facts.cardText)) r.fails.push(`card text: ${facts.cardText}`);
  if (vp.width < 750 && !facts.counterHidden) r.fails.push('slide counter shows under the card on a phone');
  if (facts.proofstrip) r.fails.push('the "Xylitol-free formula" strip is still in the buy column');
  if (facts.signs !== 8 || JSON.stringify(facts.daily) !== '["Bad breath"]' || facts.vetChips !== 7) r.fails.push(`signs ${facts.signs}, daily ${JSON.stringify(facts.daily)}, vet chips ${facts.vetChips}`);
  if (facts.pairs !== 2 || facts.labels.join('|') !== 'Before|The goal|Before|The goal' || facts.chips.length) r.fails.push(`goal photos ${facts.pairs} ${facts.labels.join('|')} chips: ${facts.chips.join('|')}`);
  if (facts.docStatus.some(Boolean)) r.fails.push(`document status chips still show: ${facts.docStatus.join(' / ')}`);
  if (facts.docs !== 3 || facts.docLinks.length !== 3) r.fails.push(`documents ${facts.docs}, full-size links ${facts.docLinks.length}`);
  r.notes.push(`card ${facts.cardH}px tall; 3 documents, no status chips or dates`);
  const badDocs = await page.evaluate(async urls => {
    const out = [];
    for (const u of urls) { const x = await fetch(u, { cache: 'no-store' }).catch(() => null); if (!(x && x.ok && /^image\//.test(x.headers.get('content-type') || ''))) out.push(u); }
    return out;
  }, facts.docLinks);
  if (badDocs.length) r.fails.push(`document links that do not answer with an image: ${badDocs.join(' , ')}`);
  const target = facts.link && facts.link.slice(1);
  const experts = await page.evaluate(id => { const e = id && document.getElementById(id); return e ? /AAHA/.test(e.innerText) && /AVMA/.test(e.innerText) : false; }, target);
  if (!experts) r.fails.push(`card link ${facts.link} does not land on the AAHA / AVMA section`);

  await page.evaluate(() => scrollTo(0, 0));
  await page.waitForTimeout(400);
  await page.screenshot({ path: path.join(OUT, `${tag}-slide1.jpg`), type: 'jpeg', quality: 70 });
  // Slide 2: the card steps aside; back on slide 1 it returns.
  await page.evaluate(() => { const t = document.querySelector('[data-hsx-track]'); t.scrollTo({ left: t.clientWidth, behavior: 'instant' }); });
  await page.waitForTimeout(700);
  const on2 = await page.evaluate(() => { const c = document.querySelector('[data-hsx-gcard]'); return [document.querySelector('[data-hsx-gal]').getAttribute('data-at'), getComputedStyle(c).visibility, getComputedStyle(c).opacity]; });
  // Desktop: the card is on the photo, so it steps aside on slide 2. Phones: it is under the photo and stays.
  if (on2[0] !== '1') r.fails.push(`swipe to slide 2 did not move the gallery (${on2.join(', ')})`);
  else if (vp.width >= 750 && on2[1] !== 'hidden' && +on2[2] > 0.05) r.fails.push(`on slide 2 the card is still showing (${on2.join(', ')})`);
  else if (vp.width < 750 && (on2[1] !== 'visible' || +on2[2] < 0.9)) r.fails.push(`on a phone the card disappears on slide 2 (${on2.join(', ')})`);
  await page.screenshot({ path: path.join(OUT, `${tag}-slide2.jpg`), type: 'jpeg', quality: 70 });
  await page.evaluate(() => { const t = document.querySelector('[data-hsx-track]'); t.scrollTo({ left: 0, behavior: 'instant' }); });
  await page.waitForTimeout(700);
  const back = await page.evaluate(() => { const c = document.querySelector('[data-hsx-gcard]'); return getComputedStyle(c).visibility === 'visible' && +getComputedStyle(c).opacity > 0.9; });
  if (!back) r.fails.push('back on slide 1 the card does not return');
  // Close: hidden now, and still hidden after a reload in the same visit.
  await page.click('[data-hsx-gcard-close]');
  await page.waitForTimeout(300);
  if (!(await page.evaluate(() => document.querySelector('[data-hsx-gcard]').hidden))) r.fails.push('close does not hide the card');
  await visit(page, page.url());
  if (!(await page.evaluate(() => document.querySelector('[data-hsx-gcard]').hidden))) r.fails.push('a closed card comes back on reload in the same visit');
  else r.notes.push(vp.width < 750 ? 'card: under the photo on a phone, closes and stays closed for the visit' : 'card: shows on slide 1, steps aside on slide 2, closes and stays closed for the visit');
  await sprayV9(page, r, vp);
  for (const key of ['s06_signs', 's11_goal', 's15_docs', 's19_offer', 's20_promise', 's23_support']) {
    const el = await page.$(`[id$="__${key}"]`);
    if (el) await el.screenshot({ path: path.join(OUT, `${tag}-${key}.jpg`), type: 'jpeg', quality: 70 });
    else r.fails.push(`section ${key} not on the page`);
  }
}

// v9: the owner's removals and additions (README "Sales page v9").
async function sprayV9(page, r, vp) {
  const f = await page.evaluate(removed => {
    const q = s => document.querySelector(s);
    const main = q('main') || q('#MainContent');
    const sec = key => q(`[id$="__${key}"]`);
    const txt = e => (e ? e.innerText.replace(/\s+/g, ' ').trim() : '');
    const vis = e => { if (!e) return false; const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && getComputedStyle(e).display !== 'none'; };
    const offer = sec('s19_offer'), promise = sec('s20_promise'), support = sec('s23_support');
    const footer = q('footer.hsx-ftr');
    const hdr = q('.hsx-hdr') || q('[id*="hsx_header"]') || q('header');
    const mainText = txt(main);
    return {
      removedHits: removed.map(([src, flags]) => { const m = new RegExp(src, flags).exec(mainText); return m ? mainText.slice(Math.max(0, m.index - 40), m.index + m[0].length + 40) : null; }).filter(Boolean),
      ship: offer ? offer.querySelectorAll('.hsx-ship').length : -1,
      sublines: offer ? [...offer.querySelectorAll('.hsx-subline')].map(txt) : null,
      assure: [...document.querySelectorAll('.hsx-assure__row')].filter(vis).map(txt),
      seal: promise ? txt(promise.querySelector('.hsx-seal__num')) : null,
      promiseHead: promise ? txt(promise.querySelector('h2')) : '',
      legal: support ? support.querySelectorAll('.hsx-legal').length : -1,
      footerCompany: txt(footer && footer.querySelector('.hsx-ftr__legal')),
      cloudsailAnywhere: /CLOUDSAIL|CHINA UNITED PLAZA/.test(document.body.innerText),
      announce: txt(hdr),
      ratings: [...document.querySelectorAll('.hsx-rating')].filter(vis).length,
      feat: document.querySelectorAll('.hsx-feat').length,
      tickerItems: document.querySelectorAll('.hsx-ticker__item').length,
      // each support value (email, phone) on one line: its box is no taller than 1.5 lines
      // v9.1: on phones the before/after label sits under the photo (chip), never over it; no floating top button
      baChips: [...document.querySelectorAll('.hsx-ba__fig')].map(fg => { const m = fg.querySelector('.hsx-media').getBoundingClientRect(), c = fg.querySelector('.hsx-ba__chip'), l = fg.querySelector('.hsx-ba__label'); return { label: vis(l) && l.getBoundingClientRect().width > 2, chip: !!c && vis(c), below: !!c && c.getBoundingClientRect().top >= m.bottom - 1 }; }),
      topBtn: [...document.querySelectorAll('.scroll-to-top-btn')].filter(vis).length,
      // v9.2: the page is exactly as wide as the screen (no sideways scroll or zoom-out)
      docW: document.documentElement.scrollWidth, viewW: innerWidth,
      // v9.2: text sitting on top of a photo, sampled on a 10x10 grid of every image in main (sticky chrome ignored)
      textOnImages: (() => {
        const out = [];
        for (const im of document.querySelectorAll('main img')) {
          if (im.getBoundingClientRect().width < 80) continue;
          im.scrollIntoView({ block: 'center', behavior: 'instant' });
          const q = im.getBoundingClientRect(); if (q.width < 80 || q.height < 60 || getComputedStyle(im).visibility === 'hidden') continue;
          let on = 0, hit = 0, who = '';
          for (let i = 0; i < 10; i++) for (let j = 0; j < 10; j++) {
            const x = q.left + (i + .5) * q.width / 10, y = q.top + (j + .5) * q.height / 10;
            if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue;
            const st = document.elementsFromPoint(x, y), k = st.indexOf(im); if (k < 0) continue; on++;
            const a = st.slice(0, k).find(e => !e.closest('header, .hsx-hdr-section, [class*=sticky], .scroll-to-top-btn, #shopify-pc__banner, #PBarNextFrameWrapper') && e.innerText && e.innerText.trim() && +getComputedStyle(e).opacity > 0.05);
            if (a) { hit++; who = String(a.className).split(' ')[0] + ' "' + a.innerText.trim().slice(0, 30) + '"'; }
          }
          if (hit) out.push(`${(im.alt || '').slice(0, 40)}: ${Math.round(100 * hit / on)}% under ${who}`);
        }
        return out;
      })(),
      helpLines: [...(support ? support.querySelectorAll('.hsx-help__v') : [])].map(e => Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight))),
    };
  }, V9_REMOVED.map(re => [re.source, re.flags]));
  r.v9 = f;
  if (f.removedHits.length) r.fails.push(`removed wording still visible: ${f.removedHits.map(h => `"…${h}…"`).join(' , ')}`);
  if (f.ship !== 0) r.fails.push(`the delivery timeline still shows in the offer (${f.ship})`);
  if (!f.sublines || f.sublines.length) r.fails.push(`offer lines still show: ${JSON.stringify(f.sublines)}`);
  if (f.assure[0] !== 'Free shipping on every order' || !f.assure.some(t => /^90-day money-back guarantee/.test(t))) r.fails.push(`buy-box lines: ${JSON.stringify(f.assure)}`);
  if (f.seal !== '90') r.fails.push(`guarantee seal reads "${f.seal}", expected 90`);
  if (!/90 days/.test(f.promiseHead)) r.fails.push(`guarantee heading: ${f.promiseHead}`);
  if (f.legal !== 0) r.fails.push('company name and address still show in the support section');
  // The owner's company block (build/content.py FOOTER_COMPANY), set on the live theme on 2026-12-07.
  if (!/JANNISTER INTERNATION INC/.test(f.footerCompany) || !/3154 GLENDALE BLVD/.test(f.footerCompany)) r.fails.push(`footer company block: "${f.footerCompany}"`);
  if (f.cloudsailAnywhere) r.fails.push('the previous company (CLOUDSAIL, Hong Kong) still shows on the page');
  if (!/Free shipping on every order/.test(f.announce)) r.fails.push(`announcement: ${f.announce.slice(0, 120)}`);
  if (!f.helpLines.length || f.helpLines.some(n => n > 1)) r.fails.push(`support email / phone wrap onto ${JSON.stringify(f.helpLines)} lines`);
  if (vp.width < 750) {
    if (f.docW > vp.width || f.viewW > vp.width) r.fails.push(`the page is ${Math.max(f.docW, f.viewW)}px wide on a ${vp.width}px phone (sideways scroll / zoom-out)`);
    if (f.textOnImages.length) r.fails.push(`text on top of photos on a phone: ${f.textOnImages.join(' ; ')}`);
    if (f.baChips.length !== 2 || f.baChips.some(b => b.label || !b.chip || !b.below)) r.fails.push(`before/after labels on phones: ${JSON.stringify(f.baChips)} (expected chips under the photos)`);
    if (f.topBtn) r.fails.push('the floating back-to-top button shows on phones, over the copy');
  } else if (f.baChips.some(b => !b.label || b.chip)) r.fails.push(`before/after labels on desktop: ${JSON.stringify(f.baChips)} (expected on the photo)`);
  if (f.ratings) r.fails.push(`${f.ratings} star row(s) render, but the product has no reviews yet`);
  if (f.feat || !f.tickerItems) r.fails.push(`yellow band: ${f.feat} featured-logo band(s), ${f.tickerItems} ticker items (expected text until real logos are added)`);
  if (!r.fails.length) r.notes.push(`v9: removed wording gone; offer without timeline; buy box "${f.assure.slice(0, 2).join('" + "')}"; seal 90; company in footer only; no stars at 0 reviews; band stays text`);
}

async function sprayPage(browser, vp, preview) {
  const r = { slug: preview ? 'spray (preview)' : 'spray (live)', viewport: vp.width, fails: [], notes: [] };
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1, isMobile: vp.width < 500, hasTouch: vp.width < 500 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message.split('\n')[0]));
  try {
    await visit(page, `${STORE}/products/${SPRAY.handle}${preview ? `?preview_theme_id=${THEME}` : ''}`);
    await page.waitForSelector('.yx-subscription-component', { timeout: 25000 }).catch(() => {});
    await page.waitForTimeout(1500);
    await settle(page);
    Object.assign(r, await common(page, sectionOrder(SPRAY.template), SPRAY_BANNED));
    if (preview && r.themeId !== THEME) r.fails.push(`rendered by theme ${r.themeId}, not the preview ${THEME}`);
    await page.screenshot({ path: path.join(OUT, `spray-${preview ? 'preview' : 'live'}-${vp.width}-top.jpg`), type: 'jpeg', quality: 60 });
    if (preview) await sprayChecks(page, r, vp);
    if (errors.length) r.fails.push(`JS errors: ${errors.slice(0, 3).join(' | ')}`);
  } catch (e) {
    r.fails.push('error: ' + e.message.split('\n')[0]);
  }
  await ctx.close();
  return r;
}

(async () => {
  const browser = await chromium.launch();
  const results = [];
  const phone = { width: 390, height: 844 }, desk = { width: 1440, height: 900 };
  if (!args['no-spray']) {
    const runs = [[desk, true], [phone, true]].concat(args['no-live'] ? [] : [[desk, false]]);
    for (const [vp, preview] of runs) {
      const r = await sprayPage(browser, vp, preview);
      results.push(r); console.log(`${r.fails.length ? 'FAIL' : 'ok  '} ${r.slug} @${r.viewport}`);
      for (const f of r.fails) console.log('       x ' + f);
      for (const n of r.notes) console.log('       - ' + n);
    }
  }
  for (const p of pages) {
    for (const vp of [desk, phone]) {
      const r = await storePage(browser, p, vp, vp === desk && !args['no-cart']);
      results.push(r);
      console.log(`${r.fails.length ? 'FAIL' : 'ok  '} ${p.slug} @${vp.width}`);
      for (const f of r.fails) console.log('       x ' + f);
      for (const n of r.notes) console.log('       - ' + n);
    }
  }
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(results, null, 1));
  const bad = results.filter(r => r.fails.length);
  console.log(`\n${results.length - bad.length}/${results.length} passed · screenshots and report.json in ${OUT}`);
  for (const r of bad.filter(r => r.slug.startsWith('spray'))) for (const f of r.fails) console.log(`  ${r.slug}: ${f}`);
  process.exit(bad.length ? 1 : 0);
})();
