#!/usr/bin/env node
/* Accessibility check with axe-core (WCAG 2.2 AA rules).
   node scripts/axe.cjs <url-or-file> [out.json]   exit 1 on any serious or critical issue. */
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');
const { AxeBuilder } = require('@axe-core/playwright');
(async () => {
  const target = process.argv[2];
  const out = process.argv[3];
  const url = /^https?:/.test(target) ? target : 'file://' + path.resolve(target);
  const browser = await chromium.launch();
  const report = {};
  let bad = 0;
  for (const width of [390, 1440]) {
    const ctx = await browser.newContext({ viewport: { width, height: 900 } });
    const page = await ctx.newPage();
    await page.goto(url, { waitUntil: 'load' });
    await page.waitForTimeout(800);
    // #PBarNextFrame is Shopify's own preview bar: it only exists on theme previews and is not theme code.
    const res = await new AxeBuilder({ page }).exclude('#PBarNextFrame').withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']).analyze();
    report[width] = res.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length, sample: v.nodes.slice(0, 4).map(n => ({ target: n.target.join(' '), html: n.html.slice(0, 160), summary: (n.failureSummary || '').split('\n').slice(0, 3).join(' | ') })) }));
    bad += res.violations.filter(v => v.impact === 'serious' || v.impact === 'critical').length;
    await ctx.close();
  }
  await browser.close();
  if (out) fs.writeFileSync(out, JSON.stringify(report, null, 2));
  for (const w of Object.keys(report)) {
    console.log(`\n${w}px: ${report[w].length} rule(s) with issues`);
    for (const v of report[w]) { console.log(`  [${v.impact}] ${v.id} x${v.nodes}: ${v.help}`); for (const s of v.sample) console.log(`      ${s.target}\n        ${s.summary}`); }
  }
  process.exit(bad ? 1 : 0);
})();
