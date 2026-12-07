# Art direction: Housueioae Pet Tooth Cleaning Spray

Every image on the page was generated with **Kie.ai (nano-banana)** or composited from the **real pack photo**. All 71 generations (30 for the first build, 11 for the carousel version, 7 for v4 and 23 for v5, all three 2026-12-06, rejected ones included), with their exact prompts, settings, Kie task ids, reference images and final file names, are in [`art/kie-prompts.json`](art/kie-prompts.json). The table and prompts below are the ones that carry the page.

## Look

- **Palette:** warm cream, oat and natural oak, plus one sunflower-yellow accent (#F5B400) that echoes the carton. No cold blues and no clinical white.
- **Light:** soft window daylight from the left, physically correct shadows and a dark contact shadow under every object.
- **Lens:** 35–85 mm full-frame look with shallow depth of field and subtle film grain.
- **People:** a real US dog parent in their 30s to 60s, at home. No models posing at the camera, and no teens.
- **Dogs:** calm and happy. Never snarling. The mouth is shown gently, and nothing gross.
- **Real, not staged (v4):** smartphone realism for people scenes: everyday clothes, lived-in rooms, imperfect framing, natural expressions. A before/after pair changes clothes, place and camera angle, like two moments weeks apart, never one photo edited twice.
- **Close-ups that teach (v4):** how-to images are tight, hands-in-frame shots from different angles, one action each.
- **Drawn, not generated, for explanations (v4):** the root problem and benefits are illustrated in code in the carousel style (`build/art.py`): ink outlines, carton yellow, cream discs, hard shadows. **v5 (owner's brief):** the 5 why-it-works steps and the 4 ingredients are photos again, shot as real studio still lifes on carton yellow with hard sun from the upper left, so they sit with the illustrations.
- **Labels on images:** scene-setting photos carry none (owner's request). **Review-card photos are the exception (v5):** they are back, one per card, and each carries an "Illustrative photo" chip, because a photo on a review reads as the reviewer's own. The v1 vet photo is back in the experts section, unnamed and without the product.

## Real-pack pipeline (the label must be the real label)

1. **Reference:** use the supplied pack photo, flattened on white (`hsx-pack-white.jpg`). This is the only source of truth for the pack.
2. **Generate:** generate the scene with the pack photo as the reference image, using the master instruction "Use the product in the reference image exactly as it is…" (see prompt 1).
3. **Restore:** run `tools/restore_label.py`. It finds each bottle and carton in the AI image (SIFT + RANSAC homography), warps the real label faces onto them, and transfers the scene's shading and colour cast. The text and illustrations end up pixel-true, and the lighting still belongs to the scene.
4. **Bundles:** never generate bundle shots. AI re-draws repeated labels. `tools/bundle_composite.py` places real pack cutouts on an empty AI plinth (prompt 21) with contact shadows, a cast shadow, warm grading and matched grain.

## Sticker-look reject rules

Reject any product image that shows one or more of these:

1. **No contact shadow.** The pack floats, or there is no dark line where it touches the surface.
2. **Wrong shadow direction.** The cast shadow doesn't match the scene's light, which comes from the left in this set.
3. **Mismatched lighting.** The pack is brighter, cooler or sharper than its surroundings, with no colour cast from the room.
4. **Cut-out edges.** A halo, a fringe or an over-sharp outline around the bottle or carton.
5. **Label drift.** Any misspelled, re-drawn, translated or missing label text or dog illustration. Compare it with `hsx-pack-white.jpg` at 100%.
6. **Wrong scale.** The 100 ml bottle reads larger than a hand or a mug, or the carton is not taller than the bottle.
7. **Extra product.** A bottle, box or brand that isn't the Housueioae pack, including a second pack the prompt didn't ask for.
8. **Bad anatomy.** Hands without five fingers, a grip that can't hold the pump, or a dog's mouth or teeth that look wrong.

Prompts 29 and 30 (the three- and five-pack scenes) failed rule 5 even after label restore. They were replaced with composites.

## The key images

| # | File | Where | Real pack? | Pipeline |
|---|---|---|---|---|
| | *v1–v3 table, kept for history. Since v4 the review photos, the vet photo, the Daily Film macro, the beagle before/after, the doodle how-to and the AI ingredient photos are no longer on the page (see "v4" below).* | | | |
| 1 | hsx-hero-kitchen.jpg | Hero, gallery 1 | **Yes** | AI scene + label restore |
| 23 | hsx-spray-in-hand.jpg | Gallery 2, step 2 | **Yes** | AI scene + label restore (bottle) |
| 2 | hsx-pack-plinth.jpg | Gallery 4 | **Yes** | AI scene + label restore |
| 3 | hsx-ingredients.jpg | Gallery 5, section 8 | **Yes** | AI scene + label restore |
| C1–C3 | hsx-offer-1/3/5-…jpg | Offer cards, quantity breaks | **Yes** | Real cutouts composited on plinth #21 |
| 4 | hsx-kiss-sofa.jpg | Gallery 3 | No | AI lifestyle |
| 5 → 26 | before / after | Section 11 | No | AI lifestyle, then an edit with the same man and dog |
| 6 | hsx-brushing-fight.jpg | Section 6 (problem) | No | AI lifestyle |
| 22 | hsx-daily-film.jpg | Section 7 (Daily Film Gap) | No | AI macro, labelled Illustrative photo |
| 7 | hsx-vet-exam.jpg | Section 10 (vet-informed) | No | AI, unnamed vet, labelled Illustrative photo |
| 25 | hsx-couple-labradoodle.jpg | Section 13 (dream) | No | AI lifestyle, labelled Illustrative photo |
| 11–20 | hsx-review-01…10.jpg | Reviews | No | AI phone-style, labelled Illustrative photo |

### 1: Hero (real-pack composite: YES)
`1:1 · 2K · reference: hsx-pack-white.jpg`

> Use the product in the reference image exactly as it is: a white pump-spray bottle with a sunflower-yellow label and its matching sunflower-yellow carton box. Reproduce the product's shape, colors, proportions, cartoon dog illustrations and every word of label text exactly as in the reference; do not redesign, restyle, translate or misspell anything, and do not add any other bottle or box.
>
> Scene: the bottle and the carton stand upright side by side on a folded cream linen tea towel on a warm natural-oak kitchen counter. The bottle stands front-left, the carton just behind and to the right, both facing the camera straight on. Morning sunlight from a window on the left casts soft, long, physically correct shadows to the right, with a gentle dark contact shadow where each item touches the linen, and a faint warm bounce of yellow light onto the linen next to the carton. Beside them: a small matte cream ceramic water bowl, a loose sprig of fresh mint and a few dry green tea leaves. Background softly out of focus: a bright cream kitchen, sunlit window, a hint of green plant.
>
> Camera at counter height, looking very slightly down, 50mm lens, f/4, the product group centered and filling about 45 percent of the frame height. Photorealistic premium editorial still-life photography, true-to-life materials, subtle film grain. No added text, no watermark.

### 23: Spray in hand (real-pack composite: YES)
`1:1 · 2K · reference: hsx-pack-white.jpg`

> Use the spray bottle from the reference image exactly as it is … do not show the carton.
>
> Scene: a close, candid photograph in a bright kitchen. A woman's left hand gently lifts the upper lip of a calm, relaxed golden doodle sitting on the floor, while her right hand holds the white spray bottle upright about 10 centimeters from the side of the dog's mouth, the label facing the camera, index finger resting on the pump. The dog looks content and patient. Soft window daylight from the left, natural hand anatomy with five fingers on each hand, realistic grip, cream and oak tones. Full-frame camera, 50mm lens, f/3.2, shallow depth of field focused on the bottle and mouth. Photorealistic, true-to-life fur, skin and plastic, subtle grain. No added text, no watermark.

### 3: Ingredients (real-pack composite: YES)
`1:1 · 2K · reference: hsx-pack-white.jpg`

> [master product instruction, as in 1] Scene: an ingredient still-life for a premium pet-care brand. The bottle and carton stand upright, facing the camera, at the back center of a warm oak tabletop. In front of them, arranged loosely and naturally: a small handmade ceramic dish of loose green tea leaves, a small dish of fresh mint sprigs, a brewed cup of pale green tea in a clear glass, and a few scattered tea leaves and mint leaves on a cream linen napkin. Soft window daylight from the left, physically correct soft shadows to the right, crisp contact shadows under every object. Background a warm cream plaster wall, softly lit. Camera slightly above, 50mm lens, f/5.6. Photorealistic editorial food-style photography, subtle grain. No added text, no watermark.

### 21: Empty plinth for the bundles (real-pack composite: YES, after compositing)
`1:1 · 2K · no reference`

> Empty premium studio set for a product packshot, with nothing on it: a long, low, pale travertine stone plinth placed horizontally across the frame against a warm cream seamless paper backdrop. Soft directional daylight from the upper left with a gentle dappled leaf shadow on the backdrop. The top surface of the plinth is completely empty and clearly visible. A single sprig of fresh mint lies at the far right edge of the plinth. Camera straight on at plinth-top height, slightly above, 85mm lens. Photorealistic, true-to-life stone texture, subtle grain. No products, no text, no watermark.

### 4: Kiss on the sofa, the dream (real-pack composite: NO)
`4:5 · 2K`

> Candid lifestyle photograph for a premium pet-care brand. A woman in her late 30s wearing a cream knit sweater sits on a linen sofa in a bright, sunlit living room. Eyes closed and smiling, she rests her nose against the snout of her happy medium-sized wheaten terrier mix, who leans in to lick her cheek. Intimate, joyful, relaxed, a real moment of closeness. Soft morning window light from the left, warm cream, oat and natural-oak palette with a small sunflower-yellow cushion. Full-frame camera, 50mm lens, f/2.2, shallow depth of field, true-to-life skin and fur texture, natural film grain. No text, no logos, no watermark.

### 5 → 26: Before / after (real-pack composite: NO)
`4:5 · 2K`. Prompt 26 is an edit of 5, so it shows the same man, dog and room.

> **5** Candid, relatable lifestyle photograph. Evening on a cream linen sofa in a cozy living room lit by a warm table lamp. A man in his mid-30s in a grey t-shirt leans back and turns his face away, scrunching his nose and holding his breath with a pained, half-laughing expression, while his affectionate tricolor beagle mix climbs onto his chest, tail wagging, trying to lick his face. Slightly humorous, warm, true to life, nothing gross. …
>
> **26** Edit this photograph. Keep the exact same man, the same tricolor beagle mix, the same sofa, room, lamp, framing, camera angle and warm lighting. Change only the moment: the man is now relaxed and laughing, eyes crinkled, leaning his face toward the dog with their noses almost touching … No text, no watermark.

v3 only. v4 replaced this pair (the owner found it too staged: same shirt, same frame) with a new one; see "v4" below.

### 6: The brushing fight (real-pack composite: NO)
`4:5 · 2K`

> Candid, humorous lifestyle photograph. In a bright white bathroom, a woman in her 30s kneels on the tiled floor holding a small dog toothbrush, while her fluffy shih tzu twists its head away with its paws pushing against her arm, clearly refusing. Her expression is tired, patient and a little exasperated. Natural daylight from a frosted window, cream towels, true-to-life textures, full-frame camera, 35mm lens, f/2.8, subtle film grain. No text, no logos, no watermark.

### 7: Vet, as educational authority (real-pack composite: NO)
`4:5 · 2K`

> Documentary-style photograph in a bright, modern veterinary clinic. A friendly female veterinarian in her 40s with dark hair tied back, wearing plain navy scrubs and a stethoscope, no name tag, no logos, gently lifts the upper lip of a calm beagle sitting on a stainless-steel exam table to look at its teeth and gums. She is smiling softly and focused on the dog. Soft daylight from a large window, clean white and pale wood interior, calm and trustworthy mood. Full-frame camera, 50mm lens, f/2.8, shallow depth of field, true-to-life skin and fur texture, subtle grain. No text, no logos, no watermark.

v4 removed her for a designed card. **v5 brought her back** (owner's brief) in the experts section, with the AAHA, AVMA and VCA statements beside her. She stays unnamed and never holds the product, and her alt text describes the exam only (CLAIMS-CHECKLIST, Vet authority).

### 22: The Daily Film Gap (real-pack composite: NO)
`4:5 · 2K`

> Macro close-up photograph of a calm adult dog's mouth: a person's finger gently lifts the dog's upper lip, showing the canine tooth and premolars with a faint, natural soft yellowish film along the gumline, the kind that builds up between brushings. Healthy pink gums, clean and educational, not gross, no blood, no severe tartar. Soft daylight, shallow depth of field, warm neutral tones, true-to-life textures. Full-frame camera, 100mm macro lens. No text, no watermark.

### 11–20: Review photos (real-pack composite: NO)
`1:1 · 1K`. Ten prompts in one template, each matched to the dog its review describes (two 6-month Maltipoos, a geriatric dachshund, a chihuahua licking a palm, and so on):

> Casual smartphone photo taken by a pet owner: two fluffy six-month-old Maltipoo puppies, one apricot and one cream, sitting side by side on a living-room rug and looking up at the camera. Natural window light, ordinary home background with a toy on the floor, slightly imperfect framing, phone-camera look, realistic, not professional. No text, no watermark.

These photos never showed the product. v4 removed them; **v5 brought them back** (owner's brief) and added 10 more in the same template (a beagle mix, a labradoodle, a toy poodle and shih tzu, a Maltese, a boxer, a corgi, two French bulldogs, a pit bull mix, an Aussie, a Havanese), so all 20 cards have a photo of the dog their review describes. Every card marks its photo "Illustrative photo".

## Carousel, ingredients, logo and kit (2026-12-06)

The hero gallery became a **10-slide carousel that sells on its own** (inspired by the swipe-to-understand galleries on Wuffes and Freesoul): one job per slide, big type, the brand's yellow, ink and cream, and the real pack in every product moment. **No slide reuses an earlier image**, and no two slides share a photo.

**How a slide is made.** `build/slides.py` lays out a 1080 px HTML canvas (Poppins 500–900, the logo SVGs, ink outlines and hard shadows like the carton's cartoon style), places the Kie photos and the real pack cutout, and Chromium renders it at 1.5x to a 1620 px JPG. The build fails if any element leaves the canvas, and it refuses a review excerpt that isn't word for word.

| Kie image | Used in | Prompt (start) |
|---|---|---|
| n1b_hero_sun (+ label restore) | Slide 1 | Use the product in the reference image exactly as it is: a white pump-spray bottle with a sunflower-yellow label and its matching sunflower-yellow carton box. Reproduce the product's shape, colors, proportions, cartoon … |
| n2b_flinch | Slide 2 | A candid, slightly humorous lifestyle photograph in a bright modern apartment living room. A woman in her early 30s with dark curly hair, wearing a soft oatmeal knit sweater, sits on a light sofa. Her red smooth-coated … |
| n3_tea / n4_ferment / n5_mint | Slide 4 and the mechanism ingredient cards | Premium ingredient still-life photograph for a natural oral-care brand: a small, loose heap of fresh, vivid green Camellia sinensis tea leaves (young two-leaf-and-a-bud tips, glossy, with tiny water droplets) resting on … |
| n6_lift / n7_spray (+ label restore) / n8_reward | Slide 5 (lift, spray, praise) | Use the spray bottle from the reference image exactly as it is: a white pump-spray bottle with a sunflower-yellow label. Reproduce its shape, colors, proportions, cartoon dog illustrations and every word of label text … |
| n9_porch | Slide 9 | A joyful, candid lifestyle photograph on a sunny wooden back porch in late-afternoon golden light. A man in his mid 30s with a short beard, wearing a faded denim shirt, sits on the porch steps laughing with his eyes … |

n1 and n2 were not used. n1b was regenerated as a wider frame with empty space for the slide headline; n2b asks for a clearer, lightly humorous recoil, so the problem reads at a glance. Slides 3, 6, 7, 8 and 10 are pure layout: diagram, comparison table, review cards, cited vet facts, and the kit with the bonus covers.

**Ingredient photos.** Three still lifes on the page's cream: fresh and dried green-tea leaves, a dish and vial of milky ferment, mint sprigs with menthol crystals. They show the ingredient, never a result, and sit in the mechanism section's ingredient cards and on slide 4.

**Logo and header.** `tools/make_logo.py` builds the logo as outlined SVG (no font needed to display it): a "kiss-close" badge (sunflower disc, dog's nose, happy mouth, little red tongue, a sparkle of fresh mist) beside the Housueioae wordmark in Poppins ExtraBold with a tagline. `logo/` has the lockup, a reverse lockup for ink backgrounds, the wordmark alone and the badge alone. The sales header (`hsx-header`) uses it on an ink announcement bar and a cream logo row, to match the page, not the store's default header.

**Kit covers.** The four bonus covers come straight from the PDFs (`build/bonuses.py`). The mystery bonus has its own sealed cover (a red gift box with question marks) so the surprise stays hidden on the page.

## v4: realistic before/after, real how-to close-ups, brand illustrations (2026-12-06)

The owner's notes on v3: the before/after looked staged (same man, same shirt, same frame), the how-to was "almost the same image three times", and the ingredient photos looked AI. The fixes:

**Before / after.** A new pair, two different moments: an evening couch in a lived-in room, then a sunny back porch, with new clothes and a new camera angle, same woman and same scruffy terrier mix. The after image is generated with the before as a reference, so the people and the dog match while everything else changes.

> **v4_before** (4:5 · 2K) An unposed, real-life smartphone photo, the kind a friend snaps without warning. Evening at home in an ordinary lived-in living room: a woman in her late 30s with shoulder-length light brown hair loosely tied back, wearing a faded burgundy hoodie and grey sweatpants, sits sideways on a worn tan fabric couch with a crumpled throw blanket. Her medium-size scruffy wheaten …
>
> **v4_after** (4:5 · 2K, reference: v4_before) Use the woman and the dog from the reference photo: the same woman (same face, same light brown hair, same age) and the same scruffy wheaten terrier mix with the shaggy beard. This is a different day and a completely different photo: a bright Saturday morning on the wooden back-porch steps of her house, green garden softly behind. She now …

**How to use: three different close-ups** of one yellow Labrador in one kitchen: the lip lift from the side, the spray from above and behind the dog's head (the real label restored with `tools/restore_label.py`), and the treat from over the owner's shoulder. Two were rejected: v4_lift, because the lifted lip read as a snarl (redone gentler as v4_lift2), and v4_spray, because it repeated the lift photo's framing, the very problem the owner flagged (redone from above and behind as v4_spray2).

> **v4_lift2** A close-up real-life photograph in a bright home kitchen with soft daylight from a window. Side-profile framing of a calm, happy adult yellow Labrador retriever sitting, its head filling most of the frame, mouth relaxed and CLOSED. A woman's hand with short natural nails rests …
>
> **v4_spray2** (references: v4_lift2 and the pack photo) Photorealistic candid smartphone macro photo, a completely NEW camera angle: shot from above and slightly behind the head of the SAME yellow labrador from the first reference image, looking down along the side of its muzzle (we see the top of the head, one ear, …
>
> **v4_reward** (reference: v4_lift2) Photorealistic candid smartphone photo of the SAME yellow labrador from the reference image, now photographed from above and slightly behind the owner's shoulder on a wooden kitchen floor, close-up of the dog's head as it gently takes a small brown biscuit treat from an open …

**Ingredients and explanations, drawn.** `build/art.py` draws the four ingredients (green-tea leaf, ferment flask, mint sprig, glycerin drop), the four root-cause steps (bowl, tooth film, bacteria gas, the skipped brush), the benefit icons and the experts' stethoscope as SVG in the carousel's style. `build/visuals.py` sets them on carton-yellow cards, along with the root-cause, solution, experts and formula-facts images, the picker tier images (real pack ×1/×3/×5 with a gift badge) and the offer kit images. The product is always the real pack cutout.

**Carousel: 12 slides** in the page's story order (README, "Hero carousel"), built by `build/slides.py` with the same pieces. Every photo is used once.

Full prompts, settings and task ids, rejected ones included: `art/kie-prompts.json` → `generations_v4`, `composites_v4`.

## v5: nose-pinch before, real step and ingredient photos, review photos back (2026-12-06)

The owner's v5 notes: she should close her nose in the before photo, the 5 science steps and the ingredients should be real images, the review photos and the vet should come back, and the FAQ photo should be a dog.

**Before.** The v4 before photo, edited rather than regenerated, so nothing else changes:

> **v5_before_pinch** (4:5 · 2K, reference: hsx-v4-before-couch) Edit the reference photo. Keep everything exactly the same: the same woman (same face, same light brown hair loosely tied back, same faded burgundy hoodie and grey sweatpants), the same scruffy wheaten terrier mix … The ONLY change: she now pinches her nose shut with the thumb and index finger of one hand, eyes squeezed, face turned slightly away from the dog's breath …

**The 5 steps** (4:3 · 1K), one photo per step, each a different subject and angle: a fine mist on a golden retriever's back teeth, a cup of green tea with fresh leaves, a ferment being pipetted in a formulation lab, a scruffy terrier licking its lips as its owner leans in face to face, a border collie at its dinner bowl with a plain unlabelled spray bottle set down beside it. **The 4 ingredients** (1:1 · 1K): a green-tea sprig, the ferment flask, peppermint with menthol crystals, a glycerin drop with sorbitol, all on seamless carton yellow under hard sun.

> **v5_step1_mist_b** Real macro photograph, not CGI. Side-profile close-up of a calm, happy adult golden retriever sitting in a bright home kitchen, its mouth relaxed and CLOSED, eyes soft. A woman's thumb gently raises just the corner of the upper lip near the back of the mouth, uncovering only a few back teeth along the gumline … A very fine, soft white mist drifts onto those back teeth from the left, from the tip of a plain white spray nozzle just entering the frame, out of focus …

> **v5_ing_ferment_b** Real studio still-life photograph, not CGI. A small clear glass laboratory Erlenmeyer flask half-filled with a pale, slightly cloudy cream-colored ferment liquid and a glass stirring rod resting against it, standing alone on a seamless sunflower-yellow (#F5B400) paper backdrop … Nothing else in the frame: no tablets, no pills, no dish, no labels, no text, no logos, no watermark.

Two were rejected and redone: **v5_step1_mist** (the lifted lip read as a snarl, and the teeth showed heavy tartar, which the spray can't remove) and **v5_ing_ferment** (pill-like tablets appeared next to the flask; the formula has none).

**FAQ.** A woman reading her phone on the sofa at night with her cavapoo asleep on her lap, replacing the cat.

**Carousel.** The corner logo became a **laurel badge** (`build/laurel.py`) that says "Xylitol-free formula": the look of an award, carrying only a fact from the label. Slide 8 uses the nose-pinch photo and slide 12 the Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free labels.

Full prompts, settings and task ids: `art/kie-prompts.json` → `generations_v5`, `composites_v5`.

## v7: store product pages (2026-12-07)

Twelve photographs per product for the 7 store sales pages, plus 4 carousel slides and 3 quantity-card images, all made from the **real pack**.

**Model.** A bake-off on two scenes (drain cleaner in a sink, paste on a stove) compared `nano-banana-2`, `seedream-5-pro`, `gpt-image-2.5-flare` and `gpt-image-2.5-sunburst` on Kie. `gpt-image-2.5-sunburst` (Kie's top GPT image model) kept the label text and pack shape most faithfully and produced the most natural light, so every page shot uses it, with the product's white photo (`clean-NN-white.png` in Shopify Files) as the reference image.

**Prompt pattern** (every prompt is in `build/clean/kie-ledger.json`):
1. *Product lock:* "Use the product in the reference image exactly as it is: <pack described in words, every label word quoted>. Reproduce its shape, colors, proportions … and every word of label text exactly as in the reference; do not redesign, restyle, translate or misspell anything, and do not add any other bottle, brand or product."
2. *Scene:* one plain sentence of place, props, action and camera height.
3. *Camera:* "Shot on a full-frame camera, 50mm lens, f/2.8, soft window daylight …, physically correct soft shadows … dark contact shadow where the product meets the surface. Photorealistic editorial still-life photography, true-to-life materials and colors, subtle film grain, no CGI look. No added text, no watermark."

**Shots per page** (key → where it appears): `hero` (gallery 1, scarcity), `inuse` (gallery, solution story, support), `detail` (gallery, mechanism, reviews, kit), `plinth` (gallery, facts, kit), `macro` (gallery, root cause), `dream` (gallery, dream), `problem` (problem story), `before` / `after` (section 11, captioned illustrative), `step1`–`step3` (how-to; step1 also experts, step3 also FAQ). `export.py` writes the approved take as `hsc-<slug>-<key>.jpg` and a 1:1 crop (`-sq`) for 3:4 shots used in square slots.

**Reject rules used in review** (37 of 119 takes rejected or lost; reasons are in the ledger):
- physics: a cone balanced on its point, a filter floating in mid-air, a bottle upside-down in the drain;
- invented text: back labels, hazard pictograms, instruction cards, any garbled print;
- claims the copy doesn't make: standing water (implies "unclogs"), a phone timer showing a contact time the label never states;
- safety the page itself recommends: a mold-cleaning scene without a mask;
- third-party marks: a real university's name on a sweatshirt;
- a second product or container in frame.

**Slides and quantity images** (`build/clean/slides_clean.py`): the 4 carousel slides (why, before/after, how, specs) are 1080 px HTML canvases rendered by Chromium at 1.5x, in Poppins with the laurel badge carrying each page's honest badge line (`P["badge"]`), the ink bar and balanced headings; the render fails on any overflow or broken image. The quantity-card images tile the trimmed white pack photo 1, 2 or 3 times on a 1200 px white square.

## v8: tooth-trouble signs and a realistic home image (2026-12-07)

**Signs** (1:1 · 2K, `gpt_image_2` sunburst on Kie, all approved on the first take): the owner's eight reference cards redrawn as candid phone photos in the page's warm home palette (cream walls, sunflower and mustard accents), with no text baked in; the titles are coded in `hsx-signs`. Each prompt ends with the same realism lock: "Shot on an iPhone 15 Pro main camera (24mm), handheld … natural available light, slightly imperfect everyday framing. Natural skin texture …, realistic hands with five fingers …, real fur and whiskers, lived-in surroundings. True-to-life colors, no beauty retouching, no CGI, no studio look. No added text, no watermark." Mouth close-ups (bleeding gums, loose teeth, tartar) show a gentle adult hand lifting the lip, never an open snarl. The product is in none of them.

**Home image** (`hsx-v8-home-pack-kitchen`): the real bottle and carton on a kitchen counter, made with the white pack photo (`clean-17-white.png`) as the reference and the v7 product lock (every label word quoted, nothing redesigned). It is the product's first media, so it shows on the home page, collection cards and link previews.

**Not generated:** the supplier's teeth photos and the three factory documents are the owner's files, cropped and uploaded as they are (`hsx-v8-supplier-*`, `hsx-v8-doc-*`). Slide 1 (`hsx-v8-slide-01-kissable-breath`) is the v5 hero re-rendered by `build/slides.py` without the laurel and with the headline lower, to clear the coded Vet Guidance card.

Full prompts, settings and task ids: `art/kie-prompts.json` → `generations_v8`.

## Adding a new image

1. Write the prompt in the house look above. Product scenes always start with the master instruction from prompt 1.
2. For product scenes, run `python3 -I tools/restore_label.py PACK.png gen.jpg out.jpg [bottle,carton] [--max=N]`.
3. Check the image against the eight reject rules at 100% zoom.
4. Upload it with `stagedUploadsCreate` and `tools/staged_upload.py`, then `fileCreate`. Add alt text and name the file `hsx-…`.
5. Add it to `art/kie-prompts.json` and, if it is shopper-visible, to `build/content.py`.
