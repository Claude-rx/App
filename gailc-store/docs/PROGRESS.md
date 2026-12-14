# Progress

Updated 12 Dec 2026. **Part 8 (odor pages) done on the build theme. Home page now has brand dog and cat drawings on the Shop-by-pet tiles, photo reviews across 12 products under a 4.9 rating block, and a tests-and-certificates section. Pricing and SKU sheet ready for costs. Waiting on Zed for gates 1–3 and certificate documents (Z-25) and the source of the 4.9 (Z-26).**

**14 Dec (D-85).** Zed published v3 (live, 187795144781). Live audit: prices all match the sheet; subscriptions not live (0 plans, Z-42); policies 404 (Z-41). New build theme v4 (187857436749): 20-section dog and cat Mist Gun pages, subscription copy gated until plans exist. Preview: `https://gailcpet.com/products/gailc-dog-odor-spray?preview_theme_id=187857436749`

**13 Dec, night (D-83, D-84).** Home v5 on v3: reviews on white, the GAILC Promise takes the yellow band, new comparison table, "Before you buy" objection cards, proof-gated "Featured in" and University research (hidden from visitors until the documents exist: Z-44, Z-45, Z-25), FAQ rewritten, every product photo and card opens its page. All 23 product templates: reviews and service sections white. The two odor pages can sell again on v3 (native Add to bag, D-84); **the live theme v2 cannot (Z-46)**.

Build theme: `GAILC Brand v3 (build) — 2026-12-12` (unpublished, ID 187795144781). Preview: `https://gailcpet.com/?preview_theme_id=187795144781`
Template sales page: `https://gailcpet.com/products/gailc-dog-dental-water?preview_theme_id=187795144781`
Live theme: `GAILC Brand v2 (build) — 2026-12-11` (ID 187774828621), published in the admin on 12 Dec at about 04:58 UTC, not by this job (D-39). It still shows the old odor-page problems until v3 is published. No file on it has been written since.

## Phase plan

| Phase | Scope | Stop |
|---|---|---|
| 0 | Part 2 read attachments, Part 3 audit | — |
| 1 | Part 4 Brand System | **Checkpoint 1** |
| 2 | Part 5 store-wide rollout on v2 | — |
| 3 | Part 7.3 catalogue decisions table | **Gate 3** (merges, Chamomile) |
| 4 | Part 9 pricing sheet | **Gate 2** (prices) |
| 5 | Part 7 template product sales page | **Checkpoint 2** |
| 6 | Part 7 remaining sales pages | — |
| 7 | Part 8 odor pages: optimize | — |
| 8 | Part 9 data: SKUs, weights, tags, SEO, feeds | — |
| 9 | Part 10 QA on every page, final report | **Checkpoint 3 / Gate 1** (publish) |

## Phase 0 — Inventory and audit ✅

- [x] Read A1, A2, A3, A4 (brand kit zip, 831 files), A7 (skill), A9 (review sheet), A11
- [x] `docs/SOURCE_INVENTORY.md`, with what is missing
- [x] Theme map, template-to-product map, handle logic for the cat odor page
- [x] Every listed live defect confirmed with root cause; 8 more found
- [x] Collections, pages, menus, redirects, channels recorded
- [x] Lighthouse mobile baseline on 4 pages (`qa/baseline/lighthouse/`)
- [x] Claims scan: theme with file and line; every product description and metafield (`qa/baseline/claims/`)
- [x] Snapshot of all product descriptions and metafields before any change (`products/_snapshot/`)
- [x] `docs/AUDIT.md`
- [ ] Mac folder `/Users/user/Downloads/Gailc Pet/Gailc Products`: **not reachable**, see SOURCE_INVENTORY

## Phase 1 — Brand System ✅ (awaiting approval)

- [x] Unpublished duplicate theme created
- [x] `brand/tokens.json` → `theme/assets/gailc-tokens.css` (colour, type, space, radius, shadow, motion)
- [x] `brand/CONTRAST.md`: 29 allowed pairs pass, banned pairs listed
- [x] Fonts: Noto Sans SC Black + Noto Sans 400/500/700, self-hosted WOFF2, Latin subset, `font-display: swap`, 5 files
- [x] Logos: 12 SVG, 24 PNG, favicon set, OG image, checkout logo; `brand/logo/logo-sheet.png`
- [x] Logo and favicon set in theme settings on v2
- [x] Icon set: 64 line icons, 2px, inline SVG
- [x] Components (CSS + Liquid): announcement bar, header, mobile menu, footer, buttons, badges, price block (NaN fix), quantity, variant pills, pack cards, trust strip, guarantee badge, benefit list, comparison table, FAQ accordion, review card with source label, before/after, how-to steps, lab-proof card, sticky add-to-cart, media block
- [x] Living style guide: section, two templates, hidden page `gailc-style-guide`
- [x] 36 files pushed to v2; nothing on the live theme touched
- [x] QA local and on the real preview: no horizontal scroll at 390 or 1440, no broken images, no `NaN`, no `$0.00`, no Liquid error, fonts load, **axe: 0 serious or critical**
- [x] `docs/DECISIONS.md`, `docs/LAUNCH_TODO.md`, `docs/INSPIRATION.md`, `README.md`
- [ ] **Zed: approve the style guide, logo sheet and tokens**

## Phase 2 — Store-wide rollout ✅ built on the build theme (two items left)

- [x] Lean layout `layout/gailc.liquid`; header with mega and mobile menu, announcement bar, footer and cart drawer as sections
- [x] Home page: hero, shop by pet, shop by need, Dog Odor Sprayer as lead product, all other products in a filterable grid, Why GAILC, reviews, guarantee band, FAQ teaser, email capture
- [x] Navigation: Shop Dogs · Shop Cats · Shop by Need · Our Story · Help
- [x] 8 smart collections from `pet:*` and `need:*` tags (dogs 18, cats 16, shop-all 23, oral 5, home 6, grooming 5, litter 3, treats 4); collection template with intro and need filter; collections list
- [x] Default product template (sections 01 to 05): price fix, no `$0.00`, no handle logic, "Coming soon" when the price is 0
- [x] Pages: About, Care and order help, Customer reviews, Contact
- [x] Cart page and drawer (no countdown timer), search, 404
- [x] Reviews: `gailc_page.reviews` on 13 products, word for word, source and date on every card
- [x] QA at 390 and 1440 on 15 page types: no horizontal scroll, no Liquid error, no `NaN`, no `$0.00`, no broken image, no script error on any rebuilt page; axe: 0 serious or critical
- [x] The two odor pages: Part 8 fixes done on v3 (see `ODOR_PAGES_CHANGELOG.md`). Prices stay hidden until gate 2; the Ouyify script error stays until Z-7
- [ ] SEO pass (titles, descriptions, alt text, JSON-LD) across all products: Part 9

## Phase 5 — Template product sales page ✅ (Checkpoint 2, awaiting approval)

- [x] `products/gailc-dog-dental-water/persona.md`: built from 737 written reviews
- [x] `products/gailc-dog-dental-water/copy-deck.md`: 20 sections, about 2,170 words, 10 FAQs, 4 buttons. Validator: **PASS**, 0 errors
- [x] 8 sales-page sections (`gailc-sp-*`), generated by `scripts/build_sp_sections.py`
- [x] `scripts/build_sales_page.py`: deck → `product.gailc-dog-dental-water.json` (16 Shopify sections covering 01 to 20, plus "Goes well with")
- [x] On the preview: sections 01 to 20 all present in order at 390 and 1440; 0 flags
- [x] Reviews on the page: 6 of 6 match the source word for word; 1 critical review in the first three; no stars
- [x] Banned-word scan of 65 theme files and the deck: 0 real hits (26 raw matches are `preventDefault`, "limited", icon path numbers and notes that say no "Verified" badge exists)
- [x] axe: 0 serious or critical; 3 minor findings fixed
- [x] Live page checked after the change: still the old template, unchanged
- [x] **Cart to checkout reaches the payment step** (13 Dec, after US market shipping): free standard shipping, total $49.99, card / Shop Pay / Apple Pay / PayPal offered. No order placed (`qa/final/checkout-payment-step.png`)
- [ ] 18 placeholders remain in the deck, all listed in `LAUNCH_TODO.md`
- [ ] **Zed: approve the page, or send changes**

## Next, after approval

- [x] Part 8: the two odor pages (dog and cat), 13 fixes, `docs/ODOR_PAGES_CHANGELOG.md`. Banned-claim hits 47 → 0 (dog) and 104 → 0 (cat); invented names 40 → 0; unbacked star ratings 42 → 0
- [x] Sales pages for the other 21 listings: 22 decks validate PASS, 22 templates on v3, template suffixes set (D-46)
- [x] Visual re-QA of all 22 sales pages on v3 (`qa/sales-v3/log.txt`): every page 1 H1, sections 01 to 20 in order at 390 and 1440, 0 flags, 0 broken images, 0 JS errors
- [x] Store pages re-shot (`qa/pages-v3/`): home, dogs, cats, oral care, all products, contact, cart, search pass. About, Help and Reviews return 404 because those pages are hidden (Z-14)
- [x] Cat Litter Companion: clean sachet image on the page and the home card; flagged supplier photos (FDA / SGS marks, "Bacteria Control") held back from gallery, structured data, sticky bar and share image (D-52). Re-shot in `qa/fix-v3/`: home, litter companion, 3 treat pages, finger wipes all pass
- [ ] Gate 3: remove the flagged litter companion photos from the product itself (Z-24, L-12)
- [x] Store-wide sweep on 33 pages (`qa/sweep-v3/`, D-55): axe at 390 and 1440 plus a banned-word / `$0.00` scan of text, alt text, meta tags and JSON-LD. The 22 sales pages and store pages had 0 banned words. Fixed: `$0.00` and "bacteria" on both odor pages, a dead banner link, 4 keyboard-unreachable scrollers, small grey text below AA, 3 landmark labels. Recheck: 0 axe findings, 0 banned words
- [x] Lighthouse mobile on 6 v3 pages (`qa/lighthouse-v3/summary.md`, D-56): new pages 74–91, accessibility and SEO 100, layout shift 0. Cat odor page layout shift 0.496 → 0.000 (card decks now render in their final state)
- [x] Home: "What buyers say, product by product": 9 real, dated reviews from 9 different products, read from each product's review list, including one critical review (D-57)
- [x] Home: "Tests and certificates": the documented lab result plus 4 certificate slots that appear only when the document is uploaded. No certificate documents exist yet (D-58)
- [x] Re-checked home on v3 (`qa/sweep-home-proof/`, `qa/home-proof/`, `qa/lighthouse-home-proof/`): axe 0, banned words 0, 1 H1, no horizontal scroll, 0 broken images, 0 JS errors; Lighthouse mobile 78, accessibility 100, SEO 100, layout shift 0.000, LCP 2.7 s
- [x] Home reviews rebuilt as photo reviews: 12 products, one real buyer photo + one curated review each, under a 4.9 overall-rating block; buyer-photo section above switched off to avoid repeats (D-59). Checked: axe 0, banned words 0, 1 H1, no horizontal scroll, 0 broken images, 0 JS errors; Lighthouse mobile 93, accessibility 100, SEO 100, layout shift 0.000 (`qa/home-reviews/`, `qa/sweep-home-reviews/`, `qa/lighthouse-home-reviews/`)
- [ ] **Zed: certificate scans and numbers (Z-25)**
- [x] Shop-by-pet tiles: buyer photos replaced by two brand drawings (dog, cat) in the sticker's doodle style, exact brand yellow and ink, on mist cards (D-60). Checked at 390, 820 and 1440: drawing and text never overlap, no horizontal scroll; home axe 0, banned words 0, 1 H1, 0 broken images, 0 JS errors; Lighthouse mobile 92, accessibility 100, SEO 100, layout shift 0.000 (`qa/home-pets/`, `qa/sweep-home-pets/`, `qa/lighthouse-home-pets/`)
- [x] Home v4 (D-61): less white. Yellow and ink bands down the page, an ink promise strip under the hero, a scrolling GAILC wordmark on yellow, a spinning brand sticker on the hero, ink-plate / marker heading highlights, and pop-in on scroll with staggered cards. Range limited to six cards (one swipe row on phones). Checked at 390 and 1440: axe 0 (also with reduced motion, where nothing is hidden and nothing moves), banned words 0, 1 H1, no horizontal scroll, 0 broken images, 0 Liquid errors, 0 theme JS errors, pause buttons work; Lighthouse mobile 91, accessibility 100, SEO 100, layout shift 0.000, LCP 2.8 s (`qa/home-v4/`, `qa/sweep-home-v4/`, `qa/lighthouse-home-v4/`). Best practices 75: the shop.app framing error and third-party cookies come from Shopify, not the theme (D-56)
- [ ] **Zed: source and date of the 4.9 rating (Z-26)**
- [ ] Catalogue decisions table: dental water 8 → 2, odor family roles, bundles → **gate 3**
- [x] `docs/PRICING.xlsx`: 61 variants, formulas for cost → rule price → charm price → margin → per-unit, SKU plan, 4 bundles. **Gate 2:** needs supplier costs (O-3)
- [x] Collections fixed (D-41); missing tags added to Pet Dental Water
- [ ] Write SKUs, weights, HS codes once the sheet is approved (D-40); media order, feeds
- [x] Pricing from real costs (D-62): 1688 supplier costs, shipping by weight at (85 ¥ × kg) + 20 ¥, CPA, card and fixed costs, 30% profit floor, landed-cost cap; 43 sell units, 17 subscription plans, 7 systems, 61 variants; 1,179 formulas, 0 errors. **Gate 2**
- [x] Offers and subscriptions on every product page (D-63): named offer, "What you get" card, subscribe-and-save plan (live once a subscriptions app exists, gate 5), dream-outcome headlines, the GAILC Promise proposal; `docs/OFFERS.md`
- [x] Home (D-64): white hero back, calmer bands, dream-outcome subhead, FAQ answers refunds and refills
- [x] **Mist Gun page for dog and cat owners** (D-65 to D-70): persona from 643 review rows (`products/gailc-mist-gun/persona.md`), 20-section deck (validator PASS), template `product.mist-gun` at `/products/gailc-dog-odor-spray?view=mist-gun`; HD hero cut-outs (700 → 1600 px) and five "Dramatization" scenes made with Kie AI from real photos; header, home hero and empty cart point to it. Checked (`qa/mistgun/`, `qa/mistgun-sweep2/`, `qa/perf-b/`): 1 H1, no horizontal scroll, 0 broken images, 0 Liquid errors, no `$0.00` or `NaN`, 0 console errors at 390 and 1440; axe 0 on Mist Gun, home, cat dental, all products, reviews; banned words 0; care line and disclaimer present; 12 unique reviews; Lighthouse mobile 82 (69–82 over four runs), accessibility 100, SEO 100, layout shift 0.000, LCP 2.9 s
- [x] Responsive theme images (D-68): `gailc-asset` serves 360–1600 px through the CDN, thumbnails 160 px. Mist Gun page images 472 → 307 KB
- [ ] **Zed: which listing hosts the Mist Gun page (Z-32, gate 3)**
- [ ] Full QA, final report → **gate 1**

## Open approvals

| Gate | What | State |
|---|---|---|
| — | **Were the publishes of `GAILC Brand v2 — 2026-12-11` (11 Dec, 16:22 UTC) and `GAILC Brand v2 (build) — 2026-12-11` (12 Dec, about 04:58 UTC) intended?** | **Needs Zed** (D-25, D-39, Z-17, Z-19) |
| Checkpoint 1 | Brand System | No answer yet; work continued on the recommended defaults |
| Checkpoint 2 | Dog Dental Water sales page | **Waiting** |
| Gate 2 | Prices: 34 launch prices written 13 Dec (D-71). Open: refill pack price (Z-34) | Done; Z-34 needs Zed |
| Gate 5 | Shopify Subscriptions approved 13 Dec. Install the app and create the 10 plans (`SUBSCRIPTIONS_SETUP.md`, Z-27) | **Needs Zed (install)** |
| A10 | The GAILC Promise terms (Z-3) | Needs Zed |
| Store setting | US shipping: live 13 Dec, free standard shipping on the United States market (D-77) | Done |
| Gate 3 | Remove 4 Chamomile variants; merge 5 legacy dental-water listings; redirects | Rows marked red in `PRICING.xlsx` |
| Gate 3 | Cat Litter Companion: remove 3 flagged product photos, add the clean sachet first (Z-24) | Needs Zed |
| Store setting | Publish the About, Help and Reviews pages | Needs Zed (changes the live site) |
| Documents | Certificate scans and numbers for the home page (Z-25) | Needs Zed |
| Rating | Source and date of the 4.9 shown on the home page (Z-26) | Needs Zed |
| Gate 5 | Ouyify script: remove or keep | Needs Zed |
| Gate 3 | Mist Gun page: assign `product.mist-gun` to a listing or create one combined product (Z-32) | Needs Zed |
| Gate 1 | Publish the build theme | End of job |

## 13 Dec: prices live, subscriptions ready to switch on

- [x] Gate 2: 34 launch prices written and read back (D-71). Compare-at empty. Live on gailcpet.com
- [x] Subscription plan sheet: 10 plans with percentage, rhythm and the exact variants, each checked against the 30% floor (`docs/SUBSCRIPTIONS_SETUP.md`, D-72)
- [x] Theme: plan picker hides on variants without a plan and falls back to one-time; skip list for kits, trial pack, 102 mL bottles (`gailc-plan-skip`). Pushed to v3, md5 4/4; browser test of the picker PASS; 5 pages re-shot at 390 and 1440 with no errors
- [ ] Zed: install Shopify Subscriptions, create the plans (Z-27)
- [ ] Zed: refill pack three or six (Z-34); litter off US checkout (Z-36, now urgent); checkout claim (Z-40); $0 variants (Z-35)

## 13 Dec: final version on v3

- [x] Launch audit: policies (privacy only), shipping (Hong Kong only), pixels (Shopify only), payments (not readable), legacy pages (Ouyify block, "2,000+ reviews")
- [x] v3 fixes: $0 prices never shown, unpriced products off the grids (D-73); legacy odor pages cleaned (D-74); auto-renewal line (D-75). 10 files pushed, md5 10/10
- [x] Policy drafts (D-76); go-live runbook `docs/LAUNCH_READY.md` with the six approvals
- [x] Final sweep, 36 pages (`qa/sweep-final/`)
- [ ] Zed: pixels, Shopify Subscriptions, policy facts (LAUNCH_READY A)
- [ ] Zed: approvals 1 to 6 (LAUNCH_READY B), then publish

## 13 Dec (evening): shipping, policies, Promise, listings

- [x] US market: express $5.90 (4 to 8 business days) next to free standard (7 to 14); checkout shows both, express total $55.89 on a $49.99 item (D-78)
- [x] Policies final with defaults (D-78); copy page `docs/policies/PASTE_INTO_SHOPIFY.html`. Writing them from here is denied (`write_legal_policies`), so Zed pastes (Z-41)
- [x] Listings: pack lines, names, 94% removed from descriptions; SKUs on 43 variants (D-79)
- [x] v3 theme: 30-day Promise on every page, shipping and reply-time facts, dispatch markers cleared, pee pads and mist sprayer packs, 60-day and lifetime warranty removed from the legacy odor pages (D-80). 33 files via upsert (md5 33/33) and 2 commits for legacy files
- [x] $0 checkout hole closed: 9 variants tracked at 0 stock; checkout now says "Out of stock" (D-81)
- [x] QA: string check on 31 pages (no "shipping cost at checkout", 60-day, lifetime or pack markers; 23 guarantee seals at 30 days with 4 terms); axe and banned-word sweep (`qa/sweep-evening/`)
- [ ] Zed: paste policies (Z-41), create the 10 plans (Z-42), litter off US checkout (Z-36), publish v3 (gate 1)
