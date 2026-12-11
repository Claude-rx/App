# Product data claims scan — 2026-12-11

Source: Admin API export of all 29 products (description + every metafield), saved in `products/_snapshot/`. Scanner: `scripts/scan_products.py` (word-boundary regex, case-insensitive).

**Result: 0 banned or health-claim words in any product description, `pdp_detail`, `label_sources`, SEO title or SEO description. Every hit is inside the stored buyer reviews (`gailc_us.feedback_N`, `gailc_us.matched_N`).**

| Product | Status | Stored review objects | With a banned word (6.2) | With a health/disease word | Not usable as-is | With photo field |
|---|---|---:|---:|---:|---:|---:|
| `gailc-mineral-clumping-cat-litter` | ACTIVE | 2 | 0 | 0 | 0 | 0 |
| `gailc-folding-litter-box` | ACTIVE | 69 | 0 | 0 | 0 | 0 |
| `gailc-cat-dental-water` | ACTIVE | 198 | 2 | 30 | 31 | 0 |
| `gailc-dog-dental-water` | ACTIVE | 1191 | 2 | 165 | 166 | 0 |
| `gailc-dog-shampoo-and-conditioner` | ACTIVE | 1 | 0 | 0 | 0 | 0 |
| `gailc-dog-pee-pads` | ACTIVE | 4 | 0 | 0 | 0 | 0 |
| `gailc-refillable-pet-odor-sprayer` | ACTIVE | 765 | 91 | 9 | 92 | 0 |
| `gailc-pet-dental-water` | ACTIVE | 152 | 0 | 12 | 12 | 0 |
| `gailc-pet-toothpaste-and-brush-set` | ACTIVE | 234 | 4 | 74 | 76 | 0 |
| `gailc-pet-toothbrush` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-pet-oral-care-spray` | ACTIVE | 10 | 0 | 1 | 1 | 0 |
| `gailc-pet-ear-cleaner` | ACTIVE | 144 | 23 | 32 | 41 | 0 |
| `gailc-waterless-bath-spray` | ACTIVE | 4 | 0 | 0 | 0 | 0 |
| `gailc-pocket-grooming-wipes` | ACTIVE | 22 | 0 | 0 | 0 | 0 |
| `gailc-liquid-probiotic-for-pets` | ACTIVE | 1 | 0 | 0 | 0 | 0 |
| `gailc-pet-bowl-cleaning-mousse` | ACTIVE | 13 | 0 | 0 | 0 | 0 |
| `gailc-baked-chicken-dog-treats` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-baked-duck-dog-treats` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-baked-duck-and-sweet-potato-dog-treats` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-pet-odor-mist-sprayer` | ACTIVE | 5 | 0 | 0 | 0 | 0 |
| `gailc-pet-odor-pump-spray` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-pet-finger-wipes` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-cat-litter-companion` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-probiotic-dental-water` | DRAFT | 0 | 0 | 0 | 0 | 0 |
| `gailc-probiotic-dental-water-for-dogs` | DRAFT | 0 | 0 | 0 | 0 | 0 |
| `gailc-probiotic-dental-water-for-cats` | DRAFT | 0 | 0 | 0 | 0 | 0 |
| `gailc-dog-odor-spray` | ACTIVE | 765 | 91 | 9 | 92 | 0 |
| `gailc-cat-dental-water-1` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| `gailc-dog-dental-water-1` | ACTIVE | 0 | 0 | 0 | 0 | 0 |
| **Total** | | **3580** | | | **511** | |

`feedback_N` and `matched_N` can hold the same review twice (one list per variant match), so the totals count stored objects, not unique reviews. De-duplication happens in Part 7 intake.

Per-hit detail (product, metafield key, term, character offset, 120-character context): `product-data-hits.json`.
