# Source inventory (Part 2)

Read on 11 Dec 2026. **Five of the eleven attachments have not arrived** (A5, A6, A8, A10 and the review photos for A9). Work carries on with placeholders; every gap is in `LAUNCH_TODO.md`.

| # | Attachment | Status | What arrived | Feeds |
|---|---|---|---|---|
| A1 | GAILC Brand Guide | **Received** | `Gailc brand.zip` → `GAILC_Brand_Guidelines.pdf` (29 pages): identity, logo, colour, type, elements, mascots, imagery, motion, icons, CSR, hero product, US compliance, supplier requests | Part 4 |
| A2 | Design system / brand elements | **Received** | `GAILC_Brand_Kit_v1/15_Design_Tokens` (`tokens.json`, `colors.css`, `components.css`), `03_Colors` (ASE, CSS, JSON, GPL, TXT, palette PNG), `04_Typography` (Noto Sans SC subset + licence), `06_Brand_Elements` (14 files), `07_Icons` (10 files) | Parts 4 and 5 |
| A3 | Logo files | **Received, with a caveat** | `02_Logos` (43 files): symbol, tag-weight symbol, wordmark, horizontal lockup, ticket tag as SVG, PDF, EPS and PNG, plus supplier originals. **The kit says its wordmark is an exact-measure reconstruction, not the supplier's master vector.** No stacked or compact lockup in the kit | Part 4.3 |
| A4 | Supplier brand assets | **Received (images only)** | `10_Packaging` (33: 16 pack renders + product stage cards), `11_Hero_Product_Odor_Eliminator` (49), `12_Source_Library_Tmall` (456 images, 24 listings), `13_Source_Library_1688` (109), `14_Source_Library_gailc.cn` (8), `08_Illustrations_and_3D`, `09_Mascots`, `05_Animations`, "Genral images" (45). **Chinese-language listing images; none can be published as-is.** Tmall product videos were not captured | Parts 4, 7, 9 |
| A5 | Product list and specs | **MISSING** | No SKUs, sizes, INCI, SDS, supplier cost, weights or pack contents. The store has 6 `label_sources` metafields with supplier listing URLs and nothing else | Parts 7 and 9. **Blocks pricing (gate 2), SKUs, weights, ingredients, feeding guides** | **13 Dec: supplier costs found** for 38 of 43 sell units on GAILC's 1688 shop (read through Apify), and packed weights from Zed's shipping sheet; see `docs/PRICING.xlsx` (D-62). |
| A6 | Buyer persona reports + VOC banks | **MISSING** | `GAILC_Dog_Owner_Buyer_Persona_v1.md` and `GAILC_Cat_Owner_Buyer_Persona_v1.md` were not attached | Part 7 phase 2 for the odor products; Part 8 item 9 |
| A7 | Long-sales-page skill | **Received** | Installed skill `long-sales-page`: `SKILL.md`, `page-structure.md`, `copy-deck-format.md`, `compliance.md`, `intake-questions.md`, `buyer-persona.md`, example deck, `validate_copy.py`, `build_page.py`. The two "Long landing page structures" images match its 20 sections | Part 7 |
| A8 | Lab test reports | **MISSING** | No report files. Report 2024ZD01151R01 is known only from this prompt and from supplier listing images | Proof sections; Part 6. **Every lab number stays `[PROOF NEEDED]` until the report is on file** |
| A9 | Real customer reviews | **Received (text only)** | `00_ALL_REVIEWS_MASTER_Tmall_1688.xlsx`, collected 30 Nov 2026. 1,912 rows (1,832 written, 80 default), Tmall 1,824 + 1688 88, 28 Jun 2024 to 30 Nov 2026, 194 flagged negative. Columns include product, platform, listing ID, date, reviewer (masked), English text, photo **count**. **No star ratings. No photo files** (the sheet counts 2,924 photos and points to per-product `3_Reviews` folders that were not sent) | Section 18; Part 6.3 |
| A10 | Offer rules | **MISSING** | No guarantee terms, shipping policy, Refill Club terms or launch dates | Sections 5, 15, 16, 17. **Guarantee, urgency and subscription copy stay `[CONFIRM]`** | **13 Dec: proposals written** (The GAILC Promise, 17 subscription plans, 7 systems, `docs/OFFERS.md`, D-63); terms still Zed's. |
| A11 | Audit of the two odor pages | **Received** | Part 8 of the master prompt | Part 8 |

## Not reachable

**`/Users/user/Downloads/Gailc Pet/Gailc Products`** (the product list with reviews, review images and image details). This session runs in the cloud and that Mac is not connected: the folder list came back empty on five checks. It most likely holds A5 and the `3_Reviews` photo folders, which would close the two biggest gaps. Two ways to get it here: share the folder in the Claude desktop app (Settings → Claude Code → Remote Control), or upload it as a zip.

## Review counts: three numbers, one explanation

| Source | Count |
|---|---:|
| Master prompt | "about 765 stored" |
| Review sheet (A9) | 1,912 rows |
| Store metafields today | 3,580 stored objects, **1,768 unique** |

The store already holds most of the sheet. The same review is stored under several metafield keys, which is why the raw count is double. None of the three sources has a star rating, so **no average rating can be shown**.

## Where prompt and attachments disagree

Logged with the ruling in `DECISIONS.md`: red usage (D-2), page background (D-3), radius (D-4), logo minimums (D-5), the "MADE IN CHINA" ticket tag (D-8), review count (D-12), ratings (D-13).

## Supplier links sent on 11 Dec 2026

| Link | Result |
|---|---|
| Tmall shop category page (`gailc.tmall.com/category.htm`) | Login wall and bot check. Not read. This job does not work around either |
| 1688 shop page (`shop405y665368057.1688.com`) | Same: login wall and bot check. Not read |

What is needed instead: an export or screenshots of the two product lists, or the Mac folder `Gailc Products` shared with this session (it was checked again on 11 Dec 2026 and is still not connected). The product list this job can stand behind today is `docs/PRODUCTS.md`, built from the Shopify records.

## Images made for the Mist Gun page (13 Dec 2026)

All from real GAILC product photos; prompts and sources are in `media/manifest.json` (`op: kie-ai` and `kie-hd-cut`).

| File | What | How | Label on the page |
|---|---|---|---|
| `g-odor-cut-gun-refills` (1600 × 1101) | Gun + two Reed refills, cut out | 4K faithful re-render of the real photo (Nano Banana), background removed (Recraft). Replaces the 700 × 480 cut | None: product photo |
| `g-odor-cut-refills` (1400 × 1091) | Two Reed refills, cut out | Same method | None: product photo |
| `g-mg-cut-gun` (1400 × 1228) | The gun alone, cut out | Same method | None: product photo |
| `g-mg-ai-hero` | Dog and cat beside the gun on GAILC yellow | Generated from the product photo | "Dramatization" |
| `g-mg-ai-dogbed`, `g-mg-ai-litter`, `g-mg-ai-sofa`, `g-mg-ai-bluelight` | Misting a dog bed, a litter corner, a calm sofa evening, the gun in a dim hallway | Generated from the product photo | "Dramatization" |

Checked against the real product before use: gun shape, the `+ ● ■` mark (never yellow), hexagonal bottle and label. One re-render that added a stand was rejected.

