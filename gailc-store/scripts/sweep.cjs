#!/usr/bin/env node
/* Store-wide sweep on a theme preview: axe (WCAG 2.2 AA + best practice) at 390 and 1440,
   and a banned-word / bad-value scan of what a visitor or crawler sees
   (visible text, image alt text, title, meta tags, JSON-LD).
   node scripts/sweep.cjs <theme_id> <out_dir> name=/path ...
   Needs @axe-core/playwright: npm i it in this folder, or set AXE_DIR to a folder that has it. */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { AxeBuilder } = require(require.resolve('@axe-core/playwright', { paths: [process.env.AXE_DIR || '', process.cwd(), __dirname].filter(Boolean) }));

const [theme, out, ...items] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const BANNED = [
  /\bkill(s|ed|ing)?\b/i, /\beliminat\w*/i, /\bgerms?\b/i, /\bbacteri\w*/i, /\bmites?\b/i,
  /\ballergens?\b/i, /\bdisinfect\w*/i, /\bsaniti[sz]\w*/i, /\bantibacterial\b/i,
  /safe for (pets|dogs|cats)/i, /\bpet[- ]safe\b/i, /\bnon[- ]toxic\b/i, /\bvet[- ]approved\b/i,
  /\bFDA\b/, /\bverified\b/i, /\bcure\b/i, /\$0\.00/, /\bNaN\b/, /\bundefined\b/, /Liquid error/i,
];
const DISCLAIMER = /diagnose, treat, cure or prevent/i;

(async () => {
  const browser = await chromium.launch();
  const summary = [];
  for (const item of items) {
    const i = item.indexOf('=');
    const name = item.slice(0, i), p = item.slice(i + 1);
    const url = 'https://gailcpet.com' + p + (p.includes('?') ? '&' : '?') + 'preview_theme_id=' + theme + '&pb=0';
    const row = { name, path: p, axe: {}, words: [] };
    for (const width of [390, 1440]) {
      const ctx = await browser.newContext({ viewport: { width, height: 900 } });
      const page = await ctx.newPage();
      try {
        await page.goto(url, { waitUntil: 'load', timeout: 60000 });
        await page.waitForTimeout(1200);
        // Scroll the whole page once so pop-in-on-scroll content (D-61) is shown before axe checks it.
        await page.evaluate(async () => {
          for (let y = 0; y < document.documentElement.scrollHeight; y += Math.round(innerHeight * 0.7)) {
            scrollTo(0, y); await new Promise(r => setTimeout(r, 120));
          }
          scrollTo(0, 0);
        });
        await page.waitForTimeout(1200);
        const res = await new AxeBuilder({ page }).exclude('#PBarNextFrame')
          .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']).analyze();
        row.axe[width] = res.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length,
          sample: v.nodes.slice(0, 3).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary || '').split('\n').slice(1, 2).join(' ')) }));
        if (width === 1440) {
          const text = await page.evaluate(() => {
            const parts = [document.body.innerText, document.title];
            document.querySelectorAll('meta[name="description"],meta[property^="og:"],meta[name^="twitter:"]').forEach(m => parts.push(m.content || ''));
            document.querySelectorAll('img[alt]').forEach(im => parts.push('[alt] ' + im.alt));
            document.querySelectorAll('script[type="application/ld+json"]').forEach(s => parts.push('[ld] ' + s.textContent));
            return parts.join('\n');
          });
          for (const line of text.split('\n')) {
            for (const re of BANNED) {
              const m = line.match(re);
              if (!m) continue;
              if (/cure/i.test(m[0]) && DISCLAIMER.test(line)) continue;
              const at = line.search(re);
              row.words.push({ word: m[0], ctx: line.slice(Math.max(0, at - 70), at + 70).replace(/\s+/g, ' ') });
            }
          }
        }
      } catch (e) { row.error = String(e).slice(0, 200); }
      await ctx.close();
    }
    const serious = Object.values(row.axe).flat().filter(v => v.impact === 'serious' || v.impact === 'critical');
    const minor = Object.values(row.axe).flat().filter(v => !(v.impact === 'serious' || v.impact === 'critical'));
    console.log(`${name.padEnd(8)} axe serious/critical=${serious.length} other=${minor.length} words=${row.words.length}${row.error ? ' ERROR ' + row.error : ''}`);
    for (const v of serious) console.log(`   [${v.impact}] ${v.id} x${v.nodes} ${v.sample[0] || ''}`);
    for (const w of row.words) console.log(`   word "${w.word}": ...${w.ctx}...`);
    summary.push(row);
    fs.writeFileSync(path.join(out, 'sweep.json'), JSON.stringify(summary, null, 1));
  }
  await browser.close();
  console.log('exit=0');
})();
