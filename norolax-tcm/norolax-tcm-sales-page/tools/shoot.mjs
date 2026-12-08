// shoot.mjs PAGE.html [outdir]
// Full-page screenshots at 360, 390, 768, 1024 and 1440 px, plus a horizontal-overflow report.
// Needs Playwright: npm i -D playwright && npx playwright install chromium
import { createRequire } from 'node:module';
let chromium;
try { ({ chromium } = await import('playwright')); }
catch { ({ chromium } = createRequire(import.meta.url)('playwright')); }  // global install / NODE_PATH
import path from 'node:path';
import fs from 'node:fs';

const page = process.argv[2] || 'site/index.html';
const out = process.argv[3] || 'shots';
fs.mkdirSync(out, { recursive: true });
const widths = [360, 390, 768, 1024, 1440];
const browser = await chromium.launch();
let bad = 0;
for (const w of widths) {
  const ctx = await browser.newContext({ viewport: { width: w, height: 900 }, deviceScaleFactor: w < 600 ? 2 : 1 });
  const p = await ctx.newPage();
  const errors = [];
  p.on('pageerror', e => errors.push(String(e)));
  p.on('requestfailed', r => errors.push('failed: ' + r.url()));
  await p.goto('file://' + path.resolve(page));
  await p.waitForTimeout(1200);
  const info = await p.evaluate(() => ({
    sw: document.documentElement.scrollWidth,
    wide: [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1).slice(0, 5)
      .map(e => e.tagName.toLowerCase() + (e.className ? '.' + String(e.className).split(' ')[0] : '')),
    sections: [...document.querySelectorAll('[data-section]')].map(e => e.dataset.section),
  }));
  await p.screenshot({ path: `${out}/page-${w}.png`, fullPage: true });
  const over = info.sw > w;
  if (over || errors.length) bad++;
  console.log(`${w}px  scrollWidth ${info.sw}${over ? '  OVERFLOW ' + info.wide.join(', ') : ''}  sections ${info.sections.length}${errors.length ? '  errors: ' + errors.slice(0, 3).join(' | ') : ''}`);
  await ctx.close();
}
await browser.close();
process.exit(bad ? 1 : 0);
