# GAILC store: final version and go-live runbook

**Final version (preview, not live yet):** https://gailcpet.com/?preview_theme_id=187795144781
Theme: `GAILC v3` (id 187795144781, unpublished). The live site still runs `GAILC Brand v2 (build)` until gate 1.

Main ad landing page: **GAILC Mist Gun**, one page for dog and cat owners:
https://gailcpet.com/products/gailc-dog-odor-spray?view=mist-gun&preview_theme_id=187795144781

## What is finished

| Area | State |
|---|---|
| Design | Brand system v3, home, 4 collections, cart, search, contact, 404, 24 product pages on the 20-section sales structure, Mist Gun page for cold traffic |
| Copy | Persona-led copy on every page, named offers, systems and plans; banned-word scan clean |
| Prices | 34 approved launch prices live in Shopify (D-71). Cards and structured data use only priced variants; $0 variants and unpriced products stay hidden until they get a price (D-73) |
| Subscriptions | Theme picker ready (one-time or plan, per-variant, auto-renewal terms line). 10 plans specified in `SUBSCRIPTIONS_SETUP.md` |
| Proof | Real dated reviews with source, buyer photos, lab result with report number, no invented stats; legacy "2,000+ reviews" replaced with the real 539 (D-74) |
| Clean-up | Ouyify subscription block removed from both legacy odor pages on v3 (Z-7) |
| Policies | Refund, shipping, terms (with subscription terms) and contact drafts in `docs/policies/` |
| QA | Final sweep, 36 pages at 390 and 1440 (`qa/sweep-final/`); Lighthouse in `qa/` |

## Go-live: what only Zed can do

### A. In Shopify admin (the connector cannot)

1. **Payments:** Settings → Payments, check Shopify Payments (or PayPal Express) is active. Subscriptions need it.
2. **Ad tracking:** install **Facebook & Instagram** and **TikTok** from the Shopify App Store and connect your pixels, with purchase events on. Today only Shopify's own pixels run.
3. **Subscriptions:** install **Shopify Subscriptions** and create the 10 plans (`SUBSCRIPTIONS_SETUP.md`). Keep its "Subscription widget" embed off.
4. **Ouyify:** if the Ouyify app is still installed, uninstall it (Apps). The theme no longer uses it.
5. **Policies:** fill the `[CONFIRM]` facts in `docs/policies/` (legal name, address, handling time, delivery window), then I write them to Settings → Policies.

### B. Approvals (say yes per line, Claude does the rest)

| # | Change | Gate | What exactly changes |
|---|---|---|---|
| 1 | **US shipping (blocker)** | store setting | **Step 1 done 13 Dec (your yes):** the General profile now has a "United States" zone, all states, "Free standard shipping" $0.00. **It does not reach checkout:** the store uses market-driven shipping, so checkout reads shipping from each market, and the United States market has none set (`delivery.shipping: null`; Hong Kong has its two HKD rates). Products still read "Sold out" to US visitors after step 1. **Step 2, waiting for your yes:** United States market gets shipping turned on with one flat rate "Free standard shipping" $0.00 USD from "Shop location". Admin route if you prefer: Settings → Markets → United States → Shipping. Matches "Free US shipping on every order"; prices already include shipping |
| 2 | **Mineral litter off US checkout** | 3 / store setting | Its 4 kg and 20 kg bags are over the 2 kg parcel limit and the "20 kg" variant is priced as 8 kg. Move it to its own delivery profile with no US rate (or set it to draft) until US stock exists |
| 3 | **Refill packs** (Z-34) | 2 or 3 | (a) make the packs 6 refills and gun + 3 refills, prices stay; or (b) keep the packs, new lower prices |
| 4 | **Remove 4 Chamomile variants** (Z-35) | 3 | Deletes the four $0 Chamomile variants on the dog spray and the cat sprayer |
| 5 | **Mist Gun page on both odor listings** (Z-32) | 3, at publish | Template suffix `mist-gun` on `gailc-dog-odor-spray` and `gailc-refillable-pet-odor-sprayer`, set in the same minute as step 6, so both listings open the combined page |
| 6 | **Publish v3** | 1 | v3 becomes the live theme; v2 stays in the library for a one-click rollback |

Publishing also makes these public, so they need a yes too: **the GAILC Promise** (30 days, refund without a return, Z-3), **the 94% lab result** with its report number (you hold report 2024ZD01151R01, L-1), **the 4.9 rating** and its source (Z-26), and the **cat-household note on essential oils** in the Reed refill (Z-6). On the preview these carry markers; the live theme never shows markers.

### C. After publish (Claude)

- Check live home, Mist Gun page, cart and checkout up to the payment step (no order placed); one real test order only with your approval.
- Turn on the subscribe picker check once the plans exist.
- Lighthouse and axe on live.

## Ads: start here

1. Landing page: the Mist Gun page (both listings once step 5 is done).
2. Pixel purchase event firing on a test order before spending.
3. First budget on dog and cat owners separately with the two hooks in `products/gailc-mist-gun/persona.md`; cat ads only after the essential-oils note is settled (Z-6).
