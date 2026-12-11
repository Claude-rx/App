# Progress

Updated 11 Dec 2026. **Current stop: CHECKPOINT 2 (first product sales page). Waiting for Zed.**

Build theme: `GAILC Brand v2 (build) — 2026-12-11` (unpublished, ID 187774828621). Preview: `https://gailcpet.com/?preview_theme_id=187774828621`
Template sales page: `https://gailcpet.com/products/gailc-dog-dental-water?preview_theme_id=187774828621`
Live theme: `GAILC Brand v2 — 2026-12-11` (ID 187766734925), published in the admin on 11 Dec at 16:22 UTC, not by this job (D-25). No file on it has been written since.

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
- [ ] The two odor pages still use the old layout and still show `$0.00` and a script error (same as live). Fixed in Part 8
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
- [ ] **Cart to checkout: blocked.** Add-to-cart is refused with "already sold out" on every product (price 0, no US shipping zone). No order was placed or attempted (Z-16)
- [ ] 18 placeholders remain in the deck, all listed in `LAUNCH_TODO.md`
- [ ] **Zed: approve the page, or send changes**

## Next, after approval

- [ ] Part 8: the two odor pages (dog and cat), 13 fixes, `docs/ODOR_PAGES_CHANGELOG.md`
- [ ] Sales pages for the other 21 listings, same system (deck → validate → compile → QA)
- [ ] Catalogue decisions table: dental water 8 → 2, odor family roles, bundles → **gate 3**
- [ ] `docs/PRICING.xlsx` → **gate 2** (blocked: needs supplier costs, A5)
- [ ] SKUs, weights, HS codes, product types, media order, feeds
- [ ] Full QA, final report → **gate 1**

## Open approvals

| Gate | What | State |
|---|---|---|
| — | **Was the 16:22 UTC publish of `GAILC Brand v2 — 2026-12-11` intended?** | **Needs Zed** (D-25, Z-17) |
| Checkpoint 1 | Brand System | No answer yet; work continued on the recommended defaults |
| Checkpoint 2 | Dog Dental Water sales page | **Waiting** |
| Gate 2 | Prices: every variant is 0.00 | Needs A5 (costs) or Zed's prices |
| Store setting | US shipping zone and rates. Today: Hong Kong only | Needs Zed |
| Gate 3 | Remove Chamomile variants; merge dental-water listings; redirects | Proposal follows |
| Store setting | Publish the About, Help and Reviews pages | Needs Zed (changes the live site) |
| Gate 5 | Ouyify script: remove or keep | Needs Zed |
| Gate 1 | Publish the build theme | End of job |
