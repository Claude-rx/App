// raster_hero.mjs: render the step-1 hero composition (book box + pouch on rice paper with two engraved herbs)
// to PNG with Chromium, then tools/make_web_assets.py turns it into WebP (620, 860 and 1240 px wide).
// Also renders a 240 px PNG of the placement map for the gallery thumbnail.
// Used until Zed's hero video and photography exist (docs/02 step 1). Run: node tools/raster_hero.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = await import('playwright')); }

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.join(root, 'assets', 'web', 'hero');
fs.mkdirSync(out, { recursive: true });
const a = f => 'file://' + path.join(root, f);
const html = `<!doctype html><html><head><style>
html,body{margin:0}
.c{position:relative;width:1240px;height:840px;overflow:hidden;background:#F2EBDA}
.grain{position:absolute;inset:0;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .32 0 0 0 0 .26 0 0 0 0 .18 0 0 0 .09 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.leaves{position:absolute;inset:-40px;width:calc(100% + 80px);height:calc(100% + 80px);object-fit:cover;opacity:.35;mix-blend-mode:multiply}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(251,246,234,0) 55%,rgba(58,42,31,.16) 100%)}
.box{position:absolute;left:0;top:-44px;width:1240px}
.h1{position:absolute;left:-40px;bottom:-56px;width:250px;transform:rotate(-12deg)}
.h2{position:absolute;right:-30px;bottom:-58px;width:270px;transform:rotate(8deg)}
</style></head><body><div class="c">
<img class="box" src="${a('assets/packaging/norolax-book-box-and-pouch.svg')}">
<img class="leaves" src="${a('assets/print/leaves-1600x900.svg')}">
<img class="h1" src="${a('assets/herbs/herb-duzhong-charcoal.webp')}">
<img class="h2" src="${a('assets/herbs/herb-sanqi-charcoal.webp')}">
<div class="vig"></div><div class="grain"></div>
</div></body></html>`;
const tmp = path.join(out, '_hero.html');
fs.writeFileSync(tmp, html);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1240, height: 840 } });
await p.goto('file://' + tmp);
await p.waitForTimeout(600);
await p.locator('.c').screenshot({ path: path.join(out, 'hero-composition.png') });
// gallery thumbnail of the placement map: the SVG is 123 KB, far too heavy for a 52 px thumbnail
const t = await b.newPage({ viewport: { width: 240, height: 304 } });
fs.writeFileSync(tmp, `<!doctype html><html><body style="margin:0;background:#FBF6EA"><img src="${a('assets/scenes/placement-map.svg')}" style="display:block;width:240px;height:304px"></body></html>`);
await t.goto('file://' + tmp);
await t.waitForTimeout(300);
await t.screenshot({ path: path.join(out, 'placement-map-thumb.png') });
await b.close();
fs.unlinkSync(tmp);
console.log('wrote assets/web/hero/hero-composition.png and placement-map-thumb.png');
