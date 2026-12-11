# CLAUDE.md · Norolax TCM sales page

You are building the **sales page for the Norolax Herbal Back Plaster**: a Miao herbal plaster sold in the US under the Norolax brand, with a Traditional Chinese Medicine (TCM) identity built around **the old Chinese secret** for a working back. Everything you need is in this folder. Read this file, then the docs in order, then build. `PROMPT.md` is the same brief as one kickoff message.

Owner: Zed (CEO). Kit updated 11 Dec 2026 (v11). Store: norolax.com (Shopify).

---

## 1. The idea

**The old Miao secret, made modern.** In the mountains of Guizhou, Miao healers treated the body from the outside (外治), and passed the know-how down by memory, never in a book (祖传). Norolax keeps the eleven-botanical formula whole and puts it in a modern plaster you peel, press and wear for 24 hours, right where your back aches.

Tagline: **Ancestral ingredients. Modern medicine.** Seal phrase: **古方新制**, "the old formula, newly made".

The page must feel like an heirloom, not a drugstore: high perceived value through restraint, the seal and real detail. Since v4 (10 Dec 2026) the look is premium-modern, "Indigo and Porcelain": soft serif headlines, white rounded cards, deep indigo bands and still-life photography (Zed rejected the paper-and-print look as cheap and pointed at im8health.com for the polish; we take the polish only, never their content or brand). docs/05 and docs/06 are the current system. Since v5 (10 Dec 2026, Zed: "show it the way the Chinese showed it") the story in steps 6 to 8 is told in classical Chinese paintings (`pt-*`, tagged Illustration, docs/06) and the hero, the founder, is on the page in the third person; only his name, real portrait and own words stay real-only (docs/09). A doctor can take the founder's place as the hero once a real, licensed one signs: the doctor version is built as a SAMPLE for Zed to show him (`toggles.doctor`, off; docs/14). Since v6 (10 Dec 2026) the offer is **Buy 1 Get 1 Free** and **Buy 3 Get 2 Free** with bundle photos; the first-screen gallery is a carousel of square slides made from the page's own words (`npm run slides`); and steps 12 and 18 have SAMPLE layouts for the paperwork (FDA listing, facility, GMP, lab) and the reviews, seen only in the review build `npm run build:preview-samples`, never live until real (docs/13 v6). Since v7 (10 Dec 2026) the gallery is square with square thumbs (a rail beside the image from 1024 px); the SAMPLE parts (the doctor in 8f and as frame 2 of the gallery, the paperwork, the reviews, three video slots) also show on the **unpublished Shopify preview theme**, never on the live one (`tcm_preview` reads `theme.role`); step 11 has five more before/after days and step 14 five people wearing it, all models, tagged Model; docs/15 is the plan to collect real reviews, videos and before/after stories. Since v8 (10 Dec 2026, Zed: "show the root problem directly… the root solution with our product, explained by the doctor, with these ingredients"; "it is not a patch"; "a better offer, more gifts, a mystery gift") step 6 shows the root problem itself (no suffering figure), step 7 why pills, heating pads and thin drugstore patches cannot reach it, and step 8 the root solution: the plaster, with the doctor (now Chinese-American: born and raised in California, his own back ached at 40, he saw the elders in China still climbing at eighty and flew to Guizhou for the secret) explaining the eleven botanicals as tradition; the product is a **gāoyào (膏药), the Chinese herbal plaster**, never "a patch"; the offer is Buy 1 Get 1, Buy 2 Get 2 and Buy 3 Get 3 Free with a free Welcome Kit (guide, indigo pouch, jade gua sha, a mystery gift on the largest pack), IM8-style elements under our brand; the paperwork and the reviews are realistic SAMPLES, preview theme only. Since v9 (10 Dec 2026, Zed: "the whole story from Act 0 to the final act… shown in the 6th page with images, and the whole travel"; "focus more on the storytelling") **step 6 is the whole story in nine acts, each with a picture**: the ache (the root problem), why it keeps coming back, the hero's question, the other way (外治, the root solution), the journey to Guizhou, the mountain (how hard the eleven are to reach), three thousand years from master to apprentice, the shift to a modern plaster, and home; the hero (the founder live, the doctor as a SAMPLE with eleven photos) walks through it; step 8 is now short (the answer, the eleven botanicals, why it works), and **every photo of the plaster shows its real shape** (wide and rounded, with a dome at the top and bottom and a lobe at each end). Since v10 (11 Dec 2026, Zed: "a prelander as an advertorial… the sales page directly problem, root problem, solution, root solution"; "bullet points, people don't read"; "reviews at least 3 times"; "a small element with sample on it, for all the disclaimers") **the whole story lives on a story page** (`site/story.html`, docs/16) that leads to the sales page; **step 6 is the problem and the root problem** only (the ache; the circle as a loop of four drawings), step 7 the old saying as pictures, step 8 the root solution (the plaster, the eleven, how a gāoyào was always made, why it works, the hero) with SAMPLE **proof in three places** (testimonials after the plaster, a "used by [N] doctors in the USA" wall and video reviews after the hero, customer photos in step 18); the offer is **Buy 1 Get 1, Buy 3 Get 2, Buy 5 Get 3** with the free boxes shown and a gift ladder (ebook at 5 boxes, ebook and Mystery gift at 8); bigger titles and short bold-led points; and **every SAMPLE carries the same small badge**, in its pixels and on the page. Since v11 (11 Dec 2026, Zed: "the sales page need to be shorter… The funnel will be story page > sales page > checkout page… keep the structure… less story just a short recap and more benefit and emotion and social proof") **the sales page recaps the story instead of retelling it**: step 6 the ache in one screen, step 7 the circle and the old saying once, step 8 the plaster, then **the story in four pictures** (the mountain, handed down, cooked, now ready to wear), the eleven, why it works and the hero in three lines; step 10 opens with **six benefits with photos** ("What one plaster gives you back"); the proof stays in three places and swipes on phones; the review wall shows four reviews and a "Show all" button. The live page went from 46,011 to 27,980 px at 390 (−39%); the tests keep it under 30,000. Relief, never cure.

## 2. Non-negotiables

1. **Structure = Zed's Long Landing Page Structure, 20 steps, exact order** (`docs/02-page-structure.md`; slides in `reference/structure/`). Steps 1 to 5 form the first screen. Nothing added between steps, nothing skipped, nothing reordered.
2. **Story order (v11: the funnel is story page → sales page → checkout, so steps 6 to 10 recap the story and spend the space on benefits, emotion and proof, docs/13 v11; v9; v10: the journey, acts 2 to the final act, moved to the story page, docs/16, so step 6 is the problem and the root problem, and the hero, the doctors and the proof are in step 8):** step 6 is **the whole story in nine acts with pictures** (Act 0 to the final act: the root problem directly, why it returns, the question, the root solution 外治, the journey, how hard the herbs are to reach, master to apprentice, the shift to a modern plaster, home), with the hero walking through it (the founder on the live page until a real doctor signs); step 7 the root cause in the old Chinese view and **why the usual fixes cannot reach it**; step 8 **the root solution in your hands: the plaster itself**, the eleven botanicals (as tradition) and why the outside way works; step 9 **not a patch, a gāoyào** (the mechanism comparison); step 10 the product: the 24-Hour Herb Layer, the label and the honest limit.
3. **Copy = `docs/03-copy.md`, word for word.** Shorten only if layout forces it; never add claims. `{placeholders}` come from `config/page.config.json`. Lines marked [VERIFY] stay off the live page until Zed confirms. Since copy v2 (8 Dec 2026) the deck is **generated from the page**: change the words in `site/sections/`, then `npm run copy`; `npm run check` fails if the deck and the page differ. The kit's first deck is `docs/03-copy-v1.md`; docs/13 says what changed.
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
| 3 | `docs/03-copy.md` | Final copy for every step (v2, generated from the page by `tools/export_copy.py`) |
| 4 | `docs/04-brand-identity.md` | Name, logo, seal, voice, words we use and never use |
| 5 | `docs/05-design-system.md` | Colour, type, layout, components, ornament, motion, accessibility |
| 6 | `docs/06-art-direction.md` | Porcelain still-life photography (v4), honesty chips, the engraving archive, shot list |
| 7 | `docs/07-buyer-persona.md` | Who we write for, their words, which step uses each finding |
| 8 | `docs/08-claims-and-compliance.md` | What we can and cannot say, label and safety text |
| 9 | `docs/09-story-and-sources.md` | Heritage facts with sources, the eleven ingredients, narrator rule |
| 10 | `docs/10-assets-manifest.md` | Every asset, where it goes, sizes |
| 11 | `docs/11-build-and-shopify.md` | Static prototype, then Shopify sections |
| 12 | `docs/12-qa-checklist.md` | What must pass before hand-back |
| 13 | `docs/13-copy-edit-pass.md` | Every change Zed asked for since copy v2, and why (v3, v4, v5, the founder, the doctor sample, v6: the offer, the carousel, the paperwork, the reviews layout; v7: square gallery, SAMPLE parts on the preview theme; v8: root problem and root solution, the Chinese-American doctor, the gāoyào, the Welcome Offer, SAMPLE certificates and review wall; v9: the whole story in step 6 in nine acts, eleven doctor photos, the plaster in its real shape; v10: the story page, problem to root solution, offer v4, proof in three places, the doctors wall, bigger titles and points, one small SAMPLE badge; v11: the shorter sales page for the funnel story → sales → checkout, the story as a recap in four pictures, six benefits, swipe rows for the proof) |
| 14 | `docs/14-doctor-hero-brief.md` | The doctor as the hero of step 6 (all nine acts, since v9): a SAMPLE to show the real doctor. The story word for word, act by act, his facts, the eleven-photo shot list, his public persona (bios, full story, voice, look, where he appears, a 60-second script), what he may say, the paperwork, how it goes live |
| 15 | `docs/15-testimonial-collection-plan.md` | Real social proof: how to collect reviews with photos, video testimonials and before/after stories (review app, when to ask, written release, incentives disclosed, what never to do) |
| 16 | `docs/16-advertorial.md` | The story page (v10; since v11 the first page of the funnel story → sales → checkout): the prelander advertorial that tells the whole story, act by act, and leads to the sales page; its build, port and tests |
| data | `config/page.config.json`, `config/ingredients.json` | Prices, packs, urgency, scarcity, toggles, ingredients |
| look | `docs/05` (v4) | The current look. `reference/visual-reference/index.html` is the v1 print look, kept for reference: **not the structure** (its extra buttons break the two-CTA rule) and, since v4, not the look |

## 4. How to work

1. **Prototype in `site/`**: plain HTML, CSS, vanilla JS. Steps 1 to 5 live in one file, `site/sections/01-05-first-screen.html` (the framed first-screen wrapper with five children, each with its own `data-section`); every later step gets its own file, `site/sections/NN-id.html` (ids in docs/02). `python3 tools/build_sections.py` assembles `site/index.html`. The story page (v10): `site/story/` → `python3 tools/build_story.py` → `site/story.html` (docs/16).
2. Mobile first; check 390 and 1440 after every step. No horizontal scroll.
3. `python3 tools/qa_check.py site/index.html` until it reports 0 errors; `node tools/shoot.mjs site/index.html` and look at every screenshot.
4. **Shopify**: port to `sections/tcm-NN-id.liquid` + `templates/product.tcm.json` on a duplicated theme (docs/11). Live inventory for step 17 comes from Liquid.
5. Hand back: prototype, screenshots at 390 and 1440, QA output, open items.

## 5. Open decisions (use the defaults, list them in your hand-back)

| Decision | Default | Where |
| --- | --- | --- |
| Logo | Proposal 01, The Seal House | `assets/brand/logo/` |
| Chinese name | 诺络舒, native-speaker check pending | docs/04 |
| Offer | v10: Buy 1 Get 1 Free (2 boxes, $39) · Buy 3 Get 2 Free (5 boxes, $117, recommended, default) · Buy 5 Get 3 Free (8 boxes, $195) · a single box $39 (no card); each card shows its boxes with the free ones marked. Free gifts by pack, behind `welcome_kit` (off until they exist): the ebook with 5 boxes, the ebook and the Mystery gift with 8. Gift "worth" values only once Norolax really sells each gift at that price. Note: the bigger packs cost more per plaster ($1.95 / $2.34 / $2.44). The store still sells 1 / 2 / 3 boxes at $39 / $69 / $89 until Zed approves the variant change (BUILD.md) | config `offer`, docs/13 v10 |
| Paperwork (step 12) | hidden until every number is real; SAMPLE stamps in the review build only. Never "FDA approved" | `toggles.certificates`, config `certificates` |
| Guarantee | The 90-Night Promise, terms to confirm | config `guarantee` |
| Urgency | off until the shipping cutoff is confirmed | config `urgency` |
| Scarcity | `off` (origin line only) until inventory is live | config `scarcity` |
| Hero video | to be shot; packaging composition meanwhile | config `toggles.hero_video` |
| Reviews, practitioner, narrator, FDA listing, quality report | hidden until real | config `toggles` |
| Hero of the story (v10: the story page and step 8e) | the founder; the doctor version is a SAMPLE (bracketed facts, AI stand-ins stamped SAMPLE) until a real, licensed doctor signs. Shown on the unpublished preview theme only | `toggles.doctor`, docs/14 |
| Real reviews, videos, before/after stories | collected per docs/15 (review app, day 10 and 21 asks, consent, disclosed incentives); step 18 hidden on the live store until real | docs/15 |
| Active strengths, Drug Facts | placeholders until the label exists | docs/08 |

## 6. Folder map

```
CLAUDE.md · PROMPT.md · README.md · BRIEF_ALL_IN_ONE.md
docs/01..15              read in order
design/tokens.css        the only source of colours, fonts, spacing
design/components.css    ready mf- components
config/                  page.config.json, ingredients.json
assets/brand/logo/       logo set (SVG, PNG, favicon); proposals/ for reference
assets/herbs/            11 engraved herbs x 3 inks (archive since v4: print and social only)
assets/print/            leaves, fret frame and corner, linocut mountains, print filter (archive since v4)
assets/photo/            photography masters (src/) and photos.json; web sizes in assets/web/photo/
assets/patterns/         indigo flower cloth, Miao trim
assets/scenes/           placement map, mountain elders
assets/packaging/        book box and pouch concept
assets/key-visual/       key visual, Eleven Botanicals plate
reference/structure/     Zed's two structure slides
reference/               visual reference page + screenshots, proposal boards, persona sources, moodboard (never publish)
tools/                   build_sections.py, qa_check.py, shoot.mjs
```
