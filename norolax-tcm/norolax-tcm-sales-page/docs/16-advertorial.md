# 16 · The story advertorial (the prelander)

**Status: built, and uploaded to the unpublished preview theme only (page `the-open-gate`, template
`page.tcm-story`); the live theme is untouched.** Written 11 Dec 2026 (v10); the funnel note below is v11.

Zed, 11 Dec 2026: "Add a prelander as an advertorial, focusing on the whole story, like a story page. The story page
takes people to the sales page." And: more TCM-style images, big titles, bullet points, little text, persuasive copy.

**Where it sits.** Ad → **the story** (this page) → the sales page (`config story.sales_url`) → cart. The story sells
the click, never the box: it has no cart, no price picker and no "Buy now". Every button says *See the Welcome Offer*
or *Read about the plaster* and goes to the sales page with the ad's own parameters (utm_*, fbclid, gclid...) carried
along, so the sale is credited to the ad.

**The story lives here now.** Since v10 the sales page keeps only Act 0 (the ache) and Act 1 (the circle) of step 6.
Acts 2 to 8 (the question, 外治, the journey to Guizhou, the mountain, master to apprentice, the shift, home) are told
in full only on this page, from the nine acts of step 6 in v9 (commit b37ad2c), with the same facts, sources and
pictures, and more of them.

**The funnel (v11, Zed, 11 Dec 2026): story page → sales page → checkout.** Every visitor from an ad reads this page
first, so the sales page no longer repeats it: it recaps the story in four pictures (step 8b: the mountain, handed
down, cooked, now ready to wear) and spends the space on benefits, emotion and proof (docs/13 v11). What left the
sales page in v11 lives here, untouched: the deep muscles of the lower back, the old doctors' view (整体, 经络, the
stream and the channel chart), why the usual answers cannot reach the ache, how the eleven are gathered, master to
apprentice, the history (3,000+ years, the Huangdi Neijing, 1864, 2008), the doctor's age and trip, and a day with it.
This page was not changed in v11 (28,583 px at 390, the same as v10). If a later edit adds to it, keep the two pages
from repeating each other: the story tells, the sales page recaps and proves.

---

## 1. Files and commands

| What | Where |
| --- | --- |
| The page, one file per chapter | `site/story/00-masthead.html` … `10-offer.html`, `99-footer.html` |
| Its look (tokens only, never `site/page.css`) | `site/story.css` → bundled to `site/story.bundle.css` |
| Its script (CTA parameters, sticky bar) | `site/story.js` |
| The build | `tools/build_story.py`, run through `tools/build_sections.py --page story` |
| The Shopify port | `tools/port_story.py` |
| The tests | `tools/test_story.mjs` |
| Its settings | `config/page.config.json` → `story` (sales_url, title, description, robots) |

```
npm run build:story     site/story.html (the founder, live) + site/story-preview-doctor.html (the doctor SAMPLE)
npm run port:story      shopify/ theme files for the story (run after npm run port, which empties shopify/)
npm run test:story      builds, ports and tests both (npm run check runs all three at its end)
```

The story is built with the sales page's own config, toggles, Mustache subset and `{placeholders}`
(`build_sections.py` hands itself to `build_story.py`), so a price, the guarantee or a toggle changes both pages at
once. The sales page build is untouched: `npm run build` writes byte-for-byte what it wrote before the story existed
(checked with and without the hook and with and without the `story` config block).

Two things the story build adds:

- **Pictures still being made.** `<template data-photo="name">` keeps its content once
  `assets/web/photo/name-800.webp` exists; until then the build leaves `<!-- NX TODO picture: name -->` and says so.
  `data-photo="a|b"` keeps it when either exists; `<template data-photo-off="name">` is the fallback while it is
  missing (the channel chart falls back to `pt-chart`, the offer photo to `nx-bundle-2`).
- **Responsive pictures by name.** `<img data-photo-src="name" sizes="…" alt="…">` becomes a full tag: src at 800, a
  srcset of every width that exists (240 to 1600), width and height read from the file, lazy loading (`data-eager`
  on the lead picture: `fetchpriority="high"` and a preload in the head).

## 2. The page, top to bottom

Mobile first, one 680 px reading column (pictures to 1040 px), body text 17 px on phones and 19 px from 1024 px.
Big serif titles with an italic half, short paragraphs, bullet boxes, pull quotes, a large Chinese glyph per chapter.

| # | Glyph | Chapter | From step 6 (v9) | Pictures |
| --- | --- | --- | --- | --- |
| · | | **Advertisement** label (the first text on the page), masthead (logo, 古方新制), headline, deck, byline, lead painting, the routine (pill, heating pad, thin drugstore patch), the open loop, the nine-chapter contents | | pt-press |
| 1 | 痛 | The ache | Act 0 | pb-back, nx-problem (Model) |
| 2 | 根 | The root: the circle, what the old doctors saw, 通则不痛 痛则不通, what stops the flow (Neijing), why the usual answers cannot reach it, not your fault | Act 1 + step 7 | rp-tight/stiff/guarded/stuck, tcm-meridian, tcm-river-flow/blocked, obj-pills/heating-pad/store-patch |
| 3 | 问 | The question: born in China, a life in California; what did they know that we had forgotten? | Act 2 | fd-california, fd-young, tcm-pulse |
| 4 | 通 | The other way: 外治, three rules, Wu Shiji 1864 (indigo band) | Act 3 | pt-mountain, tcm-gaoyao-old |
| 5 | 路 | The journey: the flight, the map, the stone steps, learning the old way | Act 4 | st-flight, fd-route-map, fd-journey, fd-hero-elder |
| 6 | 山 | The mountain: the three that take years (三七, 杜仲, 血竭), the eleven by name (from `config/ingredients.json`), five more herbal plates, sources | Act 5 | st-gather, tcm-herbs-drying, pt-sanqi/duzhong/xuejie, tcm-apothecary, pt-shenjincao/xuduan/jiulongteng/xuchangqing/wuxiang |
| 7 | 传 | Handed down: master to apprentice, 千年苗医 万年苗药, grind / cook / press, the timeline 3,000+ to today, sources (stone band) | Act 6 | pt-transmit, pt-grind, pt-cook, ch-old-plaster |
| 8 | 新 | The shift: then and now, the maker in Qiandongnan, kept from the masters / made new, **button 1** *Read about the plaster* | Act 7 | st-then-now, fd-handover, nx-macro-layer |
| 9 | 家 | Home: a day with it, the honesty note, the seal, **button 2** *See the Welcome Offer* | Final act + step 13 | fd-home, nx-use-press (Model) |
| · | | The offer: *Try it on your own back*, what it is (a gāoyào), peel / press / wear, 11 · 1 · 17 × 25 · 24 h, the label claim, the Welcome Offer, the 90-Night Promise, **button 3** *See the Welcome Offer* | steps 10, 15, 16 | nx-pack-5 (the recommended pack) + one thumb per pack |
| · | | The end: the red-flag line, *This is an advertisement for Norolax*, about the pictures, tradition note, the use line, the company | docs/08 | |
| · | | Sticky bar (phones only): *The old way, made new* + *See the Welcome Offer*, after the first third, hidden while the offer is on screen, never from 768 px | | |

Three buttons in the story plus the sticky bar. The doctor version replaces the founder's lines and photos in
chapters 3, 5, 6, 8 and 9 (section 5). The founder's signature (his name, his words "I did not change the secret. I
changed how you wear it." and his real photo) shows at the end of chapter 9 only with `toggles.narrator`, as on the
sales page (docs/09).

The words live in `site/story/`; there is no separate deck. Every line is either from docs/03 and the v9 step 6
(word for word where it was there) or new linking copy in the same voice, held to docs/08.

## 3. Compliance (docs/08), as the page applies it

- **Relief only.** The claim, word for word: *For the temporary relief of minor aches and pains of muscles and
  joints.* Heritage is told as tradition, and the end says so: what an herb is used for in that tradition is not a
  claim about this plaster. No cure / heal / fix / repair / permanent / detox, no disease named, never "approved".
- **It is a gāoyào, never a patch.** "Patch" appears only for other products (the thin drugstore patch).
- **Honest pictures.** Every picture of a person or a painting carries a small chip in its corner (the sales page's
  `.ph__tag`, smaller on thumbnails): Model, Dramatization · Model(s), Illustration, Illustrative scene, and
  Sample photo · replace on the doctor's stand-ins. The chip never covers more than a corner. Product photos carry
  none. Every photo of the plaster shows its real shape (wide and rounded, with a dome at the top and bottom and a lobe at each end).
- **True numbers only.** The offer reads `config offer` through the sales page's own `pack_view`: deal, boxes,
  plasters, price, the struck single-box price ("As single boxes"), the saving, the flag, the recommended pack. The
  prose is computed, never typed: *From Buy 1, Get 1 Free: up to three book boxes free.* With `toggles.welcome_kit`
  on (or a sample build) it adds *, plus a free ebook and a mystery gift on the bigger packs* and each card says
  which gifts it unlocks (*Plus the free ebook*, *Plus the free ebook and the Mystery gift*). No per-day or per-plaster price (the bigger packs cost more per plaster), never "best
  value", no "worth" on a gift, no timer, no stock count.
- **Fixed lines.** The Advertisement label, the claim, the red-flag line, the disclosure and the use line are marked
  `data-fixed` in the section files: the Shopify port keeps them in code, never as editable settings.
- **No dashes** (em or en) in any customer text; Chinese only inside `lang="zh-Hans"` and only with the characters in
  the font subset (`assets/fonts/fonts.json`).
- **robots: noindex,follow** (`config story.story_robots`): the story is for ad traffic. Change it there if Zed wants
  it found by search.

## 4. Pictures

All from `assets/web/photo/` (made by the photo pipeline, `tools/make_photos.py`). The twelve v10 pictures this page
asked for exist: tcm-meridian, tcm-pulse, tcm-river-flow, tcm-river-blocked, tcm-gaoyao-old, tcm-herbs-drying,
tcm-apothecary and the five herbal plates; the pack photos nx-pack-2, nx-pack-5 and nx-pack-8 too, so the build
reports no TODO. A missing picture never breaks the build: its slot waits as an `NX TODO` comment.

The credits line at the end says it in words: the paintings, the drawings and the staged scenes of the old ways are
illustrations; the founder and the people in the story are played by models; the journey photos are dramatizations.

## 5. The founder and the doctor

The live page is the founder's story, in the third person, without his name, played by a model (docs/09). The doctor
version (docs/14) is built as a SAMPLE only: `site/story-preview-doctor.html` (`--on doctor`). His facts are the
[bracketed] values from `config doctor`, his eleven photos the AI stand-ins `sample-dr-*`, each with a
*Sample photo · replace* chip and SAMPLE in the pixels. It is never ported to Shopify.

**When the doctor is real:** fill in `config doctor` (no brackets), put his own photos in the `doctor_photo_*` paths,
set `toggles.doctor` to true, rebuild and re-port. The doctor's parts then replace the founder's everywhere on the
story, in the prototype and in the theme.

## 6. Shopify

`npm run port:story` writes, beside the sales page port and never over it:

| File | What |
| --- | --- |
| `shopify/sections/tcm-story.liquid` | The whole story in one section. Every line of copy is a setting (244 of them, grouped by chapter headers) whose id is `t_` + 7 hex of its text's SHA-1, as on the sales page, so a re-port never moves text edited in the theme editor. |
| `shopify/layout/tcm-story.liquid` | A light layout: fonts, `tcm-story.css`, the lead picture preload, robots, Open Graph; no store header, cart or sales-page script. |
| `shopify/templates/page.tcm-story.json` | The page template (layout `tcm-story`, one section). |
| `shopify/assets/tcm-story.css`, `tcm-story.js` | The story's CSS bundle and script. |
| `shopify/assets/tcm-photo-*`, `tcm-logo-*`, `tcm-font-*` | The pictures, logos and fonts it uses, under the same names the sales port uses. |

The files are added to `shopify-manifest.json`. `npm run port` empties `shopify/` and rewrites the manifest, so run
`npm run port:story` after it (`npm run check` does).

**Section settings.**

- *Where every button goes* (`sales_url`): defaults to `config story.sales_url`. All four buttons read it.
- *Product for the offer cards* (`product_handle`): the cards and the offer line are drawn from this product's
  variants and metafields (`norolax.boxes`, `free_boxes`, `deal`, `plasters`, `pack_flag`, `hide_card`, and the
  product's `norolax.default_boxes`), the same data the sales page's cards read (docs/11). Prices are never typed: the
  struck price is the first variant's price times the boxes. With no deal variant (or a wrong handle) the cards and
  the line stay hidden and the rest of the story renders.
- *Gifts in the offer line* (`gifts_phrase`): empty by default. Fill it in (for example *a free ebook and a mystery
  gift on the bigger packs*, the prototype's words) only when every gift is real and in stock, the day `toggles.welcome_kit` goes on.
  The theme cards do not list gifts per pack.

**Set it up (on the duplicated theme, never the live one):** upload the theme files, then Online Store → Pages → Add
page, e.g. "The old way" with handle `story`, and choose the template `page.tcm-story`. Preview any page with
`?view=tcm-story` before assigning it. Point the ads at `/pages/story`. The live (founder) version only; the doctor
version stays a prototype until he is real.

## 7. Tests (`npm run test:story`)

Page order (Advertisement first, then headline, deck, lead picture; nine chapters, the offer, the end); every picture
loads, with its honesty chip, small and inside the picture; 3 or 4 buttons plus the sticky bar, all to `sales_url`,
parameters carried, `?view=` never; the sticky bar's rules; no horizontal scroll at 360, 390, 768, 1024 and 1440;
body text sizes; banned words, dashes, "patch", per-day prices; the red-flag line, disclosure and claim; Chinese
tagged and in the subset; the offer equals config; the live build shows nothing of the doctor, the doctor build
shows his eleven SAMPLE chips and bracketed facts; the schema passes the same limits as `test_shopify.mjs`; the fixed
lines stay in code; the theme, rendered with LiquidJS and a mock product from config, shows exactly the prototype's
text at the same height at 390 and 1440; the cards follow the variants; a missing product shows no prices; the gifts
phrase gives the same line as the prototype with the kit on.

## 8. Open items

1. **The red-flag wording** is the sales page's (steps 10, 14 and 19), word for word; any change there should be made
   here too (`site/story/99-footer.html`, fixed in code on Shopify).
2. **robots noindex** by default; Zed to confirm.
3. **Gifts.** Named only while `toggles.welcome_kit` is on (prototype) and with `gifts_phrase` filled in (Shopify).
4. **The theme's offer words** ("book boxes", "As single boxes", "You save", "From … : up to … book boxes free") are
   in the section code, not settings, because they wrap variant data.
5. **The founder's facts** (born in China, a life in California, back to Guizhou, the maker in Qiandongnan) are the
   ones Zed gave; confirm them with the founder before the story runs as an ad (docs/09).
6. **The CTA URL** goes to the product page as it is. If the TCM sales page is a template (`product.tcm`) rather than
   the product's default, set *Where every button goes* to `/products/norolax-contour-patches?view=tcm` (story.js
   never forwards the story's own `?view=`).
7. `site/story-preview-doctor.html` is a review file (like `site/preview-doctor.html`); keep it out of any upload.
