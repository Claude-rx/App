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
**Build, five parts in one section** (v3, 9 Dec 2026, image-led; 8e added 10 Dec 2026):
- **8a · The place**: the Miao village photo full width (Illustrative scene), eyebrow THE ROOT SOLUTION · 苗医外治, the headline "The secret they never wrote down." and one line.
- **8b · How old it is** (indigo band): a five-stop timeline (3,000+ years · 祖传 by memory · 2008 national heritage · 2016 the law · today, with the seal) and the source line.
- **8c · How the healers did it** (paper): four photos numbered 一 to 四 (know the herbs, grind by hand, cook it down, press it on the ache), tagged Illustrative scene (· Models).
- **8d · 外治, why the outside way works** (paper-deep): three icons (it goes where the ache is, it stays all day, you feel it working).
- **8e · The bridge: the hero of the story** (walnut band, **real only**, `toggles.narrator`, Zed 10 Dec 2026): the founder, born in China, a life in America, who went back to Guizhou, found the maker and brought the secret home in a modern plaster. It closes the root solution and hands over to the product. First person, the founder's own facts only (docs/09 narrator rule): never a doctor, never a medical title. Parts, in order (rebuilt the same day so the hero is seen, Zed: "we need to see him"): eyebrow THE BRIDGE · 寻根 BACK TO THE ROOTS, the headline "Someone had to carry it across." and one first-person line; a large photo of **the hero with an elder Miao herbalist** over trays of dried herbs ("Back in Guizhou, learning the old way."); an engraved Pacific map (Illustration) with the route from 贵州 Guizhou to the founder's US home (pins are HTML, so the place names stay editable); **five stops as a photo story** (01 China: a boy with his grandmother at a herb stall; 02 America: the same man in a California kitchen, hand on his lower back, a pill bottle on the counter; 03 Guizhou: the walk up into a Miao village; 04 Qiandongnan: the elder's hands passing the plaster on; 05 Home: the same man on his porch with the plaster); then the signature: the founder's **real** portrait (a real photo or a placeholder card, never generated) beside the pull quote "I did not change the secret. I changed how you wear it.", the name and "Founder of Norolax"; last, the disclosure line "The journey photos are dramatizations: the founder and the people in the story are played by models." The journey is acted by one model, the same man in every photo, face visible, in everyday clothes: **never a white coat, a stethoscope, a clinic or a title**. Every journey photo is tagged Dramatization · Model(s) and its alt text starts "Dramatization with…". Every fact comes from `config.founder` ([brackets] = not confirmed yet). The live build leaves it out until `toggles.narrator` is on; `npm run build:preview` writes `site/preview-founder.html` to review it. On Shopify it is a checkbox plus one setting per fact and a photo picker, and the storefront shows it only once every fact is filled in without brackets and a real photo is chosen (the theme editor shows it as soon as it is switched on).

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
- The narrator slot moved to **8e** (Zed, 10 Dec 2026): the founder is the hero who bridges the old way (step 8) and the new plaster (this step). A real licensed practitioner, if one ever agrees, goes in step 12 (`toggles.practitioner`).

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
