# Theme claims scan — 2026-12-11

**Scope:** every text file of the theme as it was at 13:15 UTC on 11 Dec 2026 (the `GAILC Brand v2` duplicate, byte-identical to the live theme `187590213709` at that moment): `layout/`, `sections/` (247 files), `snippets/` (187), `templates/` (60), `locales/`, `config/`, and the `gailc*` / `gh*` text assets.
**Method:** `grep -r -n -i -o -w -E` (whole-word, case-insensitive) on Shopify's theme sandbox. Lines are 1-based. Many section files are minified, so one line can hold several hits.
**Product descriptions and metafields:** see `product-data-scan.md`.

## 1. Banned claim words (Part 6.2) — 111 lines in 33 files

| File | Lines | Words found |
|---|---|---|
| `locales/en.default.json` | 36, 37, 51, 835, 925, 926, 927, 928, 945, 946, 965, 969, 973, 974, 990, 991, 992, 994, 995 | safe around, mites, mite, bacteria, bacterial, fungi, yeast, inhibition |
| `sections/gailc-reed-care.liquid` (cat odor page) | 84, 138, 492, 498, 526, 759, 867, 1060, 1066, 1081 | mites, safe around, fungi, bacteria, bacterial |
| `sections/gailc-pets-pdp.liquid` | 265, 271, 299, 520, 689, 695, 729, 1016, 1022 | safe around, mites, mite, bacteria, fungi |
| `sections/gailc-dog-pdp.liquid` (dog odor page) | 264, 270, 298, 683, 689, 723, 1004, 1010 | safe around, mites, mite, bacteria, fungi |
| `templates/product.json` (default; cat odor page copy) | 207, 208, 212, 251, 275, 313, 314, 315 | safe around, mites, bacteria, bacterial |
| `templates/product.dog-odor-spray.json` | 23, 28, 29, 66, 107, 108, 109 | mites, safe around, bacteria |
| `templates/product.dog.json` | 23, 28, 29, 66, 107, 108, 109 | mites, safe around, bacteria |
| `templates/product.pets.json` | 31, 32, 36, 75, 137, 138, 139 | safe around, mites, bacteria |
| `sections/gcw23-reports.liquid` | 206, 301, 349, 350, 386, 387, 465 | bacteria |
| `sections/gcw23-benefits.liquid` | 169 | bacteria |
| `sections/gcw23-cause.liquid` | 85 | bacteria |
| `sections/gcw23-mechanism.liquid` | 103 | bacterial |
| `sections/gcw23-reviews.liquid` | 191 | antibacterial |
| `sections/dgw15-benefits.liquid` | 114 | bacterial |
| `sections/dgw15-cause.liquid` | 42 | bacteria |
| `sections/dgw15-hero.liquid` | 483 | bacteria |
| `sections/dgw15-mechanism.liquid` | 54 | bacterial |
| `sections/dgw15-reports.liquid` | 182 | bacteria, bacterial |
| `sections/dgw14-cause.liquid` | 1 | bacteria |
| `sections/dgw14-mechanism.liquid` | 1 | bacteria |
| `sections/dgw14-reports.liquid` | 2, 3 | bacteria |
| `sections/gdog-s07-root-cause.liquid` | 8, 13 | bacteria |
| `sections/gdog-s14-experts.liquid` | 16 | bacteria |
| `sections/gdog-s15-docs.liquid` | 25, 27 | bacteria |
| `sections/gdr-cause.liquid` | 1 | bacteria |
| `sections/gdw-cause.liquid` | 15, 16 | bacteria |
| `sections/gh-offer.liquid` (home) | 95 | mites |
| `sections/gh-testing.liquid` (home) | 3 | mites |
| `snippets/gailc-cat-chapters.liquid` | 93, 95 | bacteria, yeast, mites, inhibition |
| `snippets/gailc-odor-feedback.liquid` | 1 | antibacterial, disinfects, mite |
| `templates/product.cat-dental-water.json` | 338 | antibacterial |
| `templates/product.gailc-cat-water.json` | 338 | antibacterial |
| `assets/gailc-reed-care.css` | 50 | `mites` in a class name (`.rc-benefits__crop--mites`), not copy; goes when the block goes |

**Not found anywhere in the theme (0 hits):** antimicrobial, sanitize, germs, virus, mold, allergens, non-toxic, pet-safe, "safe for pets/cats/dogs/kids", vet-approved, FDA, "Made in China", "As seen on", "people viewing", "Verified buyer".

False positives removed: a first pass without word boundaries matched `mite` inside "li**mite**d" in stock Shrine sections; those are not claims and are excluded here.

## 2. Experts and endorsements (Part 6.1)

| What | File | Lines |
|---|---|---|
| Dr. Trude Mostue, Dr. Katrina Warren, Dr. Chris Brown named | `locales/en.default.json` | 1061–1077 |
| | `sections/dgw14-vets.liquid` | 2, 9, 15 |
| | `sections/dgw15-vets.liquid` | 9, 15 |
| | `sections/gcw23-vets.liquid` ("Veterinary Profiles") | 17, 22, 180 |
| | `sections/gailc-dog-pdp.liquid` ("vets behind") | 1053 |
| | `snippets/gailc-cat-care-proof.liquid` | 16, 22, 23, 25, 27 |
| | `snippets/gailc-dog-chapters.liquid` | 43, 45, 46 |
| | `snippets/gailc-pets-chapters.liquid` | 48, 50, 51 |
| | `templates/product.dog-odor-spray.json`, `product.dog.json` | 172 |
| | `templates/product.pets.json` | 250 |
| Vet photos (17 files) | `assets/gailc-dog-vet-mostue.webp`, `gailc-dog-vet-warren.webp`, `gailc-vet-{clinical-attire,editorial,profile,scrubs}-{brown,mostue,warren}.webp`, `gailc-cat-vet-{quiet,scoop,spot}.webp` | — |
| "Vet Recommended" badge | `sections/gailc-reed-care.liquid` 393, `templates/product.json` 196, `locales/en.default.json` 41 | |

## 3. Ratings, counts and statistics

| What | File | Lines |
|---|---|---|
| "2,000+ reviews" | `locales/en.default.json` | 47, 832 |
| | `sections/gailc-dog-pdp.liquid` 194, `gailc-pets-pdp.liquid` 195, `gailc-reed-care.liquid` 422 | |
| | `templates/product.dog-odor-spray.json` 32, `product.dog.json` 32, `product.json` 199, `product.pets.json` 23 | |
| "4.9 / 5", "4.9 out of" | `locales/en.default.json` | 48, 831 |
| "95% less ammonia", "over 95%" (must be 94%) | `sections/gailc-reed-care.liquid` 664, 837; `templates/product.json` 267, 282; `locales/en.default.json` 30 | |
| "Over 80% of cat owners" | `locales/en.default.json` 29; `sections/gailc-reed-care.liquid` 658; `templates/product.json` 281 | |
| "Cat People Approved" (99 / 95 / 97%) | `sections/gailc-reed-care.liquid` 873, 880; `templates/product.json` 289 | |
| CMA / CNAS labels | `sections/gailc-dog-pdp.liquid` 412, 424; `gailc-pets-pdp.liquid` 413, 425; `gailc-reed-care.liquid` 627, 639; `snippets/gailc-cat-chapters.liquid` 14, 15; `templates/product.json` 228, 230; `product.pets.json` 52, 54 | |

`95%` also appears as a CSS height in `snippets/gailc-dog-directions.liquid` 75, `gailc-pets-directions.liquid` 75 and `sections/gailc-reed-care.liquid` 233. Those are not claims.

## 4. Invented reviewer names (Harper, Drew, Noel, Maple, Riley, Wren)

| File | Lines |
|---|---|
| `sections/gailc-reed-care.liquid` | 1251, 1258, 1510, 1511, 1512, 1513, 1517, 1519 |
| `sections/gailc-pets-pdp.liquid` | 758, 1185, 1257, 1329, 1401, 1689, 1833 |
| `sections/gcw23-reviews.liquid` | 182, 210, 437, 493 |
| `sections/gcw23-voices.liquid` | 61, 85 |
| `sections/dgw15-reviews.liquid` | 38 |
| `snippets/gailc-cat-chapters.liquid` | 37, 63, 64, 65, 66, 70, 75 |
| `snippets/gailc-pets-reviews.liquid` | 19, 23, 27, 31, 47, 55 |
| `snippets/gailc-reed-buyer-reviews.liquid` | 29 |
| `snippets/gailc-cat-care-proof.liquid` | 99 |
| `locales/en.default.json` | 755–759 |

## 5. Urgency, prices and subscription wording (Part 6.3)

| What | File | Lines |
|---|---|---|
| "Launch week" | `locales/en.default.json` 62, 797, 1002; `snippets/gailc-dog-offer.liquid` 53; `gailc-pets-offer.liquid` 52 | |
| "Seven days only" | `locales/en.default.json` 1001; `sections/gailc-dog-pdp.liquid` 1176; `gailc-pets-pdp.liquid` 1140; `templates/product.dog-odor-spray.json` 206; `product.dog.json` 206; `product.pets.json` 284 | |
| "while it's on sale" (review quote) | `locales/en.default.json` 773; `sections/gailc-pets-pdp.liquid` 2930; `snippets/gailc-cat-chapters.liquid` 66; `gailc-pets-reviews.liquid` 19; `templates/product.pets.json` 177 | |
| Evergreen cart timer ("Cart reserved for" + `<countdown-timer data-duration>`) | `snippets/cart-drawer.liquid` | 105 |
| Stock countdown blocks (only a problem if switched on) | `sections/announcement-bar.liquid` 345, `custom-columns.liquid` 186, `featured-product.liquid` 295, `main-product.liquid` 337, `snippets/countdown-timer.liquid` | |
| Hard-coded "$49.90" | `locales/en.default.json` 793, 849, 851; `sections/gailc-sprayer-pdp.liquid` 24; `gailc-sprayer-studio.liquid` 49; `snippets/gailc-reed-launch-offer.liquid` 22; `gailc-reed-storefront-hero.liquid` 105 | |
| Hard-coded "$19.99" | `locales/en.default.json` 794, 850, 852, 1011; `sections/gailc-sprayer-pdp.liquid` 25; `gailc-sprayer-studio.liquid` 50; `gdog-s19-offer.liquid` 16; `snippets/gailc-reed-storefront-hero.liquid` 109 | |
| "Subscriptions are unavailable" | `snippets/gailc-cat-subscribe.liquid` 138; `gailc-dog-hero.liquid` 125; `gailc-pets-hero.liquid` 123 | |
| "…starter-kit subscription" (contradicts the line above) | `locales/en.default.json` 1012; `templates/product.dog-odor-spray.json` 205; `product.dog.json` 205; `product.pets.json` 283 | |

## 6. Brand spelling

"Gailc's" (lower case) appears once in each of: `locales/en.default.json`, `sections/gailc-dog-pdp.liquid`, `gailc-pets-pdp.liquid`, `gailc-reed-care.liquid`, `templates/product.dog-odor-spray.json`, `product.dog.json`, `product.json`, `product.pets.json`.

## 7. The new brand-system files

`theme/` (the 36 files added to v2) was scanned locally with the same list. The only matches are rule statements on the style-guide page ("never 'certified'", "no 'Verified' badge") and numbers inside SVG icon paths. No claim is made. The style-guide snippets (`gailc-sg-*`) are excluded from the ship grep for that reason; see `docs/DECISIONS.md` D-17.
