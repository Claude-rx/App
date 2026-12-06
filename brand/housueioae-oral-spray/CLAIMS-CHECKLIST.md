# Claims and evidence checklist

Every shopper-facing claim on the page, the evidence behind it, and what still needs a decision. **Status key:** ✅ supported · ⚠️ needs evidence or sign-off before launch · ⛔ blocker.

`tests/test_page.py` enforces the banned-phrase list (invented ratings, counts, vet endorsements, cure/treat/prevent/dissolve claims, fake guarantees, fake scarcity, Trustpilot, "Made in USA") on every build.

## ⛔ Blockers before publishing the theme

| # | Issue | Why it matters | Action |
|---|---|---|---|
| B1 | **Already live today (checked 2026-12-06):** the store's current product page for this spray shows "4.8/5" and "2,700+ sold". The preview theme, copied from the live theme, carries the same default template. On top of that, saved but unpublished edits to `templates/product.json` and `snippets/oral-spray-pdp.liquid` on the live theme hardcode star ratings (4.3–4.9) and "sold" counts (2,100+ to 7,400+) for about 20 products, and `theme_publish` would push them too. The sales page template itself contains none of this. | The store has 0 orders, so these figures are invented. Star ratings count as consumer reviews under the FTC's review rule (16 CFR Part 465, §465.2), and invented sales counts are deceptive under FTC Act Section 5. | (1) ~~Assign `product.oral-care-spray` to this product~~ **Done 2026-12-06:** the spray's live page no longer shows them (verified). (2) Still open: the other products on the default template show them. Strip the ratings and counts from the default template on whichever theme goes live, or revert those two files. Both need the owner's go-ahead. |
| B2 | **Category reviews (section 18)** are 10 verbatim Amazon and Chewy reviews of *other brands'* sprays. | Even clearly labelled, a regulator could read the overall impression as "this spray works like those". The review text belongs to the reviewers and is licensed to the platforms, whose terms may bar commercial reuse. Brand names (TropiClean, Arm & Hammer) appear in an ad. | **Legal review required.** See the table below. The safest launch is with legal sign-off, or without the section until Housueioae has reviews of its own. |

## Category reviews: flagged for legal review

The original full text of each review is in [`research/review-sources.csv`](research/review-sources.csv). All were accessed on 2026-12-05 from the persona VOC bank. Each one on the page names the product and platform, shows the reviewer's real star rating and date, and keeps the quote word for word. Omissions are marked "…", and a test enforces this.

| # | Platform | Product reviewed | Stars | Date | Source |
|---|---|---|---|---|---|
| 1 | Amazon | Dental Fresh Oral Spray | 5 | 2026-08-12 | https://www.amazon.com/gp/customer-reviews/RK7VTSB365I17 |
| 2 | Amazon | Dental Fresh Oral Spray | 5 | 2025-08-29 | https://www.amazon.com/gp/customer-reviews/RVKI3VOYBSURE |
| 3 | Amazon | Dental Fresh Oral Spray | 5 | 2026-08-11 | https://www.amazon.com/gp/customer-reviews/R33O7FXECDN8NE |
| 4 | Chewy | TropiClean Fresh Breath Oral Care | 5 | 2025-03-16 | https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898 |
| 5 | Chewy | TropiClean Fresh Breath Oral Care | 5 | 2024-08-31 | same product page |
| 6 | Chewy | TropiClean Fresh Breath Oral Care | 4 | 2026-06-08 | same product page |
| 7 | Amazon | Arm & Hammer Tartar Control Dental Spray | 4 | 2024-02-18 | https://www.amazon.com/gp/customer-reviews/R2EOAPURVYX79V |
| 8 | Amazon | Arm & Hammer Tartar Control Dental Spray | 4 | 2023-05-15 | https://www.amazon.com/gp/customer-reviews/RZM8HNYWKSW4T |
| 9 | Amazon | TropiClean Fresh Breath Oral Care Spray | 4 | 2024-07-01 | https://www.amazon.com/gp/customer-reviews/R5RZMUO1WBASM |
| 10 | Chewy | TropiClean Fresh Breath Oral Care | 3 | 2022-04-23 | same product page |

**Questions for counsel**
1. Does showing labelled reviews of other brands' products create a misleading net impression under FTC Section 5 or 16 CFR Part 465?
2. Do Amazon's and Chewy's terms, or the reviewers' copyright, allow commercial reuse of the review text?
3. Is it acceptable to name TropiClean, Arm & Hammer and Dental Fresh on the page?
4. Is "Photos are illustrative and do not show the reviewers' pets" enough disclosure for the AI dog photos placed next to real reviews?

**Disclosures already on the page**
- Section lead: "Word-for-word reviews from Amazon and Chewy shoppers of other daily dental sprays."
- Each card: "Review of **[product]** on [platform] · [date]".
- Each photo: "Illustrative photo".
- Section note and footer: "not reviews of Housueioae".
- The stars are the reviewer's own rating, including the 3- and 4-star reviews.

**Exit plan:** once real orders arrive, add a review app, ask buyers for photo reviews and replace this section with Housueioae's own reviews.

## Product claims

| Claim on page | Where | Evidence | Status |
|---|---|---|---|
| "Helps freshen stinky breath" / "kissable breath" | Hero, offer, dream | Mint and menthol formula, "Fragrance of Mint" on the carton, and the category's VOC (reviews 1–10) | ⚠️ Ask the supplier for any breath-odour test data. The claim is phrased as *helps*, never as a guarantee. |
| "in about 10 seconds a day" | Hero, steps | Time for lift, 1–2 sprays and praise | ✅ Describes the routine, not a result |
| Ingredients (INCI list) | Mechanism, accordion | Supplier pack and listing | ✅ Re-check against the physical carton on arrival |
| "Tea polyphenols" from Camellia Sinensis Leaf Extract | Mechanism | Green-tea leaf extract is a recognised source of polyphenols | ✅ Presence only. No efficacy or percentage is claimed. |
| "Lactobacillus ferment" / "The Tea + Ferment Daily Coat" | Mechanism, ticker, slides 1 and 4 | The ingredient is *Lactobacillus Ferment Lysate*, a non-living ferment. The copy calls it "a ferment made from Lactobacillus, a probiotic family of bacteria." | ✅ Renamed 2026-12-06 from the brief's "Oral-Probiotic Coat": "probiotic" usually means live organisms. The words "oral-probiotic" are now banned by a test. |
| "leaves a light, mint-fresh coat over teeth and gums" | Mechanism | A physical description of a mist | ⚠️ Descriptive only. Do not upgrade it to "barrier" or "protective". |
| "One 100 ml bottle ≈ one month" and the per-day prices ($1.00 / $0.67 / $0.60) | Hero, offer, FAQ | Brief: 3 bottles = "3-month routine". Per-day prices = price ÷ (30 days × bottles). | ⚠️ **Confirm pump output (ml per spray) and the label directions.** At about 0.15 ml × 2 sprays, a bottle would last much longer than a month. In that case raise the stated duration. The per-day figures would then *understate* the value. |
| "A small amount is swallowed in normal use" | FAQ | No-rinse format | ⚠️ Get the supplier's safety data (SDS or safe-if-swallowed statement) on file |
| Cats: "ask your vet first" | FAQ | Carton shows a cat. VOC raises concerns about mint on cats. | ✅ Conservative |
| Comparison table (brush / chews / water additives / spray) | Section 9 | General category knowledge. "Removes hard tartar: No" for every option, including ours. | ✅ Opinion framed. No competitor named. |
| "Can't remove hard tartar" / "Brushing is the gold standard" / "not a replacement for brushing, professional dental cleaning, or veterinary advice" | Hero, film gap, compare, FAQ, footer | AAHA, plus honesty | ✅ Enforced by tests |
| Before/after scenes | Section 11 | Illustrative AI scenes (same man and dog) | ✅ Labelled "Illustrative scenes, not customer results" |

## Vet authority (education, not endorsement)

| Statement | Source (fetched and quoted during the build) | Status |
|---|---|---|
| "AAHA says daily toothbrushing is the best way to help prevent plaque and tartar buildup, and that plaque starts forming soon after eating." | [AAHA: Healthy mouth, healthy pet](https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/) | ✅ Attributed to AAHA and about brushing, not the spray |
| "AVMA notes that by age 3, most pets will very likely show some early evidence of periodontal disease." | [AVMA: Pet dental care](https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care) | ✅ |
| "AAHA's 2019 Dental Care Guidelines pair daily home care with regular veterinary oral exams and professional dental cleanings." | [2019 AAHA Dental Care Guidelines (PDF)](https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf) | ✅ |
| Vet photo | AI-generated: unnamed, no name tag or logo, holds no product, labelled "Illustrative photo". The section note says the sources "are not reviews or endorsements of Housueioae." | ⚠️ The image could still imply a professional endorsement (FTC Endorsement Guides, 16 CFR Part 255). Counsel to OK it, or replace it with a non-person image. |

**Not used, on purpose:** "vet recommended", any named or credentialed vet (DVM), "clinically proven", any statement about anaesthesia-free cleaning. The 2019 AAHA guidelines do not recommend anaesthesia-free dental cleaning, so the page never positions the spray as a substitute for one.

## Offer, price and policy claims

| Claim | Evidence | Status |
|---|---|---|
| $29.99 / $59.98 / $89.97 | Shopify variants 53304116379864 / 53319372898520 / 53319380173016 | ✅ Tested |
| "Buy 2, get 1 free" / "Buy 3, get 2 free" | $59.98 = 2 × $29.99 and $89.97 = 3 × $29.99 | ✅ Tested |
| Compare-at prices $37.49 / $112.47 / $187.45 and "Save $X" | Shopify compare-at prices from the brief | ⚠️ **Substantiation needed.** A former price must have been a real, recent selling price (FTC Guides Against Deceptive Pricing, 16 CFR 233, and state laws). With 0 orders, $37.49 has never been charged. Remove compare-at prices, or document a genuine basis. |
| Subscribe & save 20%, every 30 days, cancel anytime | Selling plan 8841035992 ("Delivered every 30 Days or cancel anytime", 20% off) | ⚠️ (1) The plan applies to **all variants**, so a 5-bottle subscription ships 5 bottles every 30 days. Restrict it to the 1-bottle variant. (2) The store's yx widget pre-ticks the subscription store-wide. This page starts on one-time purchase; elsewhere, set `defaultOpen:false` in the plan description. (3) The copy says cancellation is "just email". Several US automatic-renewal laws (for example California's) require an online way to cancel a subscription bought online. Enable self-serve cancellation and get counsel to confirm the disclosure. |
| Processing 1–3 business days + estimated 10–20 business days in transit | Store shipping policy | ✅ Stated above the fold, in the offer, FAQ and accordion |
| Damaged or incorrect orders are made right; change-of-mind returns not generally accepted, "subject to your rights under applicable law" | Store return policy | ✅ No money-back guarantee is offered, because none exists |
| Free bonuses by tier: No-Fight Spray Method (every order); Kiss Test Tracker and Vet-Visit Ready Card (3 and 5 bottles); mystery bonus (5 bottles) | The four PDFs in `bonuses/`, public in Shopify Files; `bonuses/order-confirmation-snippet.liquid` sends the right ones per order | ⚠️ **Owner step:** paste the snippet into Order confirmation and Shipping confirmation before publishing, or the promise isn't kept. Tested for every tier. |
| "Mystery bonus" | Kit section, offer card, slide 10, accordion | ✅ Labelled "digital" everywhere, "no physical gift in the box". It is The Reward Kitchen PDF; no surprise is promised beyond that. |
| No dollar value on any bonus | Kit, offer, slides, PDFs | ✅ Enforced by tests (FTC 16 CFR 233.1, 251.1: a "$47 value" for a free guide would be an invented price) |
| "No-Fight Help Promise": email us and we coach you through the method | Guarantee, PDFs, order email | ⚠️ Someone must answer those emails. Keep it only while support is staffed. |
| 14-Day Kiss Test refund | Not on the page (`GUARANTEE_KISS_TEST = False`) | ⛔ Only with a matching refund-policy change (OFFER.md has the draft) |
| Support: support@housueioae.com, +1 (507) 650-6299, "a real person on our team will help" | Brief | ⚠️ Confirm the phone line is answered and the inbox is staffed |
| HONGKONG CLOUDSAIL TECHNOLOGY CO., LIMITED, Lai Chi Kok, Hong Kong | Brief / store policies | ✅ Shown in the support section |
| No free-shipping, stock, countdown, viewer, award, press or origin claims | n/a | ✅ Enforced by tests |
| Store-wide announcement bar (not part of this page): "Enjoy Free Standard Shipping on Orders Over US$45.98" | The only rates in the General delivery profile are Hong Kong domestic (HKD). The rate that applies to US orders could not be confirmed from the Admin API. | ⚠️ Place a US test checkout. If shipping is free over $45.98, both bundles qualify, and "ships free" can be added to the 3- and 5-bottle cards. If not, change the banner. |

## Images

| Image | Real or AI | Label |
|---|---|---|
| Product shots (hero, in-hand, plinth, ingredients) | AI scene with the **real label** warped back on (`tools/restore_label.py`) | None needed; the product is real |
| Offer and bundle shots | Real pack cutouts composited on an AI plinth | None needed |
| Pack on white | Real supplier photo | None |
| Vet, dream couple, senior dog, cat, morning kisses, gumline macro | AI | "Illustrative photo" |
| Before / after | AI | "Illustrative scenes, not customer results" |
| Review photos 1–10 | AI | "Illustrative photo", plus "do not show the reviewers' pets" |
| Problem and brushing-fight lifestyle shots | AI | Unlabelled scene-setting. Not presented as customers or results. |
| Carousel slides 1–10 | Compositions of AI scenes, the real pack cutout and text (`build/slides.py`) | The lifestyle scenes (slides 2 and 9) carry "Illustrative photo"; slide 5's lift-spray-praise photos are how-to demonstrations, not results; slide 7 says its reviews are "not reviews of Housueioae"; every slide's text passes the banned-claim scan |
| Ingredient photos (tea, ferment, mint) | AI still life | None needed; they show the ingredient, not a result |
| Bonus covers | Rendered from the PDFs (`build/bonuses.py`) | None needed |

Full prompts and the pipeline: [`ART-DIRECTION.md`](ART-DIRECTION.md), [`art/kie-prompts.json`](art/kie-prompts.json).
