# NOROLAX TCM SALES PAGE · ALL-IN-ONE BRIEF (20-step Long Landing Page Structure)

This single file joins PROMPT.md, CLAUDE.md and docs/01 to docs/12. The kit folder has the same text split into files, plus the assets, config, tools and references.

> **Snapshot of the kit as handed over (8 Dec 2026).** The split files are current and win where they differ: copy v2 (docs/03, generated from the page), the founder chapter 8e (now 8f), the doctor-as-hero sample (docs/14), and design v4 "Indigo and Porcelain" (docs/05, docs/06, docs/13), which retires the paper, engraving and Cormorant/Plex look described below.


---

<!-- FILE: PROMPT.md -->

You are a senior direct-response designer and front-end developer. Build the long-form sales page for **Norolax Herbal Back Plaster** (Traditional Chinese Medicine line, norolax.com). Everything you need is in this folder. Read `CLAUDE.md` first, then `docs/01` to `docs/12` in order, then build. Do not start coding before you have read `docs/02-page-structure.md` and `docs/03-copy.md` in full.

## The concept (hold it in every step)

**The old Chinese secret for a working back.** High in the mountains of Guizhou, the Miao kept a medicine without books: healers treated the body **from the outside** (外治, wài zhì: hot compresses, herbs on the skin) and passed the know-how down **by memory, family to family** (祖传), never in writing. In the villages you still see elders carrying baskets of firewood and herbs up stone paths. Norolax keeps that eleven-botanical formula whole and puts it in a modern plaster you peel, press and wear for up to 24 hours, right where your back aches.

Tagline: **Ancestral ingredients. Modern medicine.** Seal phrase: **古方新制** ("the old formula, newly made"). The secret is honest: it was never a hidden ingredient (we print all eleven); it is the way of treating the body from the outside, kept and passed down.

## The structure: follow it exactly

Use Zed's **Long Landing Page Structure** (slides in `reference/structure/`): 20 steps, this order, nothing added between, nothing skipped. Every step's root element carries `data-section="NN-id"` (ids below). Full spec per step in `docs/02`, final words in `docs/03`.

**Above the fold (one framed first screen):**
1. `01-hero` · **Hero image or GIF**: the product in action (looping muted video of hands pressing the indigo plaster across a lower back; the packaging composition until the video exists).
2. `02-headline` · **Headline**: names the problem, promises the solution, shows the dream outcome. Persona pill "Can't sit, can't sleep, tired of pills?" + H1 "The old Miao secret for a back that aches all day. You wear it. You don't swallow it."
3. `03-summary` · **Summary**: how the unique mechanism (the Miao outside way, in a modern plaster) resolves the problem.
4. `04-benefits` · **Key benefits with guarantee**: four bullets + the named guarantee line.
5. `05-cta-offer` · **Call to action with offer**: book-box packs presented as an offer (what you get, per day, savings, free shipping), not a bare price. The **only** Add to cart button on the page.

**Below the fold:**
6. `06-problem` · **State the problem clearly**, in their words (the car, the desk, the night, the first steps, "nobody believes me").
7. `07-problem-mechanism` · **The problem mechanism**: The Long Way Round (pills travel the whole body and wear off; the ache never moved).
8. `08-solution-mechanism` · **The solution mechanism: TCM FIRST.** Before the product is discussed, explain Traditional Chinese Medicine as the root solution and why it works: the secret of the mountains (four story chapters), the saying, 外治 the outside way and its four reasons, the analogy "A pill is a letter sent to the whole town. A plaster is a hand on your back.", and the evidence box. This is the longest and most beautiful step.
9. `09-others-fall-short` · **Why other solutions fall short**: pills, heating pad, drugstore patches, stretches, chiropractor and massage; the self-test; the comparison table.
10. `10-why-effective` · **Why your solution is effective: NOW SWITCH TO THE PRODUCT.** Show how the whole secret was put into the new patch: 古方新制, the named mechanism **The 24-Hour Herb Layer** (layer diagram + five steps), then and now, the eleven botanicals revealed ("The secret was never a hidden ingredient."), why only Norolax, the honest limit with the red-flag line.
11. `11-before-after` · **Before and after scenarios**: "Same Tuesday. Different back." An illustrated day, before vs with Norolax, five times of day. Anecdotes, never body photos.
12. `12-proof` · **Proof elements**: a certificate wall (national heritage 2008, China Daily on Miao medicine, FDA monograph actives, Drug Facts, every ingredient printed, the guarantee). Real-only cards (FDA listing, quality report, practitioner) stay hidden until real.
13. `13-big-promise` · **Big promise and dream outcome**: the brand moment, 千年苗医 / 万年苗药 calligraphy over the khaki mountain, "ANCESTRAL INGREDIENTS. MODERN MEDICINE.", the dream-outcome paragraph, the sensation timeline on the ruler.
14. `14-usage` · **Usage instructions**: Peel, Press, Wear up to 24 hours, placement map, specs, Drug Facts panel, safety, red-flag line.
15. `15-guarantee` · **Ironclad guarantee**: the round 诺 promise seal, "Judge it on your own back."
16. `16-offer` · **Irresistible offer with urgency**: "Open the book", the value stack of the book box, packs synced with step 5, anchors. Urgency only from a real shipping cutoff or a real end date set in config. **No countdown timers.**
17. `17-scarcity` · **Scarcity**: "Small batches from Guizhou". Only real Shopify inventory or a true restock time (config `scarcity.mode`); otherwise the origin line only.
18. `18-reviews` · **Customer reviews with images**: real verified reviews with their photos only. Hidden at launch (`toggles.reviews_wall`).
19. `19-faq` · **FAQs**: 14 objection-led answers, including the honest nerve-pain answer and the red-flag line.
20. `20-customer-service` · **Customer service options**: email, reply time, company, closing line and P.S.

Global: announcement bar, header (logo + anchors), **sticky bar** (the second and last CTA: appears after step 5 scrolls away, hides while Add to cart is visible, scrolls back to step 5), footer.

## High perceived value: make it feel like an heirloom

- Rice paper ground, engraved herbs with specimen labels, the cinnabar seal, the thread-bound book box, carved leaves and the fret frame on the first screen and step 13 only.
- Numbers set like a pharmacopoeia entry in IBM Plex Mono caps (17 × 25 CM · 24 H · 11 BOTANICALS · BATCH).
- Big calm type (Cormorant Garamond headlines, Source Serif 4 body at 19 px), generous space, slow rhythm.
- One cinnabar button, one seal and one pattern per view. No discount-store badges, starbursts or "SALE".
- The offer is framed as what you get and what it replaces, never as a cheap price.
- Match `reference/visual-reference/index.html` for the look (its section order and extra buttons are not the spec).

## Hard rules

- Copy from `docs/03` word for word; shorten only for layout; never add claims. Lines marked [VERIFY] stay off the page.
- Claim: temporary relief of minor aches and pains of muscles and joints. Never cure, heal, fix, repair, permanent, detox; no disease named as a target; never "FDA approved"; no invented reviews, ratings, doctors, narrators, statistics, timers or stock counts; "Model" on non-customer people; no em or en dashes in customer text. Red-flag line in steps 10, 14 and 19. Full rules: `docs/08`.
- Never say the exact formula is thousands of years old (the tradition is believed to be), never say Chinese elders never get back pain, never invent the person who "rebuilt" the formula: the narrator block in step 10 is real-only.
- Brand: `assets/brand/logo/norolax-logo.svg` (Proposal 01, The Seal House) used as supplied; Chinese name 诺络舒; never "Mifang"; never the old navy/teal Norolax logo. Tokens only from `design/tokens.css`.
- Images only from `assets/` or Zed's real photos; never publish `reference/moodboard-do-not-publish/`; never AI-generate the product.
- Shopify: never write to the live theme; duplicate it; Zed publishes. Native checkout only.

## How to work

1. Build the static prototype in `site/` (plain HTML, CSS, vanilla JS): `site/sections/00-header.html`, `01-05-first-screen.html` (steps 1 to 5 inside the framed wrapper), then one file per step `06-problem.html` … `20-customer-service.html`, then `99-footer.html` (footer + sticky bar). Values come from `config/page.config.json` and `config/ingredients.json`.
2. Mobile first. Check 390 px and 1440 px after each step; no horizontal scroll anywhere.
3. Run `python3 tools/build_sections.py`, then `python3 tools/qa_check.py site/index.html` until it reports 0 errors, then `node tools/shoot.mjs site/index.html` and look at every screenshot yourself.
4. Then port to Shopify sections (`sections/tcm-NN-id.liquid` + `templates/product.tcm.json`) on a duplicated theme, as in `docs/11`.

## Hand back

The prototype folder, screenshots at 390 and 1440 (full page), the QA output, and a short list of open items: logo choice, Chinese name check, prices, guarantee terms, shipping cutoff, inventory source, active strengths, Drug Facts label, hero video and photography.

---

<!-- FILE: CLAUDE.md -->

# CLAUDE.md · Norolax TCM sales page

You are building the **sales page for the Norolax Herbal Back Plaster**: a Miao herbal plaster sold in the US under the Norolax brand, with a Traditional Chinese Medicine (TCM) identity built around **the old Chinese secret** for a working back. Everything you need is in this folder. Read this file, then the docs in order, then build. `PROMPT.md` is the same brief as one kickoff message.

Owner: Zed (CEO). Kit updated 8 Dec 2026. Store: norolax.com (Shopify).

---

## 1. The idea

**The old Miao secret, made modern.** In the mountains of Guizhou, Miao healers treated the body from the outside (外治), and passed the know-how down by memory, never in a book (祖传). Norolax keeps the eleven-botanical formula whole and puts it in a modern plaster you peel, press and wear for 24 hours, right where your back aches.

Tagline: **Ancestral ingredients. Modern medicine.** Seal phrase: **古方新制**, "the old formula, newly made".

The page must feel like an heirloom, not a drugstore: high perceived value through restraint, paper, print, the seal and real detail.

## 2. Non-negotiables

1. **Structure = Zed's Long Landing Page Structure, 20 steps, exact order** (`docs/02-page-structure.md`; slides in `reference/structure/`). Steps 1 to 5 form the first screen. Nothing added between steps, nothing skipped, nothing reordered.
2. **Story order:** step 8 explains **TCM first** (the Miao secret, 外治, why it works) before the product is discussed; step 10 **switches to the product**: how the whole secret was put into the new patch (the 24-Hour Herb Layer).
3. **Copy = `docs/03-copy.md`, word for word.** Shorten only if layout forces it; never add claims. `{placeholders}` come from `config/page.config.json`. Lines marked [VERIFY] stay off the live page until Zed confirms.
4. **Two calls to action only:** the Add to cart in step 5 and the sticky bar (appears after step 5 leaves the screen, hides while Add to cart is visible, scrolls back to step 5). No other buy buttons.
5. **Honest versions of the hard steps:** step 11 uses illustrated day scenarios, never bodies; step 12 shows only real proof (real-only cards behind toggles); step 16 urgency only from a real shipping cutoff or a real end date, **never a countdown timer**; step 17 scarcity only from real inventory or a true restock time; step 18 real reviews only (hidden at launch).
6. **Compliance (`docs/08`):** temporary relief of minor aches and pains of muscles and joints. Never: cure, heal, fix, repair, permanent, detox; no disease named as a target; never "FDA approved"; no invented reviews, ratings, doctors, narrators, statistics, timers or stock counts. "Model" on any non-customer person. **The red-flag line** in steps 10, 14 and 19. No em or en dashes in customer text.
7. **Brand (`docs/04`):** logo `assets/brand/logo/norolax-logo.svg` (Proposal 01, The Seal House), never redrawn or retyped. Chinese name 诺络舒. Never the retired name "Mifang" or the old navy/teal Norolax logo.
8. **Design (`docs/05`):** tokens only from `design/tokens.css`. Cinnabar for the seal, the one primary button and prices only. Body 19 px desktop, 17 px mobile minimum.
9. **Images:** only `assets/` or real photography from Zed. Never ship `reference/moodboard-do-not-publish/`. Never AI-generate the product or people presented as customers.
10. **Shopify:** never write to the live theme. Duplicate it; Zed publishes.

## 3. Read in this order

| # | File | What it gives you |
| --- | --- | --- |
| 1 | `docs/01-brief.md` | Product facts, offer, audience, goals, open decisions |
| 2 | `docs/02-page-structure.md` | **The 20-step structure**: job of each step, layout, honest versions |
| 3 | `docs/03-copy.md` | Final copy for every step |
| 4 | `docs/04-brand-identity.md` | Name, logo, seal, voice, words we use and never use |
| 5 | `docs/05-design-system.md` | Colour, type, layout, components, ornament, motion, accessibility |
| 6 | `docs/06-art-direction.md` | Print style, engravings, photography and video shot list |
| 7 | `docs/07-buyer-persona.md` | Who we write for, their words, which step uses each finding |
| 8 | `docs/08-claims-and-compliance.md` | What we can and cannot say, label and safety text |
| 9 | `docs/09-story-and-sources.md` | Heritage facts with sources, the eleven ingredients, narrator rule |
| 10 | `docs/10-assets-manifest.md` | Every asset, where it goes, sizes |
| 11 | `docs/11-build-and-shopify.md` | Static prototype, then Shopify sections |
| 12 | `docs/12-qa-checklist.md` | What must pass before hand-back |
| data | `config/page.config.json`, `config/ingredients.json` | Prices, packs, urgency, scarcity, toggles, ingredients |
| look | `reference/visual-reference/index.html` | The right visual language (open in a browser). **Not the structure** and its extra buttons break the two-CTA rule: take the look only |

## 4. How to work

1. **Prototype in `site/`**: plain HTML, CSS, vanilla JS. Steps 1 to 5 live in one file, `site/sections/01-05-first-screen.html` (the framed first-screen wrapper with five children, each with its own `data-section`); every later step gets its own file, `site/sections/NN-id.html` (ids in docs/02). `python3 tools/build_sections.py` assembles `site/index.html`.
2. Mobile first; check 390 and 1440 after every step. No horizontal scroll.
3. `python3 tools/qa_check.py site/index.html` until it reports 0 errors; `node tools/shoot.mjs site/index.html` and look at every screenshot.
4. **Shopify**: port to `sections/tcm-NN-id.liquid` + `templates/product.tcm.json` on a duplicated theme (docs/11). Live inventory for step 17 comes from Liquid.
5. Hand back: prototype, screenshots at 390 and 1440, QA output, open items.

## 5. Open decisions (use the defaults, list them in your hand-back)

| Decision | Default | Where |
| --- | --- | --- |
| Logo | Proposal 01, The Seal House | `assets/brand/logo/` |
| Chinese name | 诺络舒, native-speaker check pending | docs/04 |
| Prices | 1 / 2 / 3 book boxes: $39 / $69 / $89, 10 plasters each | config `offer` |
| Guarantee | The 90-Night Promise, terms to confirm | config `guarantee` |
| Urgency | off until the shipping cutoff is confirmed | config `urgency` |
| Scarcity | `off` (origin line only) until inventory is live | config `scarcity` |
| Hero video | to be shot; packaging composition meanwhile | config `toggles.hero_video` |
| Reviews, practitioner, narrator, FDA listing, quality report | hidden until real | config `toggles` |
| Active strengths, Drug Facts | placeholders until the label exists | docs/08 |

## 6. Folder map

```
CLAUDE.md · PROMPT.md · README.md · BRIEF_ALL_IN_ONE.md
docs/01..12              read in order
design/tokens.css        the only source of colours, fonts, spacing
design/components.css    ready mf- components
config/                  page.config.json, ingredients.json
assets/brand/logo/       logo set (SVG, PNG, favicon); proposals/ for reference
assets/herbs/            11 engraved herbs x 3 inks (transparent WebP, 800 px)
assets/print/            leaves, fret frame and corner, linocut mountains, print filter
assets/patterns/         indigo flower cloth, Miao trim
assets/scenes/           placement map, mountain elders
assets/packaging/        book box and pouch concept
assets/key-visual/       key visual, Eleven Botanicals plate
reference/structure/     Zed's two structure slides
reference/               visual reference page + screenshots, proposal boards, persona sources, moodboard (never publish)
tools/                   build_sections.py, qa_check.py, shoot.mjs
```

---

<!-- FILE: docs/01-brief.md -->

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

| Pack | Plasters | Price | Per day | Label |
| --- | --- | --- | --- | --- |
| 1 box | 10 | $39 | $3.90 | |
| 2 boxes | 20 | $69 (save $9) | $3.45 | Most chosen · free US shipping · "one for each of you" |
| 3 boxes | 30 | $89 (save $28) | $2.97 | Best value · free US shipping |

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

---

<!-- FILE: docs/02-page-structure.md -->

# 02 · The page structure: the Long Landing Page Structure (20 steps)

This page follows Zed's **Long Landing Page Structure P1 and P2** exactly (the two slides are in `reference/structure/`). Twenty steps, in this order, nothing added between them, nothing skipped. Steps 1 to 5 are the first screen ("above the fold").

**Story order inside the structure (Zed, 8 Dec 2026):**
1. Steps 6 and 7: the problem and its mechanism, in the buyer's words.
2. **Step 8: the TCM explanation first.** The root solution is Traditional Chinese Medicine itself: the Miao way of treating the body from the outside (外治), the secret that was passed down and never written down, and why it works.
3. Step 9: why everything else falls short.
4. **Step 10: then switch to the product.** How the whole formula, the "secret sauce", was put into a new, modern patch: the 24-Hour Herb Layer.

Every step has an id. Put it on the step's root element as `data-section="NN-id"`; QA checks the order.

**Real-only** = shown only with real material (config toggles). Never fill these with invented content. Where the slide asks for something we cannot do honestly (urgency, scarcity, before/after, reviews), this doc gives the honest version that still does the job.

---

## The first screen (steps 1 to 5, all visible without scrolling on desktop; on mobile 1 and 2 in the first view)

Wrap steps 1 to 5 in one `<section class="atf">` with the print frame (2.4 px cinnabar rules, fret corners). Desktop: media left (55 percent), steps 2 to 5 right (45 percent). Mobile: media, then 2, 3, 4, 5.

### 1 · Hero image or GIF `01-hero`
**Slide:** display the product in action to instantly capture attention.
**Build:** a looping, muted, autoplaying video (MP4 + WebM, under 1.5 MB, 6 to 8 s, with a poster) of hands peeling the liner and pressing the indigo plaster across a lower back. File `assets/video/hero.mp4` is **to be supplied by Zed**. Until then, use `assets/packaging/norolax-book-box-and-pouch.svg` composed on rice paper with two engraved herbs, and leave the `<video>` markup ready. Overlay chip in mono: `11 MIAO BOTANICALS · WORN 24 HOURS`. Thumbnails under it: plaster on the back (photo, to supply), the book box, the Eleven Botanicals plate, the flower cloth, the placement map.

### 2 · Headline `02-headline`
**Slide:** identifies the problem and promises a solution, with the dream outcome.
**Build:** persona pill (indigo) → eyebrow in mono → H1 (Cormorant 600, the only `<h1>`).

### 3 · Summary `03-summary`
**Slide:** a concise overview of how the unique solution mechanism resolves the problem.
**Build:** two or three sentences, Body L, max 58 ch.

### 4 · Key benefits with guarantee `04-benefits`
**Slide:** bullets with the primary benefits, plus a strong guarantee statement.
**Build:** four check bullets (moss ticks), then a guarantee line with the seal icon.

### 5 · Call to action with offer `05-cta-offer`
**Slide:** an offer instead of a plain price.
**Build:** three pack cards as radio inputs (2-box preselected) showing the offer, not just the price (what you get, per-day cost, savings, free shipping, the bonus if real). Then the **Add to cart** button (cinnabar, full width): **the only buy button on the page**. Under it: ship-today line (only if `urgency.cutoff` is real), payment icons, trust row.

**The sticky bar** (the second and last CTA): appears once the Add to cart button has scrolled out of view, hides whenever it is on screen, scrolls back to step 5. No other buy buttons anywhere (Norolax rule since 7 Oct 2026).

---

## Below the fold

### 6 · State the problem clearly `06-problem`
**Slide:** the problem in language that resonates with the customer's experience.
**Build:** a day in their words (morning, car, desk, evening, night), then the "nobody believes me" line. Paper-deep ground. Left: text; right: a checklist of five situations with numerals 一 to 五.

### 7 · Explain the problem mechanism `07-problem-mechanism`
**Slide:** the root cause; help them understand what has led to their issues.
**Build:** **The Long Way Round** (named). Headline, short body, the four-node loop diagram (inline SVG, ink lines, cinnabar arrows), then the "Why it's not your fault" box.

### 8 · Detail the solution mechanism: TCM first `08-solution-mechanism`
**Slide:** how the solution works, the special features or technology.
**Zed's order:** this step is **the TCM explanation**, before the product appears. It is the longest, most beautiful step of the page.
**Build, four parts in one section:**
- **8a · The secret of the mountains** (walnut band): brush column 祖传, the story in four chapters with cinnabar numeral discs (一 the mountain, 二 the secret that was never written down, 三 the outside way, 四 the recognition), the linocut mountain `assets/print/print-mountain-walnut.svg`, source line.
- **8b · The saying** (optional, `toggles.saying_band`): 百草皆药 / 人人会医 as a vertical couplet with the seal.
- **8c · 外治, the outside way: why it works** (paper): headline, four reasons as numbered rows, the analogy set large in Cormorant italic, the pill-versus-plaster diagram (two simple ink figures).
- **8d · The facts, plainly** (celadon evidence box, mono heading).

### 9 · Clarify why other solutions fall short `09-others-fall-short`
**Slide:** limitations of other available solutions.
**Build:** five cards (pills, heating pad, drugstore patches, stretches and videos, chiropractor and massage), each with a mono tag; the self-test box; then the comparison table (Norolax · daily pain pills · heating pad · drugstore patch), Norolax column highlighted in celadon with an indigo top rule. The table scrolls inside its own container on mobile.

### 10 · Explain why your solution is effective: the product `10-why-effective`
**Slide:** the unique aspects of the product that make it superior.
**Zed's order:** now switch to the product: **how all of the secret was put into the new patch.**
**Build, five parts in one section:**
- **10a · 古方新制, the old formula newly made**: headline and the switch line ("Here is how it fits in one plaster").
- **10b · The 24-Hour Herb Layer** (named mechanism): an exploded diagram of the plaster (layers: liner, herbal layer, flower cloth) built in SVG or HTML with mono callouts, and five numbered steps of how it is made.
- **10c · Then and now**: the two-panel comparison (THEN on paper-raised with the dragon's blood engraving; NOW on celadon with the seal).
- **10d · The secret, revealed: the eleven botanicals**: section title with 古方本草 vertical, the 4-column herb grid (engraving, specimen label, literal meaning), the cooling row (borneol, camphor, menthol), the US-label note. Data: `config/ingredients.json`.
- **10e · Why only Norolax** (five reasons as rows) and the **honest-limit box** with the red-flag line.
- Optional narrator block, **real-only** (`toggles.narrator`): a real founder or a real licensed practitioner telling how they found the maker, with disclosure. Never invented.

### 11 · Include before and after scenarios `11-before-after`
**Slide:** visuals or anecdotes that illustrate the transformation.
**Honest version:** **anecdotes, not bodies.** A split timeline "A Tuesday before" vs "A Tuesday with Norolax" (5 matching times of day). Print-style, no photos of people required; if photos are used, label them "Model". Caption: "Illustrated day. Relief is temporary and results vary." Real customer before/after stories only with consent (`toggles.real_before_after`).

### 12 · Proof elements `12-proof`
**Slide:** studies, testimonials, certifications, endorsements from authority figures.
**Build:** a "certificate wall" of cards, each a framed plate with a mono label:
- China's national intangible cultural heritage, 2008, item Ⅸ-15 (always).
- Miao medicine in the news: China Daily, 2025 quote (always; it is about Miao medicine, not our product, and must say so).
- FDA OTC monograph: camphor and menthol are listed external analgesic actives (always, wording in docs/03).
- Drug Facts label on every box (always; image when the real label exists).
- FDA establishment registration and NDC number (**real-only**, `toggles.fda_listing`).
- Maker's licence or quality test report (**real-only**, `toggles.quality_report`, after Zed verifies what report GYDJ20250030 is).
- Practitioner endorsement (**real-only**, `toggles.practitioner`).
- Customer testimonials (**real-only**, shown in step 18).

### 13 · Big promise and dream outcome `13-big-promise`
**Slide:** the significant benefits and the ultimate positive outcome.
**Build:** the brand moment, rebuilt in live HTML from the key visual: calligraphy 千年苗医 / 万年苗药 (Noto Serif SC 900 + print filter) over the khaki mountain, the seal, "ANCESTRAL INGREDIENTS. MODERN MEDICINE.", the dream-outcome paragraph, and the sensation timeline on the ruler. Engraved herbs with specimen labels at both sides on desktop; carved leaves behind at 30 percent.

### 14 · Usage instructions `14-usage`
**Slide:** clear, simple instructions.
**Build:** three steps (Peel, Press, Wear) beside the placement map; "never here" list; then the specs table and the Drug Facts panel (placeholder until the real label), safety lines and the red-flag line.

### 15 · Feature an ironclad guarantee `15-guarantee`
**Slide:** reiterate the guarantee.
**Build:** the round PromiseSeal (诺 at the centre, ring text with the guarantee name) and the terms. Paper-raised card with a double rule. Large and calm.

### 16 · Highlight an irresistible offer with urgency `16-offer`
**Slide:** a strong, time-sensitive offer.
**Build:** the value stack ("What's inside the book box", with prices anchored against what they already spend), the three packs (synced with step 5; no buttons here, the sticky bar is on screen), bonuses only if real.
**Honest urgency only** (config `urgency`): the real shipping cutoff ("Order before 2 PM ET and it ships today", only if the warehouse does that) and, only if Zed sets a real end date, "Launch price until {offer_end_date}". **Never a countdown timer, never an end date that resets.**

### 17 · Emphasize scarcity `17-scarcity`
**Slide:** limited availability.
**Honest scarcity only** (config `scarcity.mode`):
- `live_inventory`: show the real Shopify inventory of the current batch when it is below `scarcity.threshold` ("Batch {batch_id}: {inventory} boxes left in our US warehouse").
- `batch_restock`: "Each batch is made in Guizhou; the next one reaches the US in about {restock_weeks} weeks", only if true.
- `off`: the step renders only its heading line about the batch origin.
Never invented numbers, never "selling fast" claims without data.

### 18 · Incorporate customer reviews with images `18-reviews`
**Slide:** testimonials and images.
**Build:** review cards with customer photos, star rating, date, "Verified buyer", every star level shown. **Real-only** (`toggles.reviews_wall`): hidden until there are real reviews. Never sample or invented reviews; never AI photos.

### 19 · Address FAQs `19-faq`
**Slide:** common questions and objections.
**Build:** `<details>` accordion, first open. Includes the red-flag answer.

### 20 · Highlight customer service options `20-customer-service`
**Slide:** how to reach support.
**Build:** email as selectable text, reply time, company name and address, and a closing line with the seal. The final band P.S. sits here, after the contact details.

---

## Order at a glance

01 hero · 02 headline · 03 summary · 04 benefits + guarantee · 05 CTA with offer · 06 problem · 07 problem mechanism · **08 solution mechanism (TCM)** · 09 others fall short · **10 why effective (the patch)** · 11 before/after scenarios · 12 proof · 13 big promise · 14 usage · 15 guarantee · 16 offer + urgency · 17 scarcity · 18 reviews* · 19 FAQ · 20 customer service

\* real-only, hidden at launch. Global: announcement bar, header, sticky bar, footer.

## High perceived value: how the page earns it

- The product is shown as an heirloom: the thread-bound book box, the seal, the numbered herbs, the plate.
- Every number is set in mono like a pharmacopoeia entry (17 × 25 CM, 24 H, 11 BOTANICALS, BATCH NO.).
- Generous space, slow rhythm, real paper texture; no discount-store badges, no red starbursts, no "SALE".
- The offer is framed as what you get and what it replaces, never as a cheap price.
- Restraint is the luxury signal: one cinnabar button, one seal per view, one pattern per view.

---

<!-- FILE: docs/03-copy.md -->

# 03 · Copy (final words, step by step, for the 20-step structure)

Use these words exactly. `{placeholders}` come from `config/page.config.json`. **Bold** = display face or weight 600. Mono lines = IBM Plex Mono caps with letter-spacing. Chinese in Noto Serif SC (brush only where the design says). No em or en dashes. Lines marked [VERIFY] stay out of the live page until Zed confirms them.

Voice: a grandmother telling a pharmacist a family secret. Slow, sensory, exact. Short sentences. Real names, real numbers, no hype, no exclamation marks.

The concept: **the old Chinese secret for a working back, kept by the Miao in the mountains of Guizhou, passed down and never written down, now made the modern way.** The "secret" is honest: it was never a hidden ingredient (we print all eleven); it was a way of treating the body from the outside, kept in memory and passed hand to hand.

---

## Global

**Announcement bar:** The Miao secret, made modern · **Worn 24 hours** · Nothing to swallow

**Header nav:** The secret · The eleven herbs · How to wear it · Questions

**Sticky bar:** {product_name} · from {price_1} · button **Choose my pack**

**Footer, under the logo:** Ancestral ingredients. Modern medicine. A Miao herbal formula from Guizhou, made by Norolax.
Columns: Shop (Back plaster · Bundles) · The secret (The Miao · The eleven herbs · How to wear it) · Help (Track my order · {guarantee_name} · Contact)
Legal line: For the temporary relief of minor aches and pains of muscles and joints. For external use only. Read the Drug Facts label and use only as directed. Stop use and ask a doctor if redness or irritation develops. Made in China. © 2026 Norolax · {company_name}

---

## 1 · Hero (media)

Overlay chip (mono): 11 MIAO BOTANICALS · WORN 24 HOURS
Video alt / poster alt: Hands pressing a Norolax indigo herbal plaster across a lower back.
Thumbnail alts: The plaster on a lower back · The Norolax book box and pouch · The eleven botanicals, engraved · The indigo flower cloth · Where the plaster goes

## 2 · Headline

Persona pill: **Can't sit, can't sleep, tired of pills?**

Eyebrow (mono): TRADITIONAL CHINESE MEDICINE · 祖传 PASSED DOWN, NEVER WRITTEN DOWN

H1: **The old Miao secret for a back that aches all day. You wear it. You don't swallow it.**

## 3 · Summary

In the mountains of Guizhou, Miao healers treated the body from the outside, with herbs on the skin, and passed the know-how down by memory, not by book. Norolax puts their eleven-botanical formula into a modern plaster: the cool of menthol, then a gentle warmth, right where your back aches, worn up to 24 hours.

## 4 · Key benefits with guarantee

- **Right where it aches.** Camphor and menthol: cool first, then a gentle warmth
- **All day, all night.** Worn up to 24 hours: at your desk, behind the wheel, in bed
- **Nothing to swallow.** Nothing to plug in. No stretches on the floor
- **Every ingredient named.** Eleven botanicals from a Miao formula, made in Guizhou

Guarantee line (with the seal icon): **{guarantee_name}.** Judge it on your own back, or your money back.

## 5 · Call to action with offer

Offer heading (mono): CHOOSE YOUR BOOK BOX

Pack cards (from config; each card shows what you get, not just a price):
- **1 book box** · {plasters_per_box} plasters · {per_day_1} · {price_1}
- **2 book boxes** · Most chosen · One for each of you · Free US shipping · {per_day_2} · {price_2} · was {compare_2}
- **3 book boxes** · Best value · Free US shipping · {per_day_3} · {price_3} · was {compare_3}
(Struck "was" prices only if they are real prices the product has sold at. Bonus line on 2- and 3-box cards only if `offer.gifts` is set.)

Button: **Add to cart · {selected_price}**

Under the button: {urgency_cutoff_line} · {shipping_line}
Trust row (mono): MADE IN GUIZHOU · DRUG FACTS ON EVERY BOX · {guarantee_name_caps}

---

## 6 · State the problem clearly

Eyebrow (mono): SOUND FAMILIAR?

Headline: **Sitting hurts. Lying down hurts. And the pills only last so long.**

Body:
It starts in the car. By the second exit you're shifting in your seat. At the desk you stand up every twenty minutes and pretend it's for coffee. By evening you're choosing the hard chair because the soft one is worse.

Then the night. You can't find a position. And the first steps in the morning, holding the counter, are the worst steps of the day.

You've stopped saying yes to the long drive, the whole movie, the walk after dinner. And when you try to explain it, people nod, and you can tell they don't really believe how much it hurts.

Checklist heading: **If two of these are you, keep reading.**
一 You plan your day around sitting: the drive, the desk, the movie you leave early
二 Nights are the worst. So are the first steps in the morning
三 You've tried the pills, the patches, the chiropractor. Some of it helped, for an hour
四 The stretches in the videos? You can't get down on the floor, let alone back up
五 You're tired of explaining how much it really hurts

## 7 · Explain the problem mechanism

Eyebrow (mono): THE ROOT PROBLEM · WHAT WE CALL THE LONG WAY ROUND

Headline: **Your ache lives in one place. Your pills go everywhere else.**

Body:
A pill takes the long way round. Down to your stomach, into your blood, around your whole body. Then it wears off, often before your day does, and you start counting the hours to the next one.

Meanwhile the ache never moved. It sat in the same spot all day: low in your back, where you sit, where you drive, where you lie down at night.

Loop labels: You sit, drive, lie down → The ache builds in one spot → You swallow something that goes everywhere → It wears off before the day does

Box title: **Why it's not your fault.**
Box text: You did what everyone does. You reached for the bottle in the cabinet. Nobody told you about the other way: the one the Miao have kept for generations.

---

## 8 · Detail the solution mechanism: the TCM secret, first

### 8a · The secret of the mountains (walnut band)

Brush column: 祖传
Eyebrow (mono): THE ROOT SOLUTION · TRADITIONAL CHINESE MEDICINE
Headline: **The secret they never wrote down**
Lede: High in the mountains of southeast Guizhou, the Miao kept a medicine without books. What the healers knew was carried in memory, family to family, master to apprentice. This is that secret, and why it works.

Chapters:
- 一 **The mountain.** Karst peaks, rice terraces, villages of dark wooden houses on stilts. In Qiandongnan, the Miao heartland, you still see elders carrying baskets of firewood and herbs up stone paths.
- 二 **The secret that was never written down.** Miao medicine is believed to reach back at least 3,000 years. After the Miao lost their written script, it lived in memory: 祖传, passed down the family line, and 师授, taught by a master. One healing family in Leishan County has practised for nine generations.
- 三 **The outside way.** Miao healers were known for treating the body from the outside: hot compresses, herbs on the skin, rolling and tapping. Chinese medicine has a name for it: 外治, wài zhì, outside treatment.
- 四 **The recognition.** In 2008 China placed Miao bone-injury medicine from Leishan County on its national list of intangible cultural heritage.

Source line (small): Sources: China Daily (11 Apr 2025); China's national intangible cultural heritage register, item Ⅸ-15; CGTN (2017).

### 8b · The saying (optional)

百草皆药 / 人人会医 · **Every herb is medicine, and everyone knows a remedy.** · Miao folk saying, recorded in China's national intangible cultural heritage register for Leishan County, Guizhou.

### 8c · 外治, the outside way: why it works

Eyebrow (mono): 外治 WÀI ZHÌ · WHY THE OUTSIDE WAY WORKS
Headline: **Treat the ache from the outside, right where it lives.**

1 **It goes where the ache is.** Nothing travels the long way round. The herbs sit on the skin over the spot that hurts.
2 **It stays while you live your day.** No taking it every few hours. One plaster stays on, up to 24 hours.
3 **You feel it working.** Menthol brings the cool you feel first. Camphor brings the warmth that follows. In the US, both are listed by the FDA as active ingredients for the temporary relief of minor aches and pains.
4 **It carries the whole tradition.** Herbs with names like "the grass that stretches the sinews" and "mend what is broken", chosen and combined the way Miao healers have done for generations.

Analogy (large italic): **A pill is a letter sent to the whole town. A plaster is a hand on your back.**

Diagram labels: A PILL · Swallowed. Spread through the whole body. Wears off in hours. | A PLASTER · Pressed on. Stays on the spot that aches. Worn up to 24 hours.

### 8d · The facts, plainly (evidence box)

Heading (mono): THE FACTS, PLAINLY
- Miao medicine is "believed to date back at least 3,000 years" and was passed down orally (China Daily, 2025).
- Miao bone-injury medicine from Leishan County is on China's national intangible cultural heritage list (2008, item Ⅸ-15).
- China's law on Traditional Chinese Medicine (2016) counts the medicine of ethnic minorities such as the Miao as part of Chinese medicine.
- Camphor and menthol are listed as external analgesic active ingredients in the FDA's over-the-counter monograph. [VERIFY: our label strengths sit within the monograph ranges]
- We print every ingredient. We print no percentage we cannot prove.

---

## 9 · Clarify why other solutions fall short

Eyebrow (mono): WHY NOTHING LASTED
Headline: **Everything you tried was aimed somewhere else.**
Lede: None of it was foolish. Each one just stopped short of the spot that hurts.

Cards:
- **Pills.** They travel your whole body to reach one spot. Hours later, you're counting again. · WEARS OFF
- **Heating pad.** Feels good while you sit on it, plugged into the wall. Stand up and it's over. · TIED TO A CHAIR
- **Drugstore patches.** Small, thin, and gone by lunch. In back-pain groups you will read it: "the store patches didn't help." · TOO SMALL, TOO THIN
- **Stretches and videos.** Good advice, if you can get down on the floor and back up again. · HARD TO START
- **Chiropractor and massage.** Real relief, by hand, for a day or two. Then the appointment, the drive, the bill. · A DAY OR TWO

Self-test title: **Try this now.**
Self-test text: Put your hand on your back, right where it aches. That spot is where relief should go. Not your stomach. Not your whole body. There.

Comparison table heading: **Relief you wear, not swallow**

| | Norolax | Daily pain pills | Heating pad | Drugstore patch |
| --- | --- | --- | --- | --- |
| Nothing to swallow | Yes | No | Yes | Yes |
| No power or reheating | Yes | Yes | No | Yes |
| Wear it while you move | Yes, up to 24 hours | Not applicable | No | Varies |
| Covers the whole lower back | 17 × 25 cm | Not applicable | Varies | Often smaller |
| Ingredients you can name | Eleven botanicals | One drug | None | Varies |
| A tradition behind it | Miao medicine, national heritage | No | No | No |

---

## 10 · Explain why your solution is effective: the secret, in a new patch

### 10a · The switch

Eyebrow (mono): 古方新制 · THE OLD FORMULA, NEWLY MADE
Headline: **The whole secret, in one plaster.**
Lede: For generations the formula lived in a black paste, cooked down in an iron wok and spread by hand, made on the day for the people of one valley. It never reached a pharmacy, let alone your back. In Qiandongnan, the Miao heartland, the formula was kept whole and the method was made modern. Here is how it fits in one plaster.

### 10b · The 24-Hour Herb Layer (named mechanism)

Diagram callouts (mono): LINER · PEEL AND DISCARD | THE HERB LAYER · ELEVEN BOTANICALS | INDIGO FLOWER CLOTH · 17 × 25 CM

Five steps:
1 **All eleven, kept whole.** Eight Miao herbs, with borneol, camphor and menthol: the full formula, nothing left out.
2 **Blended into one thick herbal layer.** Not a thin film. A layer of herbal paste you can see and smell.
3 **Spread across the whole cloth.** 17 × 25 cm, edge to edge, wide enough for the whole lower back.
4 **On soft indigo flower cloth.** The blue and white of Miao villages, made to move with you, worn up to 24 hours.
5 **Labelled the modern way.** Drug Facts, lot number and expiry date on every box, as US rules require.

[VERIFY before adding any further manufacturing claims: individually sealed pouches, machine-spread, breathable cloth, licensed GMP facility.]

### 10c · Then and now

THEN · IN THE VILLAGE (古)
- Roots, bark and resin cooked down to a black paste in an iron wok
- Spread on cloth by the healer, thick or thin by eye
- Made on the day, for the people of one valley
- Warm, sticky, and it stains your clothes

NOW · NOROLAX (今)
- **The same eleven botanicals** from the Miao formula, every one named
- **Camphor and menthol** listed as the active ingredients
- **17 × 25 cm cloth** that covers the whole lower back
- **Peel, press, wear up to 24 hours.** No cooking, no heat, no mess
- **Drug Facts label** on every box, as US rules require

### 10d · The secret, revealed: the eleven botanicals

Vertical title: 古方本草
Headline: **The secret was never a hidden ingredient.**
Lede: It was the know-how: which herbs, together, and how to wear them. So we print every one, with what its name means.

Herb grid (from config/ingredients.json): Chinese name, English name, literal meaning.

Cooling row:
- 冰片 **Borneol** · "Ice flakes": the cool scent
- 樟脑 **Camphor** · Active ingredient, from the camphor tree: the warmth
- 薄荷脑 **Menthol** · Active ingredient, from mint: the cool you feel first

US-label note (small): In the US, camphor and menthol are the active ingredients. The eight herbs and borneol are part of the traditional formula and appear on the label as inactive ingredients.

### 10e · Why only Norolax

Headline: **Not another drugstore patch.**
1 **The whole formula.** Eleven botanicals, not one ingredient.
2 **Big enough for a back.** 17 × 25 cm, the whole lower back in one piece.
3 **Made to stay with you.** Soft flower cloth, worn up to 24 hours.
4 **From where the secret comes from.** Made in Qiandongnan, Guizhou.
5 **Made the modern way.** Drug Facts, lot number and expiry on every box.

Honest-limit box title: **The honest limit.**
Text: Relief is temporary. This plaster will not change your spine, your discs or your nerves. If you have weakness in a leg, numbness around the groin, or any change in bladder or bowel control, do not wait: see a doctor today.

Narrator block (real-only): the real person's own words about finding the formula and the maker, their name and credentials as they are, and the disclosure.

---

## 11 · Before and after scenarios

Headline: **Same Tuesday. Different back.**
Caption (small): An illustrated day. Relief is temporary and results vary.

| Time | A Tuesday before | A Tuesday with Norolax |
| --- | --- | --- |
| 7:00 | First steps holding the counter | After the shower, press one on. The cool arrives before the coffee |
| 9:00 | The drive, shifting every ten minutes | The drive. It stays on under your shirt |
| 15:00 | "You go ahead, I'll wait in the car" | The walk with the grandkids |
| 19:00 | Leaving the table early | Dinner, to the last bite |
| 23:00 | Pill number three, no position that works | A fresh one on, lights out |

---

## 12 · Proof elements

Headline: **Not a story we made up**

Cards (mono label, then one line):
- NATIONAL HERITAGE · 2008 · China listed Miao bone-injury medicine from Leishan County as national intangible cultural heritage (item Ⅸ-15).
- IN THE NEWS · CHINA DAILY · "Believed to date back at least 3,000 years." (About Miao medicine, not about Norolax.)
- FDA MONOGRAPH · Camphor and menthol: listed over-the-counter external analgesic actives.
- DRUG FACTS · On every box, with lot number and expiry date.
- EVERY INGREDIENT · All eleven printed on this page, in Chinese and English.
- {guarantee_name_caps} · Judge it on your own back.
- (real-only) FDA REGISTERED · NDC {ndc}
- (real-only) QUALITY TESTED · {quality_report_line}
- (real-only) Practitioner card: name, credentials, city, their own words, disclosure.

---

## 13 · Big promise and dream outcome

Calligraphy: 千年苗医 / 万年苗药
Caption (mono, muted): A MIAO SAYING: A THOUSAND YEARS OF HEALERS, TEN THOUSAND YEARS OF HERBS
English line: **ANCESTRAL INGREDIENTS. MODERN MEDICINE.**

Dream outcome:
Picture an ordinary day that doesn't revolve around your back. The drive without counting exits. The whole movie. Dinner to the last bite. A night where you are not counting the hours to the next pill. That is the day this old formula was made for.

Sensation timeline (mono, on the ruler):
- MINUTE 1 · THE COOL OF MENTHOL
- MINUTE 10 · A GENTLE WARMTH
- ALL DAY · UNDER YOUR CLOTHES
- HOUR 24 · PEEL, PRESS A FRESH ONE

Herb labels: 杜仲 Eucommia bark · 三七 Notoginseng · 血竭 Dragon's blood · 九龙藤 Nine-dragon vine · 五香血藤 Blood vine · 续断 Teasel root

---

## 14 · Usage instructions

Headline: **Peel, press, wear it through your day**
一 **Peel.** Clean, dry skin. Lift the paper liner. The herbal layer is thick and fragrant, spread across the whole cloth.
二 **Press.** Place it across your lower back, centred on the ache, and smooth it from the middle out.
三 **Wear up to 24 hours.** Then remove it and press on a fresh one. One plaster at a time on the same area.

Never here: on broken, irritated or numb skin, on the face, near the eyes, or under a heating pad.

Specs (mono labels): SIZE · 17 × 25 cm | IN THE BOX · {plasters_per_box} plasters | WEAR · Up to 24 hours | ACTIVE · Camphor {camphor_pct}, menthol {menthol_pct} | INACTIVE · Borneol and eight botanicals | BACKING · Indigo flower cloth | MADE IN · Qiandongnan, Guizhou, China | HEAT · None. Never with a heating pad

Drug Facts panel: placeholder box "Drug Facts: final label text goes here" until the real label exists. Never write label text yourself.

Safety: Do not use on wounds or damaged, broken or irritated skin. Do not use with a heating pad. Do not bandage tightly. Avoid contact with the eyes. Stop use and get medical help right away if you have pain, swelling or blistering where it was applied. Stop use and ask a doctor if redness or irritation develops, or if pain gets worse or lasts more than 7 days. Ask a doctor before use if pregnant or breastfeeding, or for children under 12. Keep out of reach of children.

Red-flag line: If you have weakness in a leg, numbness around the groin, or any change in bladder or bowel control, see a doctor today.

---

## 15 · Ironclad guarantee

Ring text: {guarantee_name_caps} ·
Headline: **Judge it on your own back.**
Text: {guarantee_text}
Second line: You either get your days back, or you get your money back. There is no third option.

---

## 16 · Irresistible offer with urgency

Headline: **Open the book**
Lede: Each box opens like an old thread-bound Chinese book: the story inside the cover, the plasters on the right.

Value stack heading: **What's inside the book box**
- {plasters_per_box} Norolax herbal plasters, 17 × 25 cm
- The Unwritten Book: the story, the eleven herbs and how to wear them, on a folded rice-paper leaflet [VERIFY: insert produced]
- The placement card [VERIFY: insert produced]
- {gift_lines} (only if real)

Anchor line: One massage, one chiropractor visit, a heating pad that ties you to a chair, a month of pills. Or a plaster that stays on the spot that aches, for about {per_day_2} a day.

Pack cards: same data as step 5, no buttons; selecting one updates step 5 and the sticky bar.

Urgency (only what is true):
- {urgency_cutoff_line} (for example "Order before 2 PM ET and it ships today")
- {offer_end_line} (only if a real end date is set, for example "Launch price until 31 December")

## 17 · Scarcity

Heading (mono): SMALL BATCHES FROM GUIZHOU
Line by mode:
- live_inventory: **Batch {batch_id}:** {inventory} boxes left in our US warehouse.
- batch_restock: Each batch is made in Guizhou. When this one is gone, the next reaches the US in about {restock_weeks} weeks.
- off: Every box comes from Qiandongnan, Guizhou.

---

## 18 · Customer reviews with images (real only)

Title: 口碑 · **From the people wearing it**
Note: Every review here is from a verified buyer, with their own photo, unedited, at every star level.

## 19 · FAQ

Headline: **Before you buy: the honest answers**

1. **What is the "secret"?** Not a hidden ingredient: we print all eleven. The secret is the Miao way of treating the body from the outside, kept in memory and passed down for generations, now made into a modern plaster.
2. **What is in it?** Eight Miao herbs (eucommia bark, stretch-sinew grass, teasel root, nine-dragon vine, notoginseng, dragon's blood resin, Xu Changqing herb and five-fragrance blood vine) with borneol, camphor and menthol, on indigo flower cloth. Camphor and menthol are the active ingredients.
3. **What does it feel like?** Cool first, from the menthol, then a gentle warmth. If it ever feels like burning, or you see swelling or blisters, take it off and get medical help.
4. **How long do I wear it?** Up to 24 hours, then a fresh one. One plaster at a time on the same area.
5. **Can I sleep in it?** Yes. You can press a fresh one on in the evening and wear it through the night.
6. **Can I shower with it?** Take it off before a bath or shower and press on a fresh one afterwards, on dry skin.
7. **Can I use it with a heating pad?** No. Never use heat on top of it.
8. **Is this for nerve pain down my leg?** We can't promise that, and we won't. This plaster is for temporary relief of minor aches and pains of muscles and joints. If pain runs down your leg with numbness or weakness, see a doctor.
9. **I take medicine every day. Can I use it?** Ask your pharmacist or doctor, and show them the ingredient list on this page.
10. **Does it smell?** Yes, of herbs and menthol. The scent fades through the day.
11. **Does it leave marks?** If a little paste stays on your skin, a warm damp cloth takes it off.
12. **Where is it made?** In Qiandongnan, Guizhou, the Miao heartland of southwest China.
13. **Can I buy it for someone else?** Yes. The 2-box pack is the one people choose to share: one for each of you.
14. **What if it doesn't help me?** {guarantee_short}

Red-flag line (inside answer 8 or as a note under the FAQ): If you have weakness in a leg, numbness around the groin, or any change in bladder or bowel control, see a doctor today.

## 20 · Customer service

Headline: **A real person answers**
Text: Questions before or after you order? Write to {support_email}. We answer every message within {reply_time}.
Company: {company_name} · {company_address}

Closing (with the seal): **Tonight, sit through dinner.** Your back carries you all day. Give it something that stays with it: an old Miao secret, made the modern way.
P.S. (italic): Every evening you wait is another evening of counting hours between pills. One plaster stays on the spot that aches, day and night, and {guarantee_name} means you risk nothing finding out.

---

<!-- FILE: docs/04-brand-identity.md -->

# 04 · Brand identity

## Name

- **Brand: NOROLAX.** Always the brand name. The line under it: TRADITIONAL CHINESE MEDICINE.
- **Chinese name: 诺络舒** (Nuò Luò Shū). 诺 a promise · 络 the body's channels, as in 经络 · 舒 ease, relax (it echoes the "lax" in Norolax). Read together: "the promise that eases". **Status: to be confirmed by a native Chinese speaker before anything is printed.**
- **The seal reads 诺络舒印**, "the seal of Nuo Luo Shu". Like every Chinese seal it reads right column first, top to bottom: 诺 络 (right), 舒 印 (left).
- **Product name:** Norolax Herbal Back Plaster.
- **Retired, never use as a name:** "Mifang" / 秘方 (Chinese speakers read Mifang as 米饭, cooked rice). The idea of the secret stays (祖传, passed down); the old name does not. The old navy and teal Norolax logo is not used on this line.

## The idea

**Ancestral ingredients. Modern medicine.** The old Miao formula keeps every ingredient and gains a modern form. Seal phrase: **古方新制**, "the old formula, newly made".

The page always shows both halves:
- The **ancestral half** is printed: engraved herbs, rice paper, carved leaves, the mountain, calligraphy, the seal.
- The **modern half** is precise: mono type, a measuring ruler, specs, the Drug Facts panel, celadon panels.

## Logo (Proposal 01, The Seal House)

Files in `assets/brand/logo/`:

| File | Use |
| --- | --- |
| `norolax-logo.svg` | Primary. Header, buy box, emails. On paper or white |
| `norolax-logo-reversed.svg` | On indigo, walnut or any dark ground (cream type, cinnabar seal) |
| `norolax-logo-stacked.svg` | Square placements, pouch, social, the final band |
| `norolax-seal.svg` | The seal alone: favicon, app icon, guarantee, sticky bar, small sizes |
| `png/` | PNG exports (2400 and 600 wide), seal at 512, 180, 32 and 16, `favicon.ico` |

Rules:
- Never redraw, stretch, recolour, outline, rotate, add effects or retype the logo. Never set NOROLAX in another font.
- Clear space on every side: half the seal's width.
- Minimum size: logo 140 px wide on screen (30 mm print); seal 20 px (7 mm).
- The seal is the only large use of cinnabar.
- Below 140 px wide, use the seal alone.

The other three proposals (Signboard, Herb Emblem, Medicine Drawer) are in `assets/brand/proposals/` for reference only. Zed may switch; if he does, only the files in `assets/brand/logo/` change.

## Voice

Norolax speaks like a grandmother explaining something to a pharmacist: slow, sensory, exact.

- Short sentences. Their words: ache, stiff, flare, get through the day, take the edge off.
- Chinese name first, then what it literally means: "伸筋草, the grass that stretches the sinews."
- Say where and how: "Made in Qiandongnan, Guizhou. Worn 24 hours. No heat, no pills."
- Honest limits out loud: "Relief is temporary."
- Sentence case. No exclamation marks. No emoji. No em or en dashes.

| Write | Never write |
| --- | --- |
| Relief you wear, not swallow. | The ancient miracle cure doctors don't want you to know. |
| An old Miao formula, made the modern way. | The exact 3,000-year-old imperial recipe. |
| Temporary relief of minor aches and pains of muscles and joints. | Heals your back. Fixes your discs. Ends nerve pain. |
| The cool of menthol, then a gentle warmth. | Instantly erases pain forever. |
| In Miao villages you still see elders carrying baskets up stone paths. | Chinese elders never get back pain. |
| Judge it on your own back. | Only 7 left. Offer ends in 09:59. |

## Named things (use these exact names)

- The problem mechanism: **The Long Way Round**
- The root solution (TCM): **外治, the outside way** (wài zhì, "outside treatment"), the secret passed down, **祖传**
- The product mechanism: **The 24-Hour Herb Layer**
- The guarantee: **{guarantee_name}** (default The 90-Night Promise)
- The seal phrase: **古方新制**
- The plate: **古方本草 · The Eleven Botanicals**

Do not invent more names.

---

<!-- FILE: docs/05-design-system.md -->

# 05 · Design system

Import `design/tokens.css` first, then `design/components.css` (optional ready components), then your page CSS. Use tokens only; no raw hex in components.

## Colour

| Token | Hex | Use |
| --- | --- | --- |
| `--paper` | #FBF6EA | Page ground everywhere |
| `--paper-raised` | #FFFDF7 | Cards, buy box, slips, THEN panel |
| `--paper-deep` | #F2EBDA | Alternate sections |
| `--line` / `--line-strong` | #D8CDB2 / #8C7B5E | Hairlines and double rules / control borders |
| `--ink` | #2F2C24 | Body and headings |
| `--ink-muted` | #5E5546 | Captions, pinyin, meta |
| `--print` | #37342A | Engravings, calligraphy, print rules |
| `--cinnabar` | #A3261C | The seal, ONE primary button per screen, prices |
| `--khaki` | #BFB392 | The mountain and carved leaves (decor only) |
| `--indigo` | #1F3552 | Announcement bar, footer, persona pill, the cloth |
| `--walnut` | #3A2A1F | The story band, the final band |
| `--celadon` | #E3EBE4 | The modern layer: NOW panel, evidence box, spec cards, Norolax column |
| `--on-celadon` | #1F3552 | Text on celadon |
| `--moss` | #4A5733 | Positive ticks on paper |

Proportion on a screen: about 70 paper, 20 ink, 7 indigo or walnut, 3 cinnabar. If a screen looks red, it is wrong. Never a cinnabar background larger than a button.

Contrast (measured): ink on paper 12.9:1, ink-muted on paper 6.8:1 (6.2:1 on paper-deep), on-indigo on indigo 10.2:1, on-celadon on celadon 10.2:1, cream on cinnabar 6.7:1, cinnabar text on paper 6.8:1, cream on walnut 11.3:1. Keep it that way.

## Type

| Role | Face | Desktop | Mobile |
| --- | --- | --- | --- |
| Display XL (H1, one per page) | Cormorant Garamond 600 | 56/60 | 38/42 |
| Display L (section heads) | Cormorant Garamond 600 | 46/52 | 34/40 |
| Heading (cards) | Cormorant Garamond 600 | 28/34 | 24/30 |
| English caps line | Cormorant Garamond 600, caps, +0.035em | 50/52 | 30/34 |
| Body L (all running copy) | Source Serif 4 400 | 19/31 | 17/28 |
| Body (cards, FAQ) | Source Serif 4 400 | 17/28 | 17/27 |
| Caption | Source Serif 4 400 | 14/21 | 14/21 |
| Mono label / spec | IBM Plex Mono 500/600, caps, +0.12em | 14 | 12 |
| Calligraphy (the saying) | Noto Serif SC 900 + print filter | 100 | 56 to 64 |
| Brush column (2 to 4 chars) | Ma Shan Zheng | 42 | 32 |
| Chinese labels | Noto Serif SC 600 | 15 | 15 |
| Logo, small caps labels | Cinzel 600 (only inside the logo files and tiny labels) | | |

- Running text max 62 characters per line. `text-wrap: balance` on headings.
- Chinese longer than six characters is always Noto Serif SC, never brush.
- Vertical Chinese: `writing-mode: vertical-rl`.
- Self-host the fonts for production (latin subsets plus only the CJK glyphs used); Google Fonts is fine for the prototype.

## Layout

- Container 1200 px, gutter 16 px mobile, 24 px desktop. Sections breathe: 72 px vertical padding desktop, 48 px mobile.
- Breakpoints: 390 (design), 768, 1024, 1440 (design).
- Paper is square: cards radius 0, buttons and inputs 3 px, product images 8 px, pills 999 px.
- Borders are thin ink or `--line` hairlines, often doubled (outer rule, inner rule 6 px in), like a printed plate. No coloured left-border cards.
- Shadows: `--shadow-paper` for lifted cards and the product only; `--shadow-cta` for the cinnabar button.

## Components (in design/components.css, prefix `mf-`)

| Component | Use on this page |
| --- | --- |
| `mf-btn` (cinnabar) | The single Add to cart (step 5). The sticky bar button uses `mf-btn` too |
| `mf-title` | Titles with a vertical Chinese column (steps 10d 古方本草, 18 口碑) |
| `mf-saying` | 百草皆药 / 人人会医 couplet, step 8b (optional, `toggles.saying_band`) |
| `mf-chapter` | The four chapters of the secret with numeral discs (step 8a) |
| `mf-promise` | The round promise seal with 诺 (step 15) |
| `mf-review` | Review cards with photos (step 18, real only) |
| `mf-tag` | Small fact tags |
| `mf-trim` | The Miao trim divider, max once per screen |

New components you will build (keep the same token discipline): pack selector cards (steps 5 and 16, synced), sticky bar, loop diagram (7), pill vs plaster diagram (8c), evidence box (8d), plaster layer diagram (10b), then/now panels (10c), before/after day table (11), certificate wall (12), the spec ruler (13), value stack (16), batch line (17), accordion FAQ (19).

**The spec ruler** (signature of the modern layer): a 1.5 px indigo baseline with small ticks every 13 px and tall ticks every 65 px, then a mono caps line under it with cinnabar middle dots. See `.nt-spec` in `reference/visual-reference/index.html`.

**The print frame** (signature of the ancestral layer): 2.4 px cinnabar rules inset 31 px, with `fret-corner.svg` mirrored into the four corners. Used on the first screen (steps 1 to 5) only. Carved leaves sit behind the first screen and step 13 only.

**Specimen label** (under every engraving): 1.4 px vertical ink rule, Chinese name vertical (Noto Serif SC 600, 15 px), English name (Cormorant 600, 19 to 21 px), optional literal meaning in italic.

## Motion

Slow and physical: a seal pressed (scale 1.06 to 1, 200 ms), ink fading in (opacity 0 to 1, 300 ms), the sticky bar sliding up (280 ms). Respect `prefers-reduced-motion`. No bouncing, no parallax, no auto-playing carousels.

## Accessibility

- Visible focus: 2 px gap in the ground colour, then a 2 px indigo ring.
- Touch targets 44 px minimum. Pack cards are real radio inputs with labels.
- All engravings have alt text ("Engraving of eucommia bark"); purely decorative ornaments `alt=""`.
- Chinese text has `lang="zh-Hans"`.
- The FAQ uses `<details>`/`<summary>`. Tabs use proper roles or are accordions on mobile.
- The comparison table scrolls inside its own container on mobile; the page body never scrolls sideways.

---

<!-- FILE: docs/06-art-direction.md -->

# 06 · Art direction and imagery

Reference style: Kobe Chong's "Traditional Chinese Medicine Concourse 2026" for Watsons Malaysia (Behance gallery 253312641): vintage botanical engravings, printmaking texture, specimen labels, big calligraphy over a khaki mountain, a cinnabar fret frame, faint carved leaves. We follow the spirit, never copy it.

## The house style: the print

Every illustration is printed, not drawn.

- **One ink.** Charcoal `#37342A` on paper `#FBF6EA`. Alternatives are whole prints in one other ink: indigo `#1F3552`, or cream on walnut/indigo. Never mix inks inside one illustration.
- **Engraved, not outlined.** Dense hatching, heavy blacks in the shadows, white cut lines for highlights, rough printed edges, paper grain in the ink.
- **Specimen labels** under every herb: vertical rule, vertical Chinese name, English name, literal meaning.
- **The calligraphy is the headline** in the promise band: 千年苗医 / 万年苗药 in Noto Serif SC 900 with the print filter, over the khaki mountain.
- **Frame and ground:** thin cinnabar rule with fret corners on the buy box and promise band only. Carved leaves at about 30 percent behind those two only.

## The modern layer

The "modern medicine" half of the idea is shown with precision, not with tech clichés:
- IBM Plex Mono caps for figures and specs, the measuring ruler, celadon panels, clean tables, the Drug Facts panel.
- Never: glowing skin, blue "pain" overlays, red-hot zones, 3D renders, lab-coat stock photos, molecules, heat waves.

## The engraved herbs (assets/herbs)

Eleven ingredients as they look in an apothecary drawer: bark strips, sliced roots, resin lumps, crystals. Each comes in charcoal (default on paper), indigo and cream (on dark grounds), as 800 px transparent WebP (`herb-{key}-{ink}.webp`). The 1600 px PNG masters are in the separate Mifang_Herb_Engravings pack if print ever needs them. Sizes on the page: 200 to 300 px around the promise band, 160 to 230 px in grids, never under 96 px.

If more are needed, generate with GPT Image 2.5 or Nano Banana Pro, 1:1, using this look line, then convert to one transparent ink:

> antique apothecary engraving from a 19th-century Chinese pharmacopoeia, printed in one dark charcoal ink, dense parallel and cross hatching, heavy solid blacks in the shadows, crisp white cut lines for highlights, rough woodblock print texture with slight ink spread, isolated and centred on plain off-white paper, generous margin, no colour, no text, no labels, no frame, no background scene.

## Photography (to be supplied; placeholders until then)

**Always the real product.** Indigo flower-cloth plaster, 17 × 25 cm, at true scale on real bodies.

Shot list for the page:
0. **Hero loop (step 1):** 6 to 8 s, muted: hands peel the liner, press the plaster across the lower back, smooth it from the middle out. Warm home light, linen shirt lifted. The single most important asset.
1. Lower back, plaster centred across the lumbar curve, shirt lifted by the person's own hand, warm home light. Ages 35 to 70, men and women.
2. The plaster under a work shirt at a desk (sitting is the top trigger).
3. Driver's seat, hand on the wheel, plaster outline visible under a light shirt.
4. Bedside, evening, a partner pressing it on (the spouse is a buyer).
5. Still life: the book box, the pouch, the open plaster, eucommia bark, notoginseng roots, a lump of dragon's blood resin on rice paper or a walnut table.
6. Close-up of the flower cloth texture.

Rules: light retouching only. Any person who is not a real customer is labelled "Model". Never AI-generate the product or show it glowing, steaming or emitting light. Never "before and after" bodies.

## Heritage imagery

The **Moodboard** files in `reference/moodboard-do-not-publish/` belong to others: they show the mood (Miao harvest, mortar, black paste, Qing export paintings, meridian charts) and are **never** published. Use our own engravings, the linocut mountain and the scene drawings instead, or licensed footage from Guizhou later.

Respect: the Miao are a living people. No costume mash-ups, no dragons and imperial gold, no Japanese zen props (no ensō circles), no fortune-cookie clichés, no red-and-gold New Year overload.

## What this page never looks like

Clinical white with teal; the stock smiling grandmother; neon or glow; gradients and glossy plastic; more than one pattern in a view; cinnabar as a background.

---

<!-- FILE: docs/07-buyer-persona.md -->

# 07 · Buyer persona report

Built from the two research files Zed supplied on 8 Dec 2026 (both are in `reference/persona-sources/`, open them in a browser): **10 r/Sciatica threads** (608 comments, posted Nov 2025 to Nov 2026) and **40 selected social comments** (TikTok, YouTube, Instagram, Pinterest and one public Facebook group, read 17 Nov 2026). Location is mostly unverified: the threads show US clues (New York insurance, Tucson, LA, Pennsylvania) and UK ones, and only one social comment says "America". Treat every number below as a research clue, not a market share.

## The persona in one paragraph

Someone whose back pain travels into the buttock and leg and now runs the day. Sitting is the worst of it, then nights and the first steps in the morning, then driving. They have done the rounds: physical therapy, chiropractor, acupuncture, pills, sometimes injections. Some of it helped for an hour or a day; none of it lasted. They are tired of swallowing pills, tired of exercise videos they cannot physically do, and tired of proving to family, doctors and bosses that the pain is real. They are not looking for a miracle. They want something that **takes the edge off and gets them through to the next day**, without more pills, while they wait for answers or just live their life.

## What the research says

| Finding | Evidence | What it means for the page |
| --- | --- | --- |
| **Sitting, nights and driving set off the pain** | "sit / sitting" appears 114 times in the threads, sleep or night 71, driving 35; 32 records coded as trigger moments | Show the plaster under a work shirt, in the driver's seat, in bed. Wear-for-24-hours covers the worst hours. |
| **They cannot do what the videos show** | 9 of 40 social records: "Can't even get up off the floor", "laying on hard floor like that triggers a flare up" | The strongest fit: no stretching, no floor, no movement. Peel, press, wear. |
| **They have tried everything** | 37 records of failed solutions; chiropractor named 54 times, injections or steroids 51, gabapentin or Lyrica 26, acupuncture 23 | Expect skepticism. Be honest about what it does (temporary relief), back it with a real guarantee. Acupuncture shows Chinese medicine is already in their world. |
| **Store patches have disappointed them** | "Lidocaine patches from the store didn't help." "None of those are a cure, but they get you through to the next day." | Do not look like another drugstore patch. Lead with the story, the eleven botanicals, the big 17 × 25 cm cloth and the 24-hour wear. Promise "the next day", not a cure. |
| **Nobody believes how bad it is** | 30 records on dismissal and barriers; a whole thread titled "People who don't believe the pain is *that* bad". "My own husband didn't believe me." "I hate having to prove my pain to people." | The emotional hook. Norolax takes pain seriously; the Miao have treated it as real for thousands of years. |
| **Someone else often goes looking for help** | 5 of 40 social records are a partner, husband or mother; 14 Reddit authors talk about caring for, or being cared for by, family | Sell to the spouse too: "for the one you love who can't sit through dinner". Putting the plaster on can be a two-person moment. |
| **Work makes it worse** | 14 authors name a job: UPS and truck drivers, a teacher, construction, 16-hour days at a computer, someone who quit over 12-hour seated shifts | No wires and no device: it works under clothes, at a desk, behind the wheel. |
| **Waiting for care** | MRI waits, insurance rules ("can not get MRI until after PT... 6wks"), a two-week wait for results | Position Norolax as something for the meantime, never as a replacement for a doctor. |
| **Age skews younger than our assumption** | Of 24 self-reported ages, 7 are under 30, 11 in their 30s and 6 are 40 or older (41, 56, 60, 71, 72, 72) | Reddit skews young, so keep "45+" as the lead, but test 35 to 55 and 55+ as separate audiences. |

## Five people to write for

1. **The one who can't sit.** 35 to 60, works a desk or drives for a living, aches by mid-shift, dreads the commute. *Wants:* to get through a workday. *Message:* relief you wear under your shirt, for 24 hours.
2. **The one who has tried everything.** Any age, months or years in, PT and pills behind them, skeptical of any new product. *Wants:* honesty and proof. *Message:* the story, every ingredient printed, a real promise.
3. **The one nobody believes.** Often a woman, often caring for kids or parents, feels alone with it. *Wants:* to be taken seriously and to stop feeling like a burden. *Message:* pain is real; an old medicine that treated it that way.
4. **The spouse who wants to help.** Searching for the husband or wife who can't sit through dinner. *Wants:* something to do tonight. *Message:* a gift of relief; put it on for them.
5. **The older one who wants their old self back.** 55 to 75, was active ("walking 5 miles a day"), now on several medicines. *Wants:* fewer pills, their routine back. *Message:* a formula with nothing to swallow.

## Their words (use them in copy)

"flare" or "flare-up" (35 records) · "take the edge off" · "get me through to the next day" · "I just want my life back" · "I can't sit" · "tried everything" · "back to square one" · "new normal" · "pins and needles" · "game changer" · "shooting down my leg".

Quotes to keep on the wall (verbatim, platform only, no usernames):

- "I cant do anything if i cant sit! I cant go out to dinner or the movies… I put my plate on the ground, lay down and eat off the floor like trash." (Reddit)
- "my worst times is at night no matter what position I try, and when I get up in the morning." (Reddit)
- "None of those are a cure, but they get you through to the next day." (Facebook group, about heat, ice and lidocaine patches)
- "My husband is having extreme sciatica pain and we're looking for ways to help relieve it." (Facebook group)
- "I would love to quit all the meds and start feeling like my old self. I'm 72 and up until January I was walking 5 miles a day and no pain." (Reddit)
- "Has anyone tried the magnesium rub cream and has it worked. It's pretty expensive. I'd hate to buy a pig in a poke without knowing someone has tried it." (Reddit)

## Fit and limits: read before writing any ad

- **The research is about sciatica:** nerve pain down the leg, often from a herniated disc, and many of these people are heading for surgery. Norolax is a herbal plaster whose active ingredients are camphor and menthol: temporary relief of minor aches. It fits best the person whose days are ruled by back ache, stiffness and flare days. It is not an answer for someone in an acute disc crisis.
- **Never say** Norolax treats or relieves sciatica, nerve pain or leg pain. Speak to their situations (sitting, driving, nights, flare days, tired of pills) and keep the promise inside **Claims and compliance**: temporary relief of minor aches of the lower back.
- **Put a red-flag line on every page:** leg weakness, numbness around the groin, or changes in bladder or bowel control mean see a doctor today. Several thread authors had tumours or lost bladder function; telling people this is both right and trust-building.
- **Price fear is real:** "pig in a poke". A named guarantee carries more weight with this person than a discount.

## How this changes the funnel

- **Hero call-out:** "Can't sit, can't sleep, tired of pills?" instead of a disease name.
- **Advertorial narrator:** the spouse, or the worker who can't sit; the Miao story is what they discover.
- **VSL:** the narrator's turning point is a patient who could not do a single stretch.
- **Imagery:** the plaster under a work shirt, in the driver's seat, at bedtime, and a partner pressing it on.
- **Offer:** a strong named guarantee, and a two-pack framed as "one for each of you" for couples.
- **Angles to test first:** (A) no stretching, no floor: peel, press, wear; (B) the pain nobody believes; (C) for the one you love; (D) nights; (E) nothing to swallow; (F) the long drive or the long shift.

## Where each finding lands on the page (20-step structure)

| Persona finding | Step (docs/02) | How |
| --- | --- | --- |
| Sitting, nights, driving | 2 headline, 6 problem, 11 before/after day, 13 dream outcome | The persona pill, the day-in-their-words, the illustrated Tuesday |
| Can't do the floor stretches | 4, 6, 9, 14 | Benefit "no stretches on the floor", checklist, the stretches card, "Peel, press, wear" |
| Tried everything, store patches failed | 9 others fall short, 10e why only | Honest cards, comparison table, "Not another drugstore patch" |
| Tired of pills | 2, 7 The Long Way Round, 8c | "You wear it. You don't swallow it.", the pill vs plaster analogy |
| Nobody believes them | 6 problem, 15 guarantee | "people nod, and you can tell they don't believe", "Judge it on your own back" |
| Acupuncture already tried (TCM is in their world) | 8 TCM first | The secret, 外治, why the outside way works |
| The spouse searches | 5, 16 offer, 19 FAQ | 2-box "one for each of you", FAQ "Can I buy it for someone else?" |
| Price fear ("pig in a poke") | 4, 12 proof, 15 guarantee | Named guarantee beside the button, proof wall, full guarantee step |
| Sciatica / nerve pain is common in the research | 10e honest limit, 14, 19 | Red-flag line, never a sciatica claim, honest FAQ answer |
| Ages skew 30s to 70s | Imagery | Models 35 to 70, mixed; not only grandparents |

---

<!-- FILE: docs/08-claims-and-compliance.md -->

# 08 · Claims and compliance

Working rules for the team, not legal advice. A US regulatory consultant confirms the label and the claims before launch.

## What the product is in the US

- A plaster sold to relieve pain is an **over-the-counter (OTC) drug**, under the FDA's external analgesic monograph (M017).
- Its active ingredients can only be ones the monograph allows, at the strengths it allows. In this formula those are **camphor** and **menthol**. The eight herbs and borneol are **inactive** ingredients on the US label.
- Before selling: the maker and the US labeler need FDA establishment registration; the product needs a drug listing (NDC); the box and each pouch need the Drug Facts label, net quantity, the US distributor's name and address, "Made in China", lot number and expiry date.
- The Chinese filing (贵州健字号) is not valid in the US and never appears as a claim.
- **Open with the supplier:** exact camphor, menthol and borneol percentages, full ingredient list with amounts, certificate of analysis, stability data, FDA registration status. Until then, `{camphor_pct}` and `{menthol_pct}` stay placeholders and the Drug Facts panel stays a placeholder box.

## The claim we make

> For the temporary relief of minor aches and pains of muscles and joints.

Allowed around it: "temporary relief of minor back aches", "cool then warm", "worn up to 24 hours", "no heat needed", "eleven botanicals", the heritage facts in docs/09, what people feel (the cool of menthol, the warmth after).

## Never, anywhere on the page or in alt text

- cure, heal (as a verb about the product), fix, repair, rebuild, reverse, restore, permanent, "never again", detox
- a disease as a target: sciatica, arthritis, osteoarthritis, herniated or slipped disc, stenosis, fibromyalgia, neuropathy
- "FDA approved", "FDA cleared", "doctor approved", "clinically proven", "recommended by doctors"
- any statistic we cannot source ("9 out of 10", "95 percent feel relief")
- that Chinese elders never get back pain, that this is the exact ancient or imperial recipe, that emperors, millionaires or celebrities used it
- that grandmothers make each plaster by hand, or that the maker is "licensed", "GMP" or "FDA registered" before Zed has the documents
- that the "secret" is a hidden ingredient (we print all eleven), or that this exact formula is thousands of years old (the tradition is believed to be; say so)
- an invented doctor or narrator who "discovered" or "rebuilt" the formula (step 10 narrator block is real-only)
- invented reviews, ratings, review counts, doctors, testimonials, before/after photos; AI people presented as real customers
- fake scarcity or urgency: countdowns, resetting deadlines, invented "only X left", "selling out", "price goes up tonight". Steps 16 and 17 use only a real shipping cutoff, a real end date, real Shopify inventory or a true restock time (docs/02)
- telling people to stop or skip their medicine or their doctor
- em dashes and en dashes (house style)

The honest negatives are allowed and wanted ("Relief is temporary", "This will not change your spine", "We can't promise that, and we won't").

## Required on the page

- The red-flag line in steps 10 (honest limit), 14 (usage) and 19 (FAQ).
- The use line in the footer and under the buy box.
- "Model" on any photo of a person who is not a verified customer. "Dramatization" on any acted story.
- Any payment or free product given to a reviewer or practitioner disclosed next to their words.

## Safety words (draft, replace with the final label)

Do not use on wounds or damaged, broken or irritated skin. Do not use with a heating pad. Do not bandage tightly. Avoid contact with the eyes. Stop use and get medical help right away if you have pain, swelling or blistering where it was applied. Stop use and ask a doctor if redness or irritation develops, or if pain gets worse or lasts more than 7 days. Ask a doctor before use if pregnant or breastfeeding, or for children under 12. Keep out of reach of children.

Why these lines matter: on 13 Sep 2012 the FDA warned about rare cases of serious (first- to third-degree) chemical burns where OTC muscle and joint pain relievers containing menthol, methyl salicylate or capsaicin were applied, and advised anyone with pain, swelling or blistering of the skin there to stop using the product and seek medical attention immediately. "Do not use with a heating pad" and "do not bandage tightly" are standard external-analgesic label warnings; keep them visible. Source: FDA Drug Safety Communication, 13 Sep 2012 (copy at drugs.com).

## Persona-specific limits (from docs/07)

The research behind the persona is about sciatica: nerve pain down the leg, often from a disc. This plaster is not for that, and the page never says it is. It speaks to their **situations** (sitting, driving, nights, flare days, tired of pills) and stays inside the claim above.

## Platform notes

- Meta and Google: no before/after bodies, no "you" + health condition phrasing in ads ("Do you have back pain?" in ads can be rejected), no implied knowledge of a condition. The page can use the persona pill; ads should phrase it as a situation.
- Shopify: native checkout only.

---

<!-- FILE: docs/09-story-and-sources.md -->

# 09 · Story and sources

Use these facts as written; add nothing you cannot source. Write "believed to" where the source does.

## Heritage facts

| Fact | Source |
| --- | --- |
| Miao medicine "is believed to date back at least 3,000 years" | China Daily, 11 Apr 2025 |
| Passed down orally after the loss of a written language, mainly master to apprentice | China Daily, 11 Apr 2025 |
| Common external treatments: hot compresses, tapping, rolling boiled eggs on the body | China Daily, 11 Apr 2025 |
| Transmission by family line (祖传) and by a master (师授) | ihchina.cn, national ICH entry 苗医药 |
| Sayings: 千年苗医、万年苗药 · 三千苗药、八百单方 · 百草皆药，人人会医 | ihchina.cn, national ICH entry |
| 苗医药（骨伤蛇伤疗法）, Leishan County, Guizhou, national ICH list, 2008 (2nd batch, item Ⅸ-15) | ihchina.cn |
| A Leishan healing family practising for nine generations | CGTN, 18 Jul 2017 |
| China's TCM Law (2016, art. 2) defines Chinese medicine (中医药) as including Han and ethnic-minority medicine, so Miao medicine is TCM | 中华人民共和国中医药法, adopted 25 Dec 2016, in force 1 Jul 2017 |
| 外治 (wài zhì), "external treatment", is a standard term in Chinese medicine for treatments applied to the outside of the body | general TCM terminology |
| Maker: Miaotai Health Industry (Guizhou) Co., Ltd., Qiandongnan Miao and Dong Autonomous Prefecture (internal; on the page say "made in Qiandongnan, Guizhou") | Supplier listing, 1688 offer 951328948318 |
| Sizes 17 × 25 cm and 13 × 16 cm; flower-cloth backing; no heat needed; wear 24 hours | Supplier listing |

## The eleven ingredients (data in config/ingredients.json)

| # | Chinese | Pinyin | English | Literal meaning or note | US label |
| --- | --- | --- | --- | --- | --- |
| 1 | 杜仲 | dù zhòng | Eucommia bark | Snap it and silver threads stretch between the halves | Inactive |
| 2 | 伸筋草 | shēn jīn cǎo | Stretch-sinew grass | "The grass that stretches the sinews" | Inactive |
| 3 | 续断 | xù duàn | Teasel root | "Mend what is broken" | Inactive |
| 4 | 九龙藤 | jiǔ lóng téng | Nine-dragon vine | A liana that twists like a dragon | Inactive |
| 5 | 三七 | sān qī | Notoginseng | "Three-seven": three stalks, seven leaflets | Inactive |
| 6 | 血竭 | xuè jié | Dragon's blood | A dark red resin long used in plasters | Inactive |
| 7 | 徐长卿 | xú cháng qīng | Xu Changqing herb | Named after a healer of the same name | Inactive |
| 8 | 五香血藤 | wǔ xiāng xuè téng | Five-fragrance blood vine | A mountain vine with red berry globes | Inactive |
| 9 | 冰片 | bīng piàn | Borneol | "Ice flakes": the cool scent | Inactive |
| 10 | 樟脑 | zhāng nǎo | Camphor | From the camphor tree: the warmth | **Active** |
| 11 | 薄荷脑 | bò he nǎo | Menthol | From mint: the cool you feel first | **Active** |

Describe herbs by their name and tradition only. Never say a herb does something in this plaster (no "notoginseng reduces inflammation").

## The narrator rule (for any video, advertorial or practitioner section)

- Best: a real licensed practitioner in the US (L.Ac. or MD) of Chinese origin who used the plaster with patients and agrees to tell their true story on camera, with payment or partnership disclosed.
- Also fine: the founder's own journey to Guizhou and the maker, first person.
- If dramatized: an actor, labelled "Dramatization. Portrayed by an actor.", holding no medical title and giving no medical advice.
- Never: an invented doctor with a name, degree or clinic; an AI face presented as a real physician; a real doctor's words written for them.

---

<!-- FILE: docs/10-assets-manifest.md -->

# 10 · Assets manifest

Every file in `assets/`, what it is for, and its size. Paths are relative to the kit root. Herbs are transparent WebP; SVGs can be inlined or used as `<img>`.

## `assets/brand/logo/`

Logo set (Proposal 01). Header, footer, sticky bar, favicon. Never edit.

| File | Size | Dimensions |
| --- | --- | --- |
| `norolax-logo-reversed.svg` | 75 KB | viewBox 1005.3 × 220 |
| `norolax-logo-stacked.svg` | 80 KB | viewBox 596.2 × 366 |
| `norolax-logo.svg` | 75 KB | viewBox 1005.3 × 220 |
| `norolax-seal.svg` | 13 KB | viewBox 400 × 400 |
| `png/favicon.ico` | 17 KB | 64 × 64 |
| `png/norolax-logo-2400w.png` | 154 KB | 2400 × 525 |
| `png/norolax-logo-600w.png` | 30 KB | 600 × 131 |
| `png/norolax-logo-reversed-2400w.png` | 154 KB | 2400 × 525 |
| `png/norolax-logo-reversed-600w.png` | 30 KB | 600 × 131 |
| `png/norolax-logo-stacked-2400w.png` | 264 KB | 2400 × 1473 |
| `png/norolax-seal-16.png` | 1 KB | 16 × 16 |
| `png/norolax-seal-180.png` | 27 KB | 180 × 180 |
| `png/norolax-seal-32.png` | 3 KB | 32 × 32 |
| `png/norolax-seal-512.png` | 85 KB | 512 × 512 |
| `png/norolax-seal-600w.png` | 66 KB | 600 × 600 |

## `assets/brand/proposals/`

The four logo proposals, reference only.

| File | Size | Dimensions |
| --- | --- | --- |
| `p1-icon.svg` | 13 KB | viewBox 400 × 400 |
| `p1-seal-house-reversed.svg` | 75 KB | viewBox 1005.3 × 220 |
| `p1-seal-house-stacked.svg` | 80 KB | viewBox 596.2 × 366 |
| `p1-seal-house.svg` | 75 KB | viewBox 1005.3 × 220 |
| `p2-icon.svg` | 14 KB | viewBox 400 × 400 |
| `p2-signboard-reversed.svg` | 81 KB | viewBox 820 × 282 |
| `p2-signboard.svg` | 81 KB | viewBox 820 × 282 |
| `p3-emblem.svg` | 311 KB | viewBox 320 × 320 |
| `p3-herb-emblem-reversed.svg` | 380 KB | viewBox 932.4 × 320 |
| `p3-herb-emblem.svg` | 363 KB | viewBox 932.4 × 320 |
| `p3-icon.svg` | 241 KB | viewBox 400 × 400 |
| `p4-icon.svg` | 21 KB | viewBox 400 × 400 |
| `p4-medicine-drawer-reversed.svg` | 83 KB | viewBox 785.4 × 220 |
| `p4-medicine-drawer.svg` | 83 KB | viewBox 785.4 × 220 |

## `assets/herbs/`

Engraved herbs: charcoal on paper (default), indigo, cream on dark. Steps 10c (xuejie), 10d (grid), 13 (both sides).

| File | Size | Dimensions |
| --- | --- | --- |
| `herb-bingpian-charcoal.webp` | 251 KB | 800 × 800 |
| `herb-bingpian-cream.webp` | 251 KB | 800 × 800 |
| `herb-bingpian-indigo.webp` | 253 KB | 800 × 800 |
| `herb-bohenao-charcoal.webp` | 207 KB | 800 × 800 |
| `herb-bohenao-cream.webp` | 209 KB | 800 × 800 |
| `herb-bohenao-indigo.webp` | 209 KB | 800 × 800 |
| `herb-duzhong-charcoal.webp` | 250 KB | 800 × 800 |
| `herb-duzhong-cream.webp` | 253 KB | 800 × 800 |
| `herb-duzhong-indigo.webp` | 251 KB | 800 × 800 |
| `herb-jiulongteng-charcoal.webp` | 224 KB | 800 × 800 |
| `herb-jiulongteng-cream.webp` | 225 KB | 800 × 800 |
| `herb-jiulongteng-indigo.webp` | 225 KB | 800 × 800 |
| `herb-sanqi-charcoal.webp` | 223 KB | 800 × 800 |
| `herb-sanqi-cream.webp` | 223 KB | 800 × 800 |
| `herb-sanqi-indigo.webp` | 223 KB | 800 × 800 |
| `herb-shenjincao-charcoal.webp` | 138 KB | 800 × 800 |
| `herb-shenjincao-cream.webp` | 137 KB | 800 × 800 |
| `herb-shenjincao-indigo.webp` | 139 KB | 800 × 800 |
| `herb-wuxiang-charcoal.webp` | 263 KB | 800 × 800 |
| `herb-wuxiang-cream.webp` | 264 KB | 800 × 800 |
| `herb-wuxiang-indigo.webp` | 264 KB | 800 × 800 |
| `herb-xuchangqing-charcoal.webp` | 107 KB | 800 × 800 |
| `herb-xuchangqing-cream.webp` | 106 KB | 800 × 800 |
| `herb-xuchangqing-indigo.webp` | 108 KB | 800 × 800 |
| `herb-xuduan-charcoal.webp` | 218 KB | 800 × 800 |
| `herb-xuduan-cream.webp` | 218 KB | 800 × 800 |
| `herb-xuduan-indigo.webp` | 219 KB | 800 × 800 |
| `herb-xuejie-charcoal.webp` | 245 KB | 800 × 800 |
| `herb-xuejie-cream.webp` | 246 KB | 800 × 800 |
| `herb-xuejie-indigo.webp` | 246 KB | 800 × 800 |
| `herb-zhangnao-charcoal.webp` | 216 KB | 800 × 800 |
| `herb-zhangnao-cream.webp` | 217 KB | 800 × 800 |
| `herb-zhangnao-indigo.webp` | 218 KB | 800 × 800 |

## `assets/print/`

Ancestral-layer ornaments: carved leaves (behind the first screen and step 13 only), fret frame and corner (first screen), linocut mountains (step 8a uses the walnut one), print-filter.svg (calligraphy texture in step 13).

| File | Size | Dimensions |
| --- | --- | --- |
| `fret-corner.svg` | 0 KB | viewBox 74 × 74 |
| `fret-frame-1200x1600.svg` | 1 KB | viewBox 1200 × 1600 |
| `fret-frame-1600x900.svg` | 1 KB | viewBox 1600 × 900 |
| `leaves-1440x900.svg` | 34 KB | viewBox 1440 × 900 |
| `leaves-1600x900.svg` | 34 KB | viewBox 1600 × 900 |
| `print-filter.svg` | 1 KB |  |
| `print-mountain-walnut.svg` | 115 KB | viewBox 1200 × 640 |
| `print-mountain.svg` | 115 KB | viewBox 1200 × 640 |

## `assets/patterns/`

Indigo flower cloth (gallery swatch, pouch band, sticky thumb background) and the Miao trim divider (max once per screen).

| File | Size | Dimensions |
| --- | --- | --- |
| `flower-cloth-swatch.svg` | 5 KB | viewBox 600 × 360 |
| `flower-cloth-tile.svg` | 5 KB | viewBox 120 × 120 |
| `miao-trim-band.svg` | 1 KB | viewBox 960 × 36 |
| `miao-trim-tile.svg` | 1 KB | viewBox 96 × 36 |

## `assets/scenes/`

placement-map.svg (step 14, step 1 thumbnail). mountain-elders.svg (optional, step 8a).

| File | Size | Dimensions |
| --- | --- | --- |
| `mountain-elders.svg` | 107 KB | viewBox 1200 × 640 |
| `placement-map.svg` | 123 KB | viewBox 600 × 760 |

## `assets/packaging/`

Book box and pouch concept: step 1 media (until the hero video exists), step 10e and the step 16 value stack until real photos arrive.

| File | Size | Dimensions |
| --- | --- | --- |
| `norolax-book-box-and-pouch.svg` | 321 KB | viewBox 1100 × 820 |

## `assets/key-visual/`

The key visual (reference for step 13, and for ads and the OG image) and the Eleven Botanicals plate (step 1 thumbnail, step 10d optional).

| File | Size | Dimensions |
| --- | --- | --- |
| `norolax-eleven-botanicals-plate-1200x1600.jpg` | 215 KB | 1200 × 1600 |
| `norolax-key-visual-1600x900.jpg` | 241 KB | 1600 × 900 |

## Not for publishing

`reference/moodboard-do-not-publish/` holds mood images that belong to others. Look, never ship.

## Missing, to be supplied by Zed

- Real product photography (shot list in docs/06).
- The final Drug Facts label text and artwork.
- Real reviews with photos (step 18) and a real practitioner or narrator (steps 10 and 12), if any.
- Payment icons (use the Shopify theme's own).

## Hero video (to be shot)

`assets/video/hero.mp4` + `hero.webm` + `hero-poster.jpg`: 6 to 8 s loop, muted, of hands peeling the liner and pressing the indigo plaster across a lower back (real product, real person labelled "Model"). Under 1.5 MB. Until it exists, step 1 shows the packaging composition (`toggles.hero_video=false`).

---

<!-- FILE: docs/11-build-and-shopify.md -->

# 11 · Build plan: prototype, then Shopify

## Phase 1 · static prototype (`site/`)

```
site/
  index.html            assembled by tools/build_sections.py (do not edit by hand)
  page.css              your page styles; imports ../design/tokens.css and ../design/components.css first
  page.js               pack selector, sticky bar, tabs, FAQ, gallery (vanilla, no framework)
  sections/
    00-header.html              announcement bar + header (not one of the 20 steps)
    01-05-first-screen.html     steps 1 to 5 inside the framed first-screen wrapper
    06-problem.html
    ... one file per step, ids from docs/02 ...
    20-customer-service.html
    99-footer.html              footer + sticky bar markup
  assets -> ../assets   (symlink or copy)
```

- Each step has one root element with `data-section="NN-id"` and an `id` for anchors (steps 1 to 5 are children of the first-screen wrapper).
- Fill `{placeholders}` from `config/page.config.json` at build time (`tools/build_sections.py` does simple `{key}` replacement from the flattened config; arrays like packs and ingredients are rendered by small template loops you add there or in `page.js`).
- Sections hidden by `toggles` are left out of the build entirely (not hidden with CSS).
- Run: `python3 tools/build_sections.py && python3 tools/qa_check.py site/index.html && node tools/shoot.mjs site/index.html`.

### Behaviour to implement

**Pack selector:** three radio cards in step 5, mirrored in step 16; 2-box preselected; both stay in sync; the Add to cart label and the sticky price update with the selection; keyboard and screen-reader friendly.

**Step 17 live inventory (Shopify):** `{{ product.selected_or_first_available_variant.inventory_quantity }}` shown only when below `scarcity.threshold` and `scarcity.mode` is `live_inventory`.

**Add to cart (prototype):** a real `<button>`; in the prototype it logs the selected pack. In Shopify it posts to `/cart/add` with the variant id and goes to the cart or checkout (native checkout only).

**Sticky bar:** hidden until the buy box has scrolled out of view (IntersectionObserver on the Add to cart button). Hidden again while the Add to cart button is on screen. Button scrolls to the buy box and focuses the selected pack. Respect `env(safe-area-inset-bottom)`. Add `padding-bottom` to `body` equal to the bar height while it shows.

**Gallery:** main image + thumbnails; swipe on mobile; first image `fetchpriority="high"`, others lazy.

**Tabs (buy box):** tabs on desktop, accordion on mobile, or accordion everywhere.

**FAQ:** `<details>`; first open.

**Calligraphy texture:** apply the SVG filter from `assets/print/print-filter.svg` (`filter:url(#printText)`) to the 千年苗医 / 万年苗药 block in step 13 only.

**Hero video (step 1):** `<video autoplay muted loop playsinline poster>` with MP4 and WebM, under 1.5 MB; if `toggles.hero_video` is false, render the packaging composition instead.

### Performance budget

- LCP element: the first gallery image (WebP, under 120 KB at 1080 px wide). Preload it.
- Total page weight under 2.5 MB on mobile first view; herbs as 800 px WebP (display them at 160 to 300 px); lazy-load below the fold.
- Fonts: preconnect to Google Fonts in the prototype; in production self-host WOFF2 (latin subsets; for Noto Serif SC and Ma Shan Zheng subset to the glyphs used: collect every Chinese character in the copy and subset with `pyftsubset`).
- No third-party scripts in the prototype.

## Phase 2 · Shopify (norolax.com)

1. **Never write to the live (MAIN) theme.** Duplicate the live theme (`themeDuplicate`), work on the copy, give Zed the preview link; Zed publishes.
2. Create the product "Norolax Herbal Back Plaster" (handle from config) with three variants (1, 2, 3 boxes) or one variant plus quantity-based discounts, as Zed decides. Native checkout only.
3. Port each section to `sections/tcm-NN-id.liquid` with a `{% schema %}`: text fields for every copy line, image pickers for photos, and blocks for repeatable items (checks, cards, FAQ items, packs, timeline stops). Default values = the copy in docs/03, so the page renders correctly on first install.
4. `templates/product.tcm.json` lists the sections in the 20-step order (steps 1 to 5 can be one section `tcm-01-05-first-screen`; real-only blocks present but disabled).
5. One stylesheet `assets/tcm-page.css` (tokens + components + page), loaded only when `template.suffix == 'tcm'`. One script `assets/tcm-page.js`, `defer`.
6. Upload images to `assets/` with a `tcm-` prefix (or Shopify Files for large photos) and use `asset_url` / `image_url` with width parameters and `srcset`.
7. Keep Liquid output escaped; no inline styles with raw hex (use tokens).
8. Verify on the preview at 390 and 1440: no Liquid errors, no horizontal scroll, add to cart works for all three packs, the cart shows the right totals, the sticky bar behaves, checkout opens.

Shopify theme notes from earlier Norolax builds: the store runs a Shrine Pro theme; previous custom PDPs used `sections/ss-*.liquid` and `templates/product.ss.json` successfully; a product template has a 25-section limit (the 20 steps fit as 16 sections when steps 1 to 5 are one section; keep the sticky bar inside an existing section file).

---

<!-- FILE: docs/12-qa-checklist.md -->

# 12 · QA checklist (all must pass before hand-back)

Run `python3 tools/qa_check.py site/index.html` first; it covers the items marked (auto).

## Structure
- [ ] (auto) The 20 steps of the Long Landing Page Structure (minus toggled-off step 18), in the exact order of docs/02, each with `data-section`
- [ ] Steps 1 to 5 all inside the first screen; on desktop they are visible without scrolling
- [ ] Step 8 explains TCM before the product is discussed; step 10 is where the product and the 24-Hour Herb Layer appear
- [ ] Every step does its one job (read docs/02 next to the screenshot)
- [ ] (auto) Exactly one element with `data-cta="primary"` (Add to cart) and one with `data-cta="sticky"`; no other buy links or buttons
- [ ] Sticky bar: hidden on the first screen, appears after the buy box, hides while Add to cart is visible, scrolls to the buy box

## Copy
- [ ] Matches docs/03 word for word (shortened only where layout forced it, never added to)
- [ ] (auto) No unresolved `{placeholders}` except the two strength placeholders until the label exists
- [ ] (auto) No banned words: cure, heal (verb), fix, repair, rebuild, reverse, permanent, detox, approved, cleared, clinically, sciatica, arthritis, stenosis, herniated, fibromyalgia, neuropathy, miracle, guaranteed results, countdown, hurry
- [ ] (auto) No em dashes or en dashes in visible text
- [ ] (auto) No "Mifang" anywhere
- [ ] (auto) Red-flag line present in steps 10, 14 and 19
- [ ] Urgency and scarcity show only true data (no timers, no invented counts); [VERIFY] lines are not on the page
- [ ] Every photo of a person who is not a verified customer says "Model"

## Brand and design
- [ ] Logo files used as supplied, never retyped; seal alone below 140 px
- [ ] (auto) Colours only via tokens (no raw hex in page CSS outside tokens.css)
- [ ] One cinnabar primary button per screen; no cinnabar backgrounds larger than a button
- [ ] Body 19 px desktop / 17 px mobile; running text max 62 ch
- [ ] Print frame on the first screen only; carved leaves only behind the first screen and step 13; trim max once per screen

## Accessibility
- [ ] (auto) Every `<img>` has `alt` (empty only for decoration)
- [ ] (auto) Chinese text wrapped with `lang="zh-Hans"`
- [ ] (auto) One `<h1>`; headings in order
- [ ] Keyboard: pack selector, Add to cart, tabs, FAQ, sticky bar all reachable with visible focus
- [ ] Contrast checks pass (tokens are pre-checked; re-check anything custom)
- [ ] `prefers-reduced-motion` respected

## Responsive and performance
- [ ] No horizontal scroll at 360, 390, 768, 1024, 1440 (shoot.mjs reports scrollWidth)
- [ ] Lighthouse mobile: Performance 85+, Accessibility 95+, Best practices 95+, SEO 95+
- [ ] LCP under 2.5 s (4G), CLS under 0.05
- [ ] First gallery image preloaded; everything below the fold lazy

## Hand-back
- [ ] Screenshots at 390 and 1440 (full page)
- [ ] QA output
- [ ] List of open items: logo choice, Chinese name check, prices, guarantee terms, active strengths, photography, Drug Facts label

---

