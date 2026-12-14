# Prompt for Claude Cowork (Claude in Chrome): create the 10 subscription plans

Paste everything inside the box into a Claude Cowork session on the computer where Chrome is logged in to the Shopify admin.

```text
You are setting up subscription plans for my Shopify store "Gailc Pet" (gailcpet.com, admin handle tqb0nn-fy) inside the official Shopify app called "Subscriptions" (by Shopify, already installed). Use Claude in Chrome in my already-logged-in Chrome. Work in a new tab.

WHY IN THE APP: plans must be created inside the Subscriptions app so that app owns them, bills the renewals and gives customers skip/pause/cancel. Do not use the API, a script, a different app or a bulk import.

HARD RULES
- Never type, ask for or reveal a password or 2FA code. If Shopify asks me to log in or verify, stop and tell me.
- Do not change any product, variant, price, compare-at price, inventory, collection, theme, policy, discount, shipping setting or any other app. Only create the 10 plans below and set the app's customer-portal options.
- Do not turn on the "Subscription widget" app embed and do not open the theme editor. My theme draws its own subscribe picker; the widget would show a second one.
- Do not place an order and do not open checkout.
- Do not delete anything. If a plan with the same title already exists, open it and correct it instead of creating a duplicate.
- Stop and ask me before: accepting any paid plan, charge or new terms in the app; anything that asks to install another app; anything you are not sure about.
- Leave try.gailcpet.com and Next Commerce alone.

STEP 1 - Open the app
Go to https://admin.shopify.com/store/tqb0nn-fy/settings/apps and open "Subscriptions".

STEP 2 - App settings (customer portal)
In the app's Settings, allow customers to skip, pause and cancel their subscriptions from their account, and to change the delivery frequency if that option exists. Keep every other default. Save.

STEP 3 - Create the 10 plans
For each row: Plans -> Create plan.
- Title: exactly as written.
- Products: add each product listed, then tick ONLY the variants listed and untick the others ("whole product" only where the row says so).
- Discount: type "Percentage off", value as written.
- Delivery frequency: unit "weeks". Add the first frequency, then add a second option with the second frequency and the SAME percentage. The first one is the default.
- Save. Then reopen the plan and check that the title, %, both frequencies and the variants are exactly right.

| # | Title | % off | Weeks (default first) | Product: variants to tick | Expected subscriber price |
|---|---|---|---|---|---|
| 1 | Fresh Home Refill Plan · Mist refills | 26 | 8, 12 | Dog Odor Sprayer: "Three reed-scent refills" AND Cat Odor Sprayer: "Three reed-scent refills" (not the sprayer kits, not chamomile) | $62.89 each |
| 2 | Fresh Home Refill Plan · Pump spray | 28 | 8, 4 | Pet Odor Pump Spray: "Cat home", "Dog home" | $44.63 / $45.35 |
| 3 | Fresh Bowl Plan | 28 | 8, 4 | Cat Dental Water: "305 mL"; Dog Dental Water: "305 mL"; Pet Dental Water: "Cat", "Dog" (not the 102 mL bottles) | $42.47 each |
| 4 | Paste Refill Plan | 32 | 8, 12 | Pet Toothpaste & Brush Set: "Cat toothpaste", "Dog toothpaste" (not "Toothpaste & brush") | $40.79 each |
| 5 | Ear Care Plan | 29 | 12, 6 | Pet Ear Cleaner: "Cat · 10 × 3 mL", "Dog · 10 × 5 mL" | $40.46 each |
| 6 | Bath Day Plan | 31 | 8, 12 | Dog Shampoo & Conditioner: "Shampoo", "Conditioner" (not "Shampoo & conditioner") | $48.98 each |
| 7 | Between-Baths Plan | 32 | 8, 12 | Waterless Bath Spray: "200 mL" | $40.11 |
| 8 | Pad Drop | 28 | 4, 6 | Dog Pee Pads: "Standard pack" (not "Trial pack") | $53.27 |
| 9 | Fresh Change Plan | 33 | 4, 6 | Cat Litter Companion (whole product, single variant) | $38.85 |
| 10 | Bowl Refill Plan | 20 | 12, 6 | Pet Bowl Cleaning Mousse: "300 mL" | $51.99 |

If the app's product picker only lets you add a whole product, add the whole product and tell me which plan that happened on (my theme still hides the plan on the wrong variants).
If the app's labels differ from the words above (for example "Subscription plan", "Purchase option", "Deliver every"), use the field that means the same thing and keep the values exactly.

STEP 4 - Check on the live store (no checkout)
Open these pages in a new tab, choose the variant, and confirm a "Subscribe & save" choice appears with the expected subscriber price and "Save N%":
- https://gailcpet.com/products/gailc-dog-odor-spray -> "Three reed-scent refills" -> $62.89, Save 26%
- https://gailcpet.com/products/gailc-refillable-pet-odor-sprayer -> "Three reed-scent refills" -> $62.89
- https://gailcpet.com/products/gailc-dog-pee-pads -> "Standard pack" -> $53.27
- https://gailcpet.com/products/gailc-cat-dental-water -> "305 mL" -> $42.47
Also confirm the subscribe choice does NOT appear on "Sprayer with two reed-scent refills" or the 102 mL dental bottle.
You may add one subscribed item to the cart to see the plan name on the cart page, then remove it. Never go to checkout.

STEP 5 - Report back to me
1. A table of the 10 plans as saved: title, %, frequencies, variants attached.
2. The customer-portal settings you saved.
3. The 4 storefront checks: what you saw, with a screenshot of each.
4. Anything you could not do or did differently, and why.
Close the tabs you opened.
```

After it reports back, tell Claude Code "plans are done": it re-checks every product page, the cart and checkout up to the payment step (no order), and removes the leftover plan notes (Z-42).
