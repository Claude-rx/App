# 01 · Brief

## The product

| | |
| --- | --- |
| Name on the page | **Norolax Herbal Back Plaster** (line: Traditional Chinese Medicine · Miao formula) |
| What it is | A thick herbal paste on soft indigo flower cloth, worn on the lower back |
| Size | 17 × 25 cm (lower back). A 13 × 16 cm neck and shoulder size exists (second product, not on this page unless config says so) |
| Wear time | Up to 24 hours, then replace |
| Heat | None needed. Never use with a heating pad |
| Ingredients (11) | 杜仲 eucommia bark, 伸筋草 stretch-sinew grass, 续断 teasel root, 九龙藤 nine-dragon vine, 三七 notoginseng, 血竭 dragon's blood, 徐长卿 Xu Changqing, 五香血藤 five-fragrance blood vine, 冰片 borneol, 樟脑 camphor, 薄荷脑 menthol |
| US active ingredients | Camphor and menthol (strengths to come from the maker's certificate of analysis). The herbs and borneol are inactive ingredients on the US label |
| What you feel | The cool of menthol first, then a gentle warmth |
| Made in | Qiandongnan Miao and Dong Autonomous Prefecture, Guizhou, China |
| Box | 10 plasters (placeholder) in a box designed like a thread-bound Chinese book |
| US status | An over-the-counter external analgesic. Before launch it needs a Drug Facts label, FDA establishment registration and an NDC listing (docs/08) |

## The business goal

Sell the plaster to cold paid traffic (Meta, AppLovin, Taboola advertorials) on norolax.com. The page must turn a skeptical person who has "tried everything" into a buyer of the 2-box pack, without one claim we cannot defend.

- Primary metric: conversion rate to purchase. Secondary: average order value (2-box pack chosen most), add-to-cart rate, scroll depth to step 15 (the guarantee).
- Traffic arrives on mobile first (about 80 percent). Design and test mobile first.

## The buyer (full report: docs/07)

Someone whose back aches all day and worst when they sit, drive, lie down at night or take their first steps in the morning. They have tried pills, heating pads, drugstore patches, stretches, chiropractors. Some helped for an hour. They are tired of pills, tired of videos they physically cannot do, tired of proving to people that it really hurts. They want something that "takes the edge off and gets them through to the next day". Ages in the research run from the 20s to the 70s; write for 35 to 75. Often the spouse is the one searching.

## The promise

**Relief you wear, not swallow.** Temporary relief right where the back aches, worn through the day and the night, from an old Miao formula made the modern way.

## The story in three beats (Zed's order)

1. **The ache lives in one spot; pills take the long way round** (the named problem: The Long Way Round).
2. **TCM first: the old Miao secret.** In the mountains of Guizhou, healers treated the body from the outside (外治: hot compresses, herbs on the skin) and passed the know-how down by memory (祖传), never in a book. Why the outside way works.
3. **Then the product: the whole secret in a new patch.** The same eleven botanicals in the 24-Hour Herb Layer, worn up to 24 hours, with a Drug Facts label (古方新制).

## The offer (placeholders until Zed confirms; all values in config)

v6 (10 Dec 2026, Zed: "buy 1 get 1 free / buy 3 get 2 free"). Two cards, each with its bundle photo:

| Card | Boxes | Plasters | Price | A plaster | Struck price | Flag |
| --- | --- | --- | --- | --- | --- | --- |
| Buy 1, get 1 free (default) | 2 (1 paid, 1 free) | 20 | $39 | $1.95 | $78, the 2 boxes as single boxes | Lowest price a plaster · free US shipping |
| Buy 3, get 2 free | 5 (3 paid, 2 free) | 50 | $117 | $2.34 | $195, the 5 boxes as single boxes | Most plasters · free US shipping |
| Single box (no card) | 1 | 10 | $39 | $3.90 | | The regular price that keeps "free" and the struck price true (FTC 16 CFR 251 and 233) |

- **Per plaster, the bigger pack costs more** ($2.34 against $1.95), so its card never says "best value". To make the
  bigger pack the better deal: Buy 3 Get 3 Free (6 boxes, 60 plasters, $117, $1.95 a plaster) or Buy 2 Get 3 Free
  (5 boxes, $78, $1.56). Zed decides; docs/13 v6.
- **The store still sells 1 / 2 / 3 book boxes at $39 / $69 / $89** until Zed approves the variant change in BUILD.md.
  Until then the Shopify cards show the store's real variants and the offer slide stays hidden (`tcm_offer_slide_ok`).

The v2 to v5 packs, for the record: 1 box $39, 2 boxes $69, 3 boxes $89.

- Guarantee: **The 90-Night Promise** (store-wide name at Norolax). Wording in the copy is a placeholder until the terms are final.
- No timers, no stock counts, no "only today". A launch code only if it is real.
- Checkout: Shopify native checkout only (decided 3 Nov 2026).

## Company details (footer, policies)

COLTRADE HONGKONG LIMITED · Room 507B, 5/F, Mirror Tower, 61 Mody Road, Tsim Sha Tsui, Kowloon, Hong Kong · support@norolax.com

## What "done" looks like

- All 20 steps of the Long Landing Page Structure in order, with the copy from docs/03, the look from docs/05 and the reference page.
- Lighthouse mobile: Performance 85+, Accessibility 95+, Best practices 95+. LCP under 2.5 s on 4G. CLS under 0.05.
- `tools/qa_check.py` passes with zero errors.
- Screenshots at 390 and 1440 handed back with a list of open items.
