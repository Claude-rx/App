# Progress

Updated 11 Dec 2026. **Current stop: CHECKPOINT 1 (Brand System). Waiting for Zed.**

Build theme: `GAILC Brand v2 — 2026-12-11` (unpublished, ID 187766734925).
Style guide: `https://gailcpet.com/?preview_theme_id=187766734925&view=gailc-style-guide`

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

## Phase 2 — Store-wide rollout (next, after approval)

- [ ] Header, mega/mobile menu, footer, announcement bar as live sections; retire the handle-switched header and footer
- [ ] Home page (hero, shop by pet, shop by need, hero product, Why GAILC, reviews, guarantee, FAQ teaser, email capture)
- [ ] Navigation: Shop Dogs · Shop Cats · Shop by Need · Our Story · Help
- [ ] Collection template: intro, need filter, banner; collection and page content off `/?view=` URLs
- [ ] Default product template: price fix wired in, "Sold out" and double-title fixed, no handle logic
- [ ] Pages: About, Care & order help, Customer reviews, Contact
- [ ] Cart and drawer: remove the countdown timer, true shipping message, refill upsell slot, trust line
- [ ] Search, 404, password, policies
- [ ] Remove Material Symbols font, the ipinfo call, and (if Zed agrees) the Ouyify script
- [ ] SEO: titles, descriptions, alt text, Product JSON-LD without `aggregateRating`, canonicals
- [ ] QA per page (390 and 1440, axe, Lighthouse)

## Phases 3 to 9

- [ ] Catalogue decisions table: dental water 8 → 2, odor family roles, bundles → **gate 3**
- [ ] `docs/PRICING.xlsx` → **gate 2** (blocked: needs supplier costs, A5)
- [ ] Template product sales page (20 sections, native sections + `gailc_page` metafields) → **Checkpoint 2**
- [ ] Remaining 19 sales pages
- [ ] Odor pages: 13 fixes, `docs/ODOR_PAGES_CHANGELOG.md` with 390/1440 screenshots
- [ ] SKUs, weights, HS codes, tags, product types, media order, feeds
- [ ] Full QA, final report → **gate 1**

## Open approvals

| Gate | What | State |
|---|---|---|
| Checkpoint 1 | Brand System | **Waiting** |
| Gate 2 | Prices | Not started; needs A5 |
| Gate 3 | Remove Chamomile variants; merge dental-water listings; redirects | Proposal comes in phase 3 |
| Store setting | US shipping zone with free shipping | Needs Zed |
| Store setting | Publish collections and three pages to the Online Store | Needs Zed (changes the live site) |
| Gate 5 | Ouyify script: remove or keep | Needs Zed |
| Gate 1 | Publish v2 | End of job |
