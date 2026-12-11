You are a senior direct-response designer and front-end developer. Build the long-form sales page for **Norolax Herbal Back Plaster** (Traditional Chinese Medicine line, norolax.com). Everything you need is in this folder. Read `CLAUDE.md` first, then `docs/01` to `docs/12` in order, then build. Do not start coding before you have read `docs/02-page-structure.md` and `docs/03-copy.md` in full.

## The concept (hold it in every step)

**The old Chinese secret for a working back.** High in the mountains of Guizhou, the Miao kept a medicine without books: healers treated the body **from the outside** (外治, wài zhì: hot compresses, herbs on the skin) and passed the know-how down **by memory, family to family** (祖传), never in writing. In the villages you still see elders carrying baskets of firewood and herbs up stone paths. Norolax keeps that eleven-botanical formula whole and puts it in a modern plaster you peel, press and wear for up to 24 hours, right where your back aches.

Tagline: **Ancestral ingredients. Modern medicine.** Seal phrase: **古方新制** ("the old formula, newly made"). The secret is honest: it was never a hidden ingredient (we print all eleven); it is the way of treating the body from the outside, kept and passed down.

## The funnel (since v11, 11 Dec 2026)

Ad → **the story page** (`site/story.html`, docs/16: the whole journey, act by act) → **this sales page** → checkout. The visitor has just read the story, so the sales page recaps it (four pictures in step 8) and spends its space on benefits, emotion and proof. Keep it short: the tests hold the live page at 390 px to 30,000 px or less (docs/13 v11).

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

- v4 (10 Dec 2026), "Indigo and Porcelain": warm porcelain grounds, white rounded cards with soft shadows, deep indigo bands with a soft glow, the cinnabar seal, the thread-bound book box, still-life photography (the eleven ingredients on one celadon dish). The paper-and-engraving look of v1 to v3 is retired from the page (docs/05, docs/06).
- Numbers set large and quiet (Fraunces) over thin rules, labels in Figtree caps (17 × 25 CM · 24 H · 11 BOTANICALS).
- Big calm type (Fraunces 400 headlines with one italic accent, Figtree body at 19 px), generous space, slow rhythm.
- One cinnabar button, one seal and one pattern per view. No discount-store badges, starbursts or "SALE".
- The offer is framed as what you get and what it replaces, never as a cheap price.
- The look is docs/05 (v4). `reference/visual-reference/index.html` shows the v1 print look: its section order and extra buttons are not the spec, and since v4 neither is its look.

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
