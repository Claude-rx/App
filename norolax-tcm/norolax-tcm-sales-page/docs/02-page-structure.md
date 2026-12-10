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
**Build** (v5, 10 Dec 2026, Zed: "avoid a Western guy or woman; show the root problem the way the Chinese showed it, in that old drawing style"): a classical Chinese painting (gongbi on aged silk, Illustration) of a scholar rising stiffly from his desk, hand on his lower back, captioned with one line from the Huangdi Neijing in a vertical brush column: 久坐伤肉 "Long sitting harms the flesh." Beside it, the headline "Sitting hurts. Lying down hurts. And the pills only last so long." and four moments of the reader's own day (the drive, the night, the morning, the pills). No model photograph in this step.

### 7 · Explain the problem mechanism `07-problem-mechanism`
**Slide:** the root cause; help them understand what has led to their issues.
**Build** (v5): **the root cause, the old Chinese view.** Eyebrow THE ROOT CAUSE · THE OLD CHINESE VIEW, the headline "Where it aches, the flow has stopped." and one paragraph: the body as one whole (整体), qi and blood moving along the channels (经络), the ache where the flow stops. Left: a classical channel chart painted on aged paper (Illustration) with the ache marked at the lower back, and the saying 通则不痛，痛则不通 "Where it flows, it does not hurt. Where it hurts, it does not flow." Right: **what stops the flow**, three cards with brush characters and a Huangdi Neijing line each (久坐 long sitting, 寒湿 cold and damp, 劳损 strain) and the source line. Below: "Your ache lives in one spot. Your pills go everywhere else.", the two routes (a pill, the long way round; the outside way, on the spot) and the "Not your fault" line, which hands over to the solution.

### 8 · Detail the solution mechanism: TCM first `08-solution-mechanism`
**Slide:** how the solution works, the special features or technology.
**Zed's order:** this step is **the TCM explanation**, before the product appears. It is the longest, most beautiful step of the page.
**Build, six parts in one section** (v5, 10 Dec 2026, Zed: "the whole history, the masters, how they get the ingredients, how hard and rare they are, from the mountains, from generation to generation, and the hero who turns the old way into the new"). The past is painted (classical Chinese paintings, tagged Illustration); the present is photographed. Every fact and its source is in docs/09.
- **8a · The place**: a classical landscape painting full width (misty karst peaks, a village above a river), eyebrow THE ROOT SOLUTION · 苗医外治, the headline "The secret they never wrote down." and one line.
- **8b · The history** (indigo band): eyebrow THE HISTORY · 源远流长, the headline "Older than any pill in your cabinet." and an eight-stop timeline, oldest first: 3,000+ years of Miao medicine · 2,000+ years, the Huangdi Neijing (UNESCO Memory of the World) · 168 BCE, the Mawangdui silk scroll of remedies, some laid on the body · 祖传, handed down by word of mouth · 1864, Wu Shiji's book on outside treatment · 2008, national heritage · 2016, the law · today, with the seal. The source line closes it.
- **8c · From the mountain** (paper): eyebrow FROM THE MOUNTAIN · 山中采药, a painting of a herb gatherer on a cliff, the headline "Some of the eleven take years to reach.", then three of the eleven on painted herbal plates with their sourced facts: 三七 notoginseng (three years in the ground), 杜仲 eucommia (bark from old trees), 血竭 dragon's blood (resin from the cliffs); the line "The secret was never one rare herb." and the sources. Never what a herb does in the plaster, never that our herbs are wild-gathered.
- **8d · Master to apprentice** (paper-deep): eyebrow MASTER TO APPRENTICE · 师徒相传, a painting of an old master guiding a young apprentice's hand, the headline "Never written down. Handed down.", the Leishan family of nine generations and the saying 千年苗医，万年苗药; then **what the master teaches**, three paintings numbered 一 to 三 (grind by hand, cook it down, press it on the ache).
- **8e · 外治, why the outside way works** (paper-deep): three icons (it goes where the ache is, it stays all day, you feel it working).
- **8f · The hero** (walnut band, **on the page since v5**, Zed: "we must have the hero"): the founder, born in China, a life in California, who went back to the Miao mountains to learn the old way from the masters and found the maker in Qiandongnan. **Third person, no name, no medical title**, only the facts Zed gave (docs/09 narrator rule). Parts, in order: eyebrow THE HERO · 寻根 BACK TO THE ROOTS, the headline "Someone had to carry it across." and one line; a large photo of **the hero with an elder Miao herbalist** ("Back in Guizhou, learning the old way."); the Pacific map (Illustration) with the route from 贵州 Guizhou to California; **five stops as a photo story** (01 China, 02 California, 03 Guizhou, 04 Qiandongnan, 05 Home); **the old way, made new**: what was kept from the masters (all eleven botanicals together, herbs on cloth held to the skin, worn where it aches) beside what was made new (no wok and no fire, peel and press, up to 24 hours); then **the signature, real only** (`toggles.narrator`): his real portrait (a real photo or a placeholder card, never generated), the pull quote "I did not change the secret. I changed how you wear it.", his name and "Founder of Norolax"; last, the disclosure line "The journey photos are dramatizations: the founder and the people in the story are played by models. The paintings in this step are illustrations." The journey is acted by one model, the same man in every photo, face visible, in everyday clothes: **never a white coat, a stethoscope, a clinic or a title**. Every journey photo is tagged Dramatization · Model(s) and its alt text starts "Dramatization with…". The live build shows the story and leaves the signature out until `toggles.narrator` is on; `npm run build:preview` writes `site/preview-founder.html` with it. On Shopify the signature is a checkbox, a name setting and a photo picker, and the storefront shows it only once the name has no brackets and a real photo is chosen (the theme editor shows it as soon as it is switched on).
- **8f, the doctor version** (SAMPLE, off; Zed, 10 Dec 2026: "make it as a sample… I can give you the real doctor"; the full brief is **docs/14**): when `toggles.doctor` is on, a real, licensed doctor is the hero instead of the founder (either one, never both). Parts, in order: eyebrow THE HERO · 寻根 BACK TO THE ROOTS, the headline "A doctor went looking for the secret." and the opening line (name, credential, city, years; the pills wearing off; to the Miao mountains to learn from the masters); a large photo of the doctor with a Miao master healer, captioned with the trip date; **five stops, each with his photo** (01 The clinic, 02 The question, 03 Guizhou, 04 Qiandongnan, 05 The new way); the same "old way, made new" turn; his **signature**: a real portrait, his own words, name and credential, licence, city; last, the note: his disclosure, "The words above are the doctor's own, agreed in writing.", where the photos come from, and "The paintings in this step are illustrations." Until he is real every fact is a [bracketed] placeholder and the seven photos are AI stand-ins with SAMPLE burned in and a "Sample photo · replace" tag; `npm run build:preview-doctor` writes `site/preview-doctor.html`. On Shopify the facts are settings and the photos seven image pickers; the sample photos are never ported, and the storefront shows the doctor only once every fact has no brackets and all seven real photos are chosen.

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
- The narrator slot moved to **8f** (Zed, 10 Dec 2026; 8e until v5): the founder is the hero who bridges the old way (step 8) and the new plaster (this step). A real licensed practitioner, if one ever agrees, goes in step 12 (`toggles.practitioner`).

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
- v6, "The paperwork behind every box" (**real-only**, `toggles.certificates`): four document cards (FDA drug listing with the NDC, FDA facility registration with the FEI, GMP, a third-party lab report per batch) and the line "FDA registration and listing are not FDA approval". Every number stays [bracketed] until Zed has the document; SAMPLE stamps in the review build only.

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
**Build:** review cards with customer photos, star rating, date, "Verified buyer", every star level shown. **Real-only** (`toggles.reviews_wall`): hidden until there are real reviews. Never sample or invented reviews on the live page; never AI photos. v6: the finished layout is built as a SAMPLE (rating summary, six cards with every field [bracketed], one translated-review card format), seen only in `npm run build:preview-samples`.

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
- The offer is framed as what you get and what it replaces, never as a cheap price. v6: each card shows its bundle photo (the real number of book boxes, a +N FREE badge), the deal as the headline, the struck single-box price and the price a plaster.
- v6, the first-screen carousel: square slides made from the page's own words (the plaster, the 24-hour herb layer, the history, the story behind it, the comparison, the offer), so the first screen tells the whole story at a glance.
- Restraint is the luxury signal: one cinnabar button, one seal per view, one pattern per view.
