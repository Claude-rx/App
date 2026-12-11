// make_slides.mjs: the square story slides of the step 1 gallery (v6, Zed 10 Dec 2026: "the carousel explains the
// history, the product, the benefits, reviews, the comparison, the story behind and the offer, square images").
//
// Each slide is a small HTML layout in the page's own tokens and fonts, rendered by Chromium at 800 x 800 CSS px, 2x,
// to assets/photo/src/sl-<id>.jpg (1600 px). tools/make_photos.py then makes the web sizes. Every word on a slide is
// also in its alt text (assets/photo/slides.json, read by the gallery and the tests), so nothing is image-only.
//
// Rules the slides keep (docs/08): only facts already on the page; no claim the page does not make; prices come from
// config/page.config.json (re-run after a price change: the tests fail while a slide shows an old price); the reviews
// slide is a SAMPLE (review builds only, never ported); content sits inside the middle 74 % of the height, so the
// gallery's 4:3 and 5:4 crops on short desktop screens never cut a word.
//
// Run: node tools/make_slides.mjs [id ...]   then: python3 tools/make_photos.py sl-<id> ...
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import os from 'node:os';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = require('playwright')); }

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'config', 'page.config.json'), 'utf8'));
const OUT = path.join(ROOT, 'assets', 'photo', 'src');
const A = p => 'file://' + path.join(ROOT, 'assets', p);
const photo = (name, w = 1600) => A(`web/photo/${name}-${w}.webp`);

const packs = CFG.offer.packs;
const KIT = (CFG.offer.kit && CFG.offer.kit.gifts) || [];
// The kit line, grouped by the pack that unlocks each gift: "Back Guide with every offer, Indigo pouch and Jade gua sha from 4 boxes, ..."
const KIT_LINE = () => { const by = new Map(); for (const g of KIT) by.set(g.unlock_boxes, [...(by.get(g.unlock_boxes) || []), g.short || g.name]);
  const min = Math.min(...packs.map(p => p.boxes)), max = Math.max(...packs.map(p => p.boxes)); const and = a => a.length > 1 ? `${a.slice(0, -1).join(', ')} and ${a.at(-1)}` : a[0];
  return [...by].sort((a, b) => a[0] - b[0]).map(([n, names]) => `${and(names)} ${n <= min ? 'with every offer' : n >= max ? `with ${n} boxes` : `from ${n} boxes`}`).join(', '); };
const FLAG = p => (CFG.toggles.welcome_kit && p.kit_flag) || p.flag || '';   // "Most gifts" only once the kit is live
const G = CFG.guarantee;

// ---------------------------------------------------------------- shared look
const BASE = `
@import url("${'file://' + path.join(ROOT, 'design', 'tokens.css')}");
@import url("${A('fonts/fonts.css')}");
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 800px; height: 800px; }
body { font-family: var(--font-text); color: var(--ink); -webkit-font-smoothing: antialiased; font-variant-numeric: lining-nums; }
.s { position: relative; width: 800px; height: 800px; overflow: hidden; background: var(--paper); }
.bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.safe { position: absolute; left: 60px; right: 60px; top: 108px; bottom: 108px; display: flex; flex-direction: column; }
.k { font-family: var(--font-label); font-weight: 700; font-size: 18px; line-height: 1; letter-spacing: .18em; text-transform: uppercase; color: var(--indigo); }
.k .cn { font-family: var(--font-cn); letter-spacing: .1em; }
.h { margin-top: 16px; font-family: var(--font-display); font-weight: 450; font-size: 60px; line-height: 64px; letter-spacing: -.02em; text-wrap: balance; }
.h em { font-style: italic; }
.lede { margin-top: 14px; font-size: 25px; line-height: 34px; color: var(--ink-muted); text-wrap: pretty; }
.logo { position: absolute; left: 60px; bottom: 38px; height: 36px; }
.logo--r { filter: none; }
.pager { position: absolute; right: 60px; bottom: 46px; font-family: var(--font-label); font-weight: 700; font-size: 12px; letter-spacing: .16em; color: var(--ink-muted); }
.dark { background: var(--indigo-deep); color: var(--on-indigo); }
.dark .k { color: var(--gold); }
.dark .lede { color: color-mix(in srgb, var(--on-indigo) 80%, transparent); }
.dark .pager { color: color-mix(in srgb, var(--on-indigo) 60%, transparent); }
/* v10: the same small SAMPLE badge as on the page (.rev__stamp) and in the photos (tools/stamp_sample.py), not a corner sash */
.stamp { position: absolute; z-index: 5; top: 30px; right: 30px; padding: 7px 12px; border: 1px dashed var(--gold); border-radius: 99px;
  background: var(--indigo-deep); color: var(--gold); font-family: var(--font-label); font-weight: 700; font-size: 15px; line-height: 1; letter-spacing: .14em; text-transform: uppercase; }
.tick { flex: none; width: 34px; height: 34px; border-radius: 50%; background: var(--indigo) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6.5 12.5l3.6 3.6 7.4-8.2' fill='none' stroke='%23F5EFE6' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center / 20px no-repeat; }
`;

const logo = dark => `<img class="logo" src="${A(`brand/logo/${dark ? 'norolax-logo-reversed' : 'norolax-logo'}.svg`)}" alt="">`;

// ---------------------------------------------------------------- the slides
// text: every word on the slide, in reading order (the alt text). sample: review builds only.
const SLIDES = [
  {
    id: 'product', kind: 'slide',
    text: ['THE PLASTER', 'One thick herbal layer, worn right on the ache.',
      'Eleven Miao botanicals, kept whole.', 'Cool first, then a gentle warmth.', '17 × 25 cm, the whole lower back.', 'Worn up to 24 hours, day and night.'],
    html: t => `<div class="s"><img class="bg" src="${photo('nx-macro-layer')}" alt="">
      <div class="shade"></div>
      <div class="safe">
        <p class="k">${t[0]}</p><h1 class="h">${t[1]}</h1>
        <ul class="calls">${t.slice(2).map(x => `<li><span class="tick"></span><span>${x}</span></li>`).join('')}</ul>
      </div>${logo(false)}</div>`,
    css: `.bg { object-position: 50% 60%; } .shade { position: absolute; inset: 0; background: linear-gradient(90deg, color-mix(in srgb, var(--paper) 96%, transparent) 0 44%, color-mix(in srgb, var(--paper) 70%, transparent) 62%, transparent 82%); }
      .h { max-width: 500px; font-size: 58px; line-height: 62px; } .calls { list-style: none; margin-top: auto; display: grid; gap: 12px; max-width: 500px; }
      .calls li { display: flex; align-items: center; gap: 14px; padding: 13px 18px; background: var(--paper-raised); border-radius: 14px; box-shadow: var(--shadow-card); font-size: 25px; line-height: 31px; font-weight: 600; }`,
  },
  {
    id: 'benefits', kind: 'slide',
    text: ['THE 24-HOUR HERB LAYER', 'Wear it all day. Sleep in it.',
      'On the spot, not through your stomach.', 'Up to 24 hours, day and night.', '17 × 25 cm, the whole lower back.', 'All eleven botanicals, printed on the box.',
      `${G.guarantee_name}: judge it on your own back for ${G.guarantee_days} nights, or your money back.`],
    html: t => `<div class="s"><div class="pic"><img src="${photo('nx-still-duo', 1200)}" alt=""></div>
      <div class="safe">
        <p class="k">${t[0]}</p><h1 class="h">${t[1]}</h1>
        <ul class="ben">${t.slice(2, 6).map(x => `<li><span class="tick"></span><span>${x}</span></li>`).join('')}</ul>
        <p class="promise"><img src="${A('brand/logo/norolax-seal.svg')}" alt=""><span>${t[6]}</span></p>
      </div>${logo(false)}</div>`,
    css: `.pic { position: absolute; right: -60px; top: 60px; width: 320px; height: 320px; border-radius: 50%; overflow: hidden; box-shadow: var(--shadow-lift); }
      .pic img { width: 100%; height: 100%; object-fit: cover; }
      .h { max-width: 440px; font-size: 56px; line-height: 60px; } .ben { list-style: none; margin-top: auto; display: grid; gap: 16px; max-width: 640px; }
      .ben li { display: flex; align-items: center; gap: 16px; font-size: 27px; line-height: 33px; font-weight: 500; }
      .promise { margin-top: 26px; display: flex; align-items: center; gap: 14px; padding-top: 18px; border-top: 1px solid var(--line); font-size: 23px; line-height: 31px; color: var(--ink); }
      .promise img { width: 48px; height: 48px; flex: none; }`,
  },
  {
    id: 'history', kind: 'slide',
    text: ['THE HISTORY · 苗医', 'Older than any pill in your cabinet.', 'Miao medicine is believed to reach back at least 3,000 years.',
      '外治', 'Aches treated from the outside, right on the spot.',
      '祖传', 'Never written down. Handed down, master to apprentice.',
      '2008', "Miao bone-injury medicine from Leishan County joins China's national heritage list."],
    html: t => `<div class="s dark"><img class="bg" src="${photo('pt-mountain')}" alt=""><div class="shade"></div>
      <div class="safe">
        <p class="k">${t[0].replace('苗医', '<span class="cn">苗医</span>')}</p><h1 class="h">${t[1]}</h1><p class="lede">${t[2]}</p>
        <ol class="tl">${[3, 5, 7].map(i => `<li><b class="${i < 7 ? 'cn' : ''}">${t[i]}</b><span>${t[i + 1]}</span></li>`).join('')}</ol>
      </div>${logo(true)}</div>`,
    css: `.bg { opacity: .55; } .shade { position: absolute; inset: 0; background: linear-gradient(180deg, color-mix(in srgb, var(--indigo-deep) 70%, transparent), var(--indigo-deep) 72%); }
      .tl { list-style: none; margin-top: auto; display: grid; gap: 0; border-left: 1px solid color-mix(in srgb, var(--gold) 55%, transparent); }
      .tl li { position: relative; display: grid; grid-template-columns: 104px minmax(0, 1fr); align-items: baseline; gap: 14px; padding: 11px 0 11px 26px; }
      .tl li::before { content: ""; position: absolute; left: -6px; top: 26px; width: 11px; height: 11px; border-radius: 50%; background: var(--gold); }
      .tl b { font-family: var(--font-display); font-weight: 500; font-size: 38px; line-height: 40px; color: var(--gold); }
      .tl b.cn { font-family: var(--font-cn); font-weight: 600; letter-spacing: .06em; }
      .tl span { font-size: 24px; line-height: 31px; }`,
  },
  {
    id: 'story', kind: 'slide',
    text: ['THE STORY BEHIND IT · 古方新制', 'The old way, made new.',
      'Simmered into a black paste and spread on cloth. Warmed over a fire before every use.',
      'The formula, kept whole, in a modern plaster made in Qiandongnan.',
      'Ancestral ingredients. Modern medicine.'],
    html: t => `<div class="s"><div class="art"><img src="${photo('pt-transmit', 1200)}" alt=""><span class="tag">Illustration</span></div>
      <div class="safe">
        <p class="k">${t[0].replace('古方新制', '<span class="cn">古方新制</span>')}</p><h1 class="h">${t[1]}</h1>
        <div class="txt"><p>${t[2]}</p><p>${t[3]}</p><p class="tagline">${t[4]}</p></div>
      </div>${logo(false)}</div>`,
    css: `.art { position: absolute; right: 60px; top: 254px; width: 250px; height: 330px; border-radius: 18px; overflow: hidden; box-shadow: var(--shadow-lift); }
      .art img { width: 100%; height: 100%; object-fit: cover; } .tag { position: absolute; left: 10px; top: 10px; background: var(--paper-raised); padding: 6px 11px; border-radius: 99px; font-family: var(--font-label); font-weight: 600; font-size: 16px; }
      .h { max-width: 640px; } .txt { margin-top: 24px; max-width: 400px; display: grid; gap: 12px; font-size: 23px; line-height: 31px; }
      .tagline { font-family: var(--font-display); font-style: italic; font-size: 28px; line-height: 34px; color: var(--indigo); }`,
  },
  {
    id: 'compare', kind: 'slide',
    text: ['WHY OTHER SOLUTIONS FALL SHORT', 'Relief you wear, not swallow.', 'Norolax', 'Daily pain pills', 'Heating pad', 'Drugstore patch',
      'Nothing to swallow: Norolax yes; pills no; heating pad yes; drugstore patch yes.',
      'No power or reheating: Norolax yes; pills yes; heating pad no; drugstore patch yes.',
      'Wear it while you move: Norolax yes, up to 24 hours; pills not applicable; heating pad no; drugstore patch varies.',
      'Covers the whole lower back: Norolax yes, 17 × 25 cm; pills not applicable; heating pad varies; drugstore patch often smaller.',
      'A tradition behind it: Norolax yes, Miao medicine; pills no; heating pad no; drugstore patch no.'],
    altOmit: [2, 3, 4, 5],   // the column names: each row sentence below names them
    rows: [['Nothing to swallow', 'y', 'n', 'y', 'y'], ['No power or reheating', 'y', 'y', 'n', 'y'], ['Wear it while you move', 'y', '-', 'n', '~'],
      ['Covers the whole lower back', 'y', '-', '~', 'n'], ['A tradition behind it', 'y', 'n', 'n', 'n']],
    html(t) {
      const g = { y: '<i class="g y"></i>', n: '<i class="g n"></i>', '-': '<i class="g na">n/a</i>', '~': '<i class="g na">varies</i>' };
      return `<div class="s"><div class="safe">
        <p class="k">${t[0]}</p><h1 class="h">${t[1]}</h1>
        <table><thead><tr><th></th><th class="us"><img src="${A('brand/logo/norolax-seal.svg')}" alt=""><span>${t[2]}</span></th>${t.slice(3, 6).map(x => `<th>${x}</th>`).join('')}</tr></thead>
        <tbody>${this.rows.map(r => `<tr><th>${r[0]}</th>${r.slice(1).map((v, i) => `<td class="${i === 0 ? 'us' : ''}">${g[v]}</td>`).join('')}</tr>`).join('')}</tbody></table>
      </div>${logo(false)}</div>`;
    },
    css: `.h { font-size: 56px; line-height: 60px; } table { margin-top: auto; width: 100%; border-collapse: separate; border-spacing: 0; background: var(--paper-raised); border-radius: 18px; box-shadow: var(--shadow-card); overflow: hidden; }
      th, td { padding: 14px 8px; text-align: center; font-size: 19px; line-height: 23px; border-bottom: 1px solid var(--line); }
      thead th { font-family: var(--font-label); font-weight: 700; font-size: 18px; line-height: 22px; letter-spacing: 0; color: var(--ink-muted); vertical-align: bottom; }
      tbody th { text-align: left; font-weight: 600; font-size: 21px; line-height: 26px; padding-left: 18px; width: 33%; }
      tr:last-child th, tr:last-child td { border-bottom: 0; }
      .us { background: var(--celadon); } thead .us { color: var(--indigo); font-size: 19px; } thead .us img { display: block; width: 34px; height: 34px; margin: 0 auto 6px; }
      .g { display: inline-block; width: 32px; height: 32px; border-radius: 50%; vertical-align: middle; font-style: normal; }
      .g.y { background: var(--indigo) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6.5 12.5l3.6 3.6 7.4-8.2' fill='none' stroke='%23F5EFE6' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center / 19px no-repeat; }
      .g.n { background: var(--paper-deep) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M7 7l10 10M17 7L7 17' fill='none' stroke='%234E566A' stroke-width='2.4' stroke-linecap='round'/%3E%3C/svg%3E") center / 16px no-repeat; }
      .g.na { width: auto; height: auto; border-radius: 0; font-size: 18px; color: var(--ink-muted); }`,
  },
  {
    // v8 (10 Dec 2026, Zed: "reviews even as samples, with the images"): one of the SAMPLE reviews of step 18, with its
    // stamped AI stand-in photo. Review builds and the preview theme only, never live; the real slide quotes a real buyer.
    id: 'reviews', kind: 'sample', sample: true,
    text: ['SAMPLE', 'REVIEWS · 口碑', 'Their mornings, in their own words.', '4.8', '4.8 out of 5 · Based on 1,284 reviews · Verified buyers only',
      'Sample photo · replace', 'I knelt in my garden again',
      'The cool came first, then a slow warmth, and I slept straight through. By the third box I was on my knees pulling carrots, laughing about it.',
      'Linda M., 58 · Dayton, Ohio · Verified buyer',
      'Sample layout: realistic stand-ins, never published. On the store, real verified reviews only, from the review app.'],
    html: t => {
      const tiles = '<span class="tiles"><i></i><i></i><i></i><i></i><i></i></span>';
      return `<div class="s"><span class="stamp">${t[0]}</span><div class="safe">
        <p class="k">${t[1].replace('口碑', '<span class="cn">口碑</span>')}</p><h1 class="h">${t[2]}</h1>
        <div class="sum"><b class="avg">${t[3]}</b><div>${tiles.replace('class="tiles"', 'class="tiles tiles--48"')}<p>${t[4]}</p></div></div>
        <div class="card"><div class="ph"><img src="${photo('sample-rv-1', 800)}" alt=""><span class="tag">${t[5]}</span></div>
          <div class="tx">${tiles}<p class="t">${t[6]}</p><p class="q">${t[7]}</p><p class="by">${t[8]}</p></div></div>
        <p class="note">${t[9]}</p>
      </div>${logo(false)}</div>`;
    },
    css: `.h { font-size: 46px; line-height: 50px; }
      .tiles { display: inline-flex; gap: 3px; } .tiles i { position: relative; width: 26px; height: 26px; border-radius: 5px; background: var(--indigo); }
      .tiles i::before { content: ""; position: absolute; inset: 4px; background: var(--gold); -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 1.8l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5L7 14.3l-5.3-5 7.2-.9z'/%3E%3C/svg%3E") center / contain no-repeat; }
      .tiles--48 i:nth-child(5) { background: linear-gradient(90deg, var(--indigo) 80%, var(--silver) 80%); }
      .sum { margin-top: 16px; display: flex; align-items: center; gap: 16px; } .avg { font-family: var(--font-display); font-weight: 500; font-size: 64px; line-height: 1; letter-spacing: -.03em; }
      .sum p { margin-top: 6px; font-size: 18px; line-height: 23px; font-weight: 600; }
      .card { margin-top: auto; display: grid; grid-template-columns: 196px minmax(0, 1fr); gap: 22px; padding: 16px; background: var(--paper-raised); border-radius: 18px; box-shadow: var(--shadow-card); }
      .ph { position: relative; } .ph img { display: block; width: 196px; height: 245px; object-fit: cover; border-radius: 12px; }
      .tag { position: absolute; left: 8px; bottom: 16px; padding: 6px 10px; border-radius: 99px; background: var(--indigo-deep); color: var(--gold); border: 1px dashed var(--gold); font-family: var(--font-label); font-weight: 600; font-size: 16px; line-height: 1; white-space: nowrap; }
      .tx { display: grid; align-content: start; gap: 8px; } .tx .tiles i { width: 22px; height: 22px; border-radius: 4px; } .tx .tiles i::before { inset: 3px; }
      .t { font-family: var(--font-display); font-weight: 500; font-size: 27px; line-height: 32px; } .q { font-size: 18px; line-height: 25px; }
      .by { font-size: 16px; line-height: 21px; font-weight: 700; color: var(--indigo); } .note { margin-top: 12px; font-size: 16px; line-height: 21px; color: var(--ink-muted); }`,
  },
  {
    // v8 (10 Dec 2026): Buy 1 Get 1, Buy 2 Get 2 (recommended) and Buy 3 Get 3 Free. The Welcome Kit line joins the
    // slide only once the kit is live (toggles.welcome_kit): this slide shows in the live gallery, and the gifts and
    // their values stay sample-only until they are real.
    id: 'offer', kind: 'slide',
    text: ['THE WELCOME OFFER', 'Why buy one box when the second is free?',
      ...packs.flatMap(p => [p.deal || `${p.boxes} book boxes`, `${p.boxes} book boxes, ${p.plasters} plasters`, p.price, p.compare_at ? `as single boxes ${p.compare_at}` : '']),
      CFG.offer.shipping_line, `${G.guarantee_name}`,
      ...(CFG.toggles.welcome_kit && KIT.length ? [`Plus a free Welcome Kit: ${KIT_LINE()}`] : [])],
    html(t) {
      const cards = packs.map((p, i) => { const o = 2 + i * 4; return `<div class="pk${p.id === CFG.offer.default_pack ? ' on' : ''}">${FLAG(p) ? `<span class="fl">${FLAG(p)}</span>` : ''}<p class="d">${t[o]}</p><p class="b">${t[o + 1].replace(', ', ' · ')}</p>
        <p class="pr"><b>${t[o + 2]}</b>${p.free_boxes ? `<span class="free">+${p.free_boxes} free</span>` : ''}</p>${t[o + 3] ? `<p class="was"><s>${t[o + 3]}</s></p>` : ''}</div>`; }).join('');
      const n = 2 + packs.length * 4;
      return `<div class="s"><img class="bg" src="${photo(packs.find(p => p.id === CFG.offer.default_pack)?.image || 'nx-bundle-4')}" alt=""><div class="shade"></div>
        <div class="safe"><p class="k">${t[0]}</p><h1 class="h">${t[1].replace('when', '<em>when').replace(/\?$/, '?</em>')}</h1>
          <div class="pks">${cards}</div>
          ${t[n + 2] ? `<p class="kit">${t[n + 2]}</p>` : ''}
          <p class="foot"><span class="tick"></span>${t[n]}<span class="dot">·</span><img src="${A('brand/logo/norolax-seal.svg')}" alt="">${t[n + 1]}</p>
        </div>${logo(false)}</div>`;
    },
    css: `.h { font-size: 50px; line-height: 54px; max-width: 620px; } .bg { object-position: 50% 55%; } .shade { position: absolute; inset: 0; background: linear-gradient(180deg, color-mix(in srgb, var(--paper) 94%, transparent) 0 34%, color-mix(in srgb, var(--paper) 10%, transparent) 54%, color-mix(in srgb, var(--paper) 40%, transparent) 68%, color-mix(in srgb, var(--paper) 96%, transparent) 84%); }
      .pks { margin-top: auto; display: grid; grid-template-columns: repeat(${packs.length}, minmax(0, 1fr)); gap: 14px; }
      .pk { position: relative; padding: 22px 16px 16px; background: var(--paper-raised); border-radius: 18px; box-shadow: var(--shadow-lift); border: 2px solid transparent; }
      .pk.on { border-color: var(--indigo); }
      .fl { position: absolute; left: 14px; top: -13px; background: var(--indigo-deep); color: var(--gold); padding: 7px 11px; border-radius: 99px; font-family: var(--font-label); font-weight: 700; font-size: 16px; line-height: 1; letter-spacing: .06em; text-transform: uppercase; }
      .d { font-family: var(--font-display); font-weight: 500; font-size: 28px; line-height: 31px; letter-spacing: -.01em; }
      .b { margin-top: 8px; font-family: var(--font-label); font-weight: 700; font-size: 16px; line-height: 20px; letter-spacing: .04em; text-transform: uppercase; color: var(--ink-muted); }
      .pr { margin-top: 10px; display: flex; align-items: center; justify-content: space-between; gap: 8px; } .pr b { font-size: 46px; line-height: 1; color: var(--cinnabar-text); letter-spacing: -.02em; }
      .was { margin-top: 4px; font-size: 18px; line-height: 22px; color: var(--ink-muted); }
      .free { flex: none; white-space: nowrap; background: var(--indigo); color: var(--on-indigo); padding: 7px 9px; border-radius: 99px; font-family: var(--font-label); font-weight: 700; font-size: 16px; line-height: 1; letter-spacing: .03em; text-transform: uppercase; }
      .kit { margin-top: 12px; font-size: 20px; line-height: 26px; font-weight: 600; color: var(--indigo); }
      .foot { margin-top: 14px; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; font-size: 21px; line-height: 27px; font-weight: 600; } .foot .tick { width: 28px; height: 28px; background-size: 16px; }
      .foot img { width: 30px; height: 30px; } .dot { color: var(--ink-muted); }`,
  },
];

// ---------------------------------------------------------------- render
const only = new Set(process.argv.slice(2));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 800, height: 800 }, deviceScaleFactor: 2 });
const manifest = { _note: 'Generated by tools/make_slides.mjs. The square story slides of the step 1 gallery: id, alt (every word on the slide), sample (review builds only), and the config values each was drawn from (the tests compare them with config/page.config.json).', slides: [] };
const priceKey = JSON.stringify(packs.map(p => [p.id, p.deal, p.price, p.compare_at, p.boxes, p.plasters, p.free_boxes]).concat([[CFG.offer.shipping_line, G.guarantee_name, G.guarantee_days]]));
for (const s of SLIDES) {
  const alt = s.text.filter((x, i) => x && !(s.altOmit || []).includes(i)).join(' ').replace(/\s+/g, ' ').trim();
  manifest.slides.push({ id: `sl-${s.id}`, alt, sample: !!s.sample, config: s.id === 'offer' || s.id === 'benefits' ? crypto.createHash('sha1').update(priceKey).digest('hex').slice(0, 12) : null });
  if (only.size && !only.has(s.id)) continue;
  // A file:// page, not setContent: about:blank may not load file:// photos, logos or fonts.
  const tmp = path.join(os.tmpdir(), `nx-slide-${s.id}.html`);
  fs.writeFileSync(tmp, `<!doctype html><html lang="en"><head><meta charset="utf-8"><style>${BASE}${s.css || ''}</style></head><body>${s.html.call(s, s.text)}</body></html>`);
  await page.goto('file://' + tmp, { waitUntil: 'load' });
  const broken = await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => 0)));
    return [...document.images].filter(i => !i.naturalWidth).map(i => i.src); });
  if (broken.length) throw new Error(`slide ${s.id}: image did not load: ${broken.join(', ')}`);
  const lay = await page.evaluate(() => {
    const safe = document.querySelector('.safe').getBoundingClientRect();
    const out = []; let min = 99;
    const walk = document.createTreeWalker(document.querySelector('.s'), NodeFilter.SHOW_TEXT);
    for (let n; (n = walk.nextNode());) {
      if (!n.textContent.trim()) continue;
      const el = n.parentElement; if (el.closest('.stamp')) continue;
      const r = document.createRange(); r.selectNodeContents(n); const b = r.getBoundingClientRect();
      if (el.closest('.safe') && (b.bottom > safe.bottom + 8 || b.right > safe.right + 1 || b.top < safe.top - 8)) out.push(n.textContent.trim().slice(0, 40));
      min = Math.min(min, parseFloat(getComputedStyle(el).fontSize));
      const art = document.querySelector('.art, .pic');
      if (art && el.closest('.safe')) { const a = art.getBoundingClientRect(); if (b.right > a.left + 1 && b.left < a.right && b.bottom > a.top && b.top < a.bottom) out.push('over the picture: ' + n.textContent.trim().slice(0, 30)); }
    }
    return { out, min };
  });
  if (lay.out.length) throw new Error(`slide ${s.id}: text leaves the safe area: ${lay.out.join(' | ')}`);
  if (lay.min < 16) throw new Error(`slide ${s.id}: text at ${lay.min}px is too small to read on a phone (16px minimum on the 800px slide)`);
  const fams = await page.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family));
  if (!fams.some(f => /Fraunces/.test(f))) throw new Error(`slide ${s.id}: the display font did not load`);
  const file = path.join(OUT, `sl-${s.id}.jpg`);
  await page.screenshot({ path: file, type: 'jpeg', quality: 92 });
  fs.unlinkSync(tmp);
  console.log('wrote', path.relative(ROOT, file));
}
await browser.close();
fs.writeFileSync(path.join(ROOT, 'assets', 'photo', 'slides.json'), JSON.stringify(manifest, null, 2) + '\n');
console.log('wrote assets/photo/slides.json', manifest.slides.length, 'slides');
// the gallery thumbs carry each slide's words as their data-alt: keep site/sections/01-05-first-screen.html in step
const SEC = path.join(ROOT, 'site', 'sections', '01-05-first-screen.html');
let sec = fs.readFileSync(SEC, 'utf8'), synced = 0;
for (const sl of manifest.slides) {
  const enc = sl.alt.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  sec = sec.replace(new RegExp(`(data-src="assets/web/photo/${sl.id}-1200\\.webp"[^>]*?data-alt=")[^"]*(")`), (m, a, b) => { synced++; return a + enc + b; });
}
fs.writeFileSync(SEC, sec);
console.log('synced the alt text of', synced, 'gallery slides in', path.relative(ROOT, SEC));
