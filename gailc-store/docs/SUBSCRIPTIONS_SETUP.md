# Shopify Subscriptions: setup sheet

**Status (13 Dec 2026).** Gate 5 is approved for the official **Shopify Subscriptions** app. The connector cannot install apps, so Zed installs it (about 2 minutes), then creates the 10 plans below. Each plan is checked against the price model (`docs/PRICING.xlsx`, same rules as D-62): **at least 30% profit over 4 deliveries, and the first box at $0 or better.** Every row passes.

The theme is ready. The product form reads the plans Shopify creates (`snippets/gailc-plan.liquid`): one-time or subscribe, the subscriber price, "Save N%", and `selling_plan` sent to the cart. The cart shows the plan name.

## 1. Install

1. Open https://apps.shopify.com/search?q=Shopify%20Subscriptions and install **Shopify Subscriptions** (by Shopify).
2. The store qualifies: the Admin API reports `eligibleForSubscriptions: true`. Shopify needs one of these payment providers to bill renewals: **Shopify Payments**, PayPal Express, Authorize.net, Adyen or Stripe (select merchants only). [CONFIRM: payment provider on this store; the connector cannot read it]
3. In **Online Store → Themes → Customize → App embeds**, leave **"Subscription widget" off**. The GAILC theme draws its own picker; turning the widget on would show two.
4. In the app's settings, allow customers to **skip, pause and cancel** from their account (the pages promise this).

## 2. Create the plans

In the app: **Plans → Create plan**. For each row: Title, then Products (tick only the variants listed), then "Discount and frequency options": Discount type **Percentage off** and the value, Delivery frequency in **weeks**, then **Option** to add the second frequency with the same discount. Save.

| # | Plan title (in the app) | Discount type | Value | Delivery frequency options | Products → tick only these variants | Subscriber price | Status |
|---|---|---|---|---|---|---|---|
| 1 | Fresh Home Refill Plan · Mist refills | Percentage off | 26% | every 8 weeks and every 12 weeks (first is the default) | GAILC Dog Odor Spray: **Three reed-scent refills**<br>Cat Odor Sprayer: **Three reed-scent refills** | $62.89 (was $84.99)<br>$62.89 (was $84.99) | Wait: the refill variant is priced as the 6-refill pack (decision below) |
| 2 | Fresh Home Refill Plan · Pump spray | Percentage off | 28% | every 8 weeks and every 4 weeks (first is the default) | Pet Odor Pump Spray: **Cat home**<br>Pet Odor Pump Spray: **Dog home** | $44.63 (was $61.99)<br>$45.35 (was $62.99) | Ready |
| 3 | Fresh Bowl Plan | Percentage off | 28% | every 8 weeks and every 4 weeks (first is the default) | Cat Dental Water: **305 mL**<br>Dog Dental Water: **305 mL**<br>Pet Dental Water: **Cat**<br>Pet Dental Water: **Dog** | $42.47 (was $58.99)<br>$42.47 (was $58.99)<br>$42.47 (was $58.99)<br>$42.47 (was $58.99) | Ready |
| 4 | Paste Refill Plan | Percentage off | 32% | every 8 weeks and every 12 weeks (first is the default) | Pet Toothpaste & Brush Set: **Cat toothpaste**<br>Pet Toothpaste & Brush Set: **Dog toothpaste** | $40.79 (was $59.99)<br>$40.79 (was $59.99) | Ready |
| 5 | Ear Care Plan | Percentage off | 29% | every 12 weeks and every 6 weeks (first is the default) | Pet Ear Cleaner: **Cat · 10 × 3 mL**<br>Pet Ear Cleaner: **Dog · 10 × 5 mL** | $40.46 (was $56.99)<br>$40.46 (was $56.99) | Ready |
| 6 | Bath Day Plan | Percentage off | 31% | every 8 weeks and every 12 weeks (first is the default) | Dog Shampoo & Conditioner: **Shampoo**<br>Dog Shampoo & Conditioner: **Conditioner** | $48.98 (was $70.99)<br>$48.98 (was $70.99) | Ready |
| 7 | Between-Baths Plan | Percentage off | 32% | every 8 weeks and every 12 weeks (first is the default) | Waterless Bath Spray: **200 mL** | $40.11 (was $58.99) | Ready |
| 8 | Pad Drop | Percentage off | 28% | every 4 weeks and every 6 weeks (first is the default) | Dog Pee Pads: **Standard pack** | $53.27 (was $73.99) | Ready |
| 9 | Fresh Change Plan | Percentage off | 33% | every 4 weeks and every 6 weeks (first is the default) | Cat Litter Companion: **(single variant)** | $38.85 (was $57.99) | Ready |
| 10 | Bowl Refill Plan | Percentage off | 20% | every 12 weeks and every 6 weeks (first is the default) | Pet Bowl Cleaning Mousse: **300 mL** | $51.99 (was $64.99) | Ready |

**If the product picker only takes whole listings,** add the whole listing. The theme still offers a plan only on the variants above. `snippets/gailc-plan-skip.liquid` lists the variants that never get one: the gun-and-refills kits, the Chamomile kits, the 102 mL dental bottles, Toothpaste & brush, Shampoo & conditioner and the Trial pack. Whole listings with no plan: Pet Odor Mist Sprayer (gun only; its refills plan lives on the two refill variants), Pocket Grooming Wipes, Pet Toothbrush, Folding Litter Box, Mineral Clumping Cat Litter.

**Why "Percentage off" and not "Fixed price".** Fixed price is one number per plan. On a listing with two variants at different prices it would sell both at the same price. A percentage keeps every variant in proportion, and each percentage above was set so the lowest-margin variant on the plan still passes the floor.

**Why these rhythms.** The first frequency matches the page ("every 8 weeks" and so on). The second suits single bottles that go faster (pump spray, 305 mL dental water) or homes that use less (toothpaste, shampoo).

## 3. Not yet

| Plan | Why it waits | What unlocks it |
|---|---|---|
| Fresh Home Refill Plan · Mist refills (row 1) | The variant "Three reed-scent refills" is priced at $84.99, the price of the **6-refill** pack (O3). A subscriber would pay $62.89 for three refills | Gate 3: make the variant 6 refills (Z-28), or gate 2: set a 3-refill price, then the plan follows from it (Z-34) |
| Daily Vial Plan (Liquid Probiotic) | Serving size unknown, so the delivery rhythm is unknown (blocker in OFFERS). Math is ready: 31%, every 2 or 4 weeks, $36.56 cat, $45.53 dog | Serving size [CONFIRM] |
| Walk Wipes Plan (Pocket Grooming Wipes) | The only variant is one pack of 10 at $18.99; the cheapest plan that passes the floor is $30.45, above the one-time price | 3-pack variant (W2, Z-28) at $51.99 / $34.99 |
| Pocket Spray, Little Spots, Reward Jar (×3) | No supplier cost, so no price (the variants are still $0.00) | Supplier costs (O-3) |

## 4. After the plans exist

Tell Claude. It checks on the preview theme: the picker shows on the right variants only, the price and "Save N%" are Shopify's own, the cart shows the plan, and checkout reaches the payment step. No order is placed. Then it removes the `[CONFIRM: subscriptions app…]` markers from the pages.

## 5. Profit check per variant

Floor = the higher of (landed cost + card fixed fee + fixed cost per order + CPA spread over 4 deliveries) ÷ 0.641 and the price where the first box breaks even. Inputs from the sheet's Assumptions tab.

| Plan | Variant | Unit | Landed cost | Floor | Subscriber price | First-box profit | Renewal profit | Profit over 4 deliveries |
|---|---|---|---|---|---|---|---|---|
| Fresh Home Refill Plan · Mist refills | Three reed-scent refills | O3 | $32.77 | $62.39 | $62.89 | $5.31 | $23.81 | 30.5% |
| Fresh Home Refill Plan · Mist refills | Three reed-scent refills | O3 | $32.77 | $62.39 | $62.89 | $5.31 | $23.81 | 30.5% |
| Fresh Home Refill Plan · Pump spray | Cat home | O5 | $18.22 | $41.78 | $44.63 | $2.68 | $21.18 | 37.1% |
| Fresh Home Refill Plan · Pump spray | Dog home | O4 | $18.74 | $42.33 | $45.35 | $2.84 | $21.34 | 36.9% |
| Fresh Bowl Plan | 305 mL | D1 | $16.72 | $40.19 | $42.47 | $2.15 | $20.65 | 37.7% |
| Fresh Bowl Plan | 305 mL | D1 | $16.72 | $40.19 | $42.47 | $2.15 | $20.65 | 37.7% |
| Fresh Bowl Plan | Cat | D1 | $16.72 | $40.19 | $42.47 | $2.15 | $20.65 | 37.7% |
| Fresh Bowl Plan | Dog | D1 | $16.72 | $40.19 | $42.47 | $2.15 | $20.65 | 37.7% |
| Paste Refill Plan | Cat toothpaste | T1 | $16.88 | $40.36 | $40.79 | $0.41 | $18.91 | 35.0% |
| Paste Refill Plan | Dog toothpaste | T1 | $16.88 | $40.36 | $40.79 | $0.41 | $18.91 | 35.0% |
| Ear Care Plan | Cat · 10 × 3 mL | E1 | $14.81 | $38.16 | $40.46 | $2.17 | $20.67 | 39.6% |
| Ear Care Plan | Dog · 10 × 5 mL | E2 | $15.07 | $38.43 | $40.46 | $1.91 | $20.41 | 39.0% |
| Bath Day Plan | Shampoo | S1 | $23.94 | $48.61 | $48.98 | $1.05 | $19.55 | 30.5% |
| Bath Day Plan | Conditioner | S2 | $24.04 | $48.77 | $48.98 | $0.95 | $19.45 | 30.3% |
| Between-Baths Plan | 200 mL | B1 | $16.37 | $39.82 | $40.11 | $0.28 | $18.78 | 35.3% |
| Pad Drop | Standard pack | P2 | $26.17 | $52.09 | $53.27 | $2.86 | $21.36 | 31.4% |
| Fresh Change Plan | (single variant) | L3 | $15.44 | $38.83 | $38.85 | $0.02 | $18.52 | 35.8% |
| Bowl Refill Plan | 300 mL | H1 | $20.29 | $43.98 | $51.99 | $7.54 | $26.04 | 41.2% |

Sources: [Shopify Subscriptions setup](https://help.shopify.com/en/manual/products/purchase-options/subscriptions/shopify-subscriptions/setup), [add and edit plans](https://help.shopify.com/en/manual/products/purchase-options/subscriptions/shopify-subscriptions/manage-subscriptions/add-edit-plans), [considerations](https://help.shopify.com/en/manual/products/purchase-options/subscriptions/shopify-subscriptions/considerations).
