# Housueioae Pet Tooth Cleaning Spray: branded sales page

A long-form, 20-section sales page for **Housueioae Pet Tooth Cleaning Spray**. It was built natively in **Shrine Pro** (Shopify) as editor-friendly sections and blocks, with a standalone mobile-first HTML version produced from the same source.

| | |
|---|---|
| Store | `1trtar-qv.myshopify.com` |
| Product | `/products/clean-pet-oral-care-spray` (product 10453459697880) |
| **Live theme** | **Housueioae – buy-now buttons**, `gid://shopify/OnlineStoreTheme/169192325336`. Published by the owner on 2026-12-06. Holds the previous version of the page (commit `5f6da4c`) |
| Template | `product.oral-care-spray`, **assigned to the product** (templateSuffix `oral-care-spray`), so the page is live at the product URL |
| **Ready to publish** | **Housueioae – carousel, kit + header**, `gid://shopify/OnlineStoreTheme/169194127576`, unpublished. A copy of the live theme with this version: 10-slide carousel, sales-page header and logo, the No-Fight Fresh Breath Kit, the new mechanism. Preview: https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray?preview_theme_id=169194127576 |
| Older themes | Shrine + Housueioae sales page (preview) `169191014616` and Shrine 1.6.1 -clean `169094512856`, both unpublished |

## Find it in Shopify

- **Live page:** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray
- **Edit:** Online Store → Themes → current theme → **Customize**, then **Products → oral-care-spray** in the top page selector. Every section and block is editable there.

## What's here

```
build/content.py      single source of truth: every word, price, review, bonus and image
build/build.py        turns content.py into the three outputs below, plus the header group and logo snippet
build/slides.py       composes and renders the 10 hero-carousel slides (1080 canvas -> 1620 px JPG)
build/bonuses.py      writes and renders the 4 bonus PDFs and their covers (see bonuses/README.md)
bonuses/              the 4 PDFs, covers, sources, and order-confirmation-snippet.liquid (bonus delivery)
logo/                 Housueioae logo, reverse logo and mark (SVG + PNG), made by tools/make_logo.py
theme/                every theme file we add (sections, blocks, snippets, CSS, template, header group)
  templates/product.oral-care-spray.json   pretty-printed here, minified on Shopify
  sections/hsx-header-group.json           the sales header group, used only by layout/hsx.liquid
  DEPLOYED.json       md5 of each file as it sits on the target theme (drift check)
  schemas/shrine.json snapshot of the Shrine schemas the hero uses (ids, range min/max/step, select options)
page/index.html       standalone mobile-first page with sticky add-to-cart (CTA → product URL)
COPY.md               the 20-section copy in reading order (plus 15b, the kit)
OFFER.md              the Hormozi offer: three offers, the one built, bonus delivery, Kiss Test option
STRATEGY.md           avatar, promise, mechanism, proof plan, offer logic
ART-DIRECTION.md      look, real-pack pipeline, sticker-look reject rules, key prompts
art/kie-prompts.json  all 30 Kie.ai generations: exact prompt, settings, file, real-pack flag
CLAIMS-CHECKLIST.md   every claim with evidence; launch blockers; reviews flagged for legal
research/review-sources.csv   original text of the 10 category reviews
tools/                theme recipe + image tools
tests/test_page.py    79 tests, 838 sub-checks: structure, prices, compliance (page, slides, PDFs, email),
                      verbatim reviews, carousel, kit, email tiers, header, buy-now flow, Shopify validation, drift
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

The email-snippet tests need `pip install python-liquid`, the PDF scan needs `pypdf`; without them those tests skip.

Rebuild the carousel (needs the Kie photos and the official pack cutout; see art/kie-prompts.json) and the bonuses:

```bash
python3 build/slides.py PHOTO_DIR PACK_RGBA OUT_DIR
```

```bash
python3 build/bonuses.py
```

Edit copy only in `build/content.py`, then rebuild. The tests fail in each of these cases:
- the outputs are stale;
- a section, price or call to action goes missing;
- a banned claim appears, such as an invented rating, "vet recommended", cure/treat/prevent/dissolve, a fake guarantee or fake scarcity;
- a review quote stops being word for word (also enforced inside `build/slides.py` for slide 7);
- a slide, bonus PDF or the order email trips the same banned-claim scan, a bonus gets a dollar value, or the mystery bonus stops saying it's digital;
- the email snippet would send the wrong guides for an order;
- a template value would fail Shopify's validation: unknown setting, select value not in its options, or a range value outside min/max or **off its step** (Shopify refuses the whole template for one bad value);
- the local theme files no longer match what's deployed.

## Theme build

**Sections added**

| Section | Used for |
|---|---|
| `hsx-header` | Sales-page header (logo, two-line announcement, section nav, cart, Buy now), in `hsx-header-group.json` |
| `hsx-story` | Problem, film gap, vet, dream, scarcity |
| `hsx-ticker` | Ticker strip |
| `hsx-mechanism` | Solution mechanism: 5 numbered steps, then ingredient cards with photos |
| `hsx-compare` | Comparison table |
| `hsx-before-after` | Before / after |
| `hsx-proof` | Proof |
| `hsx-steps` | Usage steps |
| `hsx-guarantee` | Our promise |
| `hsx-kit` | 15b, the No-Fight Fresh Breath Kit: 4 bonus covers by tier (one sealed mystery bonus) |
| `hsx-offer` | Offer cards |
| `hsx-reviews` | Reviews |
| `hsx-faq` | FAQ, with FAQPage schema |
| `hsx-support` | Customer service |
| `hsx-disclaimer` | Footer disclaimer |

All copy is in editable settings and blocks.

**Hero: `sections/hsx-main-product.liquid`.** It is generated *on the theme* from Shrine's `main-product.liquid` by `tools/make_main_product.sh`. The recipe reproduces the deployed file byte for byte (verified with md5).
- **Native Shrine blocks kept:** quantity-break picker, buy buttons, collapsible rows, sticky bar.
- **Added:** `hsx-pdp-intro` and `hsx-pdp-assurance` blocks (with a free-bonus line), a 10-image gallery (`hsx-gallery`), and `hsx-one-time-default`.

**Layout and header: `layout/hsx.liquid`.** Generated on the theme from `layout/theme.liquid` by `tools/make_hsx_layout.sh`: the only change is `{% sections 'header-group' %}` becoming `{% sections 'hsx-header-group' %}`. The template sets `"layout": "hsx"`, so only this page gets the sales header; the rest of the store keeps its own. The header is sticky (the announcement bar scrolls away, the logo row stays), its nav links scroll to the template sections, and it carries the hooks Shrine's cart drawer expects (`#cart-icon-bubble` inside `.header__icons`, with a `form[data-modal]`). That also fixes a JavaScript error the store's own header throws on every page.

## Hero carousel (10 slides)

Built to sell on its own: a shopper who only swipes the gallery sees the whole argument. Every slide is a new image; none repeats another or an older one.

| # | File | Job |
|---|---|---|
| 1 | `hsx-slide-01-kissable-breath` | Promise: kissable breath in 10 seconds a day; the three ingredients; no brush, no rinse, no fight |
| 2 | `hsx-slide-02-kiss-distance` | Problem: holding your breath when they lean in |
| 3 | `hsx-slide-03-film-gap` | Cause: the Daily Film Gap, the soft film that forms after every meal and holds the smell |
| 4 | `hsx-slide-04-whats-inside` | Mechanism: green tea, Lactobacillus ferment, mint, with the real pack |
| 5 | `hsx-slide-05-lift-spray-praise` | How to use: lift, spray, praise, about 10 seconds at dinner; the free method for fussy dogs |
| 6 | `hsx-slide-06-compare` | Us vs them: the spray vs toothbrush, dental chews and water additives; none removes hard tartar |
| 7 | `hsx-slide-07-reviews` | Three verbatim category reviews, labelled as other brands' |
| 8 | `hsx-slide-08-vets-agree` | What AAHA and AVMA say about daily care, and where the spray fits |
| 9 | `hsx-slide-09-what-to-expect` | Honest timeline, including what no spray can do |
| 10 | `hsx-slide-10-kit` | The offer: tiers and the free kit, digital bonuses stated |

Photos are Kie.ai scenes (art/kie-prompts.json); the product is always the real pack cutout. Alt text lives in `build/content.py` (`ALT["slide1"]`…).

## Bonuses and delivery

The offer (OFFER.md) adds the **No-Fight Fresh Breath Kit**: four digital PDFs in `bonuses/`, uploaded to Shopify Files. 1 bottle: the No-Fight Spray Method. 3 bottles: plus the 30-Day Kiss Test Tracker and the Vet-Visit Ready Card. 5 bottles: plus the sealed mystery bonus (The Reward Kitchen). No dollar values anywhere. The links reach buyers through `bonuses/order-confirmation-snippet.liquid`, which the owner pastes into two notification templates (OFFER.md, "Delivery").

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
3. Check `md5sum` on the theme against the local md5, then update `theme/DEPLOYED.json` (the drift test checks it).
4. Run `theme_commit`.
5. Run `theme_publish` only with the owner's explicit approval.

**Preview theme (unpublished) path.** `theme_bash` can't see files written through the Admin API on a duplicated theme, so the preview theme is updated over GraphQL:
1. `stagedUploadsCreate` (`httpMethod: PUT`), then `curl -X PUT -H 'Content-Type: text/plain' --data-binary @file <signed url>`.
2. `themeFilesUpsert` with a `URL` body. Sections, snippets and CSS can go straight to their path.
3. **Templates:** upsert to `assets/<name>.txt` first, then `themeFilesCopy` into `templates/`. A URL upsert that fails validation finishes silently with no file and no error; `themeFilesCopy` returns the real validation messages.
4. Section groups (`sections/*.json`) go the same way as templates: staged asset, then `themeFilesCopy`.
5. Check `checksumMd5` on every file. Shopify re-serialises templates on save, so the template's checksum there differs from the uploaded bytes (both are in DEPLOYED.json).
6. Remove the staging assets afterwards. `themeFilesDelete` is blocked for this connection, and `theme_bash` can't see GraphQL-written files, so write the same path with `theme_bash`, commit, then `rm` it and commit again.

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

0. **This version:** check the preview link above, then publish **Housueioae – carousel, kit + header** (or ask Claude to, with a clear yes). Paste the bonus email snippet first (OFFER.md, "Delivery"), so the first buyers get their guides.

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
