# Grand Slam Offer: Housueioae Pet Tooth Cleaning Spray

Built with the create-hormozi-offer pattern ($100M Offers) against the buyer persona in `research/` and the persona hand-off: the Brushing-Battle, Kiss-Distance US dog parent (30 to 65) who wants kissable breath without a nightly wrestling match, fears a scam brand, a pet that refuses, GI upset and a vet bill, and compares us with $6 to $15 Amazon sprays.

Formatting follows the pattern's rule: Markdown with no bold or italics.

## Hormozi's likely read (10 bullets, 16 words max)

Positive

1. Starving crowd: dog parents feel daily disgust, guilt and fear of a $2,000 anesthesia dental.
2. Instant win is visible tonight: mint-fresh breath right after the first spray, at kiss distance.
3. Effort collapses from a nightly brushing fight to ten seconds at dinner. That is real value.
4. Bundles plus Subscribe and save fit a daily habit and lift lifetime value naturally.
5. Honest limits (no tartar removal) raise believability in a category full of miracle claims.

Negative

6. Sold alone at $29.99 it is a commodity next to $8 Amazon sprays.
7. No money-back guarantee leaves the biggest risk, "my dog will refuse it", fully on the buyer.
8. Zero reviews and zero orders: proof must come from transparency, education and real category quotes.
9. Ten to twenty business days of transit kills urgency and invites "where is my order" refunds.
10. The name Housueioae is hard to say; the offer needs a memorable name that carries the outcome.

## Three offers

### Offer 1. The No-Fight Fresh Breath Kit (value stack, chosen and built)

- Get the spray plus a step-by-step plan that makes your dog accept it, even if they fight the brush.
- Every order: the No-Fight Spray Method, a 14-day plan from first sniff to a 10-second ritual (PDF).
- 3-month routine: also the 30-Day Kiss Test Tracker and the Vet-Visit Ready Card (PDFs), plus 1 bottle free.
- 5-bottle routine: everything above, 2 bottles free, and a sealed mystery bonus revealed in your order email (digital).
- Make-It-Right Promise: arrives damaged, leaking or wrong? Photo within 7 days of delivery and we replace or refund it.
- No-Fight Help Promise: if your dog won't take it, email us and we coach you through the plan, one-on-one.
- Daily price shown next to every option: about $1.00, $0.67 or $0.60 a day.

Why it wins: each bonus kills one named objection. The method kills "my dog will refuse it" (refund driver 2). The tracker kills "I'll forget" and "is it working?" (refund driver 1). The vet card kills "am I delaying the vet?" (objection 9). The mystery bonus pulls the 5-bottle tier without a price cut.

### Offer 2. The 14-Day Kiss Test (conditional guarantee, owner decision)

- Spray once a day at dinner for 14 days and log the Kiss Test on the tracker.
- If you can't lean in for a kiss by day 14, email your tracker and we refund the first bottle.
- Keep the bonuses. Bundles refund one bottle; unopened extra bottles follow the normal policy.
- Same Make-It-Right and No-Fight Help promises as Offer 1.

Not live. The store's refund policy currently says it does not offer change-of-mind returns, so this guarantee cannot be advertised until the owner adopts it and adds it to the refund policy (draft text below). It is the strongest single upgrade available: it turns the tracker into the claim process and makes the risk ours.

### Offer 3. Kissable Breath on Autopilot (continuity)

- Subscribe and save 20 percent: a fresh bottle every 30 days, cancel anytime by email.
- First box includes the full kit: method, tracker and Vet-Visit Ready Card.
- Never run out between transits: the second bottle ships before the first is empty.
- Same promises as Offer 1.

Not built as a separate page element; the store's Subscribe and save option carries it, and **since v4 the hero opens on it** (owner's brief). The hero shows per-day prices at the subscription price. v4 also spelled out the terms in a line next to the buy buttons; **v5 removed that line** (owner's brief), so the terms now come from the store's widget above the buttons ("Subscribe & save, SAVE 20%, Delivered every 30 Days or cancel anytime"), the Subscribe & save accordion, the FAQ and checkout (CLAIMS-CHECKLIST, Subscribe & save row). The page does not promise subscribers more than the tier's gifts, so the email snippet treats a subscription like any other order of that size; each renewal order gets the same links again, which does no harm. To add the kit to first subscription orders, extend the snippet with a `line.selling_plan_allocation` check and say so on the page.

## What was built (Offer 1)

| Tier (label since v5) | Bottles | Price | Free bottles | Bonuses (digital, sent by email) |
|---|---|---|---|---|
| **Buy 1** | 1 | $29.99 | 0 | No-Fight Spray Method |
| **Buy 2 + Get 1 Free** | 3 | $59.98 | 1 | No-Fight Spray Method, 30-Day Kiss Test Tracker, Vet-Visit Ready Card |
| **Buy 3 + Get 2 Free** | 5 | $89.97 | 2 | All of the above, plus the mystery bonus |

Where the offer shows (v4, labels from v5): the hero picker (Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free, the owner's wording) (tier images with free-bottle ribbons, per-day captions, and the **free-gifts strip**, where the four covers lock and unlock with the bottle count: 1 → 1 gift, 3 → 3, 5 → 4), carousel slide 12, the Free gifts section and the offer cards.

Bonus files (in `bonuses/`, built by `build/bonuses.py`, uploaded to Shopify Files):

| File | What it is | Objection it removes |
|---|---|---|
| `housueioae-no-fight-spray-method.pdf` | 14-day plan from first sniff to the 10-second ritual, with troubleshooting and when to stop | "My dog will refuse it" |
| `housueioae-30-day-kiss-test-tracker.pdf` | Printable fridge chart: tick the spray, score the kiss test, note the meal it's tied to | "I'll forget" / "Is it working?" |
| `housueioae-vet-visit-ready-card.pdf` | 30-second lip-lift check, the signs to call your vet (AVMA), questions for the next dental exam | "Am I delaying vet care?" |
| `housueioae-reward-kitchen.pdf` | The mystery bonus: 10 dog-safe rewards of one to three ingredients that make spray time a treat, with the ASPCA do-not-feed list | "My dog hates the taste" |

Rules kept:

- No dollar values on bonuses. A "$47 value" for a guide we wrote and give away would be an invented price (FTC Guides 16 CFR 233.1 and 251.1).
- The mystery bonus is labelled digital everywhere, so nobody expects a physical gift.
- No deadline, countdown or stock counter. The only urgency is real: the delivery window, with dates computed from today.
- Every bonus is deliverable today. Nothing on the page promises something the store can't send.

## Delivery (owner step, about 3 minutes)

Shopify's Admin API cannot edit notification templates, so the bonus links go in by hand:

1. Shopify admin, Settings, Notifications, Customer notifications, Order confirmation, Edit code.
2. Paste the whole of `bonuses/order-confirmation-snippet.liquid` just before the "Order summary" heading (search the code for it), then Save.
3. Do the same in Shipping confirmation, so a customer who misses the first email gets the links again.
4. Place a test order and check the email shows the right guides for the tier.

The snippet counts bottles across the whole order (1-bottle x 1, 3-bottle x 3, 5-bottle x 5, times quantity), so three single bottles earn the same guides as the 3-bottle routine. 1 to 2 bottles: the method. 3 to 4: plus the tracker and the vet card. 5 or more: plus the mystery bonus. Any order of the spray gets at least the method; orders without it show nothing. The tests render it for each case with python-liquid.

The store's card, Apple Pay and PayPal buttons run on the yx app's own checkout. If that checkout does not trigger Shopify's order confirmation email, the shipping confirmation snippet still delivers, and support can send the links from `bonuses/README.md` by hand.

## Draft refund policy text for Offer 2 (only if the owner adopts it)

> 14-Day Kiss Test. Use Housueioae Pet Tooth Cleaning Spray once a day for 14 days and keep the 30-Day Kiss Test Tracker. If you are not happy with your dog's breath, email support@housueioae.com within 30 days of delivery with your order number and a photo of your tracker, and we will refund the price of one bottle. Bonuses are yours to keep. Unopened extra bottles follow our standard policy. One claim per household.

When it is adopted: add that paragraph to the refund policy, then set `GUARANTEE_KISS_TEST = True` in `build/content.py` and rebuild. Until then the page shows only the two promises the current policy supports.
