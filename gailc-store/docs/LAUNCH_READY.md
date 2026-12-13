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
| Prices | 34 approved launch prices live (D-71). The 9 $0 variants are tracked at 0 stock, so they show "Sold out" and checkout refuses them (D-81). SKUs on all 43 variants (D-79) |
| Subscriptions | Shopify Subscriptions app installed. Theme picker ready (one-time or plan, per variant, auto-renewal terms). 10 plans ready to create in the app (`SUBSCRIPTIONS_SETUP.md`) |
| Proof | Real dated reviews with source, buyer photos, lab result with report number, no invented stats; legacy "2,000+ reviews" replaced with the real 539 (D-74) |
| Clean-up | Ouyify subscription block removed from both legacy odor pages on v3 (Z-7) |
| Shipping | US market: free standard (7 to 14 business days) and express $5.90 (4 to 8), verified in checkout (D-78) |
| Policies | Final refund, shipping, terms, subscription and contact text; one-click copy page `docs/policies/PASTE_INTO_SHOPIFY.html` (D-78) |
| Promise | One promise on every page and in the checkout notice: 30 days, refund without a return; the unapproved 60-day guarantee and lifetime warranty are gone from v3 (D-80) |
| QA | Final sweep, 36 pages at 390 and 1440 (`qa/sweep-final/`); Lighthouse in `qa/` |

## Go-live: what only Zed can do

### A. In Shopify admin (the connector cannot)

1. **Payments: active.** The 13 Dec test checkout offered credit card, Shop Pay, Apple Pay, PayPal, Google Pay and Venmo. The old checkout notice ("award-winning, 24/7") is replaced on v3 and goes live with it (Z-40).
2. **Ad tracking: later** (your call, 13 Dec). When ads start: Facebook & Instagram and TikTok sales channels with purchase events.
3. **Subscriptions:** the app is installed. Create the 10 plans in it (`SUBSCRIPTIONS_SETUP.md`, about 15 minutes) and keep its "Subscription widget" embed off. Plans must be made in the app, or renewals are never billed.
4. **Ouyify:** if the Ouyify app is still installed, uninstall it (Apps). The theme no longer uses it.
5. **Policies:** open `docs/policies/PASTE_INTO_SHOPIFY.html`, then Settings → Policies → Copy → paste → Save for each of the 5 (5 minutes). The connector cannot write policies.

### B. Approvals (say yes per line, Claude does the rest)

| # | Change | Gate | What exactly changes |
|---|---|---|---|
| 1 | ~~US shipping (blocker)~~ **Done 13 Dec** | store setting | On your yes: (a) General profile got a "United States" zone, "Free standard shipping" $0.00; (b) because the store uses market-driven shipping, the **United States market** got shipping turned on with one flat rate "Free standard shipping" $0.00 USD from "Shop location". **Checked after:** products read `available: true`, add-to-cart 200, and a test cart reached the payment step with "Free standard shipping FREE", total $49.99 (`qa/final/checkout-payment-step.png`). No order placed |
| 2 | **Mineral litter off US checkout** | 3 / store setting | Its 4 kg and 20 kg bags are over the 2 kg parcel limit and the "20 kg" variant is priced as 8 kg. Move it to its own delivery profile with no US rate (or set it to draft) until US stock exists |
| 3 | ~~Refill packs~~ **Closed:** approved prices kept; listings promise three refills (D-79) | — | — |
| 4 | **Remove 4 Chamomile variants** (Z-35) | 3 | Deletes the four $0 Chamomile variants on the dog spray and the cat sprayer. They are already unorderable ("Sold out", D-81) |
| 5 | **Mist Gun page on both odor listings** (Z-32) | 3, at publish | Template suffix `mist-gun` on `gailc-dog-odor-spray` and `gailc-refillable-pet-odor-sprayer`, set in the same minute as step 6, so both listings open the combined page |
| 6 | **Publish v3** | 1 | v3 becomes the live theme; v2 stays in the library for a one-click rollback |

Publishing also makes these public, so they need a yes too: **the 94% lab result** with its report number (you hold report 2024ZD01151R01, L-1), **the 4.9 rating** and its source (Z-26), and the **cat-household note on essential oils** in the Reed refill (Z-6). On the preview these carry markers; the live theme never shows markers.

### C. After publish (Claude)

- Check live home, Mist Gun page, cart and checkout up to the payment step (no order placed); one real test order only with your approval.
- Turn on the subscribe picker check once the plans exist.
- Lighthouse and axe on live.

## Ads: start here

1. Landing page: the Mist Gun page (both listings once step 5 is done).
2. Pixel purchase event firing on a test order before spending.
3. First budget on dog and cat owners separately with the two hooks in `products/gailc-mist-gun/persona.md`; cat ads only after the essential-oils note is settled (Z-6).
