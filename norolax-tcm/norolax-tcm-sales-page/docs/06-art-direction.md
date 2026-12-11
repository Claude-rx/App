# 06 · Art direction and imagery

**v4 (10 Dec 2026): the page is photographic.** Zed found the printed look (engravings, woodblock texture, paper grain) weak and cheap next to premium wellness brands, and pointed at im8health.com for the level of polish. From v4 every image on the page is a photograph or a photographic render, set in soft white cards on warm porcelain or inside deep indigo bands. The engravings stay in `assets/` for print, packaging inserts and social posts, never on the page. We take only the polish from IM8, never its content, wording, layout of claims, logo or brand assets.

**v5 (10 Dec 2026): the past is painted, the present is photographed.** Zed asked for the root problem and the root solution to be shown "the way the Chinese showed it, in that old drawing style", and no Western model in the problem. Steps 6, 7 and 8a to 8d now tell the story in **classical Chinese paintings** (`pt-*`); the hero (8f), the product and everything from step 9 on stay photographic. This is not the v1 print look Zed rejected (paper grain, woodblock, hatched engravings laid over the page): each painting is a finished museum-grade plate set in the same white rounded frames and indigo bands as the photographs.

## The paintings (v5, steps 6 to 8)

- **Style:** gongbi (fine-line) figure and landscape painting of the Song and Ming handscroll tradition, mineral colours (indigo, malachite, ochre, a little cinnabar), on aged silk the colour of weak tea; the channel chart and the three herbal plates in the manner of old herbal and channel charts on aged paper.
- **Never inside the image:** text, characters, calligraphy, seal stamps, signatures, frames or watermarks. All words, the vertical sayings included, are HTML, so they stay true, editable and translatable.
- **Honesty:** every painting is tagged **Illustration** and its alt text starts "A classical Chinese painting" (or "A classical channel chart", "A classical Chinese herbal plate"). Painted figures are never named, quoted or presented as a real healer, doctor or customer.
- **Set (v9 places):** `pt-chart` (step 7, the channel chart, the ache marked in HTML at 49.7% / 42.5%), `pt-mountain` (step 6 act 3, the other way), `pt-sanqi`, `pt-duzhong`, `pt-xuejie` (act 5, the mountain), `pt-transmit` (act 6; the right third is bare silk, so it is shown cropped to 5:4 from the left), `pt-grind`, `pt-cook`, `pt-press` (act 6, what the master teaches). Off the page: `pt-problem` (since v8; the `pb-back` plate shows the root problem in act 0) and `pt-gather` (since v9; the `st-gather` photo shows the gatherer in act 5).
- **v9 story stills** (Dramatization, docs/10): `st-flight` (act 4, the flight in over the karst), `st-gather` (act 5, the old way of gathering; never says our herbs are wild), `st-then-now` (act 7, the black paste on hemp beside one plaster). **Every photo that shows the plaster shows its real shape**: wide and rounded, 25 × 17 cm, with a broad dome at the top and bottom, a shallow notch either side of each dome and a round lobe at each end, white Miao flowers on deep indigo cloth; a shot that gets the shape wrong is re-made from the real product photo, never shipped.

Look line for new paintings (GPT Image 2.5, 2K; 3:2 or 4:3 for scenes, 16:9 for wide plates, 3:4 for herbal plates):

> classical Chinese painting in the gongbi tradition, like a Song or Ming dynasty handscroll in a museum collection; [the scene]; fine ink outlines, mineral colour in indigo, malachite, ochre and a little cinnabar; aged silk the colour of weak tea, soft and even; the Miao mountains of Guizhou where a landscape shows. Absolutely no text, no Chinese characters, no calligraphy, no red seal stamps, no signature, no frame, no border, no watermark.

## The house style: porcelain still life

- **Grounds:** seamless warm porcelain (#F3EEE7) for ingredients and heritage objects, cool porcelain grey (#EEF0F2) for the everyday things people tried (step 9). Soft daylight from the upper left, one soft contact shadow, nothing else in the frame.
- **The celadon dish:** every ingredient sits on the same pale celadon porcelain dish, shot at the same three-quarter angle and scale, so the eleven read as one set (`ing-*`).
- **Objects, not people,** wherever the page argues (step 9 pills, heating pad, drugstore patch, mat, massage table; step 20 the brush and letter).
- **Deep bands:** the route map is remade in the same world (the v4 porcelain channel figure `ch-chart` was replaced in v5 by the painted chart `pt-chart`): a midnight-indigo relief map with no text (`fd-route-map`; the place labels are HTML, so they stay translatable and true).
- **Honesty chips** stay on every image that needs one: Model, Illustrative scene (plus Models), Dramatization (plus Model or Models), Illustration (every painting). Still lifes of objects and ingredients carry none, like the herb flat lay.
- **Sample photo · replace** (dashed gold on indigo, `.ph__tag--sample`): only on the eleven AI stand-ins of the doctor in step 6 (v9: one or two per act, docs/14 A5), in the doctor review builds and on the unpublished preview theme (`sample-dr-*`, docs/14), which also carry a SAMPLE mark in the pixels. **Since v10 (11 Dec 2026, Zed: "just put a small title… a small element with sample on it. For all the disclaimers, use the same thing") every SAMPLE mark is one small badge**: in the pixels, a deep indigo pill with a gold rule and SAMPLE in the bottom right corner (`tools/stamp_sample.py`; until v9 a diagonal watermark and a band); on the page, the same look (deep indigo, dashed gold, small capitals, upright) for the review stamp (`.rev__stamp`), the photo tag (`.ph__tag--sample`), the document stamp (`.doc__stamp`) and the gallery tag (`.gal__sample`), one per card, never over the face or the product. It now also covers the SAMPLE testimonials, the doctors wall, the video reviews, the customer photos, the review wall and the paperwork. Never on the live page, the published store or an ad. The real doctor's photos are real photos only (docs/14 A5 has the shot list); his face is never generated.
- **Never:** glowing skin, blue "pain" overlays, red-hot zones, molecules, lab-coat stock, neon, glossy 3D plastic, a cinnabar background.

Look line for new stills (GPT Image 2.5, 1:1, 1K):

> premium e-commerce still-life photograph, square; [the subject] on a pale celadon porcelain dish, three-quarter overhead angle, centred, filling about half the frame; seamless warm porcelain backdrop (#F3EEE7), soft diffused daylight from the upper left, one gentle contact shadow; clean, minimal, high-end wellness brand photography; no text, no logo, no hands, no people.

For step 9 objects swap the dish for nothing and the backdrop for cool porcelain grey (#EEF0F2). Make the subject read at 170 px: the first drugstore patch (white on grey) vanished, the second is a tan patch half peeled from a white liner.

## The modern layer

The "modern medicine" half of the idea is shown with precision, not tech clichés: Figtree caps labels for figures and specs, big Fraunces numbers over thin rules, celadon (porcelain blue) panels, the comparison grid, the Drug Facts panel.

## Slides and bundle photos (v6)

- **Slides** (`sl-*`, square, 1600 px): the first-screen carousel. Not photos: `tools/make_slides.mjs` (`npm run slides`)
  lays out the page's own words in the tokens and fonts over the page's photos, on paper or indigo. One idea per slide,
  a mono eyebrow, a Fraunces headline, three or four short lines, at least 16 px when the slide shows at phone size.
  Order: in action, the plaster, the 24-hour herb layer, the history (苗医, 外治, 祖传, 2008), the story behind it
  (古方新制, the painting tagged Illustration), the comparison, [the reviews: SAMPLE, review build only], the offer,
  then the still life, the close up and the two Model shots. A slide never says what the page does not; its alt text is
  every word on it.
- **Bundles** (`nx-bundle-1` to `6`): composites, not generations: the real-looking book box of `nx-box-trio` pasted 1
  to 6 times onto the same table (`assets/photo/bundle-bg.jpg`) with a contact shadow (`tools/make_bundles.py`). The
  card shows exactly the boxes the pack holds. Replace with a real photo of the real boxes when it exists.
- **The paperwork** (step 12): document cards in porcelain and indigo, a small emblem, the number in mono. Never the
  FDA logo or a seal that looks official.

## The engraved herbs (assets/herbs, archive since v4)

Eleven engravings in charcoal, indigo and cream (800 px transparent WebP, `herb-{key}-{ink}.webp`) remain for print and social use. The page uses the still-life photos (`assets/photo/src/ing-{key}.jpg`, named in `config/ingredients.json` as `photo`). The original engraving look line, if print ever needs more:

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

The **Moodboard** files in `reference/moodboard-do-not-publish/` belong to others: they show the mood (Miao harvest, mortar, black paste, Qing export paintings, meridian charts) and are **never** published. Use our own photographs and illustrative scenes (labelled), or licensed footage from Guizhou later.

Respect: the Miao are a living people. No costume mash-ups, no dragons and imperial gold, no Japanese zen props (no ensō circles), no fortune-cookie clichés, no red-and-gold New Year overload.

## What this page never looks like

Clinical white with teal; the stock smiling grandmother; neon; glossy plastic; more than one pattern in a view; cinnabar as a background; and, since v4, the cheap-print look: paper grain, woodblock texture, hatched engravings on the page.
