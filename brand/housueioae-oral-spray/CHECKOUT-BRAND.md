# Checkout brand sheet: Ouyify funnel checkout

The card, Apple Pay and PayPal buttons on the sales page open the **Ouyify** checkout (`/a/s/checkout/…`), not Shopify's. Its look is set in the app's layout editor:
https://admin.shopify.com/store/1trtar-qv/apps/ouyify-12/app/funnel-checkout-layout-view/20693

No API or theme file reaches that editor, so these settings are entered by hand (or by Claude in Chrome in the owner's logged-in browser; brief at the end). The app's own field names may differ: match each one by meaning.

**Fix first:** the checkout's current logo image says "Served 10,000+ customers" with customer faces. The store has 0 orders, so that claim is invented; replace the image with the logo below (CLAIMS-CHECKLIST B3).

The editor (seen 2026-12-06): Components list on the left (Mobile Order Summary, Checkout Header, Countdown, Express Checkout, Contact, Delivery, Shipping Method, Tip, Payment > Credit Card Form …), Live Preview in the middle, **Base** (page title, favicon URL, logo, width) and **Theme** tabs on the right. Countdown and Tip were already off.

## Logo and icon (already in Shopify Files)

| Use | File | Size |
|---|---|---|
| Checkout header logo (light background) | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout.png?v=1796559731 | 1200 × 237, transparent PNG |
| Logo for a dark header, if the editor uses one | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout-reverse.png?v=1796559731 | 1200 × 237, transparent PNG |
| Favicon / small icon | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-mark-512.png?v=1796559731 | 512 × 512, transparent PNG |

Same files in the repo: `logo/housueioae-logo.png`, `logo/housueioae-logo-reverse.png`, `logo/housueioae-mark-512.png`. Logo display width: about 180 px on desktop, 140 px on mobile; centred or left, as the editor allows.

## Colours (the sales page's own)

| Setting | Value | Note |
|---|---|---|
| Page background | `#FFFCFA` | warm white |
| Order summary / sidebar background | `#FFF8E8` | cream |
| Main text | `#1A1A1A` | ink |
| Secondary text | `#5E574E` | muted |
| Borders and field outlines | `#E6DCCB` | |
| Field background | `#FFFFFF` | |
| Focus ring / accent | `#F0A000` | |
| **Primary button** (Pay now / Complete order) | background `#F5B400`, text `#1A1A1A`, 2 px border `#1A1A1A` | the sunflower button from the page |
| Primary button hover | `#F0A000` | |
| Secondary buttons | background `#FFFFFF`, text `#1A1A1A`, 1 px border `#1A1A1A` | |
| Links | `#1A1A1A`, underlined | |
| Errors | `#E31C23` | red only for errors |
| Success / savings text | `#1A1A1A` on `#FFF1C9` | not green, to stay on brand |

## Type and shape

- **Font:** Poppins (Google Fonts). Headings 700, body 400–500, buttons 800, uppercase, slight letter-spacing. If the editor has no Poppins, use the closest geometric sans (Montserrat), else the system font.
- **Corners:** buttons fully rounded (pill, 999 px); fields and cards 12 px.
- **Button height:** 56–60 px; full width on mobile.

## Words (only what is true)

| Spot | Text |
|---|---|
| Pay button | `Complete my order` (or the app's default) |
| Under the pay button | `Secure checkout. Card, Apple Pay or PayPal.` |
| Shipping note | `Ships in 1–3 business days, then an estimated 10–20 business days in transit.` |
| Order problems | `Arrives damaged or wrong? Email a photo within 7 days of delivery and we'll replace or refund it.` |
| Subscription line (only when Subscribe & save is in the order) | `Subscribe & save: 20% off, the same order every 30 days. Skip or cancel anytime by emailing support@housueioae.com.` |
| Free guides (**only after** the bonus email snippet is pasted, see OFFER.md "Delivery") | `Your free digital guides arrive by email with your order confirmation.` |
| Help | `Questions? support@housueioae.com · +1 (507) 650-6299` |

## Turn off (if the app shows them by default)

These would put claims on the checkout the store can't back, so they stay off:

- countdown timers, "reserved for 10:00", "X people are viewing", "only N left";
- star ratings, review widgets or testimonials (the product has 0 reviews);
- "money-back guarantee", "30-day guarantee", "risk-free" badges (the policy covers only damaged or wrong items);
- "free shipping" (not confirmed for the US), "Made in USA", "as seen on", Trustpilot or award badges;
- **pre-ticked** add-ons: shipping protection, insurance, order bumps or extra bottles must start unticked;
- generic security seals the store doesn't hold (e.g. a "Norton/McAfee secured" badge). Card-brand and PayPal/Apple Pay logos are fine.

## After saving

1. Open the sales page on your phone, choose **Buy 2 + Get 1 Free**, tap **Pay with debit/credit card**, and check the checkout shows the logo, colours, the right item and price ($47.98 with Subscribe & save, $59.98 without).
2. Place one real order to confirm payment and the order confirmation email.

Automated browsers get "Unauthorized" from this checkout (seen 2026-12-06, on both the v5 and v4 themes), so this check has to happen on a real phone.

## Brief for Claude in Chrome (paste into the extension while logged in to Shopify)

> Open https://admin.shopify.com/store/1trtar-qv/apps/ouyify-12/app/funnel-checkout-layout-view/20693 . In this checkout layout editor, apply the Housueioae brand: logo = upload or link https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout.png?v=1796559731 (about 180 px wide); favicon = https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-mark-512.png?v=1796559731 ; page background #FFFCFA; order summary background #FFF8E8; text #1A1A1A; secondary text #5E574E; borders #E6DCCB; accent/focus #F0A000; primary button background #F5B400 with text #1A1A1A and a 2 px #1A1A1A border, hover #F0A000, pill-shaped corners; secondary buttons white with #1A1A1A text and border; links #1A1A1A underlined; errors #E31C23; font Poppins (else Montserrat); field corners 12 px. Text: under the pay button "Secure checkout. Card, Apple Pay or PayPal."; shipping note "Ships in 1–3 business days, then an estimated 10–20 business days in transit."; help line "Questions? support@housueioae.com · +1 (507) 650-6299". Turn OFF any countdown timer, stock or visitor counter, reviews or star ratings, money-back or risk-free guarantee badge, free-shipping claim, "Made in USA", Trustpilot or award badges, and make sure no add-on (shipping protection, insurance, order bump) is pre-ticked. Don't change prices, products, payment settings or the subscription. Show me the preview before you save, then save.
