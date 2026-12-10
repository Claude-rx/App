# 06 · Art direction and imagery

**v4 (10 Dec 2026): the page is photographic.** Zed found the printed look (engravings, woodblock texture, paper grain) weak and cheap next to premium wellness brands, and pointed at im8health.com for the level of polish. From v4 every image on the page is a photograph or a photographic render, set in soft white cards on warm porcelain or inside deep indigo bands. The engravings stay in `assets/` for print, packaging inserts and social posts, never on the page. We take only the polish from IM8, never its content, wording, layout of claims, logo or brand assets.

## The house style: porcelain still life

- **Grounds:** seamless warm porcelain (#F3EEE7) for ingredients and heritage objects, cool porcelain grey (#EEF0F2) for the everyday things people tried (step 9). Soft daylight from the upper left, one soft contact shadow, nothing else in the frame.
- **The celadon dish:** every ingredient sits on the same pale celadon porcelain dish, shot at the same three-quarter angle and scale, so the eleven read as one set (`ing-*`).
- **Objects, not people,** wherever the page argues (step 9 pills, heating pad, drugstore patch, mat, massage table; step 20 the brush and letter).
- **Deep bands:** the channel chart and the route map are remade in the same world: a porcelain figure with indigo and red channel lines (`ch-chart`, labelled Illustration, cropped at the hips), a midnight-indigo relief map with no text (`fd-route-map`; the place labels are HTML, so they stay translatable and true).
- **Honesty chips** stay on every image that needs one: Model, Illustrative scene (plus Models), Dramatization (plus Model or Models), Illustration. Still lifes of objects and ingredients carry none, like the herb flat lay.
- **Never:** glowing skin, blue "pain" overlays, red-hot zones, molecules, lab-coat stock, neon, glossy 3D plastic, a cinnabar background.

Look line for new stills (GPT Image 2.5, 1:1, 1K):

> premium e-commerce still-life photograph, square; [the subject] on a pale celadon porcelain dish, three-quarter overhead angle, centred, filling about half the frame; seamless warm porcelain backdrop (#F3EEE7), soft diffused daylight from the upper left, one gentle contact shadow; clean, minimal, high-end wellness brand photography; no text, no logo, no hands, no people.

For step 9 objects swap the dish for nothing and the backdrop for cool porcelain grey (#EEF0F2). Make the subject read at 170 px: the first drugstore patch (white on grey) vanished, the second is a tan patch half peeled from a white liner.

## The modern layer

The "modern medicine" half of the idea is shown with precision, not tech clichés: Figtree caps labels for figures and specs, big Fraunces numbers over thin rules, celadon (porcelain blue) panels, the comparison grid, the Drug Facts panel.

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
