# Odor pages changelog (Part 8)

Pages: `gailc-dog-odor-spray` (template `product.dog-odor-spray`) and `gailc-refillable-pet-odor-sprayer` (template `product.cat-odor-spray`).
Scope: **optimize, don't rebuild.** The legacy sections stay; claims, data and structure were fixed in place.
Theme: build theme `GAILC Brand v3 (build) — 2026-12-12` (ID 187795144781, unpublished). Updated 12 Dec 2026.

**Important:** the live theme (`GAILC Brand v2 (build)`, ID 187774828621, published by someone else on 11 Dec) still shows every "before" problem below. Visitors see the fixes only when v3 is published (gate 1).

Screenshots: `docs/odor-shots/`. "Before" was captured from the live theme, which matches where the build started. "After" was captured from the build preview. Desktop width 1440 px.

## Result in numbers

| | Dog before | Dog after | Cat before | Cat after |
|---|---|---|---|---|
| Banned-claim hits in rendered text | 47 | 0 | 104 | 0 |
| Invented reviewer names shown | 0 | 0 | 40 | 0 |
| Unverified 5-star ratings shown | 1 | 0 | 41 | 0 |
| Page height at 1440 px | 27,221 px | 20,763 px | 31,530 px | 24,950 px |
| HTML size | 248 KB | 229 KB | 389 KB | 352 KB |

Scan terms: germs, bacteria, mites, fungi, yeast, mold, allergens, disinfect, sanitize, antibacterial, safe, harm, toxic, kill, eliminate, inhibit, sterilize, vet names, 95/99/80%, launch-week urgency, hard-coded prices, free shipping, "People Approved", sulfur. The one remaining hit per page is allowed: the urine chemistry line ("As bacteria break it down, they release ammonia"), which describes the problem, not the product. "Ask your veterinarian" advice is also present and is required wording.

## Must fix

| # | Item | What changed | Status |
|---|---|---|---|
| 1 | Hard-coded $49.90 on the cat page | `gailc-reed-launch-offer` now prints the live price of the kit variant. The offer block is hidden (item 6). Price strings in `gailc_reed_storefront.*` and `gailc_four.*` no longer carry prices. Pack picker shows live prices only | Done |
| 2 | Banned claims | Hero benefits on both pages: **Breaks down protein residue · Neutralizes odor at the source · Light scent, no heavy perfume · Refillable, keep the sprayer**. Removed: "Safe around pets and kids", "Helps remove grime and mites", "erase grime and mites", "ultra-fine nano mist", "slowed bacterial growth", the sulfur-gas claim (not in the report). **"Mist surfaces, not pets"** added to the hero how-to, benefits, comparison note, FAQ and description. Same fixes applied to schema defaults so a re-added block cannot bring them back. The mite and bacteria images in the benefits grids were replaced with a product shot and real buyer photos. Two gallery infographics with baked-in germ and mite claims ("microbial growth inhibition ≥99.25%", "mite reduction >99.999%", "bacterial inhibition") were removed from both galleries | Done. "Light scent" waits on `[CONFIRM: scent panel]` (O-7) |
| 3 | Comparison table | New shared snippet `gailc-odor-compare`: GAILC vs **fragrance sprays · vinegar & DIY mixes · carpet machines**, six rows, categories only, no brands, no ✓/✕ against "Others". The old cat table only rendered on unpublished themes, so it was never visible live | Done |
| 4 | Reviews | Star rating "4.9 · 2000 reviews" removed from both heroes (not verifiable). Sample and set 5-star ratings removed (40 cat records had `review_rating_* = 5`). The 40 cat review cards showed invented English names (Noel, Harper, Robin…); they now show the buyer's original masked Tmall handle, or "Anonymous buyer", with **"Tmall buyer, China · Translated from Chinese"**. Dog cards keep "Dog owner" and gained the same source label. "Noel's litter-box corner" became "One buyer's litter-box corner"; the "What our buyers say" quotes are labelled "Tmall buyer". "Dog People Approved" (39/35/26%) and "Cat People Approved" (99/95/97%) are hidden. The translated-review widget now drops any review that mentions germs, mites, safety, harm or health (`gailc-rev-filter`): on the cat page 35 of 227 are left out, 192 show | Done. Count shown = records actually rendered |
| 5 | Vets section | Hidden on both pages (dog `guide`, cat `vet_guide`). No vet names render anywhere | Done |
| 6 | Urgency and subscription | "Three free extras. Seven days only." offer hidden on both pages (no real end date, Z-8). "Launch offer", "3 free extras" and "Free U.S. shipping with your first kit" tags removed from the pack picker (shipping is not confirmed, Z-4). The announcement bar now reads "Starter kit: sprayer + 2 × 150 mL refills". The contradiction ("Subscriptions are unavailable" next to "Choose my starter-kit subscription") is gone with the offer CTA. The Ouyify panel itself is Zed's call (D-6, Z-7) | Done; app decision open |
| 7 | 95% → 94% | Cat `odor_solution`, `spotlight`, locale and schema defaults now say 94%, worded "in a lab gas sample after 24 hours", with 1.53 → 0.09 mg/m³ and report 2024ZD01151R01. "Over 80% of cat owners…" removed. The proof strip now reads Independent lab · 94% less ammonia · 1.53 → 0.09 mg/m³ · Report 2024ZD01151R01 instead of "CMA lab qualification / CNAS accreditation". Report pages, charts and the "Behind the test reports" list that showed bacteria, yeast and mite results are hidden | Done. `[PROOF NEEDED: an ammonia-only report page image]` to show the report again |
| 8 | Variants | SKU and weight plan written in `docs/PRICING.xlsx` (sheet "SKU plan"). Not written to Shopify: SKUs may feed fulfilment, and weights are unknown (D-40). Chamomile variants still live, waiting on gate 3 (Z-15) | Plan done; writes wait on Zed |
| 9 | Cat essential-oil disclosure | Clear notice in four places: hero "Where to use it", FAQ "Is it okay to use around my cat?", the "Before you spray" block and the product description. It names the oils (eucalyptus, clove leaf, lemon, tea tree, mugwort), says many cats are sensitive, and tells owners to keep the cat out of the room until dry and ask their vet | Done. `[CONFIRM: Zed decision]` (Z-6): keep with notice, pause, or wait for a cat formula |

## Should fix

| # | Item | What changed | Status |
|---|---|---|---|
| 10 | Copy | Enzyme paragraph grammar fixed. "That sharp smell has a source." replaces the 80% headline. Empty cat FAQ answers 6 (which pack) and 9 (leaks or sputters) written. Dog benefits retitled to match their pictures | Done |
| 11 | Data and SEO | Separate dog and cat product descriptions (the old one mixed "litter box" and "your dog"). Dog SEO title and description written (description was empty); cat SEO title updated. Collections fixed: the dog spray came out of "For cats" and the cat sprayer out of "For dogs"; the shared "Cats & dogs" tag became "Dogs" / "Cats" (D-41) | Done |
| 12 | Cat template suffix | Confirmed separate: dog `dog-odor-spray`, cat `cat-odor-spray`. Also fixed: the cat page opened on a plain "How to use the sprayer" block above the hero. The hero now comes first | Done |
| 13 | Performance | 6–7 sections no longer render per page (no HTML, no images). Remaining: the Ouyify script throws two 422 errors on every page (D-6) | Done; app decision open |

## Also fixed

- **"Dramatization" labels** on AI-made scenes (21 on the dog page, 17 on the cat page). Buyer photos and product shots are not labelled (D-42).
- Benefit pictures: the dog page's mite-on-fabric image became a real buyer photo (corgi, sprayer resting beside the bed). The cat page's bacteria and mite cells became the starter kit photo and a buyer photo of misting the litter box with no cat present.

## Files changed on the build theme

`templates/product.dog-odor-spray.json`, `templates/product.cat-odor-spray.json`, `locales/en.default.json`, `sections/gailc-dog-pdp.liquid`, `sections/gailc-reed-care.liquid`, `sections/gailc-product.liquid`, `snippets/gailc-odor-compare.liquid` (new), `snippets/gailc-rev-filter.liquid` (new), `snippets/gailc-dramatization-labels.liquid` (new), `snippets/gailc-dog-compare.liquid`, `snippets/gailc-dog-reviews.liquid`, `snippets/gailc-reed-buyer-reviews.liquid`, `snippets/gailc-reed-launch-offer.liquid`, `snippets/gailc-sprayer-quotes.liquid`, `snippets/gailc-cat-chapters.liquid`, `snippets/gailc-cat-care-proof.liquid`, `snippets/gailc-cat-subscribe.liquid`, `snippets/gailc-dog-hero.liquid`, `snippets/gailc-pets-hero.liquid`.

Hidden blocks are set to `"disabled": true`, so each one can be switched back on in the theme editor.

## Before / after

| Section | Before | After |
|---|---|---|
| Dog hero | ![](odor-shots/dog-hero-before.jpg) | ![](odor-shots/dog-hero-after.jpg) |
| Dog benefits | ![](odor-shots/dog-benefits-before.jpg) | ![](odor-shots/dog-benefits-after.jpg) |
| Dog comparison | ![](odor-shots/dog-compare-before.jpg) | ![](odor-shots/dog-compare-after.jpg) |
| Dog vets (removed) | ![](odor-shots/dog-vets-before.jpg) | Hidden |
| Dog launch offer (removed) | ![](odor-shots/dog-offer-before.jpg) | Hidden |
| Dog "People Approved" stats (removed) | ![](odor-shots/dog-approval-before.jpg) | Hidden |
| Cat hero | ![](odor-shots/cat-hero-before.jpg) | ![](odor-shots/cat-hero-after.jpg) |
| Cat benefits | ![](odor-shots/cat-benefits-before.jpg) | ![](odor-shots/cat-benefits-after.jpg) |
| Cat comparison | Not shown on a published theme | ![](odor-shots/cat-compare-after.jpg) |
| Cat reviews | ![](odor-shots/cat-reviews-before.jpg) | ![](odor-shots/cat-reviews-after.jpg) |
| Cat FAQ | ![](odor-shots/cat-faq-before.jpg) | ![](odor-shots/cat-faq-after.jpg) |
| Cat vets (removed) | ![](odor-shots/cat-vets-before.jpg) | Hidden |
| Cat launch offer with $49.90 (removed) | ![](odor-shots/cat-offer-before.jpg) | Hidden |
| Cat "People Approved" stats (removed) | ![](odor-shots/cat-approval-before.jpg) | Hidden |

## Follow-up from the store-wide QA sweep (12 Dec 2026)

The rendered-page scan (visible text, alt text, meta tags, JSON-LD) found five things the file-level scan missed, and Lighthouse found a sixth. All are fixed on the build theme (commits `4c27a17`, `d61045b`, `4f6e714` and `64371a5`):

| # | Found | Fix |
|---|---|---|
| 1 | The pack picker in both heroes showed **$0.00** twice (every variant is priced 0.00) | `gailc-dog-hero`, `gailc-pets-hero`, `gailc-cat-subscribe`: a zero price shows "Coming soon", the same rule as the rest of the store (D-30). Real prices show again as soon as they are set |
| 2 | The ammonia explainer said "As bacteria break it down" (dog) and "When bacteria in used litter break it down" (cat). "bacteria" is on the banned list | Now "As it breaks down, it releases ammonia" and "As it breaks down in used litter, it releases ammonia". Same meaning, no banned word. Also changed in the section default and the two legacy templates |
| 3 | The story card scroller could not be reached by keyboard (axe: serious) | `dgw15-home`, `gcw23-home`, `gailc-dog-chapters`, `gailc-pets-chapters`, `gailc-cat-chapters`: each buyer-photo scroller has `tabindex="0"`, `role="region"` and a label. Nothing visible changes |
| 4 | The yellow top line ("Starter kit: sprayer + 2 × 150 mL refills") linked to `#reed-launch-offer`, the launch-offer block hidden in Part 8, so the click went nowhere | `gailc-header`: it now jumps to the pack picker (`#reed-pack`), which exists on both pages. It also sits in a labelled landmark ("Announcement"); the look is unchanged |
| 5 | The comparison scroller repeated its section's label, and the buyer-quote scroller on the cat page could not be reached by keyboard | `gailc-odor-compare`: own label "Comparison table, scroll sideways". `dgw15-home`, `gcw23-home`, `gailc-cat-chapters`: quote scroller focusable and labelled |
| 6 | **Cat page layout shift 0.496** (Lighthouse mobile; the limit for "good" is 0.1). The "See the sprayer at home" card deck painted as a sideways scroller, then its script (running about 2.8 s in) switched it to one centred card, and everything moved | `gailc-cat-chapters`, `gailc-dog-chapters`, `gailc-pets-chapters`, `gcw23-home`, `dgw15-home`: each deck is rendered in its final state (`data-ready`, first card active, second next, the rest previous), which is exactly what the script sets. Same look; measured shift now 0.000 on both odor pages |

Recheck: `qa/sweep-v3/recheck.txt`: home, both odor pages and three sales pages, 0 axe findings of any level and 0 banned words.

## New: one Mist Gun page for dog and cat owners (13 Dec 2026)

The two odor pages above stay as they are. A third page now sells the gun to both audiences at once: `products/gailc-mist-gun/` (persona and deck), template `product.mist-gun`, reachable at `/products/gailc-dog-odor-spray?view=mist-gun` on the build theme. It follows the 20-section structure and reads reviews from the dog spray, the cat sprayer and the Pet Odor Mist Sprayer listings. Chamomile variants are hidden on this page only. The header's odor tile, the home hero button and both empty-cart buttons link to it. Which listing finally hosts it is gate 3 (Z-32). Details: `DECISIONS.md` D-65 to D-70.


## 13 Dec 2026 (evening): one promise on the legacy odor pages (D-80)

Edited on the build theme with `theme_bash` (these files are not in the repo overlay; their server md5 matched the tool's copy before each edit, D-82). Commits 1e97831c, 35053fe9, 3652e6b5.

- `sections/gailc-reed-care.liquid`, `sections/gailc-dog-pdp.liquid`, `sections/gailc-pets-pdp.liquid`: the guarantees grid. "60-Day Money-Back Guarantee" became "30 days, no return needed" (the GAILC Promise) with a new 30-day calendar icon (`assets/gailc-promise-30.svg`); "Limited Lifetime Sprayer Warranty" (never approved) became "Arrived damaged or wrong? Email us a photo within 7 days of delivery and we send a replacement or refund you" with a parcel icon (`assets/gailc-damaged-parcel.svg`). Schema default heading: "The GAILC Promise".
- `snippets/gailc-dog-footer.liquid`, `gailc-pets-footer.liquid`, `gailc-reed-footer.liquid`: link label "Starter kit guarantee" → "The GAILC Promise".
- `locales/en.default.json`: kit terms under the buy box now read "30-day GAILC Promise · Free standard US shipping"; `gailc_four.pending/proposed`, `guarantee_sub`, `promise_title/body`, `terms` follow the Promise. The checkout notice (`card_security_notice`) names the Promise instead of "free returns, 24/7, award-winning".
- Templates `product.cat-odor-spray.json` / `product.dog-odor-spray.json` (repo): heading "Our starter kit guarantee" → "The GAILC Promise".
