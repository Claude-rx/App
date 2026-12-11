#!/usr/bin/env node
/* Build brand/logo/ from the brand-kit master vectors (A3). Nothing is redrawn:
   shapes are copied byte-for-byte from GAILC_Brand_Kit_v1/02_Logos/SVG, float noise is rounded,
   and lockup variants are ARRANGED from those same shapes.

   node gailc-store/scripts/build_logos.cjs "<kit>/02_Logos/SVG"
*/
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const KIT = process.argv[2];
const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'brand', 'logo');
const ASSETS = path.join(ROOT, 'theme', 'assets');
const INK = '#0E050B', WHITE = '#FFFFFF', YELLOW = '#FFCC00';

const read = (f) => fs.readFileSync(path.join(KIT, f), 'utf8');
const round = (s) => s.replace(/-?\d+\.\d{4,}/g, (n) => String(Math.round(parseFloat(n) * 1000) / 1000));
const write = (rel, data) => {
  const p = path.join(OUT, rel);
  fs.mkdirSync(path.dirname(p), { recursive: true });
  fs.writeFileSync(p, data);
  return p;
};

// ---- master shapes, copied from the kit ----
const lockup = round(read('gailc-lockup-horizontal.svg'));
const paths = [...lockup.matchAll(/<path d="([^"]+)"\/>/g)].map((m) => m[1]);
if (paths.length !== 2) throw new Error('unexpected lockup structure');
const WORD_D = paths[0];          // "GAILC" letters inside the lockup
const DESC_D = paths[1];          // "PROBIOTIC PRODUCTS FOR PETS"
const SYMBOL = '<rect x="6.6" y="16" width="3.8" height="16"/><rect x="0" y="22.1" width="17" height="3.8"/><circle cx="49.5" cy="24" r="24"/><rect x="82" y="16" width="17" height="16"/>';
const SYMBOL_SMALL = '<rect x="9" y="2.5" width="6" height="24"/><rect x="0" y="11.5" width="24" height="6"/><circle cx="45.5" cy="14.5" r="14.5"/><rect x="70" y="2.5" width="23" height="24"/>';
const DOTS = '<circle cx="164.7" cy="25.1" r="2.6"/><circle cx="278.5" cy="25.1" r="2.6"/>';
if (!lockup.includes(SYMBOL) || !lockup.includes(DOTS)) throw new Error('kit lockup changed; re-check shapes');
if (!read('gailc-symbol-tag.svg').includes(SYMBOL_SMALL)) throw new Error('kit small symbol changed');
const wordmarkKit = round(read('gailc-wordmark.svg'));
const WORDMARK_D = wordmarkKit.match(/d="([^"]+)"/)[1];

const svg = (vb, w, h, label, body) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}" width="${w}" height="${h}" role="img" aria-label="${label}">${body}</svg>\n`;

function variants(fill) {
  const dash = (x1, y1, x2, y2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${fill}" stroke-width="1.4" stroke-dasharray="3 3"/>`;
  return {
    'gailc-symbol': svg('0 0 99 48', 99, 48, 'GAILC', `<g fill="${fill}">${SYMBOL}</g>`),
    // heavier strokes, drawn by the brand for small sizes (kit: "symbol, tag weight")
    'gailc-symbol-small': svg('0 0 93 29', 93, 29, 'GAILC', `<g fill="${fill}">${SYMBOL_SMALL}</g>`),
    'gailc-wordmark': svg('42 -758 2386 772', 2386 / 8, 772 / 8, 'GAILC', `<path fill="${fill}" d="${WORDMARK_D}"/>`),
    // master lockup, exactly as the kit
    'gailc-lockup-horizontal': svg('0 0 321 64', 321, 64, 'GAILC, probiotic products for pets',
      `<g fill="${fill}"><g transform="translate(0 8)">${SYMBOL}</g>${DOTS}<path d="${WORD_D}"/><path d="${DESC_D}"/></g>${dash(132, 10, 132, 54)}`),
    // compact: master lockup without the descriptor line, wordmark re-centred on the symbol. For widths under 200px.
    'gailc-lockup-compact': svg('0 0 281.1 48', 281.1, 48, 'GAILC',
      `<g fill="${fill}">${SYMBOL}<g transform="translate(0 -1.12)">${DOTS}<path d="${WORD_D}"/></g></g>${dash(132, 2, 132, 46)}`),
    // stacked: symbol above the "· GAILC ·" wordmark block, one unit (16) apart, both centred. No descriptor.
    'gailc-lockup-stacked': svg('0 0 119 94.88', 119, 94.88, 'GAILC',
      `<g fill="${fill}"><g transform="translate(10 0)">${SYMBOL}</g><g transform="translate(-162.1 54.32)">${DOTS}<path d="${WORD_D}"/></g></g>`),
  };
}

const b64 = (f) => fs.readFileSync(path.join(ASSETS, f)).toString('base64');
const face = (fam, w, f) => `@font-face{font-family:"${fam}";font-weight:${w};src:url(data:font/woff2;base64,${b64(f)}) format("woff2")}`;
const html = (inner, bg = 'transparent', extraCss = '') => `<!doctype html><html><head><meta charset="utf-8"><style>
${face('Noto Sans SC', 900, 'gailc-display-900.woff2')}
${face('Noto Sans', 400, 'gailc-text-400.woff2')}
${face('Noto Sans', 700, 'gailc-text-700.woff2')}
*{box-sizing:border-box}html,body{margin:0;background:${bg}}svg{display:block}${extraCss}</style></head><body>${inner}</body></html>`;

(async () => {
  const ink = variants(INK), white = variants(WHITE);
  const files = {};
  for (const [name, data] of Object.entries(ink)) files[`${name}.svg`] = data;
  for (const [name, data] of Object.entries(white)) files[`${name}-white.svg`] = data;
  for (const [name, data] of Object.entries(files)) write(`svg/${name}`, data);

  const browser = await chromium.launch();
  const page = await browser.newPage();

  // true bounding boxes, to check the arranged lockups are optically centred
  await page.setContent(html(`<svg id="s" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 321 64" width="321" height="64"><path id="w" d="${WORD_D}"/><path id="d" d="${DESC_D}"/></svg>`));
  const bb = await page.evaluate(() => ['w', 'd'].map((id) => { const b = document.getElementById(id).getBBox(); return [b.x, b.y, b.width, b.height].map((n) => Math.round(n * 100) / 100); }));
  console.log('bbox wordmark-in-lockup', bb[0], 'descriptor', bb[1]);

  async function shot(markup, w, h, file, { bg = 'transparent', scale = 1, css = '' } = {}) {
    const ctx = await browser.newContext({ viewport: { width: Math.ceil(w), height: Math.ceil(h) }, deviceScaleFactor: scale });
    const p = await ctx.newPage();
    await p.setContent(html(markup, bg, css));
    await p.evaluate(() => document.fonts.ready);
    const out = path.join(OUT, file);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.screenshot({ path: out, omitBackground: bg === 'transparent', clip: { x: 0, y: 0, width: Math.ceil(w), height: Math.ceil(h) } });
    await ctx.close();
    return out;
  }
  const sized = (svgStr, w) => svgStr.replace(/width="[\d.]+" height="[\d.]+"/, (m) => {
    const [, vw, vh] = svgStr.match(/viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"/);
    return `width="${w}" height="${Math.round((w * vh) / vw * 100) / 100}"`;
  });
  const dims = (svgStr, w) => { const [, vw, vh] = svgStr.match(/viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"/); return [w, Math.ceil((w * vh) / vw)]; };

  // PNG @1x / @2x, transparent
  const png = { 'gailc-symbol': 96, 'gailc-symbol-small': 48, 'gailc-wordmark': 160, 'gailc-lockup-horizontal': 321, 'gailc-lockup-compact': 200, 'gailc-lockup-stacked': 119 };
  for (const [name, w] of Object.entries(png)) {
    for (const [suffix, set] of [['', ink], ['-white', white]]) {
      const [W, H] = dims(set[name], w);
      await shot(sized(set[name], w), W, H, `png/${name}${suffix}.png`, { scale: 1 });
      await shot(sized(set[name], w), W, H, `png/${name}${suffix}@2x.png`, { scale: 2 });
    }
  }

  // Favicons / app icons: ink small-weight symbol on a yellow square (kit avatar_yellow)
  const icon = (size, ratio) => {
    const w = size * ratio, h = (w * 29) / 93;
    return `<div style="width:${size}px;height:${size}px;background:${YELLOW};display:flex;align-items:center;justify-content:center">${sized(ink['gailc-symbol-small'], Math.round(w * 100) / 100)}</div>`;
  };
  for (const s of [16, 32, 48]) await shot(icon(s, 0.82), s, s, `favicon/favicon-${s}.png`, { bg: YELLOW });
  await shot(icon(180, 0.68), 180, 180, 'favicon/apple-touch-icon.png', { bg: YELLOW });
  await shot(icon(192, 0.68), 192, 192, 'favicon/icon-192.png', { bg: YELLOW });
  await shot(icon(512, 0.68), 512, 512, 'favicon/icon-512.png', { bg: YELLOW });
  write('favicon/favicon.svg', `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="${YELLOW}"/><g fill="${INK}" transform="translate(5.8 23.8) scale(0.5634)">${SYMBOL_SMALL}</g></svg>\n`);
  write('favicon/site.webmanifest', JSON.stringify({
    name: 'GAILC', short_name: 'GAILC', theme_color: YELLOW, background_color: WHITE, display: 'browser',
    icons: [{ src: 'icon-192.png', sizes: '192x192', type: 'image/png' }, { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' }],
  }, null, 2) + '\n');

  // Shopify checkout logo (transparent, 2x of a 400px slot) and the theme header logo
  for (const [suffix, set] of [['', ink], ['-white', white]]) {
    const [W, H] = dims(set['gailc-lockup-compact'], 800);
    await shot(sized(set['gailc-lockup-compact'], 800), W, H, `checkout/gailc-checkout-logo${suffix}.png`);
  }

  // Social share image 1200x630: the kit's on-yellow lockup, plus the US brand line
  await shot(`<div style="width:1200px;height:630px;background:${YELLOW};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:54px;color:${INK}">
    ${sized(ink['gailc-lockup-horizontal'], 760)}
    <div style="font:900 46px/1 'Noto Sans SC';letter-spacing:-0.01em">The baby-grade standard for pets.</div>
  </div>`, 1200, 630, 'social/gailc-og-1200x630.png', { bg: YELLOW });

  await browser.close();

  // favicon.ico (16/32/48) via Pillow
  const { execFileSync } = require('child_process');
  execFileSync('python3', ['-I', '-c', `
from PIL import Image
import sys
d=sys.argv[1]
ims=[Image.open(f"{d}/favicon-{s}.png").convert("RGBA") for s in (48,32,16)]
ims[0].save(f"{d}/favicon.ico", format="ICO", sizes=[(48,48),(32,32),(16,16)], append_images=ims[1:])
`, path.join(OUT, 'favicon')]);

  // copies the theme needs
  for (const f of ['gailc-symbol.svg', 'gailc-symbol-white.svg', 'gailc-lockup-compact.svg', 'gailc-lockup-compact-white.svg',
    'gailc-lockup-horizontal.svg', 'gailc-lockup-horizontal-white.svg', 'gailc-lockup-stacked.svg', 'gailc-lockup-stacked-white.svg',
    'gailc-wordmark.svg', 'gailc-wordmark-white.svg', 'gailc-symbol-small.svg', 'gailc-symbol-small-white.svg']) {
    fs.copyFileSync(path.join(OUT, 'svg', f), path.join(ASSETS, f));
  }
  fs.copyFileSync(path.join(OUT, 'favicon', 'favicon.svg'), path.join(ASSETS, 'gailc-favicon.svg'));
  fs.copyFileSync(path.join(OUT, 'favicon', 'favicon-32.png'), path.join(ASSETS, 'gailc-favicon-32.png'));
  fs.copyFileSync(path.join(OUT, 'favicon', 'apple-touch-icon.png'), path.join(ASSETS, 'gailc-apple-touch-icon.png'));
  fs.copyFileSync(path.join(OUT, 'social', 'gailc-og-1200x630.png'), path.join(ASSETS, 'gailc-og-1200x630.png'));

  const list = [];
  const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).forEach((e) => e.isDirectory() ? walk(path.join(d, e.name)) : list.push([path.relative(OUT, path.join(d, e.name)), fs.statSync(path.join(d, e.name)).size]));
  walk(OUT);
  console.log(list.map(([f, s]) => `${f} ${s}`).join('\n'));
})();
