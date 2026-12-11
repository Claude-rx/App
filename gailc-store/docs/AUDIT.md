# GAILC Pet — Store audit (Part 3)

Audited 11 Dec 2026 on `tqb0nn-fy.myshopify.com` (gailcpet.com). Plan Basic, currency USD, timezone Asia/Hong_Kong.
Nothing in this file has been changed on the live store. Fixes happen on the unpublished theme `GAILC Brand v2 — 2026-12-11` or behind a safety gate.

**Headline:** the store cannot take an order today. All 61 variants are $0.00, the only shipping zone is Hong Kong, no collection is reachable, and the two odor pages carry claims that put the ad account at risk.

---

## 1. Theme map

### 1.1 Themes
| Theme | Role | ID |
|---|---|---|
| Shrine Pro - Cats & Dogs \| Home | **MAIN (live)** | 187590213709 |
| **GAILC Brand v2 — 2026-12-11** | Unpublished (our build) | 187766734925 |
| Horizon | Unpublished | 187123630157 |
| Shrine Pro – Cat Sprayer Cutaway | Unpublished | 187521466445 |
| Shrine Pro - Native Product Editor | Unpublished | 187523760205 |
| Shrine Pro - Cat \| Ouyify Subscription | Unpublished | 187524218957 |
| Shrine Pro - Dog \| Ouyify Subscription | Unpublished | 187586707533 |
| Shrine Pro - Cat \| Editable PDP | Unpublished | 187588968525 |
| Shrine Pro - Cat \| Editable Reviews | Unpublished | 187589853261 |

The live theme was last edited 11 Dec 2026 11:18 UTC. v2 was duplicated at 13:15 UTC; the nine product templates have identical checksums on both. One live file did not come across: `templates/product.gdw-edit-check-22.json` (a test template no product uses).

Size: 247 sections, 187 snippets, 60 template entries, 613 assets. Base is Shrine Pro (Dawn family, `html{font-size:62.5%}`).

### 1.2 Templates and what they render
| Template | Sections | Used by |
|---|---|---|
| `product.json` (default) | `main-product` → `gailc-product` → `gailc-reed-care` | 23 products with no suffix, **including the cat odor page** |
| `product.dog-odor-spray.json` | `gailc-dog-pdp` | `gailc-dog-odor-spray` |
| `product.dog.json` | `gailc-dog-pdp` (byte-identical to the one above) | none |
| `product.pets.json` | `gailc-pets-pdp` | none (`?view=pets`) |
| `product.sprayer.json` | `main-product`, `gailc-reed-care` | none |
| `product.dog-dental-water.json` | 20 × `dgw15-*` | `gailc-dog-dental-water-1` (not on Online Store) |
| `product.gailc-dental.json` | same 20 × `dgw15-*` (identical checksum) | 2 drafts |
| `product.cat-dental-water.json` | 20 × `gcw23-*` | `gailc-cat-dental-water-1` (not on Online Store) |
| `product.gailc-cat-water.json` | same 20 × `gcw23-*` (identical checksum) | 1 draft |
| `index.json` | `gh-hero`, `gh-strip`, `gh-features`, `gh-story`, `gh-testing`, `gh-offer`, `gh-refill`, `gh-last-offer`, `gh-community`, `gh-dog-dental-water`, `gh-cat-dental-water` | Home |
| `index.<view>.json` × 33 | `gailc-store` / `gailc-product` driven by the suffix | `/?view=shop`, `cats`, `dogs`, `about`, `reviews`, `help`, `shipping-returns`, `order-review`, and one per product handle |
| `collection.json`, `page.about/help/reviews.json` | `gailc-store` | collections and three pages |
| `page.contact.json` | `gailc-contact` | Contact |
| `404.json` | `gailc-service` | 404 |
| `cart.json`, `search.json`, `list-collections.json`, `password.json`, `article.json`, `blog.json` | stock Shrine sections | — |

**Header and footer:** `sections/header-group.json` holds the stock `header` plus `gailc-header`; `footer-group.json` holds the stock `footer` plus `gailc-footer`. Both custom sections switch their markup on the template suffix and on one product handle.

**Menus:** `main-menu` is still the Shopify default (Home, Catalog, Contact). `footer` is Search + Your Privacy Choices. The menu the site really uses, `gailc-store-navigation`, points at `/?view=shop`, `/?view=cats`, `/?view=dogs`, `/?view=about`, `/?view=reviews`.

### 1.3 How the cat odor page renders with no template suffix
`gailc-refillable-pet-odor-sprayer` has no suffix, so it uses `product.json`. That template stacks three sections and each decides by **handle**:

1. `sections/gailc-product.liquid` line 1: `{% unless template.name == 'product' and product.handle == 'gailc-refillable-pet-odor-sprayer' and template.suffix == blank %}`. The plain product layout is skipped for that one handle. Lines 19, 29, 41, 43, 46 and 48 carry more checks on the same handle; line 51 checks `gailc-pet-odor-pump-spray`.
2. `sections/gailc-reed-care.liquid` line 10: `{% if item.handle == 'gailc-refillable-pet-odor-sprayer' %}`. The cat page renders only for that handle.
3. `layout/theme.liquid` line 49, `sections/gailc-header.liquid` lines 1–11 and `sections/gailc-footer.liquid` lines 1–11 repeat the handle check to swap the title, header and footer. `sections/gailc-sprayer-pdp.liquid` 27 and `gailc-sprayer-studio.liquid` 18 do the same.

**Why it matters:** every other product on the default template passes through these handle checks. Renaming the handle, or editing `product.json` in the theme editor, changes 23 product pages at once. The fix (Part 8.12) is a dedicated `product.cat-odor-spray.json` and a default template with no handle logic.

### 1.4 Content lives on `/?view=` URLs
Shop, Cats, Dogs, Our story, Reviews, Help and 25 product views are alternate **home page** templates. They share the home page canonical, cannot rank, cannot be used as ad landing pages with clean URLs, and break breadcrumbs and analytics. The real pages `gailc-about`, `gailc-help` and `gailc-reviews` exist but are unpublished. Part 5 moves all of this to real collections and pages.

---

## 2. Live defects: confirmed, with root cause

### Store-wide
| # | Defect | Confirmed | Root cause | Fix |
|---|---|---|---|---|
| 1 | **Every variant is $0.00** | Yes: 61 variants on 29 products, no compare-at | Prices never entered | Part 9 pricing sheet, then gate 2 |
| 2 | **Nobody in the US can check out** | Yes | One delivery profile, one zone: "Domestic" = Hong Kong (rates 標準 / 快遞). One location, in HK | Add a US zone with free shipping (Zed approval; store setting) |
| 3 | No SKUs, all weights 0 | Yes, all 61 variants | Never entered | Part 9 (needs A5) |
| 4 | JS error on every page: `Error: HTTP error! status: 422` × 2 | Yes, on live home and all pages | `assets/yx_bundle.min.js` (Ouyify subscription script, loaded at `layout/theme.liquid` line 500) calls `us.ouyifyapi.com/api/shop` and is refused | Remove the script or finish the app setup. Zed decision D-6 |
| 5 | Third-party geo-IP call with a token in the page source | Yes: request to `ipinfo.io/json?token=…` returns 403 | Hard-coded in theme JavaScript | Remove in Part 5 |
| 6 | Render-blocking Google font | Yes: Material Symbols stylesheet, `layout/theme.liquid` line 32 | Stock Shrine icon font | Replace with the inline GAILC icon set in Part 5 |
| 7 | Evergreen cart timer: "Cart reserved for 5:00" | Yes: `snippets/cart-drawer.liquid` line 105, `<countdown-timer data-duration>` | Shrine cart block switched on | Remove in Part 5 (banned by 6.3) |
| 8 | Header logo link sits outside any landmark | Yes (axe "region", moderate) | Custom header markup | New header in Part 5 |

### Default product template (toothbrush, treats and 21 others)
| # | Defect | Confirmed | Root cause | Fix |
|---|---|---|---|---|
| 9 | `Liquid error (snippets/price line 116): Computation results in 'NaN' %` | Yes | Line 116: `compare_at_price \| minus: price \| times: 100.0 \| divided_by: compare_at_price`. The badge block runs whenever `show_badges` is on; compare-at is empty, so it divides by zero | New `gailc-price` snippet, already built: the saving only renders when compare-at > price |
| 10 | Page shows "Sold out" | Yes | Admin reports the variants as available (inventory not tracked). The storefront still prints "Sold out" while the price is $0.00 and the buyer's country has no shipping zone | Fix 1 and 2, re-test; any leftover template condition is fixed in Part 5 |
| 11 | Title doubled: `Pet Toothbrush \| GAILC \| GAILC` | Yes | The SEO title already ends in "\| GAILC" and `layout/theme.liquid` line 52 appends " \| GAILC" again | Strip the suffix in the layout when it is already there (Part 5) and clean the SEO titles (Part 9) |

### Products, channels and variants
| # | Defect | Confirmed | Detail |
|---|---|---|---|
| 12 | Eight dental-water listings | Yes | See section 3. Proposal comes in the Part 7.3 table (gate 3) |
| 13 | `gailc-dog-dental-water-1` and `gailc-cat-dental-water-1` are ACTIVE but 404 | Yes | Not published to the Online Store channel |
| 14 | Chamomile variants on both odor products | Yes | "Sprayer with two chamomile-scent refills" and "Three chamomile-scent refills" on each. PHMB: do not sell in the US. Removal is gate 3 |
| 15 | Dog and cat odor products share data | Yes | Same description, same media and alt text ("Refillable Pet Odor Sprayer — …"), same review metafields (identical scan counts) |

### Classification, metadata and collections
| # | Defect | Confirmed | Detail |
|---|---|---|---|
| 16 | Missing or inconsistent product type | Yes | Empty on `gailc-probiotic-dental-water-for-dogs` and `gailc-dog-dental-water-1`. "Pet oral care" and "Pet dental water" used beside "Oral care" |
| 17 | SEO description missing | Yes | `gailc-dog-odor-spray` and the five unpublished/draft dental-water products |
| 18 | Name mismatch | Yes | `gailc-refillable-pet-odor-sprayer`: title "Cat Odor Sprayer", SEO title "Refillable Pet Odor Sprayer \| GAILC". `gailc-dog-odor-spray`: title "GAILC Dog Odor Spray", SEO title "Advanced Dog Odor Sprayer" |
| 19 | Dog product in "For cats", cat product in "For dogs" | Yes | Both odor products are tagged "Cats & dogs" and sit in both collections |
| 20 | **No collection is reachable** | Yes | Ten of the eleven collections return 404. Each is published to one sales channel only, and it is not the Online Store |
| 21 | Collections are empty shells | Yes | All eleven: no description, no image, no SEO title or description. Manual, not rule-based |
| 22 | "Home page" collection holds one product: Mineral Clumping Cat Litter | Yes | Leftover default |
| 23 | Tags do not follow a scheme | Yes | "Cats", "Dogs", "Cats & dogs", "GAILC US" plus the need name. Target: `pet:dog\|cat\|both`, `need:…` |
| 24 | About, Help and Reviews pages are unpublished | Yes | The menu links to `/?view=` instead |
| 25 | No redirects exist | Yes | 0 URL redirects. Needed when handles merge (gate 3) |

---

## 3. Catalogue

29 products: 24 active and on the Online Store, 2 active but not published, 3 drafts. 61 variants.

| Handle | Title | Status | Template | Type | Variants | In collections |
|---|---|---|---|---|---:|---|
| `gailc-dog-odor-spray` | GAILC Dog Odor Spray | Active | `dog-odor-spray` | Home care | 4 | all, **for-cats**, for-dogs, home-care |
| `gailc-refillable-pet-odor-sprayer` | Cat Odor Sprayer | Active | default (handle logic) | Home care | 4 | all, for-cats, **for-dogs**, home-care |
| `gailc-pet-odor-mist-sprayer` | Pet Odor Mist Sprayer | Active | default | Home care | 1 | all, cats, dogs, home-care |
| `gailc-pet-odor-pump-spray` | Pet Odor Pump Spray | Active | default | Home care | 2 | all, cats, dogs, home-care |
| `gailc-pet-bowl-cleaning-mousse` | Pet Bowl Cleaning Mousse | Active | default | Home care | 1 | all, cats, dogs, home-care |
| `gailc-dog-pee-pads` | Dog Pee Pads | Active | default | Home care | 2 | all, dogs, home-care |
| `gailc-pet-oral-care-spray` | Pet Oral Care Spray | Active | default | Oral care | 1 | all, cats, dogs, oral-care |
| `gailc-pet-toothbrush` | Pet Toothbrush | Active | default | Oral care | 1 | all, cats, dogs, oral-care |
| `gailc-pet-toothpaste-and-brush-set` | Pet Toothpaste & Brush Set | Active | default | Oral care | 3 | all, cats, dogs, oral-care |
| `gailc-pet-dental-water` | Pet Dental Water | Active | default | Oral care | 2 | all, cats, dogs, oral-care |
| `gailc-dog-dental-water` | Dog Dental Water | Active | default | Oral care | 2 | all, dogs, oral-care |
| `gailc-cat-dental-water` | Cat Dental Water | Active | default | Oral care | 2 | all, cats, oral-care |
| `gailc-dog-dental-water-1` | GAILC Dog Dental Water | Active, **not on Online Store** | `dog-dental-water` | (empty) | 3 | none |
| `gailc-cat-dental-water-1` | GAILC Cat Dental Water | Active, **not on Online Store** | `cat-dental-water` | Pet dental water | 3 | none |
| `gailc-probiotic-dental-water` | GAILC Probiotic Dental Water | Draft | `gailc-dental` | Pet oral care | 6 | none |
| `gailc-probiotic-dental-water-for-dogs` | GAILC Probiotic Dental Water for Dogs | Draft | `gailc-dental` | (empty) | 3 | none |
| `gailc-probiotic-dental-water-for-cats` | GAILC Probiotic Dental Water for Cats | Draft | `gailc-cat-water` | Pet dental water | 3 | none |
| `gailc-pet-finger-wipes` | Pet Finger Wipes | Active | default | Grooming | 1 | all, cats, dogs, grooming |
| `gailc-pocket-grooming-wipes` | Pocket Grooming Wipes | Active | default | Grooming | 1 | all, cats, dogs, grooming |
| `gailc-pet-ear-cleaner` | Pet Ear Cleaner | Active | default | Grooming | 2 | all, cats, dogs, grooming |
| `gailc-waterless-bath-spray` | Waterless Bath Spray | Active | default | Coat care | 1 | all, cats, dogs, coat-care |
| `gailc-dog-shampoo-and-conditioner` | Dog Shampoo & Conditioner | Active | default | Coat care | 3 | all, dogs, coat-care |
| `gailc-mineral-clumping-cat-litter` | Mineral Clumping Cat Litter | Active | default | Litter care | 2 | **frontpage**, all, cats, litter-care |
| `gailc-folding-litter-box` | Folding Litter Box | Active | default | Litter care | 2 | all, cats, litter-care |
| `gailc-cat-litter-companion` | Cat Litter Companion | Active | default | Litter care | 1 | all, cats, litter-care |
| `gailc-liquid-probiotic-for-pets` | Liquid Probiotic for Pets | Active | default | Nutrition | 2 | all, cats, dogs, nutrition |
| `gailc-baked-chicken-dog-treats` | Baked Chicken Dog Treats | Active | default | Treats | 1 | all, dogs, treats |
| `gailc-baked-duck-dog-treats` | Baked Duck Dog Treats | Active | default | Treats | 1 | all, dogs, treats |
| `gailc-baked-duck-and-sweet-potato-dog-treats` | Baked Duck & Sweet Potato Dog Treats | Active | default | Treats | 1 | all, dogs, treats |

Vendor is GAILC on all 29. Every active product has media with alt text (2 to 9 images). A full snapshot of descriptions and metafields from before any change is in `products/_snapshot/`.

**Product metafields in use:** `global.title_tag` (24), `global.description_tag` (23), `gailc_us.pdp_detail` (24), `gailc_us.feedback_N` (87), `gailc_us.matched_N` (35), `gailc_us.label_sources` (6), `gailc_pdp.reed_kit_id` and `reed_refill_id` (dog odor product). The review metafields hold **3,580 stored review objects, 1,768 unique**, all from Tmall (3,556) or 1688 (24), dated 28 Jun 2024 to 29 Nov 2026. Fields per review: text, platform, date, listing ID, variant. **No star rating and no photo is stored.**

### Collections
| Collection | Handle | Products | Description | Image | SEO | On Online Store |
|---|---|---:|---|---|---|---|
| Home page | `frontpage` | 1 | — | — | — | Yes |
| Shop all | `gailc-all` | 24 | — | — | — | **No** |
| For cats | `for-cats` | 18 | — | — | — | **No** |
| For dogs | `for-dogs` | 20 | — | — | — | **No** |
| Oral care | `gailc-oral-care` | 6 | — | — | — | **No** |
| Home care | `gailc-home-care` | 6 | — | — | — | **No** |
| Coat care | `gailc-coat-care` | 2 | — | — | — | **No** |
| Litter care | `gailc-litter-care` | 3 | — | — | — | **No** |
| Grooming | `gailc-grooming` | 3 | — | — | — | **No** |
| Nutrition | `gailc-nutrition` | 1 | — | — | — | **No** |
| Treats | `gailc-treats` | 3 | — | — | — | **No** |

All ten "No" rows return HTTP 404 on gailcpet.com (tested 11 Dec 2026). Only `/collections/all` (Shopify's automatic list) and `/collections/frontpage` load.

### Pages
| Page | Handle | Published | Template |
|---|---|---|---|
| Contact | `contact` | Yes | `contact` |
| Your Privacy Choices | `data-sharing-opt-out` | Yes | default |
| About GAILC | `gailc-about` | **No** | `about` |
| Care & order help | `gailc-help` | **No** | `help` |
| Customer reviews | `gailc-reviews` | **No** | `reviews` |
| GAILC Style Guide (ours) | `gailc-style-guide` | No, on purpose | `gailc-style-guide` |

---

## 4. Lighthouse baseline (mobile, live theme, 11 Dec 2026)

| Page | Perf | A11y | SEO | Best pr. | LCP | CLS | TBT | JS | CSS | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Home | 69 | 100 | 92 | 75 | 5.6 s | 0 | 165 ms | 758 kB | 92 kB | 2,619 kB |
| Collection (`/collections/all`) | 85 | 100 | 92 | 75 | 2.9 s | — | 293 ms | 727 kB | 82 kB | 1,893 kB |
| Plain product (toothbrush) | 71 | 88 | 100 | 75 | 4.9 s | — | 256 ms | 922 kB | — | 2,388 kB |
| Dog odor page | 77 | 100 | 100 | 75 | 4.7 s | — | 140 ms | 738 kB | — | 2,869 kB (images 1,211 kB) |

INP cannot be measured in a lab run; Total Blocking Time is the lab stand-in and is recorded above. No real collection could be tested: they all return 404, so `/collections/all` stands in. Raw reports: `qa/baseline/lighthouse/`.

**Targets (Part 10):** performance ≥ 85, accessibility ≥ 95, SEO ≥ 95, LCP < 2.5 s, CLS < 0.1. Today three of four pages miss the LCP target and Best Practices is held at 75 by the console errors in defect 4.

---

## 5. Claims scan

Full file-and-line lists: `qa/baseline/claims/theme-scan.md` (theme) and `qa/baseline/claims/product-data-scan.md` (descriptions and metafields).

| Area | Result |
|---|---|
| Banned claim words in the theme (6.2) | **111 lines in 33 files.** Worst: `locales/en.default.json` (19 lines), the cat odor section (10), `gailc-pets-pdp` (9), the dog odor section (8), `product.json` (8) |
| Real vets named | 10 files plus 17 photo assets. Dr. Mostue, Dr. Warren, Dr. Brown. Also a "Vet Recommended" badge on the cat odor page |
| "2,000+ reviews" and "4.9" | 9 files. Not provable: the stored reviews have no star ratings at all |
| "95%" / "over 95%" ammonia | 3 files. Must read 94% |
| "Over 80% of cat owners", "Cat People Approved" | 3 files |
| Invented reviewer names | 10 files: Harper, Drew, Noel, Maple, Riley, Wren. Also on the **cat dental water** and one dog dental water section, not only the cat odor page |
| "Launch week", "Seven days only", "while it's on sale" | 11 files, no end date behind them |
| Hard-coded "$49.90" and "$19.99" | 7 files |
| "Subscriptions are unavailable" beside "starter-kit subscription" | 7 files |
| Evergreen cart timer | `snippets/cart-drawer.liquid` line 105 |
| Product descriptions, `pdp_detail`, `label_sources`, SEO tags | **0 hits** |
| Stored buyer reviews | 511 of 3,580 stored review objects contain a banned or health-claim word (antibacterial, disinfect, mites, tartar, plaque, infection, "prevents oral disease"). **These cannot be shown as-is.** A testimonial is a claim |

Two findings go beyond the brief:

1. **The dental-water pages have the same problems as the odor pages.** The `dgw15-*` and `gcw23-*` sections name the three vets, talk about bacteria, and use invented reviewer names. They get rebuilt in Part 7, so nothing is patched there now.
2. **Review selection needs a filter.** Section 18 on every page must draw only from reviews that pass the banned-word and health-claim check.
