#!/usr/bin/env node
/* Full-page screenshots at 390 and 1440 px + basic layout checks (Part 10).
   node scripts/shoot.cjs <url-or-file> <out-dir> [name]
   Fails (exit 1) on horizontal scroll, broken images, "Liquid error", "NaN" or "$0.00" in the page text. */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const [target, outDir, name = 'page'] = process.argv.slice(2);
const url = /^https?:/.test(target) ? target : 'file://' + path.resolve(target);
(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  let bad = 0;
  const report = {};
  for (const [label, width, height, scale] of [['390', 390, 844, 2], ['1440', 1440, 900, 1]]) {
    const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
    await page.goto(url, { waitUntil: 'networkidle', timeout: 90000 });
    await page.evaluate(async () => {
      await document.fonts.ready;
      document.querySelectorAll('img[loading="lazy"]').forEach((i) => { i.loading = 'eager'; });
      await new Promise((r) => { let y = 0; const t = setInterval(() => { window.scrollTo(0, y += 900); if (y > document.documentElement.scrollHeight) { clearInterval(t); window.scrollTo(0, 0); r(); } }, 40); });
    });
    await page.evaluate(() => Promise.race([new Promise((r) => setTimeout(r, 15000)),
      Promise.all([...document.images].filter((i) => !i.complete).map((i) => new Promise((r) => { i.addEventListener('load', r); i.addEventListener('error', r); })))]));   // wait for every image, max 15 s
    // Decode every image before the capture: a full-page shot does not paint decoding="async" images that were off-screen.
    await page.evaluate(() => Promise.race([new Promise((r) => setTimeout(r, 10000)),
      Promise.all([...document.images].map((i) => (i.decode ? i.decode().catch(() => {}) : 0)))]));
    await page.waitForTimeout(800);
    const info = await page.evaluate(() => {
      const de = document.documentElement;
      const text = document.body.innerText;
      const imgs = [...document.images];
      const over = [];
      document.querySelectorAll('body *').forEach((el) => { const r = el.getBoundingClientRect(); if (r.width > 0 && r.right > de.clientWidth + 1 && !el.closest('[class*="--desktop"],.g-compare-wrap,.sg-tablewrap')) over.push((el.className || el.tagName).toString().slice(0, 60)); });
      return {
        height: de.scrollHeight, hscroll: de.scrollWidth > de.clientWidth + 1, scrollWidth: de.scrollWidth,
        broken: imgs.filter((i) => i.complete && i.naturalWidth === 0).map((i) => i.src.split('/').pop()),
        liquidError: /Liquid error/i.test(text), nan: /\bNaN\b/.test(text), zero: /\$0\.00/.test(text),
        fonts: [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family + ' ' + f.weight),
        overflowing: [...new Set(over)].slice(0, 12), h1: [...document.querySelectorAll('h1')].length,
        theme: (window.Shopify && window.Shopify.theme && window.Shopify.theme.id) || null, title: document.title, todos: document.querySelectorAll('[data-g-todo]').length,
        sp: [...document.querySelectorAll('[data-g-sp]')].map((e) => e.getAttribute('data-g-sp')).join(' '),
      };
    });
    info.jsErrors = errors;
    report[label] = info;
    if (info.hscroll || info.broken.length || info.liquidError || info.nan || info.zero || errors.length) bad++;
    await page.screenshot({ path: path.join(outDir, `${name}-${label}.png`), fullPage: true });
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(outDir, `${name}-checks.json`), JSON.stringify(report, null, 2));
  console.log(JSON.stringify(report, null, 1));
  process.exit(bad ? 1 : 0);
})();
