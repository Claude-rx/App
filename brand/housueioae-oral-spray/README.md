# Housueioae Pet Tooth Cleaning Spray: branded sales page

A long-form, 20-section sales page for **Housueioae Pet Tooth Cleaning Spray**. It was built natively in **Shrine Pro** (Shopify) as editor-friendly sections and blocks, with a standalone mobile-first HTML version produced from the same source.

| | |
|---|---|
| Store | `1trtar-qv.myshopify.com` |
| Product | `/products/clean-pet-oral-care-spray` (product 10453459697880) |
| Theme | Shrine 1.6.1 -clean, `gid://shopify/OnlineStoreTheme/169094512856` (live theme) |
| Template | `product.oral-care-spray`. Open it with `?view=oral-care-spray`, or assign it to the product. |
| Theme state | Saved as commit `b2ab2f3b92a17ffb699fa89ac76e52c6146d3264`, **not published** (see Launch below) |

## What's here

```
build/content.py      single source of truth: every word, price, review and image
build/build.py        turns content.py into the three outputs below
theme/                every theme file we add (sections, blocks, snippets, CSS, template)
  templates/product.oral-care-spray.json   pretty-printed here, minified on Shopify
  DEPLOYED.json       md5 of each file as it sits on the theme (drift check)
page/index.html       standalone mobile-first page with sticky add-to-cart (CTA → product URL)
COPY.md               the 20-section copy in reading order
STRATEGY.md           avatar, promise, mechanism, proof plan, offer logic
ART-DIRECTION.md      look, real-pack pipeline, sticker-look reject rules, key prompts
art/kie-prompts.json  all 30 Kie.ai generations: exact prompt, settings, file, real-pack flag
CLAIMS-CHECKLIST.md   every claim with evidence; launch blockers; reviews flagged for legal
research/review-sources.csv   original text of the 10 category reviews
tools/                theme recipe + image tools
tests/test_page.py    43 checks (structure, prices, compliance, verbatim reviews, drift)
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
- **Native Shrine blocks kept:** quantity-break picker, buy buttons, collapsible rows, sticky add-to-cart.
- **Added:** `hsx-pdp-intro` and `hsx-pdp-assurance` blocks, an 8-image gallery (`hsx-gallery`), and `hsx-one-time-default`.

**Store integrations to know about.** `snippets/buy-buttons.liquid` renders the store's own widgets:
- **`yx-sub-14dkw9`** is the subscription checkbox. It is pre-ticked by default and updates the quantity-break prices.
- **`itcs-pay-buttons`** renders the PayPal and card buttons.

The hero therefore has no separate subscription block. `hsx-one-time-default` (section setting "Start with one-time purchase selected", on by default) unticks the yx box once on load, through its own change event.

## Deploying changes

The only write path to the theme is the Shopify MCP `theme_bash`. Edits stay pending until `theme_commit`, and visitors see nothing until `theme_publish`.

1. Upload each changed file with a quoted heredoc (`cat > path <<'HSXEOF' … HSXEOF`).
2. Upload the template **minified**, exactly as `json.dumps(tpl, ensure_ascii=False, separators=(',', ':'))`, with no trailing newline.
3. Check `md5sum` on the theme against the local md5, then update `theme/DEPLOYED.json`.
4. Run `theme_commit`.
5. Run `theme_publish` only with the owner's explicit approval.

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

1. **Clean the default template before publishing.** The live theme also has saved, unpublished edits from before this work:
   - `templates/product.json` hardcodes invented star ratings and "sold" counts on about 20 products;
   - `snippets/oral-spray-pdp.liquid` is also changed.

   `theme_publish` would push those live too. Strip or revert them first (CLAIMS-CHECKLIST B1).
2. **Legal review of the category reviews** (CLAIMS-CHECKLIST B2).
3. **Publish the theme.**
4. **Assign the template:** set the product's `templateSuffix` to `oral-care-spray`, so the page shows without `?view=`.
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
