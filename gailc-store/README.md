# gailc-store

Working repo for the GAILC Pet store overhaul (gailcpet.com, `tqb0nn-fy.myshopify.com`).

**Build theme:** `GAILC Brand v3 (build) — 2026-12-12`, unpublished, ID `187795144781`. Preview: https://gailcpet.com/?preview_theme_id=187795144781
**Live theme since 12 Dec 2026 about 04:58 UTC:** `GAILC Brand v2 (build) — 2026-12-11`, ID `187774828621` (published in the Shopify admin, not by this job; see `docs/DECISIONS.md` D-25 and D-39). This job never writes to it.
**Style guide:** https://gailcpet.com/?preview_theme_id=187795144781&view=gailc-style-guide
**Product list:** `docs/PRODUCTS.md`.
**Status and next steps:** `docs/PROGRESS.md`.

## Layout

| Folder | What is in it |
|---|---|
| `brand/` | `tokens.json` (single source of truth), `CONTRAST.md`, `fonts/`, `logo/` (SVG, PNG, favicon, OG, checkout, `logo-sheet.png`), `icons.json` |
| `theme/` | **Overlay only**: the files this job adds to or changes in the Shopify theme. The rest of the theme stays in Shopify |
| `products/<handle>/` | `persona.md` and `copy-deck.md` (the 20 sections) per product. `scripts/build_sales_page.py` compiles the deck into `theme/templates/product.<handle>.json`. `products/_snapshot/` is the export of every description and metafield taken before any change |
| `scripts/` | Build and QA tools, listed below |
| `qa/` | `baseline/` (Lighthouse and claims scans of the live store), then one folder per page touched |
| `docs/` | `AUDIT`, `SOURCE_INVENTORY`, `DECISIONS`, `PROGRESS`, `LAUNCH_TODO`, `INSPIRATION` |

## Rules that do not bend

1. **Nothing goes to the live theme.** All work lands on the unpublished build theme. Publishing is Zed's decision. Before every push the theme's role is read back; a push only goes to a theme whose role is `UNPUBLISHED`.
2. **No prices, deletions, merges, app installs or third-party scripts without Zed's yes.**
3. **No secrets in the repo.** `.env` is git-ignored. Signed upload URLs are never committed.
4. **Missing facts become placeholders**, never guesses: `[CONFIRM: …]`, `[PROOF NEEDED: …]`, `[IMAGE NEEDED: …]`, `[REAL REVIEW NEEDED: …]`, `[LEGAL CHECK: …]`. They all go in `docs/LAUNCH_TODO.md`.
5. **Compliance comes first.** The banned list is Part 6 of the master prompt. Zero hits is the bar to ship.

## Changing the brand system

Edit `brand/tokens.json`, then rebuild. Never edit `gailc-tokens.css` by hand.

```bash
python3 scripts/build_tokens.py
```

That writes `theme/assets/gailc-tokens.css` and `brand/CONTRAST.md`. It fails if an allowed colour pair drops below its contrast target.

Other builders, only needed when their source changes:

```bash
python3 scripts/build_fonts.py "<brand kit>/04_Typography" <node_modules/@fontsource/noto-sans/files>
```

```bash
node scripts/build_logos.cjs "<brand kit>/02_Logos/SVG"
```

```bash
node scripts/build_icons.cjs <node_modules/lucide-static/icons>
```

```bash
python3 scripts/build_styleguide.py
```

```bash
node scripts/build_logo_sheet.cjs
```

Everything in the theme reads CSS variables named `--g-*`. Components are classes named `g-*` inside a `.g-scope` wrapper, so they cannot leak into the old Shrine styles. All sizes are px because the theme sets the root font size to 62.5%.

## Checking a page before it ships

Render a section locally (no Shopify needed):

```bash
node scripts/render_local.cjs gailc-style-guide qa/style-guide/index.html
```

Add `--main` to render as the published theme would, with placeholders hidden.

Screenshots at 390 and 1440 plus the automatic checks (horizontal scroll, broken images, `NaN`, `$0.00`, Liquid errors, fonts, console errors):

```bash
node scripts/shoot.cjs qa/style-guide/index.html qa/style-guide local
```

Accessibility (WCAG 2.2 AA, fails on serious or critical):

```bash
node scripts/axe.cjs qa/style-guide/index.html qa/style-guide/local-axe.json
```

Both tools also take a URL, so the same checks run against the theme preview. Cut a tall screenshot into pieces for review:

```bash
python3 scripts/slices.py qa/style-guide/preview-1440.png qa/style-guide/slices 2400 1 jpg
```

### Store-wide sweep and Lighthouse (theme preview)

```bash
node scripts/sweep.cjs 187795144781 qa/sweep-v3 home=/ dog=/products/gailc-dog-odor-spray
```

axe (WCAG 2.2 AA and best practice) at 390 and 1440, plus a scan of the visible text, alt text, meta tags and JSON-LD for banned words, `$0.00`, `NaN` and Liquid errors. Writes `sweep.json`; the console line per page is the summary.

```bash
scripts/lighthouse.sh qa/lighthouse-v3 home=/ dog=/products/gailc-dog-odor-spray
```

```bash
python3 scripts/lh_summary.py qa/lighthouse-v3
```

Full-page PNGs are large, so git ignores them (`qa/**/*-390.png`, `qa/**/*-1440.png`). The JPEG slices and the check results are committed. Re-run `shoot.cjs` to regenerate the full pages.

Claims scan of product data (reads `products/_snapshot/`):

```bash
python3 scripts/scan_products.py products/_snapshot/*.json
```

## Getting files into the theme

Files go to the unpublished theme through the Shopify Admin API mutation `themeFilesUpsert`, which only accepts unpublished themes. `scripts/stage_files.py` uploads local files to temporary staged-upload slots and prints the `files` argument for the mutation. The slot URLs are signed, expire after 7 days, and live outside the repo.

The connector's theme shell is used for **reading and searching only**. It works on its own snapshot and does not see files pushed through the API (see `DECISIONS.md` D-23).

## Editing copy without code (from Part 7 on)

Each sales page is a product template made of reusable GAILC sections. The words live in product metafields under the namespace `gailc_page`, one entry per page section. To change copy: Shopify admin → Products → the product → Metafields. To reorder, hide or restyle a section: Online Store → Themes → Customize → pick the product template. Prices, variants and stock are never typed into copy; the sections read them from the product.

The full editor guide is written when the first sales page is approved (Checkpoint 2).

## Sales pages (20 sections)

One product, one deck, one template:

1. Write `products/<handle>/persona.md` and `products/<handle>/copy-deck.md` (format: the long-sales-page skill, plus `<!-- @key value -->` directives documented at the top of `scripts/build_sales_page.py`).
2. Validate: `python3 <skill>/scripts/validate_copy.py products/<handle>/copy-deck.md` must end with `RESULT: PASS`.
3. Compile: `python3 scripts/build_sales_page.py products/<handle>/copy-deck.md` writes `theme/templates/product.<handle>.json`.
4. Push the template to the build theme and set the product's `templateSuffix` to its handle. The live theme has no such template, so it keeps showing the default product page until the build theme is published.
5. QA: `python3 scripts/qa_pages.py <theme_id> qa/build name=/products/<handle>` must list `sp=[01 … 20]` with no flags.

The eight section files `theme/sections/gailc-sp-*.liquid` are generated by `scripts/build_sp_sections.py`. Edit the generator, not the output.

Notes from the Mist Gun page (D-65 to D-70):

- `@asset` takes a theme file name; the builder adds `.webp` to a bare stem and stops if the file does not exist. A missing extension makes Shopify return its grey "No image" picture, which the broken-image check cannot see.
- `@review_products a, b, c` in section 18 shows those listings' reviews instead of the product's own; a quote that appears on two listings is shown once.
- Section 01 takes `@display_name`, `@pet_label` and `@hide_variants` (comma-separated words matched against variant titles) for a page that sells under a different name than its listing.
- A page can live on a listing before its template is assigned: `/products/<handle>?view=<suffix>`. The `gailc-links` target `mist-gun` points there.
- Theme images: `{% render 'gailc-asset', name: …, sizes: '…' %}` now outputs a CDN `srcset`. Pass `sizes` for anything that is not half the page wide.
