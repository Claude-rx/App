#!/usr/bin/env node
/* Build brand/logo/logo-sheet.png (and logo-sheet.html) from brand/logo/svg.
   The sheet only places the finished logo files; nothing is drawn here.

   node scripts/build_logo_sheet.cjs
*/
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const LOGO = path.join(ROOT, 'brand', 'logo');
const tokens = JSON.parse(fs.readFileSync(path.join(ROOT, 'brand', 'tokens.json'), 'utf8'));
const c = (k) => tokens.color[k].value;
const svg = (name) => fs.readFileSync(path.join(LOGO, 'svg', name + '.svg'), 'utf8').replace(/<svg /, '<svg class="mark" ');
const font = (f) => 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'brand', 'fonts', f)).toString('base64');
const png = (rel) => 'data:image/png;base64,' + fs.readFileSync(path.join(LOGO, rel)).toString('base64');

const panel = (bg, name, h, label, file, note = '') => `
  <figure class="panel">
    <div class="stage stage--${bg}"><div class="fit" style="--h:${h}px">${svg(name)}</div></div>
    <figcaption><b>${label}</b><span>${file}</span>${note ? `<i>${note}</i>` : ''}</figcaption>
  </figure>`;

const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>GAILC logo sheet</title><style>
@font-face{font-family:"GAILC Display";font-weight:900;src:url(${font('gailc-display-900.woff2')}) format("woff2")}
@font-face{font-family:"GAILC Text";font-weight:400;src:url(${font('gailc-text-400.woff2')}) format("woff2")}
@font-face{font-family:"GAILC Text";font-weight:500;src:url(${font('gailc-text-500.woff2')}) format("woff2")}
@font-face{font-family:"GAILC Text";font-weight:700;src:url(${font('gailc-text-700.woff2')}) format("woff2")}
*{box-sizing:border-box;margin:0}
body{width:1600px;background:${c('warm-white')};color:${c('ink')};font:400 15px/22px "GAILC Text",sans-serif;padding:56px 64px 64px}
header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid ${c('ink')};padding-bottom:20px;margin-bottom:36px}
h1{font:900 44px/48px "GAILC Display",sans-serif;letter-spacing:-.01em}
header p{color:${c('ink-muted')};max-width:640px;text-align:right}
h2{font:700 13px/16px "GAILC Text",sans-serif;letter-spacing:.12em;text-transform:uppercase;margin:36px 0 14px}
.row{display:grid;gap:20px}
.row--3{grid-template-columns:repeat(3,1fr)}.row--4{grid-template-columns:repeat(4,1fr)}.row--5{grid-template-columns:repeat(5,1fr)}.row--6{grid-template-columns:repeat(6,1fr)}
.panel{background:${c('white')};border:1px solid ${c('line')};border-radius:12px;overflow:hidden}
.stage{height:190px;display:grid;place-items:center;padding:24px}
.stage--light{background:${c('white')}}.stage--page{background:${c('warm-white')}}.stage--ink{background:${c('ink')}}.stage--yellow{background:${c('yellow')}}.stage--mist{background:${c('mist')}}
.fit .mark{height:var(--h);width:auto;display:block}
figcaption{padding:12px 16px 14px;border-top:1px solid ${c('line')};display:grid;gap:2px}
figcaption b{font-weight:700}figcaption span{font:500 12px/16px ui-monospace,Menlo,monospace;color:${c('ink-muted')}}figcaption i{font-style:normal;color:${c('ink-muted')};font-size:13px;line-height:18px}
.clear{position:relative;display:inline-block;padding:44px;border:1px dashed ${c('ink-subtle')};background:
  linear-gradient(${c('cream')},${c('cream')}) top/100% 44px no-repeat,linear-gradient(${c('cream')},${c('cream')}) bottom/100% 44px no-repeat,
  linear-gradient(${c('cream')},${c('cream')}) left/44px 100% no-repeat,linear-gradient(${c('cream')},${c('cream')}) right/44px 100% no-repeat}
.clear .mark{height:59px;width:auto;display:block}
.clear::after{content:"1 ●";position:absolute;left:8px;top:12px;font:700 12px/16px "GAILC Text";color:${c('ink')}}
.mins{display:flex;gap:40px;align-items:flex-end;justify-content:center}
.mins div{display:grid;gap:10px;justify-items:center;font:500 12px/16px "GAILC Text";color:${c('ink-muted')}}
.mins .mark{display:block;height:auto}
.fav{display:flex;gap:22px;align-items:flex-end;justify-content:center}
.fav div{display:grid;gap:8px;justify-items:center;font:500 12px/16px "GAILC Text";color:${c('ink-muted')}}
.fav img{display:block;border-radius:22%}
.dont .stage{height:150px;position:relative}
.dont .stage::after{content:"";position:absolute;inset:14px;border-radius:8px;background:linear-gradient(to top right,transparent calc(50% - 1.5px),${c('red')} calc(50% - 1.5px),${c('red')} calc(50% + 1.5px),transparent calc(50% + 1.5px))}
.dont .mark{height:34px;width:auto}
.d-stretch .mark{height:22px;transform:scaleX(1.5)}
.d-colour .mark *{fill:${c('yellow')}!important;stroke:${c('yellow')}!important}
.d-fx .mark{filter:drop-shadow(0 6px 5px rgba(14,5,11,.55))}
.d-busy .stage{background:repeating-linear-gradient(45deg,${c('champagne')} 0 12px,${c('ink-subtle')} 12px 24px,${c('mint')} 24px 36px,${c('amber')} 36px 48px)}
.d-rot .mark{transform:rotate(-18deg)}
.d-type .stage b{font:900 34px/1 "GAILC Display";letter-spacing:.02em}
.og img{display:block;width:100%;height:auto}
footer{margin-top:36px;padding-top:18px;border-top:1px solid ${c('line')};color:${c('ink-muted')};display:flex;justify-content:space-between;gap:40px;font-size:13px;line-height:19px}
</style></head><body>
<header><div><h1>GAILC logo sheet</h1><p style="text-align:left;margin-top:6px">Brand System v${tokens.$version} · ${tokens.$date}</p></div>
<p>Every mark is the brand-kit master vector (A3, GAILC_Brand_Kit_v1/02_Logos), copied, never redrawn. Ink on light, white on ink. The logo itself is never yellow.</p></header>

<h2>Master lockup</h2>
<div class="row row--3">
${panel('page', 'gailc-lockup-horizontal', 64, 'Horizontal lockup, ink', 'gailc-lockup-horizontal.svg', 'Symbol, dashed divider, wordmark, descriptor. 200px wide or more.')}
${panel('ink', 'gailc-lockup-horizontal-white', 64, 'Reversed, white on ink', 'gailc-lockup-horizontal-white.svg', 'Footer and dark sections.')}
${panel('yellow', 'gailc-lockup-horizontal', 64, 'Ink on yellow', 'gailc-lockup-horizontal.svg', 'Approved. A yellow logo is not.')}
</div>

<h2>Lockup family, ink on light</h2>
<div class="row row--5">
${panel('light', 'gailc-symbol', 56, 'Symbol', 'gailc-symbol.svg', '24px wide or more.')}
${panel('light', 'gailc-symbol-small', 40, 'Small-size symbol', 'gailc-symbol-small.svg', 'Heavier strokes. 16px to 24px.')}
${panel('light', 'gailc-wordmark', 44, 'Wordmark', 'gailc-wordmark.svg', '60px wide or more.')}
${panel('light', 'gailc-lockup-compact', 40, 'Compact lockup', 'gailc-lockup-compact.svg', 'Header and checkout, 120px to 200px. [CONFIRM: arrangement]')}
${panel('light', 'gailc-lockup-stacked', 104, 'Stacked lockup', 'gailc-lockup-stacked.svg', 'Square spaces. [CONFIRM: arrangement]')}
</div>

<h2>Lockup family, white on ink</h2>
<div class="row row--5">
${panel('ink', 'gailc-symbol-white', 56, 'Symbol', 'gailc-symbol-white.svg')}
${panel('ink', 'gailc-symbol-small-white', 40, 'Small-size symbol', 'gailc-symbol-small-white.svg')}
${panel('ink', 'gailc-wordmark-white', 44, 'Wordmark', 'gailc-wordmark-white.svg')}
${panel('ink', 'gailc-lockup-compact-white', 40, 'Compact lockup', 'gailc-lockup-compact-white.svg')}
${panel('ink', 'gailc-lockup-stacked-white', 104, 'Stacked lockup', 'gailc-lockup-stacked-white.svg')}
</div>

<h2>Clear space, minimum size, favicon</h2>
<div class="row row--3">
  <figure class="panel"><div class="stage stage--light" style="height:230px"><div class="clear">${svg('gailc-lockup-horizontal')}</div></div>
    <figcaption><b>Clear space = the height of the ●</b><i>Keep one ● of empty space on every side. No text, edges or other logos inside it.</i></figcaption></figure>
  <figure class="panel"><div class="stage stage--light" style="height:230px"><div class="mins">
      <div><span style="width:120px">${svg('gailc-lockup-horizontal').replace('class="mark"', 'class="mark" style="width:120px"')}</span>120px lockup</div>
      <div><span>${svg('gailc-wordmark').replace('class="mark"', 'class="mark" style="width:60px"')}</span>60px wordmark</div>
      <div><span>${svg('gailc-symbol').replace('class="mark"', 'class="mark" style="width:24px"')}</span>24px symbol</div>
      <div><span>${svg('gailc-symbol-small').replace('class="mark"', 'class="mark" style="width:16px"')}</span>16px small</div>
    </div></div>
    <figcaption><b>Minimum widths</b><i>Below 24px switch to the small-size symbol. Never below 16px.</i></figcaption></figure>
  <figure class="panel"><div class="stage stage--mist" style="height:230px"><div class="fav">
      <div><img src="${png('favicon/icon-192.png')}" width="96" height="96" alt="">192 / 512</div>
      <div><img src="${png('favicon/apple-touch-icon.png')}" width="72" height="72" alt="">180</div>
      <div><img src="${png('favicon/favicon-32.png')}" width="32" height="32" alt="">32</div>
      <div><img src="${png('favicon/favicon-16.png')}" width="16" height="16" alt="">16</div>
    </div></div>
    <figcaption><b>Favicon and app icon</b><span>brand/logo/favicon/</span><i>Small-size symbol, ink on yellow (the kit's avatar). favicon.ico, favicon.svg, 32, 180, 192, 512, web manifest.</i></figcaption></figure>
</div>

<h2>Do not</h2>
<div class="row row--6 dont">
  <figure class="panel d-stretch"><div class="stage stage--light">${svg('gailc-lockup-compact')}</div><figcaption><b>Stretch or squash</b></figcaption></figure>
  <figure class="panel d-colour"><div class="stage stage--light">${svg('gailc-lockup-compact')}</div><figcaption><b>Recolour</b></figcaption></figure>
  <figure class="panel d-fx"><div class="stage stage--light">${svg('gailc-lockup-compact')}</div><figcaption><b>Add effects</b></figcaption></figure>
  <figure class="panel d-busy"><div class="stage">${svg('gailc-lockup-compact')}</div><figcaption><b>Busy backgrounds</b></figcaption></figure>
  <figure class="panel d-rot"><div class="stage stage--light">${svg('gailc-symbol')}</div><figcaption><b>Rotate or rearrange</b></figcaption></figure>
  <figure class="panel d-type"><div class="stage stage--light"><b>GAILC</b></div><figcaption><b>Type the wordmark</b></figcaption></figure>
</div>

<h2>Social share image and checkout logo</h2>
<div class="row row--3">
  <figure class="panel og"><img src="${png('social/gailc-og-1200x630.png')}" alt=""><figcaption><b>Social share image</b><span>brand/logo/social/gailc-og-1200x630.png</span><i>1200 × 630.</i></figcaption></figure>
  <figure class="panel"><div class="stage stage--light" style="height:262px"><img src="${png('checkout/gailc-checkout-logo.png')}" width="360" alt=""></div><figcaption><b>Checkout logo, ink</b><span>brand/logo/checkout/gailc-checkout-logo.png</span><i>800px transparent PNG.</i></figcaption></figure>
  <figure class="panel"><div class="stage stage--ink" style="height:262px"><img src="${png('checkout/gailc-checkout-logo-white.png')}" width="360" alt=""></div><figcaption><b>Checkout logo, white</b><span>brand/logo/checkout/gailc-checkout-logo-white.png</span><i>For a dark checkout header.</i></figcaption></figure>
</div>

<footer><span>Files: 12 optimised SVG · 24 PNG (@1x, @2x) · favicon set · OG image · checkout logo. Built by scripts/build_logos.cjs.</span>
<span>[CONFIRM: master vector] The kit's wordmark is an exact-measure reconstruction. Replace with the supplier's master vectors when received. Compact and stacked lockups are arranged from the kit shapes and need brand-owner sign-off.</span></footer>
</body></html>`;

(async () => {
  fs.writeFileSync(path.join(LOGO, 'logo-sheet.html'), html);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2 });
  await page.setContent(html, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const out = path.join(LOGO, 'logo-sheet.png');
  await page.screenshot({ path: out, fullPage: true });
  const h = await page.evaluate(() => document.documentElement.scrollHeight);
  await browser.close();
  console.log('wrote', path.relative(ROOT, out), '1600 x', h, '@2x', Math.round(fs.statSync(out).size / 1024) + ' kB');
})();
