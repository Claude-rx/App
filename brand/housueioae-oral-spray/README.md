# Housueioae Pet Tooth Cleaning Spray: branded sales page

A long-form sales page (hero plus 19 story sections) for **Housueioae Pet Tooth Cleaning Spray**. It was built natively in **Shrine Pro** (Shopify) as editor-friendly sections and blocks, with a standalone mobile-first HTML version produced from the same source.

| | |
|---|---|
| Store | `1trtar-qv.myshopify.com` |
| Product | `/products/clean-pet-oral-care-spray` (product 10453459697880) |
| **Live theme** | **Housueioae – v8 signs, goal photos + paperwork**, `gid://shopify/OnlineStoreTheme/169231024344`. Published 2026-12-07 (found live at 09:13Z, published outside this repo's sessions). The sales page on it is the v8 page |
| Template | `product.oral-care-spray`, **assigned to the product** (templateSuffix `oral-care-spray`), so the page is live at the product URL |
| **v9 (ready, unpublished)** | **Housueioae – v9 guarantee, free shipping + cleanup**, `169233023192`, a copy of live v8 with the owner's v9 edits: the wording the owner listed is gone, a **90-day money-back guarantee** (refund, keep the bottle), **free shipping on every order**, the company block in the footer only, a star row that appears only with real reviews, and a yellow band that turns into a "featured in" logo band once real logos are added. **Preview:** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray?preview_theme_id=169233023192. Publishing waits for the owner's yes. See "Sales page v9" below |
| v8 (live) | `169231024344`: the Vet Guidance card, the 8 signs, the goal photos, the factory paperwork and the emotional copy. Live since 2026-12-07. See "Sales page v8" below |
| v5 | A copy of the v4 theme with: the brand footer, a laurel strip and laurel slide badge ("Xylitol-free formula"), a star rating that appears only once real reviews exist, a bigger ticker, Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free in the picker, real photos for the 5 science steps and the 4 ingredients, the vet photo back in the experts section, a dog in the FAQ photo, review photos back (each marked "Illustrative photo"), the nose-pinch before photo, and Housueioae first in the comparison on every screen. |
| v6 | **Housueioae – v6 store-wide branding**, `169200320728`. The brand on the whole store. Live from 2026-12-07 07:09Z until v8; now unpublished, untouched |
| **v7 store sales pages (on v6 and v8)** | Full sales pages for the other 7 products, in the spray page's 20-section order with their own Kie photos. They live on the v6 theme (and its v8 copy) as `product.clean-*` templates; **no product uses them yet** (assigning a template is a product change: owner's yes). Preview links in "Store sales pages (v7)" below |
| **Roll back** | From v8: republish v6 (`169200320728`). From v9 once published: republish v8 (`169231024344`), and send back the three policy texts in `build/policies_before_v9/` |
| Older themes | Housueioae – v5 footer, laurel + real photos `169197207768` (live until v6), Housueioae – v4 story, gifts + subscribe `169196323032` (live until v5), Housueioae – carousel, kit + header `169194127576` (v3), Housueioae – buy-now buttons `169192325336`, Shrine + Housueioae sales page (preview) `169191014616` and Shrine 1.6.1 -clean `169094512856`, all unpublished |

## Find it in Shopify

- **Live page:** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray (the v5 page, on the v6 theme)
- **v8 preview:** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray?preview_theme_id=169231024344
- **Edit:** Online Store → Themes → current theme → **Customize**, then **Products → oral-care-spray** in the top page selector. Every section and block is editable there.

## What's here

```
build/content.py      single source of truth: every word, price, review, bonus and image
build/build.py        turns content.py into the three outputs below, plus the header and footer groups and the
                      logo, icon and laurel snippets
build/laurel.py       the laurel branch (SVG) used by the laurel strip, the footer badges and the slide badge
build/art.py          hand-drawn brand illustrations and icons (SVG): ingredients, root-cause steps, benefit icons
build/slides.py       composes and renders the 12 hero-carousel slides (1080 canvas -> 1620 px JPG)
build/visuals.py      renders the page images in the carousel style: ingredients, root cause, solution,
                      experts, formula facts, picker tiers, offer kits (real pack cutout, never an AI redraw)
build/bonuses.py      writes and renders the 4 bonus PDFs and their covers (see bonuses/README.md)
bonuses/              the 4 PDFs, covers, sources, and order-confirmation-snippet.liquid (bonus delivery)
logo/                 Housueioae logo, reverse logo and mark (SVG, made by tools/make_logo.py) and checkout PNGs
                      (logo and reverse 1200 px, mark 512 px; in Shopify Files as hsx-logo-checkout*, hsx-mark-512)
ads/pangle-endcards/  Pangle end cards (self-contained MRAID HTML + 640x1138 JPG each), their builder, the
                      Chromium click/layout verifier and the 7-concept plan (see ads/pangle-endcards/README.md)
theme/                every theme file we add (sections, blocks, snippets, CSS, template, header and footer groups)
  sections/hsx-store-header.liquid, hsx-store-footer.liquid   v6 store header and footer (header-group.json,
                      footer-group.json); the header also holds the store-only brand tokens (see "Store-wide brand")
  sections/hsx-home-*.liquid               v6 home page: hero, facts, tasks (ranges), products, spotlight, steps, FAQ
  sections/hsx-collection-hero.liquid      v6 collection hero with range chips
  snippets/hsx-link-url.liquid             menu links: unpublished range collections fall back to /collections/all/<tag>
  snippets/hsx-logo-store.liquid           the store logo (inline SVG)
  assets/hsx-store.css                     v6 styles for every store page (never loaded by the sales page)
  templates/index.json                     v6 home page
  templates/product.oral-care-spray.json   pretty-printed here, minified on Shopify
  sections/hsx-header-group.json           the sales header group, used only by layout/hsx.liquid
  sections/hsx-footer-group.json           the brand footer group, used only by layout/hsx.liquid
  DEPLOYED.json       md5 of each file as it sits on the target theme (drift check)
  schemas/shrine.json snapshot of the Shrine schemas the hero uses (ids, range min/max/step, select options)
page/index.html       standalone mobile-first page with sticky add-to-cart (CTA → product URL)
COPY.md               the copy in reading order, 23 numbered parts (hero image to customer service)
OFFER.md              the Hormozi offer: three offers, the one built, bonus delivery, Kiss Test option
STRATEGY.md           avatar, promise, mechanism, proof plan, offer logic
CHECKOUT-BRAND.md     brand settings for the Ouyify checkout editor (logo files, colours, type, true copy, what to
                      switch off) and a ready-to-paste brief for Claude in Chrome
ART-DIRECTION.md      look, real-pack pipeline, sticker-look reject rules, key prompts
art/kie-prompts.json  every Kie.ai generation (v1, v2, v4, v5): exact prompt, settings, task id, file, used or rejected
CLAIMS-CHECKLIST.md   every claim with evidence; launch blockers; reviews flagged for legal
build/v6/theme-edits.json   v6 edits made on the theme itself (product, collection and list-collections templates,
                      newsletter text, global settings), read back and diffed against the theme
research/review-sources.csv   original text of the 20 category reviews (product, platform, stars, date, link)
tools/                theme recipe + image tools
tests/test_page.py    137 tests, 1,398 sub-checks: story order, prices, compliance (page, slides, PDFs, email,
                      store copy), verbatim reviews, carousel, gifts strip, kit, email tiers, header, footer, laurel
                      and rating rules, Shopify validation, v6 store brand (store-only tokens, sales-page settings
                      untouched, palette, checkout buttons, link fallback, templates), drift for v5 and v6, and a
                      Chromium run of page/index.html (Subscribe & save default, gifts per tier, live per-day
                      captions, ours-first sticky compare, mobile layout)
screens/              screenshots of each version on Shopify (v5-mobile-*, v5-desktop-*, v5-carousel-12-slides,
                      v6-mobile-* and v6-desktop-*: 17 store views each)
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
| `hsx-ticker` | Ticker strip: large type (64 px desktop, 55 px mobile), paw separators, text only (no third-party logos) |
| `hsx-mechanism` | Why it works (the Tea + Ferment Daily Coat): 5 sourced steps, each with its own photo, then 4 ingredient cards with real ingredient photos |
| `hsx-benefits` | Benefits: 6 icon cards (icons from `snippets/hsx-icon.liquid`) |
| `hsx-compare` | Comparison table: Housueioae is the first column on every screen, and on mobile it stays pinned while the other columns scroll |
| `hsx-before-after` | Before / after |
| `hsx-proof` | Formula facts (true to the label: xylitol-free, no ethanol, paraben-free, 100 ml) |
| `hsx-steps` | How to use: lift, spray, praise, three different close-ups |
| `hsx-guarantee` | Our promise |
| `hsx-kit` | Free gifts: the No-Fight Fresh Breath Kit, 4 bonus covers by tier (one sealed mystery bonus) |
| `hsx-offer` | Offer cards |
| `hsx-reviews` | 20 verbatim category reviews; each card names the platform and the product reviewed and carries a photo marked "Illustrative photo". The header shows the real average of these 20 reviews (4.7), labelled as Amazon and Chewy reviews of other sprays |
| `hsx-faq` | FAQ, with FAQPage schema |
| `hsx-support` | Customer service |
| `hsx-footer` | The brand footer (yellow CTA band, ink panel with logo, label-fact badges, page links, the store's Customer Care menu, contact details, legal entity, payment icons), in `hsx-footer-group.json` |

**Snippets added:** `hsx-logo`, `hsx-icon`, **`hsx-laurel`** (a laurel badge for a fact about the product itself; never an award, ranking or endorsement) and **`hsx-rating`** (stars from the product's `reviews.rating` / `reviews.rating_count` metafields, which review apps write; it renders nothing while the product has no reviews, so the page never shows a rating the store doesn't have). The hero puts `hsx-rating` above the title. The reviews section shows stars with the average of its own 20 category reviews (4.7), labelled as such.

All copy is in editable settings and blocks.

**Hero: `sections/hsx-main-product.liquid`.** It is generated *on the theme* from Shrine's `main-product.liquid` by `tools/make_main_product.sh`. The recipe reproduces the deployed file byte for byte (verified with md5).
- **Native Shrine blocks kept:** quantity-break picker, buy buttons, collapsible rows, sticky bar.
- **Added:** `hsx-pdp-intro`, `hsx-pdp-assurance` and **`hsx-pdp-gifts`** blocks, a 12-image gallery (`hsx-gallery`), and `hsx-one-time-default` (off, so the page opens on Subscribe & save).
- **`hsx-pdp-gifts`** sits under the routine picker: the 4 gift covers lock and unlock with the selected bottle count (1 → 1 gift, 3 → 3, 5 → 4), and each picker caption's "$x.xx/day" is rewritten from the live price (Subscribe & save when ticked, one-time when not). v5 removed the dashed subscription line (owner's brief): the store's yx widget right above the buy buttons already states "Subscribe & save, SAVE 20%, Delivered every 30 Days or cancel anytime". The picker reads **Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free** (1, 3 and 5 bottles). Prices come from Shopify (variant price and the selling-plan allocation), never from the block.

**Layout, header and footer: `layout/hsx.liquid`.** Generated on the theme from `layout/theme.liquid` by `tools/make_hsx_layout.sh`: the only changes are `{% sections 'header-group' %}` becoming `{% sections 'hsx-header-group' %}` and (v5) `{% sections 'footer-group' %}` becoming `{% sections 'hsx-footer-group' %}`. The template sets `"layout": "hsx"`, so only this page gets the sales header and brand footer; the rest of the store keeps its own. The header is sticky (the announcement bar scrolls away, the logo row stays), its nav links scroll to the template sections, and it carries the hooks Shrine's cart drawer expects (`#cart-icon-bubble` inside `.header__icons`, with a `form[data-modal]`). That also fixes a JavaScript error the store's own header throws on every page.

## Sales page v9 (unpublished)

The owner's v9 brief, built on `169233023192`, a `themeDuplicate` of live v8. Screens: `screens/v9-*`. Preview: https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray?preview_theme_id=169233023192

| Asked | Shipped |
|---|---|
| Remove "Ships in 1–3 business days, then an estimated 10–20 business days in transit" (and say free shipping) | The buy box's first line reads **Free shipping on every order**; the offer's 3-step delivery timeline is off (`show_timeline`), and the FAQ and the shipping accordion start "Shipping is free on every order." Transit times stay in the FAQ and the facts table, because buyers still need them |
| Remove "Expired", "A filing, not an approval", "Expired · other product" and the "Dates" lines | The 3 documents show no status chip and no dates. Each still names its issuer, real scope and reference, and the callout above them still says none of them is a certificate for this spray and two have expired (CLAIMS-CHECKLIST "v9") |
| Remove "Supplier photo" and the "About these photos" note | Gone from view. The photos keep their "Before / The goal" labels and the heading **"Get there with your vet. Stay there with 10 seconds a day."**, and the lead says hardened tartar needs a professional cleaning. The alt text (for screen readers) still says supplier photo |
| Remove the "Subscribe & save 20% is selected at the top of the page…" line and the urgency line | Both gone from the offer. The subscription terms stay in the buy-box accordion, the FAQ and checkout: the law on automatic renewals requires them before payment |
| Company name and address on the sales page, not the footer | Gone from the support section and the facts table (its row is now "Talk to us"). The footer keeps the company block **exactly as you set it on the live theme**: "Website operator & payment processing entity: JANNISTER INTERNATION INC…" |
| Remove the shipping-timeline section (image 1) | The offer's timeline block is off (above) |
| Add the 90-day guarantee | Hero promise box, buy-box line, the guarantee section (seal **90**, "Try it for 90 days. Love the kisses, or get every cent back."), the FAQ and the returns accordion. Terms: email within 90 days of delivery for a full refund to the original payment method, no need to send the bottle back |
| Featured-in logos in the yellow band (image 2) | `hsx-ticker` turns into a logo band ("As featured in" + scrolling logos, ink or original colours) **as soon as you add logo blocks** in Customize (Ticker → Add block → Logo: image, outlet name, link to the feature). With no logo blocks it stays the text ticker. Only outlets that really featured Housueioae |
| Stars under the title (image 3) | `hsx-rating` above the title: stars, rating and count (e.g. "(1.2k reviews)"), and up to 5 round reviewer photos (`avatar_1`–`avatar_5` on the intro block). Fed only by the product's real review metafields, so **it shows nothing while the product has 0 reviews** |
| (your phone screenshot) Before/after labels wrapped and covered the photos; the round arrow button sat on the text | On phones (under 750 px) the labels sit under each photo as chips, so both photos are fully visible, and the theme's floating back-to-top button is hidden (the sticky header keeps "Buy now" in reach). Desktop unchanged. Checked at iPhone SE, 13, 14 Pro Max and 115% zoom |
| (you: "make sure about the mobile version the text is hiding the images") | On phones **no text sits on any photo**: the Vet Guidance card moves under the first gallery photo, and every tag, chip and number moves beside or under its photo (bonus tiers, "Illustrative photo" on reviews, Before / The goal, story and expert photo tags, "Call your vet" chips, step numbers). Checked with an audit of every image on the page: 0 covered at iPhone SE, 13, 14 Pro Max and 115% zoom (live: 52 of 77). Also found and fixed: every phone page was wider than the screen (a long source link), which made the page slide sideways and cut off the sticky "Buy now". Desktop keeps its design |
| (found) Support email broke mid-address | Support cards stack when they can't each be 340 px wide; email and phone stay on one line at 1440 and 390 px |
| (kept, your answer) "Amazon review of" and "Illustrative photo" | Unchanged: they keep the category reviews from reading as reviews of this spray (FTC 16 CFR 465) |

**Owner edits found on live and carried into v9.** After v8 went live you changed both footers in the editor: the company block now names JANNISTER INTERNATION INC (Los Angeles), and the sales footer lists Shopify's policy pages too. The sales-footer edit landed a minute after v9 was copied, so it was written to v9 as you left it. The rendered footer reads the same on live and on the v9 preview (compared in Chromium). The repo copies and `build/content.py` (`FOOTER_COMPANY`) follow it.

**Policies.** `build/policies.py` builds the Refund policy (90-day guarantee on the spray by name, the store's standard terms for the other products), the Return Policy page (same text) and the Shipping Policy page (free standard shipping on every order). They are **not sent yet**: they go live in the same step as publishing v9, after checkout charges $0 shipping (Shopify's own rates only cover Hong Kong, so the US rate lives in the external checkout). The texts they replace are in `build/policies_before_v9/`.

**Verify:** `node tools/verify_clean_pages.js --theme 169233023192 --spray-only --no-live --out <dir>`. It runs the v8 checks plus the v9 ones: none of the removed wording visible, offer without timeline or extra lines, the buy-box lines, the 90 seal, the support block without company, the footer company block and CLOUDSAIL nowhere, the announcement, no stars at 0 reviews, the band still text, email and phone on one line. Last run, 2026-12-07: passed at both widths, no JS errors. Against live v8 the same checks fail on every removed item (negative control).

**Deploy record:** `theme/DEPLOYED.json` → `v9_spray` and `owner_edits_on_live`.

## Sales page v8 (live)

The owner's v8 brief, built on `169231024344`, a `themeDuplicate` of live v6 (the store brand and the v7 templates come along unchanged). Screens: `screens/v8-*`.

| Asked | Shipped |
|---|---|
| Remove the "Xylitol-free formula" laurel from the buy box; code a card like the reference on the slider, not an image | `HERO_CARD` in `build/content.py`: a laurel label "Vet Guidance", one bold line ("Vet associations agree: daily home dental care counts. This is the 10-second version."), three round icon avatars (tooth, stethoscope, paw), an underlined link "See what AAHA & AVMA say" to the experts section, and a close button. HTML and CSS, no image. It sits flush in the top-left corner of slide 1 with the slanted right edge of the reference, hides on every other slide, and stays closed for the visit once closed (`sessionStorage`). Slide 1 lost its laurel and its headline moved down to clear the card |
| Tooth issues in the problem section, in brand style | `sections/hsx-signs.liquid`, right after the problem story: 8 realistic photos (Kie, `generations_v8`) with coded titles. Only **Bad breath** is tagged "Daily care"; the other seven say **"Call your vet"**, and a callout says so in words |
| Before/after teeth photos, keep the smell before/after | `sections/hsx-goal.liquid`: the supplier's two pairs, labelled **Before / The goal**, each photo chipped "Supplier photo", with a disclosure. The smell before/after section is unchanged |
| Add the product's certification | `sections/hsx-docs.liquid`: the three documents the supplier sent, each with its issuer, real scope, number, dates and status (two expired, one covers hand sanitizer, one is a filing, not an approval), and a "View full size" link. See CLAIMS-CHECKLIST "v8" |
| More emotional copy from the persona report | Rewritten around the dog's hidden discomfort and the owner's dream (close, kissable cuddles), with the copywriting and marketing-psychology skills; every claim kept within the evidence. Full copy: `COPY.md` |
| New realistic first image on the home page | `hsx-v8-home-pack-kitchen.jpg` (the real bottle and carton on a kitchen counter, Kie with the real pack as reference) is the product's first media. That is product data, so it is **already live** on the home page and collection cards; the sales page gallery doesn't use it |

**How the card gets onto the slider.** A section can't read its theme blocks' settings: `section.blocks` lists them as type `@theme` with empty settings. So the card can't be rendered by the gallery snippet. The `hsx-pdp-intro` block (where the card's settings live, editable in Customize) renders it in a `<template>`, and a small script clones it into the gallery of the same section, before the slide counter. The gallery sets `data-at` to the current slide, and the CSS shows the card only at `data-at="0"`.

**Verify:** `node tools/verify_clean_pages.js --theme 169231024344 --spray-only --no-live --out <dir>` loads the spray page at 1440 and 390 px and checks the card (HTML, slide 1 only, text, link target, close and reload), the 8 signs and their tags, the goal labels and chips, that the 3 document links load as images, and screenshots slide 1, slide 2 and the three new sections. Last run, 2026-12-07: passed at both widths, no JS errors. The 7 v7 pages were re-checked on the same theme (`--no-spray --no-cart`).

**Deploy record:** `theme/DEPLOYED.json` → `files` (md5s as uploaded) and `v8_spray` (Shopify's template checksum, the staging-asset cleanup, findings).

## Store-wide brand (v6, live)

v6 puts the Housueioae brand on every page of the store: sunflower `#F5B400`/`#F0A000`, light sunflower `#FFF1C9`, ink `#1A1A1A`, cream `#FFF8E8`/`#FFFCFA`, muted `#5E574E`, red `#E31C23` only for the cart count, Poppins, pill buttons, and the dog-mark logo. The sales page does not change.

**How the sales page stays exactly as on v5.** The sales page uses `layout/hsx.liquid`, which builds its `:root` variables from the same global settings as the rest of the store. So every global setting the sales page reads (colours, body font, heading scale and spacing, radii, shadows, sale badge text and colour) keeps its v5 value. The brand reaches store pages through a `{% style %}` block in `sections/hsx-store-header.liquid`, which re-points the theme's own variables (fonts, colours, radii, shadows) to the brand. That section renders only in `layout/theme.liquid`, never on the sales page. Checked in Chromium at 390 and 1440 against live v5: same text, page height, section heights, `:root` variables and computed style on every visible element (2,155 and 2,183). The only changes on the sales page are the cart drawer's heading ("Your cart (1)" instead of "Cart • 1 items") and the favicon, which is now the dog mark instead of v5's green "H".

| Page | What v6 does |
|---|---|
| Header and footer (every store page) | `hsx-store-header`: dark announcement bar, logo, shop menu (Shop all, Odor, Stains, Hair & lint, Mold & mildew, Pet oral care, Contact), search, cart. Below 1100px the menu folds into a panel that works without JavaScript. `hsx-store-footer`: CTA band, ink panel, label-fact badges, shop and help menus, contact, legal entity, payment icons |
| Home (`templates/index.json`) | Hero, facts strip (shipping, damaged-item policy, checkout methods, support), the four ranges with live product counts, product grid, the spray spotlight, three steps, FAQ |
| Ranges | The four range collections are not on the Online Store channel, so their links use tag views (`/collections/all/odor-removal` and so on): every product carries its range's handle as a tag. `hsx-collection-hero` shows the range's title and line and chips for all four, and `/collections` lists the ranges. Once the collections are published, the same links and chips switch to them automatically |
| Every default product (7) | Brand price and buttons. The Ouyify card button is a sunflower pill with a lock and the PayPal button a white pill, on the product page, the cart drawer and the cart page. An assurance block under the buttons states real shipping times, the damaged-or-wrong-item rule and contacts. A "Keep going" grid shows 4 more products. **The invented star rating block is gone** (live v5 still shows "4.6–4.8/5" on these pages; see CLAIMS-CHECKLIST B1) |
| Cards | Ink prices. No compare-at price and no "SAVE x%" badge on store cards. Sold-out badges stay |
| Cart drawer and cart | Brand colours. The heading reads "Your cart (1)" |
| Newsletter (7 templates) | "Occasional emails about new products and offers. Unsubscribe anytime." instead of the stock "exclusive offers" line |

Edits made on the theme itself (templates and settings) are recorded in `build/v6/theme-edits.json`. Liquid and CSS files are in `theme/`, with md5s in `theme/DEPLOYED.json` under `v6_store_brand`.

## Store sales pages (v7)

Long-form sales pages for the 7 other products, built like the spray page: same 20 sections in the same order, a buy box with 1/2/3 quantity cards, real Kie photos of each real product, carousel slides, compare table, experts, kit, offer, promise, FAQ and support. They sit on the **v6 theme** (`169200320728`, live since 2026-12-07, and its v8 copy) next to the store brand, so they use the store header and footer.

| Product | Template | Preview | Opens on |
|---|---|---|---|
| Laundry Lint Filter | `product.clean-lint-filter` | [preview](https://1trtar-qv.myshopify.com/products/clean-laundry-lint-filter?view=clean-lint-filter&preview_theme_id=169200320728) | One-time (reusable) |
| Frog Lint Roller | `product.clean-frog-roller` | [preview](https://1trtar-qv.myshopify.com/products/clean-frog-lint-roller?view=clean-frog-roller&preview_theme_id=169200320728) | One-time (reusable) |
| Foaming Drain Cleaner | `product.clean-drain-cleaner` | [preview](https://1trtar-qv.myshopify.com/products/clean-foaming-drain-cleaner?view=clean-drain-cleaner&preview_theme_id=169200320728) | Subscribe & save |
| Pink Cleaning Paste | `product.clean-pink-paste` | [preview](https://1trtar-qv.myshopify.com/products/clean-pink-cleaning-paste?view=clean-pink-paste&preview_theme_id=169200320728) | Subscribe & save |
| Dinosaur Toilet Freshener | `product.clean-dino-freshener` | [preview](https://1trtar-qv.myshopify.com/products/clean-dinosaur-toilet-freshener?view=clean-dino-freshener&preview_theme_id=169200320728) | Subscribe & save |
| Wall Mold Stain Remover | `product.clean-wall-mold` | [preview](https://1trtar-qv.myshopify.com/products/clean-wall-mold-stain-remover?view=clean-wall-mold&preview_theme_id=169200320728) | Subscribe & save |
| White Fabric Mildew Stain Spray | `product.clean-fabric-mildew` | [preview](https://1trtar-qv.myshopify.com/products/clean-white-fabric-mildew-stain-spray?view=clean-fabric-mildew&preview_theme_id=169200320728) | Subscribe & save |

**How it differs from the spray page, and why**
- **One variant, sold in quantities.** The buy box uses the theme's quantity cards (1, 2, 3 at quantity × $29.99) instead of bundle variants, and section 19 is a new section, `sections/hsc-offer.liquid`, whose cards pick the same quantity in the buy box. No compare-at price, no "save" figure, no free gifts.
- **Subscribe & save is real on every product** (the store's plan: 20% off, $23.99, every 30 days, skip or cancel anytime). Consumables open on it like the spray; the lint filter and frog roller are reusable, so they open on a one-time order and offer the plan as an option. The assurance line, the offer cards, the line under them and a FAQ answer all say which mode is selected and how to switch.
- **No reviews section with cards:** the store has none, so section 16 says "No reviews yet. We won't invent them." and asks buyers to email feedback. No star rating anywhere.
- **No ingredient list:** the listings don't publish one; section 9 shows what each part does.
- **Store colours, sales-page buttons.** The pages use the store layout, whose solid-button labels are ink (for sunflower buttons), while the shared sales sections paint buttons ink. `assets/hsx-store.css` (store pages only, never loaded by the spray's layout) sets cream button labels inside `.hsx.hsx-pdp`, as on the spray, so the "SAVE 20%" pill and the sticky bar's button read cream on ink. It also keeps the support email on one line on phones.

**Files**
```
build/clean/products/*.py   one content module per page (copy, image keys, compare rows, FAQ…) + common.py (shared copy)
build/clean/build_clean.py  writes theme/templates/product.clean-*.json, build/clean/copy/<slug>.md, uploads.json, pages.json
build/clean/export.py       picks each shot's approved Kie take and writes hsc-<slug>-<key>.jpg (+ -sq crops)
build/clean/slides_clean.py renders the 4 carousel slides and the 3 quantity-card images per page
build/clean/kie-ledger.json every Kie task: page, shot, take, model, prompt, reference, verdict and reason
theme/sections/hsc-offer.liquid  the quantity offer (section 19)
tools/verify_clean_pages.js the browser check (below)
tests/test_clean_pages.py   build, structure, claims, prices, subscription, images, schemas, drift
```

**Change a page:** edit its module, then `python3 build/clean/build_clean.py <export dir>` (the folder export.py and slides_clean.py wrote) and `python3 -m pytest tests/test_clean_pages.py`. The tests rebuild every page from the modules without the JPGs and fail on any banned claim, wrong subscription wording, unknown setting or unwrapped rich text (Shopify rejects those at upload).

**Deploy** (v6 is unpublished, so the Admin API can write to it): stage each template minified (`json.dumps(…, ensure_ascii=False, separators=(',', ':'))`) with `stagedUploadsCreate` (PUT, `Content-Type: text/plain` only), `themeFilesUpsert` it to `assets/clean-<slug>-v7.txt`, check `checksumMd5`, then `themeFilesCopy` it to `templates/` (that step reports Shopify's validation errors). `sections/hsc-offer.liquid` goes straight to its path. Record the md5s in `theme/DEPLOYED.json` under `v7_store_pages`.

**Check in a browser:** `node tools/verify_clean_pages.js --out <dir>` loads each page at 390 and 1440 px on the preview and checks section order, images, overflow, banned text, the quantity cards, the Subscribe & save mode and toggle, the offer cards and their "pick", the sticky bar, and (desktop) that the buy-box form puts the right quantity and plan in the cart. It also loads the spray page (preview and live). Shopify answers bursts of page loads with a bot check (HTTP 429), so loads are spaced (`--gap`, default 8 s) and retried; a full run takes about 15 minutes (40 with `--gap 25000`, which avoids the bot check). Last full run, 2026-12-07: **16/16**; carts confirmed on all 7 (3 units: $89.97 one-time, $71.97 on Subscribe & save).

**To make a page live:** v6 is live, so set the product's template (`templateSuffix`) to its `clean-*` suffix. Both need the owner's yes.

## Hero carousel (12 slides)

Built to sell on its own: a shopper who only swipes the gallery sees the whole argument. Every slide is a new image; none repeats another or an older one. **v5:** the logo in the top-left corner became a laurel badge ("Xylitol-free formula", a label fact), slide 8 uses the nose-pinch before photo, and slide 12 uses the picker's Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free labels.

| # | File | Job |
|---|---|---|
| 1 | `hsx-v5-slide-01-kissable-breath` | Promise: kissable breath in 10 seconds a day; the three key ingredients; no brush, no rinse, no fight |
| 2 | `hsx-v5-slide-02-kiss-distance` | Problem: holding your breath when they lean in |
| 3 | `hsx-v5-slide-03-root-problem` | Root problem: the film that forms after every meal, in four illustrated steps (AAHA, VCA) |
| 4 | `hsx-v5-slide-04-meet-the-spray` | Solution: the real pack and what it is |
| 5 | `hsx-v5-slide-05-why-it-works` | Why it works: the four ingredients as brand illustrations, formula facts, the Lodhia study |
| 6 | `hsx-v5-slide-06-benefits` | Six benefits |
| 7 | `hsx-v5-slide-07-how-to-use` | Lift. Spray. Praise. Three different close-ups |
| 8 | `hsx-v5-slide-08-before-after` | From nose-pinch to lean-in |
| 9 | `hsx-v5-slide-09-compare` | Us vs them, our column first |
| 10 | `hsx-v5-slide-10-experts` | What AAHA, AVMA and VCA say about daily care |
| 11 | `hsx-v5-slide-11-reviews` | Three verbatim category reviews, each naming platform and product |
| 12 | `hsx-v5-slide-12-offer` | The offer: Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free, Subscribe & save prices per day, gifts per tier |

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
4. Section groups (`sections/*.json`, the header and footer groups) go the same way as templates: staged asset, then `themeFilesCopy`.
5. Check `checksumMd5` on every file. Shopify re-serialises templates on save, so the template's checksum there differs from the uploaded bytes (both are in DEPLOYED.json).
6. Remove the staging assets afterwards with `theme_bash` `rm` and `theme_commit` (`themeFilesDelete` is blocked for this connection). If `theme_bash` took its snapshot before the staging files existed, `rm` fails with "no such file": write a blank copy of each in `theme_bash`, `theme_commit`, then `rm` and `theme_commit` again (v5).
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

0. **Publish v9** (`169233023192`, preview link above): a copy of live v8 plus the v9 spray files and your footer edit, so nothing else on the store changes. Needs your explicit yes. In the same step: (a) set **$0 shipping** in your checkout first, (b) then the Refund policy, Return Policy page and Shipping Policy page switch to the v9 texts. To roll back, republish v8 (`169231024344`) and send back `build/policies_before_v9/`.
   - **Featured-in logos:** send the logos and the link to each real feature (article, episode, post); they go in as logo blocks and the yellow band switches by itself.
   - **Stars:** install a review app (Judge.me, Loox, Okendo or Shopify Product Reviews). The star row and reviewer photos appear with the first real review.
   - **Company name on other places:** your footers and policies now name JANNISTER INTERNATION INC. The 7 v7 templates (not on any product yet) still say "Who we are · HONGKONG CLOUDSAIL…" in their facts and support blocks, and the 4 bonus PDFs print CLOUDSAIL in their footer line. Say how they should read and they get updated. Also check the spelling "INTERNATION" (not "INTERNATIONAL") is the registered name.
0. ~~Publish v8~~ **Done 2026-12-07** (published outside this repo's sessions).
0. ~~Publish v6~~ **Done 2026-12-07 07:09Z.** (`169200320728`) It brings the brand to the whole store, leaves the sales page as it is, and **removes the invented star ratings that live v5 still shows on the other 7 products** (B1). To roll back, republish v5 (`169197207768`).
   - Optional, your call: publish the 4 range collections (Odor Removal, Stain Removal, Hair & Lint, Mold & Mildew) to the Online Store. Range links already work without this, through tag views. Once published, they get their own collection URLs and SEO.
   - The **Shipping Policy page** says "free standard shipping" over $45.98, but Shopify delivery has only a Hong Kong zone, so it can't be confirmed (CLAIMS-CHECKLIST). Place a US test checkout in Ouyify, then keep or change the page.
   - `/pages/track-order` doesn't exist (the theme has the template). The v6 menus don't link to it; create the page only if you want order tracking.
0. ~~Publish v5~~ **Done 2026-12-06** (owner's yes). Still open: paste the bonus email snippet if it isn't in yet (OFFER.md, "Delivery"), so the first buyers get their guides. To show stars, install a review app (Shopify Product Reviews, Judge.me, Loox, Okendo); `hsx-rating` picks up its rating as soon as the first real review exists.

1. **Clean the default template.** **Fixed in v6** (rating block and trust section removed, verified on all 7 products); still live until v6 is published. Background: the store's current product page already shows invented "4.8/5" and "2,700+ sold" figures, and the preview theme inherited them. The live theme also has saved, unpublished edits from before this work:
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
8. **v7 store pages** (on v6; see "Store sales pages (v7)"):
   - **Assign the templates:** v6 is live, so set each product's `templateSuffix` to its `clean-*` suffix (table above). Nothing changes on the live store until then.
   - **Dinosaur Toilet Freshener** carries the tag `needs-ip-review` (a character-like shape). Check the design before you sell it.
   - **Subscription mode:** consumables open on Subscribe & save, the reusable lint filter and frog roller on one-time. Say if you want all 7 the same.
   - **1¢ display rounding in the buy box:** with Subscribe & save ticked, the theme's subscription widget takes 20% off the quantity card's total, so 3 units show $71.98 while the cart charges $71.97 (3 × $23.99, in the buyer's favour). The offer cards lower on the page show $71.97. The fix is in the shared widget (`snippets/yx-sub-14dkw9.liquid`), which the spray page also uses, so it waits for your go-ahead.
   - **Stock theme Liquid error (every product without a compare-at price):** `snippets/price.liquid` divides by the compare-at price to work out the sale percentage, which renders a hidden "Liquid error" text node when there is none. Invisible to shoppers; the fix is a one-line guard in a snippet the spray page also uses, so it waits for your go-ahead.
   - **Spray support card:** on phones the email wraps mid-address ("…co / m") in `hsx-support`. Fixed on the 7 store pages through `hsx-store.css`; on the spray page it needs your go-ahead, since that page is off-limits without it.

## Sources used on the page

- [AVMA: Pet dental care](https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care)
- [AAHA: Healthy mouth, healthy pet](https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/)
- [2019 AAHA Dental Care Guidelines for Dogs and Cats (PDF)](https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf)
