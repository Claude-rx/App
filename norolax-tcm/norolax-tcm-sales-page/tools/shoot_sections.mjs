// shoot_sections.mjs PAGE.html [outdir] [width] [height]
// Review aid: the first screen exactly as a visitor sees it (viewport shot), then one screenshot per step.
// Served over local HTTP (tools/serve.mjs) so fonts load as online.
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { serve } from './serve.mjs';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = await import('playwright')); }
const page = process.argv[2] || 'site/index.html';
const out = process.argv[3] || 'shots/sections';
const w = +(process.argv[4] || 1440), h = +(process.argv[5] || 900);
fs.mkdirSync(out, { recursive: true });
const site = await serve(page);
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
const p = await ctx.newPage();
await p.goto(site.url, { waitUntil: 'load' });
await p.evaluate(() => document.fonts.ready);
await p.waitForTimeout(800);
await p.screenshot({ path: `${out}/${w}-fold.png` });
const fold = await p.evaluate(() => [...document.querySelectorAll('[data-section^="0"]')].slice(0, 5)
  .map(e => { const r = e.getBoundingClientRect(); return `${e.dataset.section}: ${Math.round(r.top)}..${Math.round(r.bottom)}`; }));
console.log(`fold ${w}x${h}:`, fold.join(' | '));
const ids = await p.evaluate(() => [...document.querySelectorAll('[data-section]')].map(e => e.dataset.section));
for (const id of ids) {
  if (/^0[1-5]-/.test(id)) continue;
  const el = p.locator(`[data-section="${id}"]`);
  await el.scrollIntoViewIfNeeded();
  await p.waitForTimeout(250);
  await el.screenshot({ path: `${out}/${w}-${id}.png` });
}
await b.close();
site.close();
console.log('wrote', out);
