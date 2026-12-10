# 11 · Build plan: prototype, then Shopify

## Phase 1 · static prototype (`site/`)

```
site/
  index.html            assembled by tools/build_sections.py (do not edit by hand)
  page.css              your page styles; imports ../design/tokens.css and ../design/components.css first
  page.js               pack selector, sticky bar, tabs, FAQ, gallery (vanilla, no framework)
  sections/
    00-header.html              announcement bar + header (not one of the 20 steps)
    01-05-first-screen.html     steps 1 to 5 inside the framed first-screen wrapper
    06-problem.html
    ... one file per step, ids from docs/02 ...
    20-customer-service.html
    99-footer.html              footer + sticky bar markup
  assets -> ../assets   (symlink or copy)
```

- Each step has one root element with `data-section="NN-id"` and an `id` for anchors (steps 1 to 5 are children of the first-screen wrapper).
- Fill `{placeholders}` from `config/page.config.json` at build time (`tools/build_sections.py` does simple `{key}` replacement from the flattened config; arrays like packs and ingredients are rendered by small template loops you add there or in `page.js`).
- Sections hidden by `toggles` are left out of the build entirely (not hidden with CSS).
- Run: `python3 tools/build_sections.py && python3 tools/qa_check.py site/index.html && node tools/shoot.mjs site/index.html`.

### Behaviour to implement

**Pack selector:** three radio cards in step 5, mirrored in step 16; 2-box preselected; both stay in sync; the Add to cart label and the sticky price update with the selection; keyboard and screen-reader friendly.

**Step 17 live inventory (Shopify):** `{{ product.selected_or_first_available_variant.inventory_quantity }}` shown only when below `scarcity.threshold` and `scarcity.mode` is `live_inventory`.

**Add to cart (prototype):** a real `<button>`; in the prototype it logs the selected pack. In Shopify it posts to `/cart/add` with the variant id and goes to the cart or checkout (native checkout only).

**Sticky bar:** hidden until the buy box has scrolled out of view (IntersectionObserver on the Add to cart button). Hidden again while the Add to cart button is on screen. Button scrolls to the buy box and focuses the selected pack. Respect `env(safe-area-inset-bottom)`. Add `padding-bottom` to `body` equal to the bar height while it shows.

**Gallery:** main image + a scrolling strip of thumbnails; swipe on touch screens, arrows on hover, arrow keys on the thumbnails, a counter; the strip follows the choice and the page never jumps; first image `fetchpriority="high"`, others lazy. v6: square slides (`sl-*`, `npm run slides`) sit between the in-action shot and the still life; the offer slide shows on Shopify only while the store's variants match its packs and prices (`tcm_offer_slide_ok`); SAMPLE frames only in the samples build.

**Tabs (buy box):** tabs on desktop, accordion on mobile, or accordion everywhere.

**FAQ:** `<details>`; first open.

**Calligraphy texture:** apply the SVG filter from `assets/print/print-filter.svg` (`filter:url(#printText)`) to the 千年苗医 / 万年苗药 block in step 13 only.

**Hero video (step 1):** `<video autoplay muted loop playsinline poster>` with MP4 and WebM, under 1.5 MB; if `toggles.hero_video` is false, render the packaging composition instead.

### Performance budget

- LCP element: the first gallery image (WebP, under 120 KB at 1080 px wide). Preload it.
- Total page weight under 2.5 MB on mobile first view; herbs as 800 px WebP (display them at 160 to 300 px); lazy-load below the fold.
- Fonts: preconnect to Google Fonts in the prototype; in production self-host WOFF2 (latin subsets; for Noto Serif SC and Ma Shan Zheng subset to the glyphs used: collect every Chinese character in the copy and subset with `pyftsubset`).
- No third-party scripts in the prototype.

## Phase 2 · Shopify (norolax.com)

1. **Never write to the live (MAIN) theme.** Duplicate the live theme (`themeDuplicate`), work on the copy, give Zed the preview link; Zed publishes.
2. Create the product "Norolax Herbal Back Plaster" (handle from config) with three variants (1, 2, 3 boxes) or one variant plus quantity-based discounts, as Zed decides. Native checkout only.
3. Port each section to `sections/tcm-NN-id.liquid` with a `{% schema %}`: text fields for every copy line, image pickers for photos, and blocks for repeatable items (checks, cards, FAQ items, packs, timeline stops). Default values = the copy in docs/03, so the page renders correctly on first install.
4. `templates/product.tcm.json` lists the sections in the 20-step order (steps 1 to 5 can be one section `tcm-01-05-first-screen`; real-only blocks present but disabled).
5. One stylesheet `assets/tcm-page.css` (tokens + components + page), loaded only when `template.suffix == 'tcm'`. One script `assets/tcm-page.js`, `defer`.
6. Upload images to `assets/` with a `tcm-` prefix (or Shopify Files for large photos) and use `asset_url` / `image_url` with width parameters and `srcset`.
7. Keep Liquid output escaped; no inline styles with raw hex (use tokens).
8. Verify on the preview at 390 and 1440: no Liquid errors, no horizontal scroll, add to cart works for all three packs, the cart shows the right totals, the sticky bar behaves, checkout opens.
9. **SAMPLE parts on the preview theme only (v7).** Every section with a SAMPLE part (1 to 5: frame 2 of the gallery and the reviews slide; 8: the doctor; 12: the paperwork; 18: the reviews and video slots) sets `tcm_preview` from `theme.role`: true only on an `unpublished` or `development` theme with the section's "Preview theme only: show the SAMPLE parts" ticked (default). On the live theme (`main`) it is false whatever is ticked, so publishing the theme switches every SAMPLE part off by itself; if `theme.role` were ever missing, it is false too. `node tools/render_shopify.mjs --role unpublished` renders the preview; `--no-preview` unticks the box. Step 18 guards itself the same way: on the live theme it renders nothing until "Show step 18: real, verified reviews only" is ticked, and its real reviews come from the review app's block (Add block > Apps; docs/15).

Shopify theme notes from earlier Norolax builds: the store runs a Shrine Pro theme; previous custom PDPs used `sections/ss-*.liquid` and `templates/product.ss.json` successfully; a product template has a 25-section limit (the 20 steps fit as 16 sections when steps 1 to 5 are one section; keep the sticky bar inside an existing section file).
