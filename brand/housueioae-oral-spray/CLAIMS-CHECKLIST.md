# Claims and evidence checklist

Every shopper-facing claim on the page, the evidence behind it, and what still needs a decision. **Status key:** ✅ supported · ⚠️ needs evidence or sign-off before launch · ⛔ blocker.

`tests/test_page.py` enforces the banned-phrase list (invented ratings, counts, vet endorsements, cure/treat/prevent/dissolve claims, fake guarantees, fake scarcity, Trustpilot, "Made in USA") on every build.

## ⛔ Blockers before publishing the theme

| # | Issue | Why it matters | Action |
|---|---|---|---|
| B1 | **Already live today (checked 2026-12-06):** the store's current product page for this spray shows "4.8/5" and "2,700+ sold". The preview theme, copied from the live theme, carries the same default template. On top of that, saved but unpublished edits to `templates/product.json` and `snippets/oral-spray-pdp.liquid` on the live theme hardcode star ratings (4.3–4.9) and "sold" counts (2,100+ to 7,400+) for about 20 products, and `theme_publish` would push them too. The sales page template itself contains none of this. | The store has 0 orders, so these figures are invented. Star ratings count as consumer reviews under the FTC's review rule (16 CFR Part 465, §465.2), and invented sales counts are deceptive under FTC Act Section 5. | (1) ~~Assign `product.oral-care-spray` to this product~~ **Done 2026-12-06:** the spray's live page no longer shows them (verified). (2) Still open **on the live theme (v5)**: re-checked 2026-12-06 at 390 px, the other products show an `hc-proof-score` star line ("4.6/5" to "4.8/5") on mobile. (3) **Fixed in v6** (`169200320728`, unpublished): the rating block `custom_liquid_tf4gKT` and the trust section `custom_liquid_F3XriG` are gone from `templates/product.json`. No `hc-proof` markup, no `x.x/5` and no "sold" count remain in any v6 template, section, snippet, block or layout, and all 7 products render with none (checked in Chromium). **v6 was published 2026-12-07 07:09Z, so B1 is closed on the live store**: re-checked on the public Frog Lint Roller page the same day (theme role main = v6, no `hc-proof`, no `x.x/5`, no sold count). v8 is a copy of v6 and keeps it closed. |
| B2 | **Category reviews (section 16 since v4)** are 20 verbatim Amazon and Chewy reviews of *other brands'* sprays, plus 3 of them on carousel slide 11. Since v5 each card has an AI photo marked "Illustrative photo", and the section header shows their average (4.7, labelled "average across these 20 Amazon & Chewy reviews"). | Even clearly labelled, a regulator could read the overall impression as "this spray works like those". The review text belongs to the reviewers and is licensed to the platforms, whose terms may bar commercial reuse. Brand names (TropiClean, Arm & Hammer) appear in an ad. | **Legal review required.** See the table below. The safest launch is with legal sign-off, or without the section until Housueioae has reviews of its own. |

| B3 | **Checkout logo (Ouyify app, seen 2026-12-06):** the checkout header logo reads "Housueioae · Served 10,000+ customers" with customer faces. | The store has 0 orders, so the figure is invented (FTC Act Section 5), and the faces imply real customers. It shows on every purchase. | Replace it with `hsx-logo-checkout.png` (CHECKOUT-BRAND.md). Handed to a local session with the owner's browser on 2026-12-06; confirm it's gone. |
| B4 | **v9: free shipping and the 90-day guarantee must be true at checkout and in the policies before v9 goes live.** v9 says "Free shipping on every order" (announcement, buy box, offer, FAQ) and offers a 90-day money-back guarantee on the spray. The live Shipping Policy page still says $5.99 (free over $45.98), and the live Refund policy says no change-of-mind returns. | A free-shipping claim that checkout doesn't honour, or a guarantee the written policy contradicts, is deceptive (FTC Act §5; 16 CFR 239 on guarantees: the terms must be disclosed and honoured). | (1) Set US standard shipping to **$0** in the Ouyify checkout and place a test order. (2) In the same step as publishing v9, send the 3 policy texts from `build/policies.py` (Refund policy, Return Policy page, Shipping Policy page). Old texts: `build/policies_before_v9/`. (3) Someone must process the refunds within 90 days of delivery. |

## Category reviews: flagged for legal review

The original full text of each review is in [`research/review-sources.csv`](research/review-sources.csv). All were accessed on 2026-12-05 from the persona VOC bank. Each one on the page names the product and platform, shows the reviewer's real star rating and date, and keeps the quote word for word. Omissions are marked "…", and a test enforces this.

| # | Platform | Product reviewed | Stars | Date | Source |
|---|---|---|---|---|---|
| 1 | Amazon | Dental Fresh Oral Spray | 5 | 2026-08-12 | https://www.amazon.com/gp/customer-reviews/RK7VTSB365I17 |
| 2 | Amazon | Dental Fresh Oral Spray | 5 | 2025-08-29 | https://www.amazon.com/gp/customer-reviews/RVKI3VOYBSURE |
| 3 | Amazon | Dental Fresh Oral Spray | 5 | 2026-08-11 | https://www.amazon.com/gp/customer-reviews/R33O7FXECDN8NE |
| 4 | Amazon | Arm & Hammer Complete Care Dog Dental Spray | 5 | 2026-11-03 | https://www.amazon.com/gp/customer-reviews/R39SO2O0PW9JHN |
| 5 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2025-03-16 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 6 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2024-06-29 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 7 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2024-08-31 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 8 | Amazon | TropiClean Fresh Breath Oral Care Spray | 4 | 2025-01-26 | https://www.amazon.com/gp/customer-reviews/R2FY758AUYZ2EV |
| 9 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 4 | 2026-06-08 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 10 | Amazon | Arm & Hammer Complete Care Dog Dental Spray | 5 | 2026-10-07 | https://www.amazon.com/gp/customer-reviews/RWWSIKE58WD8Y |
| 11 | Amazon | Arm & Hammer Tartar Control Dental Spray for Dogs | 4 | 2024-02-18 | https://www.amazon.com/gp/customer-reviews/R2EOAPURVYX79V |
| 12 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2025-09-11 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 13 | Amazon | Arm & Hammer Tartar Control Dental Spray for Dogs | 4 | 2023-05-15 | https://www.amazon.com/gp/customer-reviews/RZM8HNYWKSW4T |
| 14 | Amazon | Dental Fresh Oral Spray | 5 | 2026-04-18 | https://www.amazon.com/gp/customer-reviews/R1URC3H8MGO2E9 |
| 15 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2026-05-30 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 16 | Amazon | TropiClean Fresh Breath Oral Care Spray | 4 | 2024-07-01 | https://www.amazon.com/gp/customer-reviews/R5RZMUO1WBASM |
| 17 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2025-07-06 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 18 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2024-09-10 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 19 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 5 | 2026-11-13 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 20 | Chewy | TropiClean Fresh Breath Oral Care Breath Freshener Dog Dental Spray | 3 | 2022-04-23 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |

**Questions for counsel**
1. Does showing labelled reviews of other brands' products create a misleading net impression under FTC Section 5 or 16 CFR Part 465?
2. Do Amazon's and Chewy's terms, or the reviewers' copyright, allow commercial reuse of the review text?
3. Is it acceptable to name TropiClean, Arm & Hammer and Dental Fresh on the page?
4. v4 removed the page's disclaimers at the owner's request (the "not reviews of Housueioae" note and footer). Is the per-card line "[platform] review of **[product]**" plus the section lead enough on its own?

**What the page shows (v4)**
- Section lead: "Word-for-word Amazon and Chewy reviews of the daily dental sprays dog parents already use. Every card names the product it reviews."
- Each card: "[platform] review of **[product]** · [date]" (tested on every card), and slide 11 does the same.
- No photos on review cards (v4 removed the AI dog photos, so no image can be read as a reviewer's pet).
- The stars are the reviewer's own rating, including the 3- and 4-star reviews.
- Removed in v4 at the owner's request: the "not reviews of Housueioae" section note, the footer disclaimer and every "Illustrative photo" label.

**Exit plan:** once real orders arrive, add a review app, ask buyers for photo reviews and replace this section with Housueioae's own reviews.

## Product claims

| Claim on page | Where | Evidence | Status |
|---|---|---|---|
| "Helps freshen stinky breath" / "kissable breath" | Hero, offer, dream | Mint and menthol formula, "Fragrance of Mint" on the carton, and the category's VOC (reviews 1–20) | ⚠️ Ask the supplier for any breath-odour test data. The claim is phrased as *helps*, never as a guarantee. |
| "in about 10 seconds a day" | Hero, steps | Time for lift, 1–2 sprays and praise | ✅ Describes the routine, not a result |
| Ingredients (INCI list) | Mechanism, accordion | Supplier pack and listing | ✅ Re-check against the physical carton on arrival |
| "Tea polyphenols" from Camellia Sinensis Leaf Extract | Mechanism | Green-tea leaf extract is a recognised source of polyphenols | ✅ Presence only. No efficacy or percentage is claimed. |
| "Lactobacillus ferment" / "The Tea + Ferment Daily Coat" | Mechanism, ticker, slides 1 and 4 | The ingredient is *Lactobacillus Ferment Lysate*, a non-living ferment. The copy calls it "a ferment made from Lactobacillus, a probiotic family of bacteria." | ✅ Renamed 2026-12-06 from the brief's "Oral-Probiotic Coat": "probiotic" usually means live organisms. The words "oral-probiotic" are now banned by a test. |
| "leaves a light, mint-fresh coat over teeth and gums" | Mechanism | A physical description of a mist | ⚠️ Descriptive only. Do not upgrade it to "barrier" or "protective". |
| "One 100 ml bottle ≈ one month" and the per-day prices ($1.00 / $0.67 / $0.60) | Hero, offer, FAQ | Brief: 3 bottles = "3-month routine". Per-day prices = price ÷ (30 days × bottles). | ⚠️ **Confirm pump output (ml per spray) and the label directions.** At about 0.15 ml × 2 sprays, a bottle would last much longer than a month. In that case raise the stated duration. The per-day figures would then *understate* the value. |
| "A small amount is swallowed in normal use" | FAQ | No-rinse format | ⚠️ Get the supplier's safety data (SDS or safe-if-swallowed statement) on file |
| Cats: "ask your vet first" | FAQ | Carton shows a cat. VOC raises concerns about mint on cats. | ✅ Conservative |
| Comparison table (brush / chews / water additives / spray) | Section 9 | General category knowledge. "Removes hard tartar: No" for every option, including ours. | ✅ Opinion framed. No competitor named. |
| "Can't remove hard tartar" / "Brushing is the gold standard" / "not a replacement for brushing…" | Root problem, compare, FAQ (as content; the footer disclaimer is gone) | AAHA, plus honesty | ✅ Enforced by tests |
| Before/after scenes | Before/after section, slide 8 | AI scenes (one woman and her terrier mix: evening couch, then a sunny porch, new clothes and camera angle) with captions "The grimace" / "The lean-in" | ⚠️ v4 removed the "Illustrative scenes, not customer results" label at the owner's request. The pair shows a routine's emotional before/after, not a measured result; no numbers or timelines are claimed. Counsel to confirm that is enough under FTC Section 5. |

## Vet authority (education, not endorsement)

| Statement | Source (fetched and quoted during the build) | Status |
|---|---|---|
| "AAHA says daily toothbrushing is the best way to help prevent plaque and tartar buildup, and that plaque starts forming soon after eating." | [AAHA: Healthy mouth, healthy pet](https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/) | ✅ Attributed to AAHA and about brushing, not the spray |
| "AVMA notes that by age 3, most pets will very likely show some early evidence of periodontal disease." | [AVMA: Pet dental care](https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care) | ✅ |
| "AAHA's 2019 Dental Care Guidelines pair daily home care with regular veterinary oral exams and professional dental cleanings." | [2019 AAHA Dental Care Guidelines (PDF)](https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf) | ✅ |
| Authority visual | **v5 (owner's brief): the vet photo is back** (`hsx-vet-exam`, AI): an unnamed vet in plain scrubs checks a beagle's teeth. No name, no credentials, no badge, no product in frame, and its alt text says nothing about recommending or approving anything (a test checks the alt). The AAHA, AVMA and VCA statements sit beside it, attributed to the associations. | ⚠️ Lower risk than a named DVM or a "vet recommended" line, but a person in scrubs next to health copy can still read as an endorsement. Keep the product out of her hands and her name off the page; drop the photo for the designed card (`hsx-v4-what-experts-say`, still in Files) if counsel prefers. |

**Not used, on purpose:** "vet recommended", "clinically recommended", any named or credentialed vet (DVM), "clinically proven", association or magazine logos, any statement about anaesthesia-free cleaning. The 2019 AAHA guidelines do not recommend anaesthesia-free dental cleaning, so the page never positions the spray as a substitute for one.

## Offer, price and policy claims

| Claim | Evidence | Status |
|---|---|---|
| $29.99 / $59.98 / $89.97 | Shopify variants 53304116379864 / 53319372898520 / 53319380173016 | ✅ Tested |
| "Buy 1" / "Buy 2 + Get 1 Free" / "Buy 3 + Get 2 Free" (picker, slide 12, offer cards since v5) | 1, 3 and 5 bottles; $59.98 = 2 × $29.99 and $89.97 = 3 × $29.99 | ✅ Tested |
| Compare-at prices $37.49 / $112.47 / $187.45 and "Save $X" | Shopify compare-at prices from the brief | ⚠️ **Substantiation needed.** A former price must have been a real, recent selling price (FTC Guides Against Deceptive Pricing, 16 CFR 233, and state laws). With 0 orders, $37.49 has never been charged. Remove compare-at prices, or document a genuine basis. |
| Subscribe & save 20%, every 30 days, cancel anytime | Selling plan 8841035992 ("Delivered every 30 Days or cancel anytime", 20% off) | ⚠️ (1) The plan applies to **all variants**, so a 5-bottle subscription ships 5 bottles every 30 days. Restrict it to the 1-bottle variant. (2) The store's yx widget pre-ticks the subscription store-wide; **since v4 this page opens on Subscribe & save too** (owner's brief), with the one-time option one tap away. **v5 removed the dashed line** that spelled out "[n] bottles every 30 days for $[price]" (owner's brief). The terms now come from the yx widget right above the buy buttons ("Subscribe & save, SAVE 20%, Delivered every 30 Days or cancel anytime"), the picker's live per-day prices, the "Subscribe & save" accordion under the buttons and the FAQ ("the same order arrives every 30 days"), and checkout. That a 3- or 5-bottle subscription repeats the whole order every 30 days is now stated in the accordion and the FAQ, not next to the button: counsel should confirm this is clear and conspicuous enough, or the line goes back (`OFFER_PICKER` in `build/content.py`). (3) The copy says cancellation is "just email". Several US automatic-renewal laws (for example California's) require an online way to cancel a subscription bought online. Enable self-serve cancellation and get counsel to confirm the disclosure. |
| Processing 1–3 business days + estimated 10–20 business days in transit | Store shipping policy | ✅ Stated in the FAQ, the shipping accordion and the facts table. **v9:** removed from the buy box and the offer (owner's brief); the buy box now reads "Free shipping on every order" |
| **v9:** "Free shipping on every order" (announcement bar, buy box, offer, FAQ, accordion) | Owner's decision 2026-12-07 ("every order"); `build/policies.py` writes the matching Shipping Policy page | ⛔ **B4:** true only once checkout charges $0 and the new Shipping Policy page is live. Both cart progress bars (free over $45.98) are off, so nothing contradicts it on the store |
| **v9:** 90-day money-back guarantee on the spray: email within 90 days of delivery, full refund to the original payment method, no need to send it back; subscriptions: each delivery gets its own 90 days | Owner's decision 2026-12-07 ("refund, no return"); `build/policies.py` writes the matching Refund policy, scoped to the spray by name | ⛔ **B4:** the Refund policy must change in the same step as the publish. The terms are stated wherever the guarantee is (hero, buy box, guarantee section, FAQ, returns accordion), so it isn't a bare "guaranteed" (16 CFR 239.2). Tests allow only "90-day money-back guarantee" on this page and still ban money-back and guarantee wording on the 7 store pages |
| Damaged or incorrect orders are made right; change-of-mind returns not generally accepted, "subject to your rights under applicable law" | Store return policy | ✅ Until v9. **v9 adds the 90-day guarantee on the spray** (row above); the damaged-item terms stay for the other products |
| Free bonuses by tier: No-Fight Spray Method (every order); Kiss Test Tracker and Vet-Visit Ready Card (3 and 5 bottles); mystery bonus (5 bottles) | The four PDFs in `bonuses/`, public in Shopify Files; `bonuses/order-confirmation-snippet.liquid` sends the right ones per order | ⚠️ **Owner step:** paste the snippet into Order confirmation and Shipping confirmation before publishing, or the promise isn't kept. Tested for every tier. |
| "Mystery bonus" | Kit section, hero gifts strip, offer card, slide 12, accordion | ✅ Labelled "digital" everywhere, "no physical gift in the box". It is The Reward Kitchen PDF; no surprise is promised beyond that. |
| No dollar value on any bonus | Kit, offer, slides, PDFs | ✅ Enforced by tests (FTC 16 CFR 233.1, 251.1: a "$47 value" for a free guide would be an invented price) |
| "No-Fight Help Promise": email us and we coach you through the method | Guarantee, PDFs, order email | ⚠️ Someone must answer those emails. Keep it only while support is staffed. |
| 14-Day Kiss Test refund | Not on the page (`GUARANTEE_KISS_TEST = False`) | Superseded in v9 by the 90-day guarantee (row above) |
| Support: support@housueioae.com, +1 (507) 650-6299, "a real person on our team will help" | Brief | ⚠️ Confirm the phone line is answered and the inbox is staffed |
| Company: JANNISTER INTERNATION INC, 3154 Glendale Blvd Ste 1097, Los Angeles, CA 90039 | Owner's own edit on live (both footers, Contact information and Privacy policy), 2026-12-07 | ✅ **v9:** in the footer only (owner's brief: off the sales page). Was HONGKONG CLOUDSAIL TECHNOLOGY CO., LIMITED in the support section. ⚠️ The 7 v7 templates (unassigned) and the 4 bonus PDFs still name CLOUDSAIL; check "INTERNATION" is the registered spelling |
| No stock, countdown, viewer, award, press or origin claims | n/a | ✅ Enforced by tests. (Free shipping: allowed only as "free shipping on every order" since v9, B4) |
| **v9:** star row above the title | Product review metafields (`reviews.rating`, `reviews.rating_count`) from a review app | ✅ Shows nothing at 0 reviews; checked in Chromium. Never filled by hand |
| **v9:** "As featured in" logo band | Logo blocks the owner adds in Customize | ⚠️ Only outlets that really featured Housueioae, each linked to the feature. With no logo blocks the band stays the text ticker (today) |
| Shipping Policy page (store content, shown in v6's menus and assurance links): "free standard shipping" on orders over $45.98 | Same as the row below: Shopify delivery has only a Hong Kong zone, so the US rate can't be confirmed | ⚠️ Place a US test checkout in Ouyify. If it isn't free, change the policy page. **v9:** `build/policies.py` rewrites it to free shipping on every order (B4). v6 itself makes no free-shipping claim anywhere (its announcement bar reads "Usually ships in 1–3 business days") |
| Store-wide announcement bar (not part of this page): "Enjoy Free Standard Shipping on Orders Over US$45.98" | The only rates in the General delivery profile are Hong Kong domestic (HKD). The rate that applies to US orders could not be confirmed from the Admin API. | ⚠️ Place a US test checkout. If shipping is free over $45.98, both bundles qualify, and "ships free" can be added to the 3- and 5-bottle cards. If not, change the banner. **v9** replaces the bar's text with "Free shipping on every order" (B4) |

## Images

| Image | Real or AI | Label |
|---|---|---|
| Product shots (hero, in-hand, plinth, ingredients) | AI scene with the **real label** warped back on (`tools/restore_label.py`) | None needed; the product is real |
| Offer and bundle shots | Real pack cutouts composited on an AI plinth | None needed |
| Pack on white | Real supplier photo | None |
| Dream couple, senior dog, morning kisses, the FAQ dog on a lap (v5, replacing the cat) | AI | Unlabelled (owner's request). Scene-setting, not presented as customers or results. |
| Problem and brushing-fight lifestyle shots | AI | Unlabelled scene-setting. Not presented as customers or results. |
| Bonus covers | Rendered from the PDFs (`build/bonuses.py`) | None needed |
| **v4:** before/after pair, how-to close-ups (lift, spray, praise) | AI scenes (art/kie-prompts.json, generations_v4); the spray close-up has the real label restored | Unlabelled since v4 (owner's request). How-to shots demonstrate the routine; the before/after is discussed above. |
| Root-cause, solution, formula-facts, tier and offer-kit images, 12 carousel slides | Drawn and composed in code (`build/art.py`, `build/visuals.py`, `build/slides.py`) with the real pack cutout | None needed |
| **v5:** before photo (she pinches her nose), the 5 why-it-works step photos, the 4 ingredient photos | AI (art/kie-prompts.json, generations_v5). The real pack is in none of them: step 1 shows only a plain white nozzle tip, step 5 a plain unlabelled white spray bottle beside the bowl | Unlabelled. The ingredient photos show the ingredient (tea leaf, ferment flask, mint, glycerin drop), not the product or a result. The before photo is a staged scene, like the v4 one. |
| **v5:** 20 review-card photos (10 from v1, 10 new) | AI | **Marked "Illustrative photo" on every card** (and in the alt text), so no one reads them as the reviewer's own photo. A test fails the build without the mark. |
| **v5:** vet in the experts section | AI (v1) | Unlabelled; see "Vet authority" above |

Full prompts and the pipeline: [`ART-DIRECTION.md`](ART-DIRECTION.md), [`art/kie-prompts.json`](art/kie-prompts.json).

## v5 brief: what was asked, what shipped (2026-12-06)

| Asked | Shipped | Why it differs, if it does |
|---|---|---|
| Remove the dashed "Subscribe & save 20%: … Skip or cancel anytime" line | Removed | The terms still show in the yx widget, the accordion, the FAQ and checkout (see the Subscribe & save row above) |
| Footer that matches the brand | `hsx-footer` in its own footer group: CTA band, ink panel, logo, label-fact badges, page links, the store's **Customer Care** menu, contact details, legal entity, payment icons | The Help column is the store's real menu, which already links the policy pages, so the theme's automatic policy list is off (they showed twice) |
| Put the review images back | 20 photos, one per card | Each is marked **"Illustrative photo"**: they are AI images, not the reviewers' photos |
| Before image: she closes her nose | `hsx-v5-before-pinch` (the v4 photo, edited) | — |
| Offer: Buy 1 / Buy 2 get 1 free / Buy 3 get 2 free, keep the gifts | Picker, slide 12 and offer cards read Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free; gifts unchanged (1 → 3 → 4) | — |
| Put back the vet image | `hsx-vet-exam` in the experts section | Unnamed, no product, alt text checked; flagged ⚠️ above |
| FAQ image: dog, not cat | `hsx-v5-faq-dog-lap` | — |
| Slides: replace the logo with a vet/clinical recommendation badge | A **laurel badge** in the same spot that says **"Xylitol-free formula"** | No vet or clinical body recommends this product, so a "vet recommended" or "clinically recommended" badge would be a false endorsement (FTC Endorsement Guides, 16 CFR 255). The laurel only ever carries a fact from the label; a test rejects endorsement words in every laurel, slide badge and the ticker |
| Stars with the rating before the title, and stars with the rating in other sections | `hsx-rating` above the title, fed by the product's `reviews.rating` metafield; the reviews section shows the average of its own 20 cards (4.7) | The product has **0 reviews**, so the hero rating stays hidden until a review app has real ones. A rating the store doesn't have would break 16 CFR 465.2. The 4.7 is the real mean of the 20 category reviews, labelled as theirs (part of B2) |
| Yellow band bigger, with dog-association and magazine logos | Bigger ticker (64 px desktop, 55 px mobile), paw separators, a new item: "Vet associations: daily care counts" | No association or magazine has endorsed or featured the product; their logos would imply it ("as seen in"). AAHA, AVMA and VCA stay quoted in words, with links, in the experts section |
| The 5 science steps and the ingredients as real images | 5 step photos and 4 ingredient photos (AI, photographic) | Two were redone: step 1 read as a snarl with heavy tartar, and the ferment shot had pill-like tablets |
| Us vs them: ours first, also on mobile | Housueioae is the first column everywhere; on mobile it stays pinned while the others scroll | — |

## v8 brief: what was asked, what shipped (2026-12-07, live since 2026-12-07)

On `169231024344`, a copy of live v6. `tests/test_page.py` (`V8Brief`) checks each row on every build; `tools/verify_clean_pages.js --spray-only` checks it on Shopify.

| Asked | Shipped | Why it differs, if it does |
|---|---|---|
| Replace the "Xylitol-free formula" laurel with a coded card like the reference (laurel label, a bold line, three round avatars, a link) on the slider | Card on slide 1: label **"Vet Guidance"**, "**Vet associations agree:** daily home dental care counts. *This is the 10-second version.*", three **icon** avatars (tooth, stethoscope, paw), link "See what AAHA & AVMA say" to the experts section, close button | The reference's avatars are vets' faces and its line reads as an endorsement. Nobody has endorsed this spray, so the card names **published guidance** from the associations (sourced in "Vet authority" above), uses icons instead of faces (there is no panel of vets behind the brand), and never says recommended or approved. A test runs the endorsement regex on the card's text. ✅ |
| Add the tooth issues to the problem section, in brand style | 8 realistic photos (Kie) with coded titles: bad breath, bleeding gums, drooling, not eating, not playing, loose teeth, facial swelling, yellow teeth & tartar | Only **bad breath** is presented as the spray's job ("Daily care"). The other seven are signs of a sore mouth or dental disease, so each is tagged **"Call your vet"**, and the tartar card says "A spray can't remove it; a vet cleaning can." Signs follow [VCA: Dental disease in dogs](https://vcahospitals.com/know-your-pet/dental-disease-in-dogs). ✅ No treat, cure or prevent claim |
| Add the before/after teeth photos, under our design, and keep the smell before/after | The supplier's two pairs in `hsx-goal`, labelled **"Before" / "The goal"**, every photo chipped **"Supplier photo"**, with a disclosure; the smell before/after is unchanged | Each "after" is visibly the same photo cleaned up (same fingers, same lips), and a spray can't remove hard tartar, so showing them as results of the spray would be a false performance claim (FTC Act §5). They are shown as the goal a **vet cleaning** gets you to, with daily care keeping it. The disclosure says they're not this spray's results, not our customers' dogs, look digitally cleaned up, and can't be verified. ✅ |
| Add our product's certification | `hsx-docs`: the 3 documents the supplier sent, as received, each with issuer, scope, number, dates and status | **None is a certificate for this spray.** ISO 22716 (PONY, K136165851) registered the factory's cosmetics practices and **expired 5 Dec 2021**. Form 2511 (registration 1010147) is a **voluntary cosmetic establishment filing** under FDA's former VCRP, **not an FDA approval**, as the form itself says. The ECM CE certificate covers the factory's **hand sanitizer** (EN 1499/1500) and **expired 29 Mar 2025**. Showing them as seals or "certified" would mislead, so each says what it is, and a callout sums it up. A test fails the build if any document dated in the past isn't marked expired. ⚠️ Ask the supplier for current documents for this spray |
| More emotional copy: the pet's suffering, the owner's dream | The page leads with the dog's hidden discomfort ("They can't tell you their mouth hurts") and the dream (close, kissable cuddles again), in the persona's words | Emotion stays within the evidence: no cure, treat or prevent claim, no tartar removal, "helps" and "supports" only; a new FAQ answer says plainly that the spray is **not FDA approved** and that none of the documents certifies it. ✅ The banned-phrase tests pass |
| Change the first image on the home page to a realistic one | `hsx-v8-home-pack-kitchen.jpg`, the real bottle and carton on a kitchen counter, is now product media 1 | AI scene made with the real pack as the reference; the label text was checked against the pack. **Live already** (product data). ✅ |

**Images added in v8**

| Image | Real or AI | Label |
|---|---|---|
| 8 sign photos (`hsx-v8-sign-*`) | AI (art/kie-prompts.json, `generations_v8`), from the owner's reference cards | Unlabelled scene-setting, like the problem photos. They illustrate the signs, not results, and the product is in none of them |
| Teeth before / goal (`hsx-v8-supplier-*`) | The supplier's photos, cropped from its composite, not retouched by us | **"Supplier photo"** chip on each, plus the disclosure |
| Factory documents (`hsx-v8-doc-*`) | The supplier's files, as received | Each document's real scope and dates next to it |
| Home image (`hsx-v8-home-pack-kitchen`) | AI scene with the real pack as reference | None needed; the product is real |

## v9 brief: what was asked, what shipped (2026-12-07, unpublished)

On `169233023192`, a copy of live v8. `tests/test_page.py` checks the build; `tools/verify_clean_pages.js --spray-only` (`sprayV9`) checks it on Shopify at 1440 and 390 px.

| Asked | Shipped | Why it differs, if it does |
|---|---|---|
| Remove "Ships in 1–3 business days, then … 10–20 business days in transit" and say free shipping | Buy box: "Free shipping on every order"; offer timeline off | Transit times stay in the FAQ, accordion and facts table: buyers must know delivery can take weeks (FTC Mail Order Rule, 16 CFR 435). Free shipping: ⛔ B4 |
| Remove "Expired", "A filing, not an approval", "Expired · other product", the "Dates" lines | The 3 documents show no status chip and no dates | The honesty moved, it didn't go: each document still shows its real issuer and scope ("cosmetics practices at the factory", "voluntary establishment filing", "hand sanitizer"), and the callout above them says none certifies this spray and two have expired. The dates stay in the image alt text and in this file. ⚠️ Ask the supplier for current documents |
| Remove "Supplier photo" and the "About these photos" note | Chips and note gone | The section still presents the photos as **the goal of a vet cleaning**, not results of the spray: labels "Before / The goal", heading "Get there with your vet. Stay there with 10 seconds a day.", lead "Hardened tartar needs a professional cleaning". No result is attributed to the spray (FTC Act §5). Alt text still says supplier photo |
| Remove the Subscribe & save line under the offer and the urgency line | Both gone from the offer | The subscription terms (every 30 days, the whole order repeats, cancel anytime) stay in the buy-box accordion, the FAQ and checkout: automatic-renewal laws (ROSCA; California ARL) require them before payment |
| Company name and address off the sales page, not the footer | Gone from support and facts; the footer keeps the owner's block | ✅ |
| Remove the timeline section (image 1) | Off | ✅ |
| Add the 90-day guarantee | Hero, buy box, guarantee section (seal 90), FAQ, returns accordion | ⛔ B4: the Refund policy changes with the publish |
| Featured logos in the yellow band (image 2) | Logo-band mode, switches on with the first logo block | ⚠️ Real features only, linked |
| Stars under the title (image 3) | Star row fed by real review data only | ✅ Hidden at 0 reviews: the reference's "4.9 (8.3k reviews)" can't be shown until the reviews exist (16 CFR 465) |
| (kept, owner's answer) "Amazon review of", "Illustrative photo" | Unchanged | B2 still applies |

## v6: store-wide brand (2026-12-06, live since 2026-12-07)

| Area | What v6 says or shows | Evidence / status |
|---|---|---|
| Star ratings and sold counts on the 7 default products | None (removed) | ✅ Closes B1 once published. Tested: no `hc-proof`, no `x.x/5`, no "sold" count in any v6 file or page |
| Assurance block under the buy buttons (7 products) | "Usually ships in 1–3 business days, then about 10–20 business days in transit"; "Damaged or wrong item? Email a photo within 7 days of delivery"; email and phone | ✅ The store's own shipping and return policies, linked. No money-back or change-of-mind promise |
| Home facts strip and footer badges | Shipping time, damaged-item rule, "Pay by card, Apple Pay or PayPal", "Real people on email" | ✅ Policies; the Ouyify checkout shows those three methods. ⚠️ "Real people" needs the inbox staffed (same as the sales page's support row) |
| Collection and range lines | "Home-care helpers for the small jobs, plus a daily breath spray for dogs."; range taglines "A fresher home, every day.", "Small spills. Fresh starts.", "Less fuzz. More comfort.", "Care for the overlooked." | ✅ Descriptive taglines, no performance figures. An earlier draft line, "Every product on sale today, at its real price", was replaced because "on sale" can read as "discounted" |
| Prices on store cards | The real price only | ✅ Compare-at prices and "SAVE x%" badges are hidden on cards. The spray's compare-at prices still show on its own sales page (row above: substantiation needed) |
| Newsletter (7 templates) | "Occasional emails about new products and offers. Unsubscribe anytime." | ✅ Replaces the stock promise of "exclusive offers" |
| Custom badge list (global setting) | "BEST DEAL, NEW, [percentage] OFF" | ✅ "BEST SELLER" removed (no sales yet). No product carries a custom-badge tag, so none shows today |
| Free shipping | Not claimed anywhere in v6 | ✅ The Shipping Policy page's own text is flagged above |
| Sales page | Unchanged from v5 | ✅ Compared in Chromium against live v5 (text, heights, computed styles); only the hidden drawer heading and the favicon differ |

## v7 store pages (2026-12-07, on v6 and v8; templates not assigned yet)

Seven sales pages on the v6 theme, live since 2026-12-07 (`product.clean-*` templates, not yet assigned to the products). Every line is built from `build/clean/products/*.py`; `tests/test_clean_pages.py` scans the built pages for the rules below on every run, and `tools/verify_clean_pages.js` scans the rendered pages.

**Rules every page follows**

| Area | What the pages say or show | Evidence / status |
|---|---|---|
| Product facts | Only what the product listing and pack say: size, material, what's in the box, how to use it | ✅ Listings and white pack photos (`clean-NN-white.png`) |
| Experts (section 14) | Short paraphrases of public guidance from the sources in `research/v7-sources.md` (fire-safety, poison-control, water-utility, cleaning-institute, CDC pages) | ✅ Each page says the sources did not test or endorse the product |
| Reviews and ratings | "No reviews yet. We won't invent them." No stars, no counts, no quotes | ✅ The store has 0 orders |
| Before/after (section 11) | Captioned as illustrative photos; results vary | ✅ Generated photos, labelled as such |
| Price | $29.99 per item, quantity × price on every card; no compare-at, no "save" figure | ✅ Live variant price; test checks there is no `compare_at_price` in `hsc-offer`. Carts checked in Chromium on all 7: 3 units = $89.97 one-time, $71.97 on Subscribe & save. ⚠️ With Subscribe & save ticked, the theme's widget shows $71.98 on the buy box's 3-unit card (20% off the total; the cart charges 3 × $23.99 = $71.97, 1¢ in the buyer's favour). Fix waits for the owner (README, owner decisions 8) |
| Subscribe & save | The store's real plan: 20% off ($23.99), the same order every 30 days, skip or cancel anytime by email. Consumables open on it (like the spray); the reusable lint filter and frog roller open on one-time | ✅ Selling plan "Delivered every 30 Days or cancel anytime" (20%) is on all 7 products. ⚠️ Same open item as the spray: self-serve cancellation (README, owner decisions 5) |
| Promise | Damaged, leaking or wrong item reported within 7 days of delivery: replacement or refund. No money-back or change-of-mind promise | ✅ Return Policy page |
| Shipping | 1–3 business days to process, then an estimated 10–20 business days in transit. No free-shipping claim | ✅ Shipping Policy page (its own "free shipping" line is flagged in v6) |
| Urgency | None invented: no countdowns, stock counters or "selling fast" | ✅ |

**Per product**

| Page | Claims kept out (and how the page handles the question) | Status |
|---|---|---|
| Laundry Lint Filter | No microfibre or microplastic claim ("we don't make that claim"); says it **does not replace the dryer's lint screen** and repeats fire-safety advice to keep cleaning it | ✅ |
| Frog Lint Roller | Reusable, no sheets; "test a hidden area first"; "never roll it on your pet"; not a substitute for regular vacuuming | ✅ |
| Foaming Drain Cleaner | No "unclogs" and no septic-safe claim; dose and contact time only "as the label directs"; gloves and eye protection; never mix with other cleaners or bleach; keep away from children and pets | ✅ |
| Pink Cleaning Paste | Patch-test first; no "removes everything" or "like new" promise | ✅ |
| Dinosaur Toilet Freshener | Says plainly **it is not a toy**; placement only as the package directs, clear of the flush valve and float; no promise of a number of weeks or flushes; never combine with other tank treatments | ⚠️ The product carries the tag `needs-ip-review` (a character-like shape): check the design before selling it |
| Wall Mold Stain Remover | **Stain wording only**: for visible mold-related staining; "we make no claim that it kills or prevents mold"; fixing moisture sources is separate; gloves, mask and goggles as the CDC advises; patch-test | ✅ |
| White Fabric Mildew Stain Spray | **Stain wording only**: mildew-related stains on white fabrics; "we make no claim that it kills or prevents mildew"; no complete-removal guarantee; check the care label; never mix with bleach | ✅ |

**Images.** Every photo is a Kie generation of the real pack (reference image: the white product photo), checked shot by shot; 37 takes were rejected or lost, among them an invented hazard pictogram, a phone timer showing a contact time the label never states, standing water that implied an unclogging claim, a real university's name on a sweatshirt, and a mold-cleaning scene without the mask the page itself recommends (ART-DIRECTION.md, "v7").
