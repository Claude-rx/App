# Housueioae Pet Tooth Cleaning Spray: branded sales page

A long-form sales page (hero plus 19 story sections) for **Housueioae Pet Tooth Cleaning Spray**. It was built natively in **Shrine Pro** (Shopify) as editor-friendly sections and blocks, with a standalone mobile-first HTML version produced from the same source.

| | |
|---|---|
| Store | `1trtar-qv.myshopify.com` |
| Product | `/products/clean-pet-oral-care-spray` (product 10453459697880) |
| **Live theme** | **Housueioae – carousel, kit + header**, `gid://shopify/OnlineStoreTheme/169194127576`. Published by the owner on 2026-12-06. Holds v3 (10-slide carousel, kit, sales header) |
| Template | `product.oral-care-spray`, **assigned to the product** (templateSuffix `oral-care-spray`), so the page is live at the product URL |
| **Ready to publish (v4)** | **Housueioae – v4 story, gifts + subscribe**, `gid://shopify/OnlineStoreTheme/169196323032`, unpublished. A copy of the live theme with v4: the full story order (problem → root problem → solution → why it works → benefits → before/after → how to use → us vs them → authority → facts → 20 reviews), free gifts and Subscribe & save in the hero picker, a 12-slide carousel, brand illustrations, no disclaimers. Preview: https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray?preview_theme_id=169196323032 |
| Older themes | Housueioae – buy-now buttons `169192325336`, Shrine + Housueioae sales page (preview) `169191014616` and Shrine 1.6.1 -clean `169094512856`, all unpublished |

## Find it in Shopify

- **Live page:** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray
- **Edit:** Online Store → Themes → current theme → **Customize**, then **Products → oral-care-spray** in the top page selector. Every section and block is editable there.

## What's here

```
build/content.py      single source of truth: every word, price, review, bonus and image
build/build.py        turns content.py into the three outputs below, plus the header group, logo and icon snippets
build/art.py          hand-drawn brand illustrations and icons (SVG): ingredients, root-cause steps, benefit icons
build/slides.py       composes and renders the 12 hero-carousel slides (1080 canvas -> 1620 px JPG)
build/visuals.py      renders the page images in the carousel style: ingredients, root cause, solution,
                      experts, formula facts, picker tiers, offer kits (real pack cutout, never an AI redraw)
build/bonuses.py      writes and renders the 4 bonus PDFs and their covers (see bonuses/README.md)
bonuses/              the 4 PDFs, covers, sources, and order-confirmation-snippet.liquid (bonus delivery)
logo/                 Housueioae logo, reverse logo and mark (SVG + PNG), made by tools/make_logo.py
theme/                every theme file we add (sections, blocks, snippets, CSS, template, header group)
  templates/product.oral-care-spray.json   pretty-printed here, minified on Shopify
  sections/hsx-header-group.json           the sales header group, used only by layout/hsx.liquid
  DEPLOYED.json       md5 of each file as it sits on the target theme (drift check)
  schemas/shrine.json snapshot of the Shrine schemas the hero uses (ids, range min/max/step, select options)
page/index.html       standalone mobile-first page with sticky add-to-cart (CTA → product URL)
COPY.md               the copy in reading order, 23 numbered parts (hero image to customer service)
OFFER.md              the Hormozi offer: three offers, the one built, bonus delivery, Kiss Test option
STRATEGY.md           avatar, promise, mechanism, proof plan, offer logic
ART-DIRECTION.md      look, real-pack pipeline, sticker-look reject rules, key prompts
art/kie-prompts.json  every Kie.ai generation (v1, v2, v4): exact prompt, settings, task id, file, used or rejected
CLAIMS-CHECKLIST.md   every claim with evidence; launch blockers; reviews flagged for legal
research/review-sources.csv   original text of the 20 category reviews (product, platform, stars, date, link)
tools/                theme recipe + image tools
tests/test_page.py    105 tests, 1,142 sub-checks: story order, prices, compliance (page, slides, PDFs, email),
                      no disclaimers, verbatim reviews, carousel, gifts strip, kit, email tiers, header, Shopify
                      validation, drift, and a Chromium run of page/index.html (Subscribe & save default, gifts per
                      tier, live per-day captions, mobile layout)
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
python3 build/slides.py PHOTO_DIRS PACK_RGBA OUT_DIR
```

```bash
python3 build/visuals.py PHOTO_DIR PACK_RGBA OUT_DIR
```

```bash
python3 build/bonuses.py
```

Edit copy only in `build/content.py`, then rebuild. The tests fail in each of these cases:
- the outputs are stale;
- a section, price or call to action goes missing;
- a banned claim appears, such as an invented rating, "vet recommended", cure/treat/prevent/dissolve, a fake guarantee or fake scarcity;
- a review quote stops being word for word (also enforced inside `build/slides.py` for slide 11);
- a slide, bonus PDF or the order email trips the same banned-claim scan, a bonus gets a dollar value, or the mystery bonus stops saying it's digital;
- the email snippet would send the wrong guides for an order;
- a template value would fail Shopify's validation: unknown setting, select value not in its options, or a range value outside min/max or **off its step** (Shopify refuses the whole template for one bad value);
- the local theme files no longer match what's deployed.

## Theme build

**Sections added**

| Section | Used for |
|---|---|
| `hsx-header` | Sales-page header (logo, two-line announcement, section nav, cart, Buy now), in `hsx-header-group.json` |
| `hsx-story` | Problem, root problem, solution, what the experts say, dream, why today |
| `hsx-ticker` | Ticker strip |
| `hsx-mechanism` | Why it works (the Tea + Ferment Daily Coat): 5 sourced steps, then 4 ingredient cards with brand illustrations |
| `hsx-benefits` | Benefits: 6 icon cards (icons from `snippets/hsx-icon.liquid`) |
| `hsx-compare` | Comparison table |
| `hsx-before-after` | Before / after |
| `hsx-proof` | Formula facts (true to the label: xylitol-free, no ethanol, paraben-free, 100 ml) |
| `hsx-steps` | How to use: lift, spray, praise, three different close-ups |
| `hsx-guarantee` | Our promise |
| `hsx-kit` | Free gifts: the No-Fight Fresh Breath Kit, 4 bonus covers by tier (one sealed mystery bonus) |
| `hsx-offer` | Offer cards |
| `hsx-reviews` | 20 verbatim category reviews; each card names the platform and the product reviewed |
| `hsx-faq` | FAQ, with FAQPage schema |
| `hsx-support` | Customer service |

All copy is in editable settings and blocks.

**Hero: `sections/hsx-main-product.liquid`.** It is generated *on the theme* from Shrine's `main-product.liquid` by `tools/make_main_product.sh`. The recipe reproduces the deployed file byte for byte (verified with md5).
- **Native Shrine blocks kept:** quantity-break picker, buy buttons, collapsible rows, sticky bar.
- **Added:** `hsx-pdp-intro`, `hsx-pdp-assurance` and **`hsx-pdp-gifts`** blocks, a 12-image gallery (`hsx-gallery`), and `hsx-one-time-default` (off, so the page opens on Subscribe & save).
- **`hsx-pdp-gifts`** sits under the routine picker: the 4 gift covers lock and unlock with the selected bottle count (1 → 1 gift, 3 → 3, 5 → 4), each picker caption's "$x.xx/day" is rewritten from the live price (Subscribe & save when ticked, one-time when not), and one line spells out the subscription ("3 bottles every 30 days for $47.98 … Skip or cancel anytime"). Prices come from Shopify (variant price and the selling-plan allocation), never from the block.

**Layout and header: `layout/hsx.liquid`.** Generated on the theme from `layout/theme.liquid` by `tools/make_hsx_layout.sh`: the only change is `{% sections 'header-group' %}` becoming `{% sections 'hsx-header-group' %}`. The template sets `"layout": "hsx"`, so only this page gets the sales header; the rest of the store keeps its own. The header is sticky (the announcement bar scrolls away, the logo row stays), its nav links scroll to the template sections, and it carries the hooks Shrine's cart drawer expects (`#cart-icon-bubble` inside `.header__icons`, with a `form[data-modal]`). That also fixes a JavaScript error the store's own header throws on every page.

## Hero carousel (12 slides)

Built to sell on its own: a shopper who only swipes the gallery sees the whole argument. Every slide is a new image; none repeats another or an older one.

| # | File | Job |
|---|---|---|
| 1 | `hsx-v4-slide-01-kissable-breath` | Promise: kissable breath in 10 seconds a day; the three key ingredients; no brush, no rinse, no fight |
| 2 | `hsx-v4-slide-02-kiss-distance` | Problem: holding your breath when they lean in |
| 3 | `hsx-v4-slide-03-root-problem` | Root problem: the film that forms after every meal, in four illustrated steps (AAHA, VCA) |
| 4 | `hsx-v4-slide-04-meet-the-spray` | Solution: the real pack and what it is |
| 5 | `hsx-v4-slide-05-why-it-works` | Why it works: the four ingredients as brand illustrations, formula facts, the Lodhia study |
| 6 | `hsx-v4-slide-06-benefits` | Six benefits |
| 7 | `hsx-v4-slide-07-how-to-use` | Lift. Spray. Praise. Three different close-ups |
| 8 | `hsx-v4-slide-08-before-after` | From flinch to lean-in |
| 9 | `hsx-v4-slide-09-compare` | Us vs them, our column first |
| 10 | `hsx-v4-slide-10-experts` | What AAHA, AVMA and VCA say about daily care |
| 11 | `hsx-v4-slide-11-reviews` | Three verbatim category reviews, each naming platform and product |
| 12 | `hsx-v4-slide-12-offer` | The offer: Subscribe & save prices per day, free bottles, gifts per tier |

Photos are Kie.ai scenes (art/kie-prompts.json); the product is always the real pack cutout. Alt text lives in `build/content.py` (`ALT["slide1"]`…).

## Bonuses and delivery

The offer (OFFER.md) adds the **No-Fight Fresh Breath Kit**: four digital PDFs in `bonuses/`, uploaded to Shopify Files. 1 bottle: the No-Fight Spray Method. 3 bottles: plus the 30-Day Kiss Test Tracker and the Vet-Visit Ready Card. 5 bottles: plus the sealed mystery bonus (The Reward Kitchen). No dollar values anywhere. The links reach buyers through `bonuses/order-confirmation-snippet.liquid`, which the owner pastes into two notification templates (OFFER.md, "Delivery").

**Store integrations to know about.** `snippets/buy-buttons.liquid` renders the store's own widgets:
- **`yx-sub-14dkw9`** is the subscription checkbox (`input[name="subscription_enabled"]`). It is pre-ticked by default and updates the quantity-break prices; the buy form then sends `selling_plan=8841035992`.
- The **yx app** also injects the payment panel (`.xy-custom-button-pannel`): **Pay with debit/credit card** (`#yx_checkout`), **Apple Pay** (`#btn-apple-pay`, Safari only) and **PayPal** (`#yx_paypal_checkout`). Each reads the routine selected in the hero form at click time and goes straight to checkout (`/a/s/checkout/…`). (`itcs-pay-buttons` is also rendered, but its container stays empty on this store.)

**Buy-now flow (no add-to-cart step).**
- The payment panel is the buy box: `hsx-pdp.css` hides Add to cart **only when `#yx_checkout` exists** (`:has()`), so if the app ever fails to load, Add to cart comes back.
- Brand styling: card button sunflower yellow with an ink border and lock icon (primary); Apple Pay stays black as Apple requires, with pill corners; PayPal uses its white style with an ink border, so it doesn't clash with the yellow.
- Sticky bar: **Buy now** scrolls to the routine picker (`scroll_#variant-selects-id`; Shrine's quantity-breaks div has no id, so `scroll_#quantity-breaks-id` does nothing).
- Offer cards (section 16): **Get …** selects that routine in the hero picker and brings the payment buttons into view (section setting *Card buttons*). Without the picker or the payment panel they fall back to a normal add to cart.

The hero therefore has no separate subscription block. **v4 opens on Subscribe & save** (the owner's brief): `hsx-one-time-default` (section setting "Start with one-time purchase selected") is off. Ticking it would untick the yx box once on load, through its own change event. Verified on the preview: the 3-bottle routine reaches checkout as "Pet Oral Care Spray - 3 bottles" at $47.98 on "Delivered every 30 Days or cancel anytime".

## Deploying changes

The only write path to the theme is the Shopify MCP `theme_bash`. Edits stay pending until `theme_commit`, and visitors see nothing until `theme_publish`.

1. Upload each changed file with a quoted heredoc (`cat > path <<'HSXEOF' … HSXEOF`).
2. Upload the template **minified**, exactly as `json.dumps(tpl, ensure_ascii=False, separators=(',', ':'))`, with no trailing newline.
3. Check `md5sum` on the theme against the local md5, then update `theme/DEPLOYED.json` (the drift test checks it).
4. Run `theme_commit`.
5. Run `theme_publish` only with the owner's explicit approval.

**Preview theme (unpublished) path.** Admin API theme-file writes are refused on the live theme, so a new version goes onto a `themeDuplicate` of it (check first that the live files still match DEPLOYED.json, so no editor change is lost). The copy is updated over GraphQL:
1. `stagedUploadsCreate` (`httpMethod: PUT`), then `curl -X PUT -H 'Content-Type: text/plain' --data-binary @file <signed url>`.
2. `themeFilesUpsert` with a `URL` body. Sections, snippets and CSS can go straight to their path.
3. **Templates:** upsert to `assets/<name>.txt` first, then `themeFilesCopy` into `templates/`. A URL upsert that fails validation finishes silently with no file and no error; `themeFilesCopy` returns the real validation messages.
4. Section groups (`sections/*.json`) go the same way as templates: staged asset, then `themeFilesCopy`.
5. Check `checksumMd5` on every file. Shopify re-serialises templates on save, so the template's checksum there differs from the uploaded bytes (both are in DEPLOYED.json).
6. Remove the staging assets afterwards with `theme_bash` `rm` and `theme_commit` (`themeFilesDelete` is blocked for this connection).
7. **`theme_bash` works on the snapshot it took on its first call.** Files written over GraphQL after that look stale inside it (v4: the template still showed v3 there while Shopify had v4). Only pending files are committed, so a stale copy is never pushed, but read the real file with `graphql_query` before relying on what `theme_bash` shows.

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

0. **This version (v4):** check the preview link above, then publish **Housueioae – v4 story, gifts + subscribe** (or ask Claude to, with a clear yes). Paste the bonus email snippet first (OFFER.md, "Delivery"), so the first buyers get their guides.

1. **Clean the default template.** The store's current product page already shows invented "4.8/5" and "2,700+ sold" figures, and the preview theme inherited them. The live theme also has saved, unpublished edits from before this work:
   - `templates/product.json` hardcodes invented star ratings and "sold" counts on about 20 products;
   - `snippets/oral-spray-pdp.liquid` is also changed.

   `theme_publish` would push those live too. Strip or revert them first (CLAIMS-CHECKLIST B1).
2. **Legal review of the category reviews** (CLAIMS-CHECKLIST B2).
3. ~~Publish a theme~~ **Done 2026-12-06** (the owner published the preview theme).
4. ~~Assign the template~~ **Done 2026-12-06** (`templateSuffix` = `oral-care-spray`).
5. **Fix the selling plan** (more pressing now the page opens on Subscribe & save):
   - today one plan covers every variant, so a 3- or 5-bottle subscription ships 3 or 5 bottles **every 30 days**. The page says exactly that, so it is honest, but the better offer is one delivery per bottle-month: give the 3-bottle routine a 90-day interval and the 5-bottle one 150 days (or restrict Subscribe & save to 1 bottle);
   - add `defaultOpen:false` to its description so other pages stop pre-ticking it;
   - enable self-serve cancellation.
6. **Compare-at prices:** substantiate them or remove them.
7. **Supplier facts:** confirm pump output, so the "about a month per bottle" claim is right, and get safe-if-swallowed documentation.

## Sources used on the page

- [AVMA: Pet dental care](https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care)
- [AAHA: Healthy mouth, healthy pet](https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/)
- [2019 AAHA Dental Care Guidelines for Dogs and Cats (PDF)](https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf)
