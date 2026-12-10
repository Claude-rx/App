# 02 · The page structure: the Long Landing Page Structure (20 steps)

This page follows Zed's **Long Landing Page Structure P1 and P2** exactly (the two slides are in `reference/structure/`). Twenty steps, in this order, nothing added between them, nothing skipped. Steps 1 to 5 are the first screen ("above the fold").

**Story order inside the structure (Zed, 8 Dec 2026; v8 and v9, 10 Dec 2026):**
1. **Step 6: the whole story, in nine acts, each with a picture** (v9, Zed: "the whole story from Act 0 to the final act… shown in the 6th page with images, and the whole travel"): the ache, the root problem, the question, the root solution (the Miao outside way, 外治), the journey, the mountain (how hard the herbs are to reach), three thousand years of master and apprentice, the shift to a modern plaster, and home. The hero walks through it.
2. Step 7: the root cause in the old Chinese view, and why the usual fixes cannot reach it.
3. **Step 8: the root solution in your hands**: the plaster itself, a gāoyào, the eleven botanicals as tradition, and why the outside way works.
4. Step 9: not a patch, a gāoyào: why everything else falls short.
5. **Step 10: the product.** How the whole formula was put into one modern plaster: the 24-Hour Herb Layer.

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

### 6 · State the problem clearly, then tell the whole story `06-problem`
**Slide:** the problem in language that resonates with the customer's experience.
**Build** (v9, 10 Dec 2026; Zed: "the whole story from Act 0 to the final act must be explained not as a small part, but shown in the 6th page with images"; "they need to feel the whole heritage and the whole story"). The step opens on the problem, then tells the whole story in nine acts. A story index under the step (THE WHOLE STORY · 来龙去脉, `#story`) links every act (`#act-0` to `#act-8`); each act has its own picture. The past is painted (classical Chinese paintings, Illustration), the present photographed (Dramatization, Model; Sample photo in the doctor build). Every plaster shown has its real shape. Every fact and its source: docs/09.
- **Act 0 · 痛 The ache** (v8, unchanged): an anatomical plate of the lower back with the ache where it sits ("The ache sits here", Illustration, no figure in pain), the headline "How long has your back been running your day?", the four moments in the buyer's words (the morning, the drive, the grandkids, the night) and what it takes from you (five lines).
- **Act 1 · 根 The root problem**: "Why it keeps coming back." The circle in four cards: TIGHT, STIFF ("in the old Chinese view, the flow through that spot slows down"), GUARDED, STUCK; then "That is the root problem: one spot, tight and tired, all day long. Whatever helps has to stay on that spot all day too." Then the hero's own ache (the founder in California with a pill bottle; or, SAMPLE, the doctor's back at 40).
- **Act 2 · 问 The question**: where the hero comes from (born in China, a life in California; or the doctor's family kitchen and the elders of eighty on the hill steps), then "What did they know that we had forgotten?"
- **Act 3 · 通 The root solution**: a landscape painting, "The other way. The one they never wrote down."; then how the outside way meets the root: many herbs together (a gāoyào), right on the spot, left on for hours; Wu Shiji's 外治之理即内治之理 (1864); "One spot, all day. The root solution for the root problem. But the know-how stayed in the mountains."
- **Act 4 · 路 The journey · 寻根**: "Someone had to carry it across." (or "A California doctor went back for the secret."); the flight over the karst mountains of Guizhou (Dramatization, no person); the Pacific map, California to 贵州 Guizhou (Illustration); the village steps and the master.
- **Act 5 · 山 The mountain · 山中采药**: the old way of gathering (Dramatization · Model, never "our herbs are wild-gathered"), "Some of the eleven take years to reach.", three painted plates with sourced facts (notoginseng, eucommia bark, dragon's blood), "The secret was never one rare herb." and the sources. The doctor version adds WHAT THE MASTERS SHOWED HIM with his photo at the table of the eleven botanicals.
- **Act 6 · 传 Three thousand years · 师徒相传**: the master-and-apprentice painting, "Never written down. Handed down.", "Miao medicine is believed to reach back three thousand years, passed from master to apprentice", the Leishan family of nine generations, 千年苗医，万年苗药, what the master teaches (grind by hand, cook it down, press it on the ache); then the history, oldest first (3,000+, 2,000+, 1864, 2008, today) and its sources.
- **Act 7 · 新 The shift · 古方新制**: "The same eleven botanicals. A new way to wear them."; then and now on one table (the black paste on hemp cloth by the wok; the plaster, its liner peeled back); the maker in Qiandongnan; the old way, made new (three kept, three made new; the doctor holding the plaster in his version).
- **Final act · 家 Home**: "Home again, with the old way in his hands."; the founder at home (or the doctor at home and pressing the plaster on a back); the signature, real only (`toggles.narrator`: his real portrait or a placeholder card, "I did not change the secret. I changed how you wear it.", his name; or the doctor's portrait, words, licence and city); the note on dramatizations and illustrations (or the doctor's disclosure); the seal and 古方新制, "The old formula, newly made. Ancestral ingredients. Modern medicine."
- **The hero.** Live: the founder, **third person, no name, no medical title**, only the facts Zed gave (docs/09), played by one model (never a white coat, a stethoscope or a clinic), every photo tagged Dramatization · Model(s), alt text starting "Dramatization with…". SAMPLE (`toggles.doctor`, off; docs/14): a Chinese-American doctor instead, either one, never both; every fact a [bracketed] placeholder, eleven AI stand-ins stamped SAMPLE, preview builds and the unpublished theme only. On Shopify the founder's signature and the doctor's facts and eleven photo pickers are settings of `tcm-06-problem`, each behind its guard.

### 7 · Explain the problem mechanism `07-problem-mechanism`
**Slide:** the root cause; help them understand what has led to their issues.
**Build** (v5): **the root cause, the old Chinese view.** Eyebrow THE ROOT CAUSE · THE OLD CHINESE VIEW, the headline "Where it aches, the flow has stopped." and one paragraph: the body as one whole (整体), qi and blood moving along the channels (经络), the ache where the flow stops. Left: a classical channel chart painted on aged paper (Illustration) with the ache marked at the lower back, and the saying 通则不痛，痛则不通 "Where it flows, it does not hurt. Where it hurts, it does not flow." Right: **what stops the flow**, three cards with brush characters and a Huangdi Neijing line each (久坐 long sitting, 寒湿 cold and damp, 劳损 strain) and the source line. Below: "Your ache lives in one spot. Your pills go everywhere else.", the two routes (a pill, the long way round; the outside way, on the spot) and the "Not your fault" line, which hands over to the solution.

### 8 · Detail the solution mechanism: the root solution in your hands `08-solution-mechanism`
**Slide:** how the solution works, the special features or technology.
**Build** (v9, 10 Dec 2026; the story moved to step 6): three parts in one section (`#secret`).
- **8a · The answer**: the plaster itself (`nx-still-duo`), "A gāoyào: the old outside way, made to wear.", its name (gāoyào · the Chinese herbal plaster. Not a patch.) and what it is.
- **8b · The eleven botanicals** (`#herbs`), in the brand's own voice in both versions: "The secret was never a hidden ingredient.", the herbs photo, eight herbs each with one line told as tradition, the cooling three (borneol, camphor, menthol), the US actives line and the tradition note.
- **8c · 外治, why the outside way works** (deep band): three lines with icons (it goes where the ache is, it stays while you live your day, you feel it working).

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
- The hero (the founder, or the SAMPLE doctor) lives in **step 6** since v9 (8c in v8, 8f in v5, 8e before): he carries the old way to the new plaster. A real licensed practitioner, if one ever agrees, goes in step 12 (`toggles.practitioner`).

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
