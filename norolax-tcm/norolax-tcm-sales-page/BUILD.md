# BUILD.md · how this page is built, tested and shipped

The kit (CLAUDE.md, docs/01 to 16) says **what** the page is. This file says **how** the build works, what the tests
cover, and the exact Shopify state. Last updated 11 Dec 2026 (v10: ads land on the story page `site/story.html` (docs/16), which tells the whole journey and leads to the sales page; step 6 is the problem and the root problem only; step 8 the root solution with SAMPLE proof in three places (testimonials after the plaster, the "used by [N] doctors in the USA" wall and video reviews after the hero; customer photos in step 18); offer v4 (Buy 1 Get 1, Buy 3 Get 2, Buy 5 Get 3) with the free boxes shown and a gift ladder; bigger titles and bold-led points; one small SAMPLE badge on every stand-in; 34 photos remade with the plaster in its real shape; the SAMPLE styles in `site/samples.css` and `assets/tcm-preview.css`; docs/13 v10, docs/16. Before it, v9: step 6 is the whole story in nine acts with a picture each, from the ache to home, the hero walking through it (the founder live; the doctor SAMPLE with eleven photos in story order, settings on "TCM 06 problem"); step 8 is short (the answer, the eleven botanicals, why it works); every photo of the plaster in its real shape; docs/13 v9, docs/14. Before it, v8: the root problem and root solution, the Chinese-American doctor, the gāoyào, the Welcome Offer. Before it, v7: a square gallery with square thumbs, the SAMPLE parts on the unpublished preview theme only via `theme.role`, five more before/after days in step 11, five people wearing it in step 14, three SAMPLE video slots and a review-app block in step 18, docs/15 for real proof; docs/13 v7. Before it, the 8f doctor as the hero, built as a SAMPLE for a real doctor to take over: docs/14. Before it, v5, the story told the old Chinese way: steps 6 to 8 in classical Chinese paintings, the history, the mountain herbs, master to apprentice, and the founder as the visible hero; docs/06, docs/09, docs/13. v4 before it: the premium redesign, Fraunces and Figtree, porcelain and indigo).

## Quick start

```bash
npm install            # liquidjs + axe-core (Playwright and Chromium are already on the machine)
npm run check          # build (+ the review builds: founder, doctor, samples) → QA → copy deck check → 43 prototype tests → port → 36 theme tests → screenshots → the story page: build, port, 24 tests
npm run slides         # re-render the square gallery slides after a change to their words, prices or photos
```

Open `site/index.html` in a browser for the prototype. `shots/` holds the screenshots (gitignored).

## Pipeline

```
config/page.config.json ─┐
config/ingredients.json ─┼─► tools/build_sections.py ─► site/index.html ─► qa_check · test_page · shoot
site/sections/*.html ────┘                                    │
                                                              ▼
                                         tools/port_shopify.py ─► shopify/ (sections, snippets, layout, template, assets)
                                                              │
                                                              ▼
                              tools/render_shopify.mjs (LiquidJS mock of the store) ─► test_shopify

site/sections/*.html + config ─► tools/export_copy.py ─► docs/03-copy.md (the copy deck, generated)
assets/photo/src/*.jpg ─► tools/make_photos.py ─► assets/web/photo/*.webp (240 to 1600 px)

site/story/*.html + config ─► tools/build_sections.py --page story ─► site/story.html ─► test_story   (v10, docs/16)
                                    tools/port_story.py ─► shopify/sections/tcm-story.liquid, layout/tcm-story.liquid,
                                                           templates/page.tcm-story.json, assets/tcm-story.css and .js
```

`site/index.html`, everything in `shopify/` and `docs/03-copy.md` are **generated**. Edit `site/sections/`,
`site/page.css`, `site/page.js`, the config or the tools, then rebuild (`npm run copy` rewrites the deck).

## Tools

| Tool | npm | What it does |
| --- | --- | --- |
| `tools/build_sections.py` | `build` | Assembles `site/index.html` from `site/sections/` with a small mustache subset (`{key}` from the flattened config, `{{#list}}…{{/list}}` loops for packs, styles, herbs, ingredients). Toggled-off sections are left out, not hidden. Writes the public `NX_CONFIG` (packs, styles, prices, toggles). `--on narrator --out site/preview-founder.html` (`npm run build:preview`) and `--on doctor --out site/preview-doctor.html` (`npm run build:preview-doctor`) switch a real-only toggle on for a review build only; it refuses to write `site/index.html`. `<template data-toggle="x">` keeps its body when x is on, `<template data-toggle-off="x">` when x is off (step 6: the founder or the doctor), and they nest. `npm run build:preview-samples` (`--on certificates --on sample --on reviews_wall`) writes `site/preview-samples.html`: the v6 SAMPLE paperwork and reviews and the SAMPLE frames of the gallery |
| `tools/export_copy.py` | `copy`, `copy:check` | Writes `docs/03-copy.md` from the section files in page order: every heading, line, button, caption, table cell, FAQ answer and image alt, under the 20 step titles, with real-only and [VERIFY] blocks marked by their toggle. `--check` exits 1 when the deck is out of date (part of `npm run check`) |
| `tools/qa_check.py` | `qa` | Structure (20 steps in order, `data-section` ids), the two-CTA rule, banned words and claims (docs/08), the red-flag line in 10, 14 and 19, no em or en dashes, alt text, tokens only. Must report 0 errors |
| `tools/test_page.mjs` | `test` | 43 Playwright tests on the prototype (v10: step 6 is the problem and the root problem, no story index, the loop of four drawings; step 8 in order (the plaster, the SAMPLE testimonials, the eleven, how a gāoyào was always made, why it works, the hero, the doctors wall, the video reviews); the offer cards show their free boxes and the gift ladder; the bold-led points; one SAMPLE badge style for reviews, photos, documents and the gallery frame, upright and small; v9: step 6 in nine acts in order with the story index, the act eyebrows, the founder's and the doctor's headlines, nineteen story pictures with their honesty tags, the loop, the three ways, the sayings and sources; the doctor sample's eleven stand-ins in story order and the filled version's eleven real photos; step 8 is answer, herbs, why. v7: the gallery is square with square thumbs at every width, a rail beside the image from 1024 px that scrolls itself; frame 2 of the samples build is the SAMPLE doctor): build and toggles, the step 6 doctor (a sample behind `toggles.doctor`: absent from the live build; in the review build his eleven stand-ins in story order, one or two per act, every one tagged "Sample photo · replace" with alt text saying it is an AI stand-in; with real facts and photos no sample, bracket or tag left; docs/14), the founder in step 6 (the live build: the nine acts with his headlines and Dramatization tags, no medical title, no dashes; his signature real-only), structure and the two CTAs, pack and style sync between steps 5 and 16, cart (prototype and Shopify), sticky bar per width, gallery (thumbnails, and the peel, press, wear frames: loaded after the page, never with reduced motion), FAQ, keyboard and focus, links, no horizontal scroll 360 to 1920, steps 1 to 5 above the fold, body text size (ledes and FAQ answers), rendered-text compliance, asset loading and first-screen weight (below-the-fold images Chrome fetches early are reported apart), axe WCAG 2.1 AA; v6: the gallery (thumbnails, arrows, swipe and keys, the strip follows, the page never jumps), the slides (square 1600 px masters, every line on the page, alt text = every word, no banned word, the offer slide matches the config), and the SAMPLE paperwork and reviews (only in the samples build: stamps, [brackets], the 21 CFR 207.77 line, a translated card) |
| `tools/make_slides.mjs` | `slides` | Renders the square gallery slides (`sl-*`, 1600 px) with Playwright from the page's own words, tokens, fonts and photos; fails on a missing image or font, text outside the safe area or over the picture, or text under 16 px. Writes `assets/photo/slides.json` (alt text = every word on the slide) and syncs it into the gallery. The offer slide reads its packs and prices from the config |
| `tools/shoot.mjs` | `shoot` | Full-page screenshots at 360, 390, 768, 1024 and 1440 into `shots/`, with an overflow and failed-request report. Served over local HTTP by `tools/serve.mjs`, so fonts load as online |
| `tools/shoot_sections.mjs` | | Review aid: the first screen as a visitor sees it, then one screenshot per step |
| `tools/port_shopify.py` | `port` | Ports the prototype to Shopify: `sections/tcm-NN-id.liquid` with `{% schema %}` (every copy line editable, defaults = docs/03), snippets (packs, styles, per-day, gallery), `layout/theme.tcm.liquid`, `templates/product.tcm.json`, `assets/tcm-page.css`, `assets/tcm-page.js`, `tcm-`-prefixed images and fonts, and `shopify-manifest.json`. A section's copy line gets an id from its own text (`t_` + 7 hex of SHA-1), so a re-port never moves text Zed edited in the theme editor onto another line; block fields stay positional slots (`b001`…) |
| `tools/render_shopify.mjs` | `render:shopify` | Renders the port with LiquidJS against a mock that mirrors the real product (2 styles × 3 book boxes, variant metafields). Flags: `--single-style`, `--style-prices id=a,b,c`, `--unavailable style:3-box`, `--images-only`, `--prices`, `--design-mode` (as the theme editor), `--founder-real` (step 6's signature: a test name, a photo chosen), `--doctor` (the doctor switch on, facts still in brackets), `--doctor-real` (test facts and all eleven photos chosen), `--doctor-blank KEY` (with `--doctor-real`, leave one field or photo empty), `--role unpublished` (theme.role; default main, the live theme), `--no-preview` (every "Preview theme only: show the SAMPLE parts" unticked). An unset photo picker is nil, as in Shopify. Output in `shopify/_preview/` (gitignored) |
| `tools/test_shopify.mjs` | `test:shopify` | 36 tests on the rendered theme (v10: on a preview theme the SAMPLE testimonials, doctors wall and video reviews in step 8 and the customer photos in step 18 match the prototype in order, text, shape and badge; the live theme renders none of them, no `<video>`, no `.mp4` and no `tcm-preview.css`; each video review is a theme asset under 600 KB; v9: the founder and doctor settings and the eleven doctor pickers live on `tcm-06-problem`, none on step 8; on the preview theme eleven stand-ins in step 6 in story order): picture parity (every step shows the prototype's pictures in order with the same alt text, a block with two photos keeps both; a `src` or `alt` only on an image); v7, the preview rule (on the live theme, role main, no SAMPLE part renders in six modes; with the box unticked none either; on an unpublished or development theme the doctor and his eleven stand-ins in step 6 (v9), the stamped paperwork and the review cards; every section that reads `tcm_preview` has the setting and decides it from `theme.role`); step 18 wrapped in its own guard with a review-app block; the step 6 doctor's guard (off by default, off with any [bracket] or any of the eleven photos missing, on in the theme editor; eleven named empty photo slots in the editor on the live theme; the real render with its alt text, order and no horizontal scroll), the founder's guard (off by default, off while a fact has [brackets] or no photo is chosen, shown in the theme editor, in place in step 6 with real facts, same order and Dramatization tags as the prototype), schema validity (incl. the 50-character limit on select values, and setting labels of 55 or fewer and help text of 230 or fewer characters: Shopify silently dropped an upload with 75-character labels and 289-character help text), stable copy ids, template order, every Liquid file parses, compliant defaults, text and layout parity with the prototype, prices from the variants, cart and no-JS form, sold-out packs, the style switch (re-pointing, one-option product, sticky title), toggles, live scarcity, gallery source and the Model tag, payment icons from the store's enabled methods, no card overlap and no horizontal scroll 360 to 1920, axe WCAG 2.1 AA; v6: the slides are theme assets, the offer slide shows only while the store sells its packs at its prices; v7: SAMPLE frames only inside `{%- if tcm_preview -%}`, and on a preview theme the doctor is frame 2 and the reviews slide sits before the offer |
| `tools/build_story.py` | `build:story` | v10: the story page (docs/16), built through `build_sections.py --page story` so both pages read one config: `site/story.html` (the founder) and `site/story-preview-doctor.html` (the doctor SAMPLE, never ported, not committed). A picture slot fills itself once its photo exists; the offer prose is computed from the config |
| `tools/port_story.py` | `port:story` | v10: ports the story to `sections/tcm-story.liquid` (every line a setting, every button to one `sales_url`, the honesty chips and the red-flag line fixed in code), `layout/tcm-story.liquid`, `templates/page.tcm-story.json`, `assets/tcm-story.css` and `.js`. Run after `port` (it adds its files to the manifest) |
| `tools/test_story.mjs` | `test:story` | v10: 24 tests on the story page and its port: no horizontal scroll 360 to 1440, body text sizes, every button to `story.sales_url` with the ad's parameters (never `?view=`), the sticky bar, head and robots, the offer from config, the doctor only in the SAMPLE build, schema limits, the rendered theme word for word |
| `tools/stamp_sample.py` | | v10: burns the one small SAMPLE badge (a deep indigo pill with a gold rule) into the bottom right corner of an AI stand-in. Every `sample-*` master is stamped from its raw; the raws stay out of the repo |
| `tools/make_photos.py` | | Turns the photography masters in `assets/photo/src/` into WebP at 240, 480, 800, 1200 and 1600 px (never wider than the master) with per-width quality (thumbnails lighter). `assets/photo/photos.json` lists each photo, its kind and whether it shows a person (Model label). The ingredient cards take `ing-{key}` from `config/ingredients.json` (`photo`). Needs Pillow |
| `tools/make_fonts.py` | | Self-hosts the fonts as WOFF2 (v4: Fraunces pinned at optical size 72 and SOFT 100, Figtree; latin and latin-ext), Chinese fonts subset to the glyphs the copy uses; writes `assets/fonts/fonts.css` and `fonts.json` and removes faces no longer used. The first-screen preloads follow `--font-display` and `--font-text` in `design/tokens.css`, so a font change needs no edit in the build or the port |
| `tools/make_web_assets.py` | | Turns the engraving and hero masters into transparent, single-ink WebP at web sizes (needs Pillow). Since v4 the engravings are archive (print and social), not on the page |
| `tools/raster_hero.mjs` | | Renders the step-1 packaging composition and the placement-map thumbnail to PNG (then `make_web_assets.py`) |

## Measured

| Check | Result |
| --- | --- |
| `qa_check.py` | 0 errors |
| Prototype tests | 43 / 43 pass (v10) |
| Story page tests | 24 / 24 pass (v10) |
| Theme tests | 36 / 36 pass (v10) |
| Lighthouse (prototype, served over HTTP) | v1: Performance 96 mobile, 99 desktop; Accessibility, Best practices, SEO 100. Not re-run since (photos added in v2 and v3) |
| First screen on a phone (2x) | v10: 782 KB over 28 files, fonts included, plus 74 KB below the fold fetched early (the remade hero photo takes `"soften": 0.8` in photos.json: 122 KB at 800 px, 143 KB without). v8: 765 KB over 29 files, fonts included, plus 74 KB below the fold fetched early. The v8 offer, kit, value stack, review wall and certificate viewer pushed it to 817 KB (budget 800); the 15 gallery thumbs now carry a 160 px file (`srcset` 160w/240w, `"thumb": true` in photos.json), which a phone at 2x and a desktop pick, and the CSS bundle is stripped of comments and spaces. v4: 621 KB over 19 files, fonts included, plus 66 KB below the fold fetched early (the lighter fonts saved 129 KB). v3: 750 KB over 21 files, fonts included (budget 800, checked by `test_page`); plus 100 KB of below-the-fold images Chrome fetches early. The hero preload now comes from `#gal-img` itself (v2 kept preloading the old hero) |
| Real storefront (unpublished theme preview) | v9 (10 Dec 2026, commit 4f4f2d3), same borrowed product: 20 sections, 0 Liquid errors, 123 of 123 images, no failed `tcm-` request at 1440 and 390; step 6 holds the nine acts `act-0` to `act-8` with their nine-link story index and Chinese eyebrows, the eleven SAMPLE doctor stand-ins in story order, the Chinese fonts loaded, no "FDA approved", no em or en dash, no horizontal scroll; "patch" only in the step 9 and 10 comparisons, never as the product's name; a contact sheet at 390 shows the plaster in its real cloud shape in acts 5, 7 and the final act. Step 6 is 15,866 px tall at 1440 and 20,756 px at 390. v8 (10 Dec 2026, commit 5f90f40), on the borrowed Crosswave product: HTTP 200 at 1440 and 390 (2x), 20 of 20 sections, 0 Liquid errors, 116 of 116 images, no failed `tcm-` request, 14 square gallery frames whose thumbs load the 160 px file, ten doctor images, the step 6 anatomical plate, the word gāoyào, the Welcome Kit (4 tiles), 4 SAMPLE certificates, 12 SAMPLE reviews, 3 video slots, 18 FAQs, the sticky bar "Claim my offer", no "FDA approved", no cure, heal, permanent or detox, no em or en dash, no horizontal scroll. The cards show the Crosswave variants (1 kit $89 / 2 kits $134 / 3 kits $178): the plaster product is not on the Online Store. The 8f doctor sample (10 Dec 2026, commit 2faca2c): HTTP 200 at 390 and 1440, 19 of 19 visible sections, 0 Liquid errors, 65 of 65 images, no failed `tcm-` request, the founder's story still showing, no doctor text and no brackets in 8f, no horizontal scroll. v5, the story told the old Chinese way (10 Dec 2026, commit 21c71eb): HTTP 200 at 390 and 1440, 19 of 19 visible sections, 0 Liquid errors, 65 of 65 images (11 of 11 paintings), no failed `tcm-` request, the hero visible with no name and no medical title, the signature hidden, no horizontal scroll. With the visible-hero 8e (10 Dec 2026, commit 6b857c8): HTTP 200 at 390 and 1440, 19 of 19 visible sections, 0 Liquid errors, 54 of 54 images, no failed request, the new 8e styles loaded and the founder chapter correctly hidden. With 8e (10 Dec 2026, commit bcf1586): HTTP 200 at 390 and 1440, 19 of 19 visible sections, 0 Liquid errors, 54 of 54 images, the 8e styles loaded and the founder chapter correctly hidden (switch off, facts in brackets). v3, 10 Dec 2026: HTTP 200 at 390 and 1440, 19 of 19 visible sections, 0 Liquid errors, 54 of 54 images loaded after a full scroll, no failed `tcm-` request, the peel, press, wear loop running (`is-ready`), no horizontal scroll. The two console errors are Shopify's own (the shop.app frame policy and a 403 outside `tcm-` files) |

Lighthouse: `CHROME_PATH=/opt/pw-browsers/chromium npx lighthouse http://localhost:8080/site/ --chrome-flags="--headless --no-sandbox"`
(add `--preset=desktop` for desktop).

## Shopify: the exact state

Store `rjwgcf-2h.myshopify.com` (norolax.com).

| What | Value |
| --- | --- |
| Theme | **169965224155** "NX TCM sales page (Zed publishes)", role **UNPUBLISHED**, a duplicate of the live theme. v9 (commit 4f4f2d3, 10 Dec 2026) uploaded 62 files (25 new, 37 changed) after an md5 check that the 63 text and overwritten files on the theme still matched the v8 upload (0 mismatches): the re-subset Chinese fonts (`29d269`), `tcm-page.css`, the sections `tcm-06-problem` (the nine acts and the eleven doctor pickers), `tcm-08-solution-mechanism`, `tcm-header`, `tcm-footer`, the story stills `st-*` and `pb-back`, the re-made real-shape photos and the two new stand-ins `sample-dr-roots` and `sample-dr-home`, then the template last; all 62 md5-checked against the repo after upload (0 mismatches). The obsolete fonts `tcm-font-…-a6f9ea.woff2` (2) and photos `tcm-photo-pt-gather-*` (4) are still on the theme, unused, waiting for Zed's yes to delete. v8 (commit 5f90f40, 10 Dec 2026) uploaded 134 files after checking that the 30 Liquid, CSS, JS, logo and template files on the theme still matched the v7 upload: 112 photos (the Chinese-American doctor stand-ins `sample-dr-*`, eight review photos `sample-rv-*`, four certificate images `sample-cert-*`, the four gifts `gift-*`, the root-problem plate `pb-back`, the 160 px gallery thumbs, the re-rendered offer and reviews slides), `tcm-page.css`, `tcm-page.js`, all 18 sections, the snippets `tcm-gallery`, `tcm-packs` and the new `tcm-gifts`, then the template last; all 134 checked by md5. v8 retired 9 files (`nx-box-trio-480` and `-800`, every size of `pt-problem`, `sample-dr-study`): **106 unused `tcm-` files** on the theme now, every one confirmed present by name and referenced by nothing (the 97 below plus those 9). v7 (commits 5e6dffd and a773b71, 10 Dec 2026) uploaded 66 files (56 photos, 54 of them new: the before/after pairs, the people wearing it, the doctor stand-ins `sample-dr-*`, the reviews slide `sl-reviews`; 10 changed: sections 01-05, 08, 11, 12, 14 and 18, the gallery snippet, `tcm-page.css`, `tcm-page.js`, the template), then the port fix (9 files: the four other "after" photos of step 11, sections 08, 09, 11 and 14, the template), after checking that every Liquid file and the template on the theme still matched our last upload; each file checked by md5. Live check of the preview at 1440 and 390: 20 of 20 sections (step 18 shows on the preview theme), 0 Liquid errors, 102 of 102 images, the gallery and its thumbs square, 14 frames with the doctor as frame 2, nine doctor photos, step 11 five pairs each with its own "after", step 14 five shots, six SAMPLE reviews, three video slots, the SAMPLE paperwork, no "FDA approved", no horizontal scroll: `theme.role` works on the real store. On the live theme none of the SAMPLE parts render (tested with role main). `nx-box-trio-480` and `-800` are used again; `nx-ba-desk-after-240` and `-800` (uploaded, then dropped by the fix) are not: still 97 unused `tcm-` files. v6 (commit c4cfbaf, 10 Dec 2026, then the three-card fix to `tcm-page.css`) uploaded the 78 files it added or changed (54 new: every size of `nx-bundle-1` to `6` and of the six live slides `sl-*`; 24 changed: 18 sections, 3 snippets, the layout, `tcm-page.css`, `tcm-page.js`) after checking that the Liquid files and the template on the theme still matched our last upload; each upload checked by md5; the template is unchanged and no sample file is on the theme. Live check at 1440 and 390: 19 of 19 sections, 0 Liquid errors, 76 of 76 images, 10 gallery frames (the offer slide stays hidden while the store's variants are not the v6 packs), arrows and counter work, no SAMPLE text, no horizontal scroll. The three `nx-box-trio` sizes are no longer used (97 unused `tcm-` files in all). Before it, all 164 files of `shopify-manifest.json` matched the repo, md5 checked file by file on 10 Dec 2026 after the 8f doctor sample (commit 2faca2c: `sections/tcm-08-solution-mechanism.liquid` and `assets/tcm-page.css` changed; the doctor's facts and seven photo pickers are in the section, switched off, and no sample photo is on the theme). Before it, v5 (commit 21c71eb, 10 Dec 2026) uploaded the 37 files it added or changed (32 new: the `pt-` painting sizes and two CJK subsets ending `a6f9ea`; 5 changed: sections `tcm-06`, `tcm-07`, `tcm-08`, `tcm-page.css`, `product.tcm.json`) after checking that the template on the theme still matched our last upload; live check at 1440 and 390: 19 of 19 sections, 0 Liquid errors, 65 of 65 images, the hero visible, the signature hidden. Before it, v4 (commit 420a55f, 10 Dec 2026) uploaded the 52 files it added or changed (31 new: the still-life photos, the 1200 px channel figure, Fraunces and Figtree, two CJK subsets; 21 changed: 13 sections, the layout, `tcm-page.css`, `product.tcm.json`, the new channel figure and route map) after checking that the template on the theme still matched our last upload; the other 101 are unchanged since commits 510eda4, bcf1586 and 6b857c8. Live preview check at 1440 and 390: 19 of 19 sections, 0 Liquid errors, 54 of 54 images, no horizontal scroll, Fraunces headings, founder chapter hidden. 94 older `tcm-` files are still on the theme and referenced by nothing: 21 that v5 replaced (CJK subsets ending `6c76f7`, every size of `ch-chart`, `ch-compress`, `ch-elder`, `ch-grind`, `ch-paste` and `nx-problem`), and 42 from v1 to 8e (v1 `tcm-hero-*`, `tcm-print-*`, `tcm-pattern-*`, `tcm-scene-*`, scene and day engravings; v2 herb engravings and CJK subsets ending `92c9af`; unused photo sizes) and 31 that v4 replaced (engraved objects, herbs and letter, the Cormorant, Source Serif and Plex fonts, CJK subsets ending `bf6bec`); all three lists are in docs/13. Delete them once Zed agrees. Nothing was written to the live theme |
| Product | **10463634850011** "Norolax Contour Patches for Lower Back, Neck & Shoulders", handle `norolax-contour-patches`, template suffix **`tcm`**, status ACTIVE but **not published to the Online Store**, inventory not tracked |
| Options | `Patch style`: Lower back, Neck or knee · `Pack`: 1 book box, 2 book boxes, 3 book boxes |
| Old draft | 10477961019611 "Norolax Herbal Back Plaster", DRAFT, made earlier in the build and no longer used. Safe to delete once Zed agrees |

Variants (prices are the kit defaults; compare-at is empty on purpose, the struck price is 1-box × n):

| Variant id | Title | SKU | Price |
| --- | --- | --- | --- |
| 51330422964443 | Lower back / 1 book box | NR-PATCH-LB-1BOX | $39 |
| 51330422997211 | Lower back / 2 book boxes | NR-PATCH-LB-2BOX | $69 |
| 51330423029979 | Lower back / 3 book boxes | NR-PATCH-LB-3BOX | $89 |
| 51330423062747 | Neck or knee / 1 book box | NR-PATCH-NK-1BOX | $39 |
| 51330423095515 | Neck or knee / 2 book boxes | NR-PATCH-NK-2BOX | $69 |
| 51330423128283 | Neck or knee / 3 book boxes | NR-PATCH-NK-3BOX | $89 |

**Proposed for v10, not applied (waiting for Zed's yes):** the page's offer needs these variants, per style
(the v8 proposal is withdrawn):

| Variant now | Becomes | Price | Metafields (`norolax`) |
| --- | --- | --- | --- |
| 1 book box, $39 | 1 book box (single, off the cards) | $39 | `hide_card` true, `boxes` 1, `plasters` 10 |
| 2 book boxes, $69 | 2 book boxes · Buy 1, Get 1 Free | $39 | `boxes` 2, `free_boxes` 1, `deal` "Buy 1, Get 1 Free", `plasters` 20 |
| 3 book boxes, $89 | 5 book boxes · Buy 3, Get 2 Free | $117 | `boxes` 5, `free_boxes` 2, `deal` "Buy 3, Get 2 Free", `plasters` 50, `pack_flag` "Recommended" |
| (new) | 8 book boxes · Buy 5, Get 3 Free | $195 | `boxes` 8, `free_boxes` 3, `deal` "Buy 5, Get 3 Free", `plasters` 80, `pack_flag` "Most plasters" |

Plus the product metafield `norolax.default_boxes` = 5 (the pack chosen on arrival) and four SKUs per style
(`NR-PATCH-*-1BOX`, `-2BOX`, `-5BOX`, `-8BOX`). **One plaster costs $1.95, $2.34 and $2.44** on the three cards: the
bigger packs cost more per plaster than Buy 1 Get 1. The page never claims otherwise, but Zed may want to re-price
before launch. Until the change the cards show the variants as they are ($39 / $69 / $89, no deal line), and the offer
slide in the gallery, whose prices are in the picture, stays hidden: the Liquid guard `tcm_offer_slide_ok` in
`snippets/tcm-gallery.liquid` shows it only while every pack of the config is on sale with that many boxes, that price
and that deal. The gifts (`snippets/tcm-gifts.liquid`) light from a variant's `boxes`: the ebook from 5 boxes, the ebook
and the Mystery gift at 8. They show only on the preview theme (`tcm_preview`) or once "Show the Welcome Kit" is
ticked, which needs the ebook and the mystery gift to exist first (a "worth" value only once Norolax sells each gift at
that price).

Variant metafields (namespace `norolax`), read by `snippets/tcm-packs.liquid` and `tcm-per-day.liquid`:
`plasters` (10, 20, 30: drives the per-day price), `pack_lines` (JSON list of card lines), `pack_flag` ("Our pick" on
the 2-box, "Best value" on the 3-box; see docs/13 §4.1). v6 adds `boxes` (book boxes in the pack, free ones
included: picks the bundle photo and the struck price), `free_boxes` (the +N FREE badge), `deal` (the card's
headline) and `hide_card` (sold, but off the cards). v8 adds the product metafield `default_boxes` (the pack chosen
on arrival; 0 or missing: the first card).

How the page reads the product:

- **Style switch** shows only when `product.options.size > 1`. Styles are `variants | map: 'option1' | uniq`; each card
  is the variant of the current style for that pack. Change a style and `tcm-page.js` re-points every card (variant
  id, price, per-day, struck price, sold-out) from `window.NX_SHOPIFY.styles`, written by the layout.
- **One-option product:** the switch disappears and the cards are the variants as they are.
- **Sold out:** a pack whose variant is unavailable is disabled; if it was selected, the first available pack is.
- **Add to cart** posts the variant id to `/cart/add` (native cart and checkout).
- **Gallery** (theme setting "Main gallery shows"): `art` (default, the kit photos: peel, press, wear in action, the
  still life of both shapes, the herbal layer close up, two model shots tagged Model) or `product` (the product's own
  media, no animation; any image whose alt text contains "Model" gets the Model tag). Keep `art` until the product
  media match the book-box offer.
- **Payment icons** under Add to cart are the store's own enabled methods (`shop.enabled_payment_types`), not a fixed list.

### Preview

The product is not on the Online Store, so its own URL is 404. Preview the page on a published product with the
alternate template:

`https://rjwgcf-2h.myshopify.com/products/norolax-crosswave-wireless-ifc-pain-relief-pods?view=tcm&preview_theme_id=169965224155`

That product has one option, so the style switch is (correctly) hidden there. The two-style path is covered by the
LiquidJS mock and `test_shopify`.

### Going live (Zed)

1. Settle the formula (docs/13 §0), then the copy proposals you want.
2. Publish product 10463634850011 to the Online Store. Rename it to match the page (docs/13 §0b).
3. Set a real shipping rate and a free-shipping rule for 2+ boxes, so the card lines are true.
4. Preview with `?preview_theme_id=169965224155` on the product URL, then publish the theme from Online Store → Themes.

### Re-porting after a change

```bash
npm run build && npm run qa && npm test && npm run port && npm run test:shopify
git commit … && git push            # the upload reads the files from GitHub
```

Upload: `themeFilesUpsert` on theme 169965224155 with each changed file as
`{filename, body:{type:URL, value:"https://raw.githubusercontent.com/Claude-rx/App/<commit>/norolax-tcm/norolax-tcm-sales-page/shopify/<path>"}}`
(`shopify/shopify-manifest.json` lists every file). The job is asynchronous: confirm with
`theme(id:…){files(filenames:[…]){nodes{filename checksumMd5}}}` against `md5sum shopify/<path>`.
**Never** target the MAIN theme and never call theme publish: Zed publishes.

## Known issues

| Issue | Where | Note |
| --- | --- | --- |
| Formula on the page ≠ formula in the store | docs/13 §0 | Blocker for launch. Needs the supplier's 成分 list |
| Live theme `snippets/price` line 116 throws "Computation results in '-Infinity'" on the product's default URL | live theme | Pre-existing, not ours; the tcm template does not use it |
| Cookie banner covers the sticky bar on first visit | storefront | Theme app banner; dismisses normally |
| `shop.app` CSP / 403 in the console | storefront | Shopify's own script, not the page |
| Logo SVG 77 KB, SVG text hardcoded | assets | Optimise once the logo is final |
| All photography is AI-made (Zed's choice, 8 Dec) | steps 1, 6 to 11, 13, 14, 16, 17, 19 | People are tagged Model, healer scenes Illustrative scene. Replace with real photos of the real box and plaster before launch, so the pictures match what ships. The step 16 box is a render of the packaging concept (real logo composited) |
| The journey acted by a model | the story page (v10; step 6 until v9) | One model plays the founder, face visible, tagged Dramatization · Model(s) with a disclosure line; never a doctor or a title. The founder's own portrait is real-only |
| The doctor is a sample | the story page and step 8e (v10; step 6 in v9) | v10: his journey lives on the story page (prototype only, `site/story-preview-doctor.html`), his short chapter in step 8e; the "used by [N] doctors in the USA" wall is a SAMPLE too (eight stand-ins; doctors of chiropractic and physical therapy count as doctors there), never "approved". Zed asked for a doctor hero built as a sample for the real doctor (10 Dec 2026). Behind `toggles.doctor` (off): bracketed facts and eleven AI stand-ins stamped SAMPLE (v9: one or two per act, in story order; v8 put the chapter in 8c and the herbs in 8d). Since v7 they show on the unpublished preview theme only (`tcm_preview`), never on the live theme. Goes live only with a real, licensed doctor, his photos and the paperwork in docs/14 |
| Step 11 shows model photos | step 11 | The kit asks for illustrated day scenarios, never bodies; v3 uses two model photos with an "illustrative, not customer results" line. Zed to confirm (docs/13) |
| The offer is not in the store yet | steps 5, 16, gallery, the story page | v10: Buy 1 Get 1 ($39, 2 boxes), Buy 3 Get 2 ($117, 5 boxes, the default), Buy 5 Get 3 ($195, 8 boxes): $1.95, $2.34 and $2.44 a plaster, the ebook from 5 boxes, the ebook and a Mystery gift at 8; the store still sells 1 / 2 / 3 boxes at $39 / $69 / $89. v8: the page sells Buy 1 Get 1 ($39), Buy 2 Get 2 ($78) and Buy 3 Get 3 Free ($117), $1.95 a plaster each, with the Welcome Kit; the store's variants are still 1 / 2 / 3 boxes at $39 / $69 / $89 and the product is not on the Online Store, so the preview borrows the Crosswave product. Proposed change above, waiting for Zed. Gift "worth" values need real prices |
| Paperwork and reviews are SAMPLE layouts | steps 8, 12, 18 | v10: SAMPLE proof in three places (testimonials and video reviews in step 8, the doctors wall, customer photos in step 18), each stand-in with the one small SAMPLE badge in its pixels and on the page, no sash. v8: four realistic certificate images (GMP, ISO, lab report, NDC listing) with a red SAMPLE stamp and a lightbox, and a review wall (4.8 from 1,284, filters, eight photo reviews, a 3-star) whose photos and words are AI stand-ins stamped as such; preview theme only, never copied from Amazon or Taobao (docs/08 v8). v6: bracketed fields, SAMPLE stamps, review build only. The theme shows the paperwork only when no number is bracketed (`tcm_certs_ok`) and the reviews only behind `toggles.reviews_wall`. No review is copied from Tmall or 1688 (docs/13 v6) |
| Before/after and people wearing it are models | steps 11, 14, gallery | v7: 16 Kie.ai photos, every person a model tagged Model, the step 11 caption "Illustrative scenes with models, not customer results". Never used as a review or testimonial photo. Real proof per docs/15: on 10 Dec 2026 the store has 4 orders in all, none for the plaster, and no review data |
| Photos: composites and close-to-real shapes | steps 1, 8, 11, 14, 18, 19, the story page | v10: 34 photos remade so the plaster is the real one. Where it shows, it is the real product cut-out composited at its real size (16) or re-rendered from the real product photos (6). Weak points: faint fill smudges on `fd-handover`, `fd-home`, `sample-rv-3`, `sample-rv-5` (maybe `nx-use-wear`, `sample-dr-apply`); re-rendered, close but not the exact cut-out: `nx-use-peel`, `nx-model-back`, `nx-model-nurse`, `nx-model-cafe`, `nx-model-kitchen` (a small nick on a notch), `nx-still-duo` (the roots look like ginseng, not notoginseng); the box art on `sample-rv-3` is copied from `nx-box-trio`; no "after" in step 11 shows the plaster (the image model refused every visible version); the knee photo is off the page (the leg looked wrong). The v10 people stand-ins: `sample-docus-3` has a garbled seal on the box, `sample-tm-2` and `-3` do not show the plaster, `sample-vid-3` has a seam, `sample-rvp-3` a bump, `sample-rvp-4` a fold. Real photos of the real plaster replace them all (docs/06 shot list) |
| Step 18 on the store | step 18 | v7: renders nothing on the live theme until "Show step 18: real, verified reviews only" is ticked; the review app's block goes in it (Add block > Apps). The SAMPLE cards and three video slots show on the preview theme only |
