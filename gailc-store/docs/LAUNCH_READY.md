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

1. **Payments: active.** The 13 Dec test checkout offered credit card, Shop Pay, Apple Pay, PayPal, Google Pay and Venmo. Nothing to do unless you want to check payout details. **One checkout claim to check:** the payment box says "Your order includes free returns and 24/7 access to our award-winning customer service". That text is set in checkout settings, not the theme; "award-winning" and "24/7" need proof or removal [CONFIRM] (Z-40)
2. **Ad tracking:** install **Facebook & Instagram** and **TikTok** from the Shopify App Store and connect your pixels, with purchase events on. Today only Shopify's own pixels run.
3. **Subscriptions:** install **Shopify Subscriptions** and create the 10 plans (`SUBSCRIPTIONS_SETUP.md`). Keep its "Subscription widget" embed off.
4. **Ouyify:** if the Ouyify app is still installed, uninstall it (Apps). The theme no longer uses it.
5. **Policies:** fill the `[CONFIRM]` facts in `docs/policies/` (legal name, address, handling time, delivery window), then I write them to Settings → Policies.

### B. Approvals (say yes per line, Claude does the rest)

| # | Change | Gate | What exactly changes |
|---|---|---|---|
| 1 | ~~US shipping (blocker)~~ **Done 13 Dec** | store setting | On your yes: (a) General profile got a "United States" zone, "Free standard shipping" $0.00; (b) because the store uses market-driven shipping, the **United States market** got shipping turned on with one flat rate "Free standard shipping" $0.00 USD from "Shop location". **Checked after:** products read `available: true`, add-to-cart 200, and a test cart reached the payment step with "Free standard shipping FREE", total $49.99 (`qa/final/checkout-payment-step.png`). No order placed |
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
