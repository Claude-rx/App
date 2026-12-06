// Renders the Housueioae bonus HTML files to PDF and cover PNG.
// Called by build/bonuses.py with a JSON job list as the only argument.
const { chromium } = require('playwright');

(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const browser = await chromium.launch();
  // 816x1056 CSS px = 8.5x11 in. Scale 1553/1056 gives a 1200x1553 cover image.
  const context = await browser.newContext({
    viewport: { width: 816, height: 1056 },
    deviceScaleFactor: 1553 / 1056,
  });
  let problems = 0;
  for (const job of jobs) {
    const page = await context.newPage();
    await page.goto('file://' + job.html, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    const report = await page.evaluate(() => {
      const out = { pages: 0, issues: [], fill: [], font: document.fonts.check('900 40px Poppins') };
      const pages = [...document.querySelectorAll('.page')];
      out.pages = pages.length;
      pages.forEach((pg, i) => {
        const r = pg.getBoundingClientRect();
        if (Math.abs(r.width - 816) > 0.5 || Math.abs(r.height - 1056) > 0.5) {
          out.issues.push(`page ${i + 1}: size ${r.width}x${r.height}`);
        }
        pg.querySelectorAll('.pb, .cv').forEach((b) => {
          if (b.scrollHeight > b.clientHeight + 1) out.issues.push(`page ${i + 1}: content overflows by ${b.scrollHeight - b.clientHeight}px`);
          if (b.scrollWidth > b.clientWidth + 1) out.issues.push(`page ${i + 1}: content too wide by ${b.scrollWidth - b.clientWidth}px`);
          let used = 0;
          [...b.children].forEach((c) => {
            if (c.classList.contains('spacer')) return;
            used = Math.max(used, c.getBoundingClientRect().bottom - b.getBoundingClientRect().top);
          });
          out.fill.push(`${i + 1}:${Math.round(used)}/${b.clientHeight}`);
        });
        pg.querySelectorAll('.recipe, .safety, .card').forEach((c) => {
          if (c.scrollHeight > c.clientHeight + 1) out.issues.push(`page ${i + 1}: ${c.className} overflows by ${c.scrollHeight - c.clientHeight}px`);
        });
        const art = pg.querySelector('.cv-art');
        if (art && art.getBoundingClientRect().height < 330) out.issues.push(`page ${i + 1}: cover art squeezed to ${Math.round(art.getBoundingClientRect().height)}px`);
        pg.querySelectorAll('.pb *').forEach((el) => {
          if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow === 'hidden' && el.clientWidth > 0) {
            out.issues.push(`page ${i + 1}: clipped <${el.tagName.toLowerCase()} class="${el.className}">`);
          }
        });
      });
      return out;
    });
    if (!report.font) { report.issues.push('Poppins 900 not available'); }
    console.log(`${job.name}: ${report.pages} pages; fill ${report.fill.join(' ')}`);
    report.issues.forEach((m) => { console.log(`  PROBLEM ${m}`); problems++; });
    if (job.pdf) await page.pdf({ path: job.pdf, format: 'Letter', printBackground: true, preferCSSPageSize: true });
    await page.locator('.cover').first().screenshot({ path: job.cover });
    await page.close();
  }
  await browser.close();
  if (problems) { console.error(`${problems} layout problem(s)`); process.exit(2); }
})().catch((e) => { console.error(e); process.exit(1); });
