# 02 · The page structure: the Long Landing Page Structure (20 steps)

This page follows Zed's **Long Landing Page Structure P1 and P2** exactly (the two slides are in `reference/structure/`). Twenty steps, in this order, nothing added between them, nothing skipped. Steps 1 to 5 are the first screen ("above the fold").

**Story order inside the structure (Zed, 8 Dec 2026; v8 and v9, 10 Dec 2026):**
**v10 (11 Dec 2026, Zed: "a prelander as an advertorial, focusing on the whole story… and then the story page take
to the sales page. And the sales page can be directly problem, root problem, solution, root solution"):** the journey
(acts 2 to the final act) moved to **the story page** (`site/story.html`, docs/16), which leads here. The sales page
now runs: **6** the problem and the root problem (Act 0 and Act 1 only, no story index); **7** the root cause, the old
saying as pictures, and why the usual fixes cannot reach it; **8** the root solution (the plaster, SAMPLE
testimonials, the eleven, how they are gathered, how a gāoyào was always made, the history, why the outside way
works, the hero, the SAMPLE doctors wall and video reviews); **9** not a patch; **10** the product. The list below is
the v9 order, kept for the story page.
**v11 (11 Dec 2026, Zed: "the sales page need to be shorter it's too long with a lot of repeat elements in the story
page. The funnel will be story page > sales page > checkout page. But we need to keep the structure of the sales page,
just make less story, just a short recap, and more benefit and emotion and social proof like now"):** the funnel is
**story page (docs/16) → sales page → checkout**. The 20 steps stay, in order; what the story page already tells is
cut to a recap here, and the room goes to benefits, emotion and proof. The sales page now runs: **6** the ache (one
plate, four moments, what it takes from you); **7** the root problem (the loop of four drawings, the old saying, the
root in one line); **8** the plaster, the story in four pictures (mountain, handed down, cooked, now), the eleven in
one list, why it works, who brought it home, and the SAMPLE proof (testimonials, doctors, videos); **9** not your
fault, then a thin film against a gāoyào and the table; **10** what one plaster gives you back (six photographs),
the 24-Hour Herb Layer, the honest limit; **11** before and after as one row you swipe on a phone; **14** how to use
it without the day strip; **18** the review wall opens at four reviews. Measured at 390 px: the live page went from
46,011 px (51 screens) to about 28,000 (31); the review build with every SAMPLE on from 63,515 to about 39,000.
Budgets in `tools/test_page.mjs` (30,000 and 42,000 px) keep it short.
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
**v10:** only **Act 0** (the ache, word for word; the lede now "It lives in one place: the deep muscles of your lower
back. Then it starts making your decisions for you.") and **Act 1** (why it keeps coming back) stay here; Act 1's
circle is a **loop of four drawings** (`rp-tight`, `rp-stiff`, `rp-guarded`, `rp-stuck`, Illustration) that plays
while on screen, the step in the list lighting with its picture; a tap on a step shows its picture; no autoplay with
reduced motion. The story index and acts 2 to the final act are gone from this page (they are the story page). The
header's "The secret" opens step 8 (`#secret`).
**v11:** step 6 is **the ache only**: the anatomical plate (a wide crop on the spot on phones), "Your back has run
your day long enough.", the four moments and what it takes from you. The loop moved to step 7. Section `#problem`,
class `band problem`; no acts, no ids `act-*`.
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
**v10:** the lede is one line ("Chinese medicine sees the body as one whole (整体).") and three bold-led points; **7a**
shows the old saying as pictures: the same mountain stream blocked (不通) and flowing (通), and the channel chart with
通则不痛, 痛则不通 (all Illustration).
**v11:** step 7 (`#root`) is **the root problem**: "Why it keeps coming back.", "It is a circle. Every morning it
starts again.", the loop of four drawings (TIGHT, STIFF, GUARDED, STUCK; it plays while on screen, never with reduced
motion), then the saying 通则不痛 痛则不通 beside "That is the root problem: …". The rivers, the meridian chart, the
causes and the two routes are on the story page.

### 8 · Detail the solution mechanism: the root solution in your hands `08-solution-mechanism`
**Slide:** how the solution works, the special features or technology.
**Build** (v9, 10 Dec 2026; the story moved to step 6): three parts in one section (`#secret`).
**v10 order inside `#secret`:** `#reveal` (8a, the plaster, its lede as three points) · `#voices` (8a+, three SAMPLE
testimonials) · `#herbs` (8b) · `#gather` (how the eleven are gathered) · `#craft` (8d, from the mountain to your back:
gathered, weighed, cooked, now ready to wear) · `#miao` (the history) · `#why` (8c, why the outside way works) ·
`#who` (8e, who brought it home: the founder, or the SAMPLE doctor) · `#doctors` (8e+, SAMPLE: "Used by [N] doctors in
the USA", eight cards) · `#videos` (8e++, three SAMPLE video reviews). The SAMPLE blocks show on review builds and the
unpublished preview theme only (docs/14 B5, docs/15).
**v11 order inside `#secret`:** `reveal` (8a, the plaster, its three keys) · `#voices` (SAMPLE testimonials, a row
you swipe on a phone) · `#miao` (**the story, in four pictures**: 山 the mountain, 传 handed down, 膏 cooked, 今 now,
ready to wear; each with one line; the footer's "The Miao" lands here) · `#herbs` (**the eleven in one list**: the dried
herb, its name in English and Chinese, what it is used for in the tradition; one note for the US actives and the
tradition) · `why` (8c, three points) · `#who` (8e: the founder, "The man who carried it across.", three lines; or the
SAMPLE doctor, "The doctor who brought it home.", two lines, his words, his licence) · `#doctors` and `#videos` (SAMPLE,
rows you swipe on a phone). Gone from here (on the story page): how the eleven are gathered, the four craft steps,
the history timeline, the herb plates, the Wu Shiji saying, the closing seal.
- **8a · The answer**: the plaster itself (`nx-still-duo`), "A gāoyào: the old outside way, made to wear.", its name (gāoyào · the Chinese herbal plaster. Not a patch.) and what it is.
- **8b · The eleven botanicals** (`#herbs`), in the brand's own voice in both versions: "The secret was never a hidden ingredient.", the herbs photo, eight herbs each with one line told as tradition, the cooling three (borneol, camphor, menthol), the US actives line and the tradition note.
- **8c · 外治, why the outside way works** (deep band): three lines with icons (it goes where the ache is, it stays while you live your day, you feel it working).

### 9 · Clarify why other solutions fall short `09-others-fall-short`
**Slide:** limitations of other available solutions.
**Build:** five cards (pills, heating pad, drugstore patches, stretches and videos, chiropractor and massage), each with a mono tag; the self-test box; then the comparison table (Norolax · daily pain pills · heating pad · drugstore patch), Norolax column highlighted in celadon with an indigo top rule. The table scrolls inside its own container on mobile.
**v11:** the head ends on "Not your fault. …" (moved from step 7); the two cross-sections sit side by side on a phone;
the gāoyào card keeps four facts (11 botanicals, Thick, 17 × 25 cm, Up to 24 h); the "what you tried" cards are gone.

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
- **v10:** the hero lives in **step 8e** (`#who`), right after why the outside way works, followed by the doctors wall
  and the video reviews; on the story page he walks through every act.
**v11:** step 10 opens on **what one plaster gives you back**: six photographs of a life with it (models, tagged),
two to a row on a phone and three from 768: Right on the ache · All day. All night. · Under whatever you wear. ·
Nothing to swallow. · You feel it working. · Easy to put on. Then the 24-Hour Herb Layer (photo, the label line) and
the honest limit with the red-flag line. The then-and-now table and the five-point list are gone.

### 11 · Include before and after scenarios `11-before-after`
**Slide:** visuals or anecdotes that illustrate the transformation.
**Honest version:** **anecdotes, not bodies.** A split timeline "A Tuesday before" vs "A Tuesday with Norolax" (5 matching times of day). Print-style, no photos of people required; if photos are used, label them "Model". Caption: "Illustrated day. Relief is temporary and results vary." Real customer before/after stories only with consent (`toggles.real_before_after`).
**v10 (Zed: "very small, so no need the text, just show before and after… quick bullet point"):** six big pairs with
no words on the pictures, three bullets under each (what hurt, the plaster, the change); on phones one big frame
flips Before / After (tap, or on its own while on screen, never with reduced motion), from 768 px both halves side by
side. Models, labelled; the line under the pairs says they are not customer results.
**v11:** on a phone and a tablet the six pairs are **one row you swipe** (each pair still flips), with Previous, "1 / 6"
and Next under it (page.js, `[data-rail]`); three to a row from 1024 px.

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
**v11:** on a phone the six proof cards are six quiet rows (icon, label, line), and the paperwork (review build and
preview theme only) is a row you swipe.

### 13 · Big promise and dream outcome `13-big-promise`
**Slide:** the significant benefits and the ultimate positive outcome.
**Build:** the brand moment, rebuilt in live HTML from the key visual: calligraphy 千年苗医 / 万年苗药 (Noto Serif SC 900 + print filter) over the khaki mountain, the seal, "ANCESTRAL INGREDIENTS. MODERN MEDICINE.", the dream-outcome paragraph, and the sensation timeline on the ruler. Engraved herbs with specimen labels at both sides on desktop; carved leaves behind at 30 percent.
**v10:** next Tuesday as four bold-led points (the drive, a grandchild, dinner, a night), then "You, back to being you."

### 14 · Usage instructions `14-usage`
**Slide:** clear, simple instructions.
**Build:** three steps (Peel, Press, Wear) beside the placement map; "never here" list; then the specs table and the Drug Facts panel (placeholder until the real label), safety lines and the red-flag line.
**v11:** on a phone each step is a row (the photo beside the words) and the two shapes sit side by side; the strip of
five people wearing it is gone (step 10's six photographs do that job).

### 15 · Feature an ironclad guarantee `15-guarantee`
**Slide:** reiterate the guarantee.
**Build:** the round PromiseSeal (诺 at the centre, ring text with the guarantee name) and the terms. Paper-raised card with a double rule. Large and calm.
**v10:** the promise in three steps (1 · Wear it, 2 · Not helping? Write to us within {guarantee_days} days, 3 · Your
money back), the closing line, then the terms in small type.

### 16 · Highlight an irresistible offer with urgency `16-offer`
**Slide:** a strong, time-sensitive offer.
**Build:** the value stack ("What's inside the book box", with prices anchored against what they already spend), the three packs (synced with step 5; no buttons here, the sticky bar is on screen), bonuses only if real.
**v10 (offer v4):** the three deals as three lines (Buy 1 Get 1, Buy 3 Get 2, Buy 5 Get 3), each pack card showing its
boxes with the free ones marked (`nx-pack-2`, `-5`, `-8`); the gift ladder (ebook at 5 boxes; ebook and Mystery gift
at 8) behind `welcome_kit`.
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
**v10:** reviews come three times on the page, each in its own format: testimonials (8a+), video reviews (8e++), and
this wall, now with a strip of four customer photos between the summary and the filters. All SAMPLE until real
(docs/15); the layout borrows the feel of a marketplace review wall, never another brand's name, logo or colours.
**v11:** the wall opens on the first four reviews and "Show all 12 reviews"; a click or any filter shows every match;
the customer photos are a row you swipe on a phone.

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
