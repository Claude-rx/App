#!/usr/bin/env node
/* Render a theme section locally with LiquidJS, for fast visual QA before pushing to Shopify.
   It shims the Shopify-only filters and tags our sections use. The Shopify preview stays the real test.

   node scripts/render_local.cjs <section-name> <out.html> [--main]     (--main simulates the live theme: hides [CONFIRM] markers)
   NODE_PATH must include a folder with liquidjs (see docs/README.md). */
const fs = require('fs');
const path = require('path');
const { Liquid } = require('liquidjs');
const ROOT = path.resolve(__dirname, '..');
const THEME = path.join(ROOT, 'theme');
const [section, outFile, flag] = process.argv.slice(2);
const outDir = path.dirname(path.resolve(outFile));
const rel = (f) => path.relative(outDir, path.join(THEME, 'assets', f)).split(path.sep).join('/');

// Shopify globals must be visible inside {% render %} snippets too, so they are engine globals, not page variables.
const GLOBALS = {
  theme: { role: flag === '--main' ? 'main' : 'unpublished' },
  request: { design_mode: false },
  shop: { name: 'GAILC', enabled_payment_types: ['visa', 'master', 'american_express', 'shopify_pay', 'apple_pay', 'paypal'] },
};
const engine = new Liquid({ root: [path.join(THEME, 'snippets')], extname: '.liquid', strictFilters: true, lenientIf: true, globals: GLOBALS });
// our own files resolve locally; images that only exist in the Shopify theme fall back to the live CDN
const LIVE_CDN = process.env.GAILC_LIVE_ASSETS || 'https://gailcpet.com/cdn/shop/t/14/assets/';
engine.registerFilter('asset_url', (f) => fs.existsSync(path.join(THEME, 'assets', f)) ? rel(f) : LIVE_CDN + f);
engine.registerFilter('stylesheet_tag', (u) => `<link rel="stylesheet" href="${u}">`);
engine.registerFilter('script_tag', (u) => `<script src="${u}"></script>`);
engine.registerFilter('money', (c) => '$' + (Number(c) / 100).toFixed(2));
engine.registerFilter('payment_type_svg_tag', (t) => `<svg class="g-pay" viewBox="0 0 38 24" role="img" aria-label="${t}"><rect width="38" height="24" rx="4" fill="#fff"/></svg>`);
engine.registerTag('schema', { parse(token, remaining) { let t; while ((t = remaining.shift())) { if (t.name === 'endschema') return; } }, render() { return ''; } });

(async () => {
  const src = fs.readFileSync(path.join(THEME, 'sections', section + '.liquid'), 'utf8');
  const body = await engine.parseAndRender(src, {
    section: { id: 'local', settings: { updated: '2026-12-11' } },
  });
  // Shell mimics the base theme: 1rem = 10px (Dawn family), Arial body, so px-based tokens are proven robust.
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GAILC style guide (local render)</title>
<style>html{font-size:62.5%}body{margin:0;font-family:Arial,sans-serif;font-size:1.6rem;color:#0E050B}h1,h2,h3{font-family:Arial;font-size:3rem;margin:0 0 1rem}a{color:blue}</style></head><body><main id="MainContent">${body}</main></body></html>`;
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(outFile, html);
  console.log('rendered', outFile, html.length, 'bytes');
})().catch((e) => { console.error(e.message); process.exit(1); });
