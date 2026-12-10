# 05 · Design system (v4, "Indigo and Porcelain", 10 Dec 2026)

Import `design/tokens.css` first, then `design/components.css` (optional ready components), then the page CSS. Use tokens only; no raw hex in components (`tools/qa_check.py` warns on any).

**Why v4.** Zed's verdict on v3: "the printing seems very weak and very cheap". The paper, engraving and woodblock look read as craft, not as a premium brand. v4 takes the *design language* of premium modern wellness sites (Zed pointed at im8health.com): a soft editorial serif at light weights, a clean grotesk for reading, warm porcelain grounds, white rounded cards with soft shadows, deep coloured bands with a glow, pill buttons, big quiet numbers and real photography. We borrow none of IM8's content, words, logo or brand assets: only the level of polish. The Norolax identity (the seal, 诺络舒, Miao indigo, the old formula made new) stays exactly as it was.

## Colour

| Token | Hex | Use |
| --- | --- | --- |
| `--paper` | #F6F2EC | Page ground: warm porcelain |
| `--paper-raised` | #FFFFFF | Cards, the buy box, tables, the comparison grid |
| `--paper-deep` | #EFE9E1 | Alternating bands: stone |
| `--line` / `--line-strong` | #E3DCD1 / #857E72 | Hairlines / control borders (radio rings, pack cards) |
| `--ink` | #121D33 | Body and headings: indigo ink, never pure black |
| `--ink-muted` | #4E566A | Captions, meta, notes |
| `--indigo` | #1C2E52 | Italic accents in headings, ticks, selected controls, the Norolax column, labels |
| `--indigo-deep` / `--night` | #0F1C33 / #0A1324 | The deep bands (the secret, the promise, the founder, the closing, the footer) |
| `--indigo-glow` | #2B4675 | The soft radial light on the deep bands (decor only) |
| `--on-indigo` | #F5EFE6 | Text on the deep bands |
| `--gold` | #E2C48C | Italic accents, rules and labels **on the deep bands only** |
| `--celadon` / `--celadon-line` / `--on-celadon` | #E9EFF2 / #C9D6DD / #1C2E52 | The modern layer: porcelain blue (selected pack, icon discs, the Norolax column tint) |
| `--cinnabar` | #A3261C | The seal, the ONE primary button, prices. Nothing else |
| `--cinnabar-deep` | #7E1A12 | The primary button's hover and pressed state |
| `--khaki` | #BFB392 | Decor only, never text |

**Legacy names stay so nothing breaks:** `--walnut` now points at night (the brown band is retired), `--moss` at indigo (ticks are indigo), `--print` at ink, `--font-mono` at the label face, `--shadow-paper` at the card shadow. `design/tokens.local.css` is the kit's first draft, referenced by nothing; ignore it.

Proportion on a screen: about 65 porcelain and white, 25 ink and indigo, 7 deep band, 3 cinnabar. Never a cinnabar background larger than a button.

Contrast (measured, WCAG): ink on porcelain 15.1:1, on white 16.8:1; ink-muted on porcelain 6.6:1, on stone 6.1:1; indigo on porcelain 12.1:1; on-indigo on indigo-deep 14.9:1, on night 16.2:1; gold on indigo-deep 10.1:1, on night 11.1:1; cream on cinnabar 7.0:1; cinnabar on porcelain 6.6:1, on white 7.4:1; on-celadon on celadon 11.6:1; line-strong (non-text) 3.3:1 on stone, 4.0:1 on white.

## Type

Two families plus the Chinese faces, self-hosted (`tools/make_fonts.py` writes `assets/fonts/`: latin and latin-ext subsets, plus only the Chinese glyphs the page uses).

| Role | Face | Phone | Desktop (1024+) |
| --- | --- | --- | --- |
| H1 (one per page) | Fraunces 420, -0.024em | 40/44 | 46/50 (42/45 on short laptop screens) |
| H2 (section heads) | Fraunces 400, -0.024em | 36/41 | 48/52, 56/60 at 1280+ |
| H3 (cards) | Fraunces 450, -0.015em | 25/30 | 27/32, 28/34 at 1280+ |
| Accent inside a heading | Fraunces italic, same weight; indigo on light, gold on deep bands | | |
| Big caps line, closing line | Fraunces 400 | 40/44, 42/46 | up to 60/62, 68/70 |
| Big numbers (3,000+, 17 × 25, prices) | Fraunces 400 lining figures; prices Figtree 700 tabular | | |
| Body (all running copy) | Figtree 400 | 17/28 | 19/32 |
| Caption, note | Figtree 400 | 14 to 16 | 14 to 16 |
| Eyebrow | Figtree 700, caps, +0.16em, indigo (gold on deep) | 12 | 12.5 |
| Label, tag, chip | Figtree 600 to 700, caps, +0.08 to 0.12em | 10.5 to 11.5 | 11.5 to 12 |
| Chinese labels and lines | Noto Serif SC 400/600 | 15 | 15 |
| Brush column (1 to 4 characters) | Ma Shan Zheng | 32 to 38 | 42 to 46 |

- **Fraunces** is pinned at optical size 72 and SOFT 100 (`tools/make_fonts.py`): the soft, rounded display cut at half the bytes of the full variable font. Never above weight 500 on the page: premium reads light.
- **Accent rule:** one italic phrase per heading, at most, in `<em>`. It carries no claim: it marks the turn of the line ("Wear it all day. *Sleep in it.*").
- Running text max 62 characters per line. `text-wrap: balance` on headings.
- Chinese longer than six characters is always Noto Serif SC, never brush. Vertical Chinese: `writing-mode: vertical-rl`.
- The logo is the SVG in `assets/brand/logo/`; its own lettering is never retyped in a web font.

## Layout

- Container 1200 px. Gutter 20 px phone, 28 px tablet, 32 px desktop.
- Bands breathe: 80 px vertical padding phone, 104 px tablet, 128 px desktop.
- Breakpoints: 390 (design), 768, 1024, 1280, 1440 (design).
- **Porcelain is soft:** cards 16 to 24 px radius, photographs 16 px (24 px when they lead a section), buttons and tags pills (999 px), thumbnails 8 px.
- **Cards** are white on porcelain or stone with `--shadow-card`; no borders. A selected card gets the celadon tint and the indigo ring.
- **Deep bands** (`.band--indigo`, `.band--walnut`): two soft radial glows of `--indigo-glow` over indigo-deep or night. Never a flat black, never a busy pattern.
- Hairlines are `--line`; the only ruled lists are the problem list, the specs and the FAQ.

## Components (design/components.css, prefix `mf-`, plus the page's own)

| Component | Use on this page |
| --- | --- |
| `mf-btn` (cinnabar pill, Figtree 700 caps, `--shadow-cta`) | The single Add to cart (step 5) and the sticky bar button |
| `mf-title` | Titles with a vertical Chinese column (steps 10d 古方本草, 18 口碑) |
| `mf-promise` | The round promise seal with 诺 (step 15) |
| `mf-review` | Review cards with photos (step 18, real only) |
| Pack cards (steps 5 and 16, synced) | White cards, radio + title + price; selected = celadon tint + indigo ring; flags are indigo pills |
| Photo chip (`.ph__tag`) | Glass pill (white 90 percent, blur) with the honesty label: Model, Illustrative scene, Dramatization, Illustration (every painting, v5) |
| Comparison grid (step 9) | White card, radius 24, the Norolax column in indigo with a celadon body; yes/no as filled circle icons (mask images, no emoji) |
| Ingredient cards (step 10d) | White card: square still-life photo on top, Chinese name, English name, one line of meaning |
| Big-number row (steps 10b, 13) | Fraunces numbers over a 1 px rule, a short Figtree caption under |
| Timeline (step 8b until v9; the age band of step 6 act 6 since) | Gold dots on a thin gold line inside the deep band; v5: eight stops, four per row on desktop, each with its own rule |
| Saying (`.saying`, steps 6 and 7, v5; the ways band of act 3 and act 6 since v9) | A classical line: the Chinese in a vertical column beside a hairline (brush for up to four characters; two columns of four in Noto Serif SC, `.saying__cn--pair`), the English in quotes in Fraunces 500, the attribution in Figtree under it |
| Cause cards (step 7, v5) | White cards, two brush characters set vertically on the left (久坐, 寒湿, 劳损), an indigo caps label, the Neijing line in Fraunces, the everyday line in Figtree |
| Herbal plate cards (step 6 act 5 since v9; 8c in v5) | White card, the painted plate 4:5 on top, the Chinese name, the English name in Fraunces, a caps label, the sourced fact |
| Old way, made new (step 6 act 7 since v9; 8f in v5) | Two cards on the walnut band: KEPT FROM THE MASTERS as a translucent outline card with gold rings, MADE NEW as a white porcelain card with indigo dots |
| Story index (`.acts`, step 6, v9) | A light band under the step 6 headline: the label THE WHOLE STORY · 来龙去脉, then nine pill links (an indigo number disc, the act's brush character, the act name) that scroll sideways on a phone and jump to `#act-0` … `#act-8` (`scroll-margin-top` 72 px) |
| Act head (`.act__head`, step 6, v9) | Each act opens with a caps eyebrow (ACT N · character · name), a Fraunces headline and a lede, max 760 px |
| The circle (`.loop`, act 1, v9) | The root problem as a loop: white numbered cards joined by indigo arrows, the last arrow turning back to the first; then a two-line end in Fraunces |
| Hero beside his photo (`.who`, acts 1, 2, 5, 7, v9) | The photo (3:2, or 4:5 tall) beside a caps key and a Fraunces line; `.who--dark` on the walnut band. A stand-in keeps its SAMPLE band in frame (`object-position` bottom) |
| Two photos (`.duo`, acts 2, 4, final, v9) | Two 4:3 photos side by side from 768 px, stacked on a phone, each with a caption and its honesty tag |
| The question (`.ask`, act 2, v9) | One centred Fraunces italic line, the key word in indigo |
| The three ways (`.ways`, act 3, v9) | On the indigo band: three cards with a gold brush character, a Fraunces title and two lines, then a saying and a two-line end in gold |
| Wide story photo (`.wide`, acts 4, 7, final, v9) | Full-bleed 16:9 photo with a caption in the gutter and its tag on the right |
| Seal phrase end (`.story__end`, final act, v9) | The seal, 古方新制 and its English, centred under a gold hairline |
| Sticky bar | White glass bar, product name, price, cinnabar pill |

## Motion

Quiet: the sticky bar slides up (280 ms), the chart spot pulses slowly (2.4 s), cards never bounce. Respect `prefers-reduced-motion` (the pulse and the slide stop). No parallax, no auto-playing carousels.

## Accessibility

- Visible focus: 2 px gap in the ground colour, then a 2 px indigo ring (gold on deep bands).
- Touch targets 44 px minimum. Pack cards are real radio inputs with labels.
- Every photo has alt text that says what is in it ("Dried eucommia bark on a celadon dish"); decorative ornaments `alt=""`.
- Chinese text has `lang="zh-Hans"`.
- The FAQ uses `<details>`/`<summary>`. The comparison grid scrolls inside its own card on phones; the page body never scrolls sideways.
- Body text never under 17 px on phones and 19 px on desktop (`tools/test_page.mjs` checks it).
