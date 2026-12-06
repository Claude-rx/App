# Housueioae Pet Tooth Cleaning Spray: branded sales page

A long-form, 20-section sales page for **Housueioae Pet Tooth Cleaning Spray**. It was built natively in **Shrine Pro** (Shopify) as editor-friendly sections and blocks, with a standalone mobile-first HTML version produced from the same source.

| | |
|---|---|
| Store | `1trtar-qv.myshopify.com` |
| Product | `/products/clean-pet-oral-care-spray` (product 10453459697880) |
| **Live theme** | **Shrine + Housueioae sales page (preview)**, `gid://shopify/OnlineStoreTheme/169191014616`. Published by the owner on 2026-12-06 |
| Template | `product.oral-care-spray`, **assigned to the product** (templateSuffix `oral-care-spray`), so the page is live at the product URL |
| **Ready to publish** | **Housueioae – buy-now buttons**, `gid://shopify/OnlineStoreTheme/169192325336`, unpublished. A copy of the live theme with the buy-now buy box (below). Preview: https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray?preview_theme_id=169192325336 |
| Previous theme | Shrine 1.6.1 -clean, `gid://shopify/OnlineStoreTheme/169094512856`, now unpublished. It holds the same page as saved commit `8699d4eda9d10e983d2f0719f73f8e70c5d3a541` |

## Find it in Shopify

- **Live page:** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray
- **Edit:** Online Store → Themes → current theme → **Customize**, then **Products → oral-care-spray** in the top page selector. Every section and block is editable there.

## What's here

```
build/content.py      single source of truth: every word, price, review and image
build/build.py        turns content.py into the three outputs below
theme/                every theme file we add (sections, blocks, snippets, CSS, template)
  templates/product.oral-care-spray.json   pretty-printed here, minified on Shopify
  DEPLOYED.json       md5 of each file as it sits on the theme (drift check), plus the preview theme
  schemas/shrine.json snapshot of the Shrine schemas the hero uses (ids, range min/max/step, select options)
page/index.html       standalone mobile-first page with sticky add-to-cart (CTA → product URL)
COPY.md               the 20-section copy in reading order
STRATEGY.md           avatar, promise, mechanism, proof plan, offer logic
ART-DIRECTION.md      look, real-pack pipeline, sticker-look reject rules, key prompts
art/kie-prompts.json  all 30 Kie.ai generations: exact prompt, settings, file, real-pack flag
CLAIMS-CHECKLIST.md   every claim with evidence; launch blockers; reviews flagged for legal
research/review-sources.csv   original text of the 10 category reviews
tools/                theme recipe + image tools
tests/test_page.py    54 checks (structure, prices, compliance, verbatim reviews, buy-now flow, Shopify validation, drift)
```

## Edit, build, test

```bash
cd brand/housueioae-oral-spray
```

```bash
python3 build/build.py
```

```bash
python3 -m unittest discover -s tests -v
```

Edit copy only in `build/content.py`, then rebuild. The tests fail in each of these cases:
- the outputs are stale;
- a section, price or call to action goes missing;
- a banned claim appears, such as an invented rating, "vet recommended", cure/treat/prevent/dissolve, a fake guarantee or fake scarcity;
- a review quote stops being word for word;
- a template value would fail Shopify's validation: unknown setting, select value not in its options, or a range value outside min/max or **off its step** (Shopify refuses the whole template for one bad value);
- the local theme files no longer match what's deployed.

## Theme build

**Sections added**

| Section | Used for |
|---|---|
| `hsx-story` | Problem, film gap, vet, dream, scarcity |
| `hsx-ticker` | Ticker strip |
| `hsx-mechanism` | Solution mechanism |
| `hsx-compare` | Comparison table |
| `hsx-before-after` | Before / after |
| `hsx-proof` | Proof |
| `hsx-steps` | Usage steps |
| `hsx-guarantee` | Our promise |
| `hsx-offer` | Offer cards |
| `hsx-reviews` | Reviews |
| `hsx-faq` | FAQ, with FAQPage schema |
| `hsx-support` | Customer service |
| `hsx-disclaimer` | Footer disclaimer |

All copy is in editable settings and blocks.

**Hero: `sections/hsx-main-product.liquid`.** It is generated *on the theme* from Shrine's `main-product.liquid` by `tools/make_main_product.sh`. The recipe reproduces the deployed file byte for byte (verified with md5).
- **Native Shrine blocks kept:** quantity-break picker, buy buttons, collapsible rows, sticky bar.
- **Added:** `hsx-pdp-intro` and `hsx-pdp-assurance` blocks, an 8-image gallery (`hsx-gallery`), and `hsx-one-time-default`.

**Store integrations to know about.** `snippets/buy-buttons.liquid` renders the store's own widgets:
- **`yx-sub-14dkw9`** is the subscription checkbox. It is pre-ticked by default and updates the quantity-break prices.
- The **yx app** also injects the payment panel (`.xy-custom-button-pannel`): **Pay with debit/credit card** (`#yx_checkout`), **Apple Pay** (`#btn-apple-pay`, Safari only) and **PayPal** (`#yx_paypal_checkout`). Each reads the routine selected in the hero form at click time and goes straight to checkout (`/a/s/checkout/…`). (`itcs-pay-buttons` is also rendered, but its container stays empty on this store.)

**Buy-now flow (no add-to-cart step).**
- The payment panel is the buy box: `hsx-pdp.css` hides Add to cart **only when `#yx_checkout` exists** (`:has()`), so if the app ever fails to load, Add to cart comes back.
- Brand styling: card button sunflower yellow with an ink border and lock icon (primary); Apple Pay stays black as Apple requires, with pill corners; PayPal uses its white style with an ink border, so it doesn't clash with the yellow.
- Sticky bar: **Buy now** scrolls to the routine picker (`scroll_#variant-selects-id`; Shrine's quantity-breaks div has no id, so `scroll_#quantity-breaks-id` does nothing).
- Offer cards (section 16): **Get …** selects that routine in the hero picker and brings the payment buttons into view (section setting *Card buttons*). Without the picker or the payment panel they fall back to a normal add to cart.

The hero therefore has no separate subscription block. `hsx-one-time-default` (section setting "Start with one-time purchase selected", on by default) unticks the yx box once on load, through its own change event.

## Deploying changes

The only write path to the theme is the Shopify MCP `theme_bash`. Edits stay pending until `theme_commit`, and visitors see nothing until `theme_publish`.

1. Upload each changed file with a quoted heredoc (`cat > path <<'HSXEOF' … HSXEOF`).
2. Upload the template **minified**, exactly as `json.dumps(tpl, ensure_ascii=False, separators=(',', ':'))`, with no trailing newline.
3. Check `md5sum` on the theme against the local md5, then update `theme/DEPLOYED.json`.
4. Run `theme_commit`.
5. Run `theme_publish` only with the owner's explicit approval.

**Preview theme (unpublished) path.** `theme_bash` can't see files written through the Admin API on a duplicated theme, so the preview theme is updated over GraphQL:
1. `stagedUploadsCreate` (`httpMethod: PUT`), then `curl -X PUT -H 'Content-Type: text/plain' --data-binary @file <signed url>`.
2. `themeFilesUpsert` with a `URL` body. Sections, snippets and CSS can go straight to their path.
3. **Templates:** upsert to `assets/<name>.txt` first, then `themeFilesCopy` into `templates/`. A URL upsert that fails validation finishes silently with no file and no error; `themeFilesCopy` returns the real validation messages.
4. Check `checksumMd5` on every file. Shopify re-serialises templates on save, so the template's checksum there differs from the uploaded bytes (both are in DEPLOYED.json).

**Sandbox notes**
- There is no python or node on the theme; only sed, awk and jq.
- `sed -f` with `c\` fails, so use awk line replacement.
- Shrine's base.css hides any empty `div` (`div:empty{display:none}`).
- Shrine's `.sticky-atc__image img` needs `:where()` selectors to avoid specificity fights.

**Images** live in Shopify Files as `hsx-*.jpg`. To add one:
1. Run `stagedUploadsCreate`.
2. Upload the file with `python3 -I tools/staged_upload.py targets.json file…`.
3. Run `fileCreate` with alt text.

See ART-DIRECTION.md for how to generate the image first.

## Launch: owner decisions needed

1. **Clean the default template.** The store's current product page already shows invented "4.8/5" and "2,700+ sold" figures, and the preview theme inherited them. The live theme also has saved, unpublished edits from before this work:
   - `templates/product.json` hardcodes invented star ratings and "sold" counts on about 20 products;
   - `snippets/oral-spray-pdp.liquid` is also changed.

   `theme_publish` would push those live too. Strip or revert them first (CLAIMS-CHECKLIST B1).
2. **Legal review of the category reviews** (CLAIMS-CHECKLIST B2).
3. ~~Publish a theme~~ **Done 2026-12-06** (the owner published the preview theme).
4. ~~Assign the template~~ **Done 2026-12-06** (`templateSuffix` = `oral-care-spray`).
5. **Fix the selling plan:**
   - restrict it to the 1-bottle variant (today a 5-bottle subscription ships 5 bottles every 30 days);
   - add `defaultOpen:false` to its description so other pages stop pre-ticking it;
   - enable self-serve cancellation.
6. **Compare-at prices:** substantiate them or remove them.
7. **Supplier facts:** confirm pump output, so the "about a month per bottle" claim is right, and get safe-if-swallowed documentation.

## Sources used on the page

- [AVMA: Pet dental care](https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care)
- [AAHA: Healthy mouth, healthy pet](https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/)
- [2019 AAHA Dental Care Guidelines for Dogs and Cats (PDF)](https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf)
