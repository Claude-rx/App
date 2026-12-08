# 05 · Design system

Import `design/tokens.css` first, then `design/components.css` (optional ready components), then your page CSS. Use tokens only; no raw hex in components.

## Colour

| Token | Hex | Use |
| --- | --- | --- |
| `--paper` | #FBF6EA | Page ground everywhere |
| `--paper-raised` | #FFFDF7 | Cards, buy box, slips, THEN panel |
| `--paper-deep` | #F2EBDA | Alternate sections |
| `--line` / `--line-strong` | #D8CDB2 / #8C7B5E | Hairlines and double rules / control borders |
| `--ink` | #2F2C24 | Body and headings |
| `--ink-muted` | #5E5546 | Captions, pinyin, meta |
| `--print` | #37342A | Engravings, calligraphy, print rules |
| `--cinnabar` | #A3261C | The seal, ONE primary button per screen, prices |
| `--khaki` | #BFB392 | The mountain and carved leaves (decor only) |
| `--indigo` | #1F3552 | Announcement bar, footer, persona pill, the cloth |
| `--walnut` | #3A2A1F | The story band, the final band |
| `--celadon` | #E3EBE4 | The modern layer: NOW panel, evidence box, spec cards, Norolax column |
| `--on-celadon` | #1F3552 | Text on celadon |
| `--moss` | #4A5733 | Positive ticks on paper |

Proportion on a screen: about 70 paper, 20 ink, 7 indigo or walnut, 3 cinnabar. If a screen looks red, it is wrong. Never a cinnabar background larger than a button.

Contrast (measured): ink on paper 12.9:1, ink-muted on paper 6.8:1 (6.2:1 on paper-deep), on-indigo on indigo 10.2:1, on-celadon on celadon 10.2:1, cream on cinnabar 6.7:1, cinnabar text on paper 6.8:1, cream on walnut 11.3:1. Keep it that way.

## Type

| Role | Face | Desktop | Mobile |
| --- | --- | --- | --- |
| Display XL (H1, one per page) | Cormorant Garamond 600 | 56/60 | 38/42 |
| Display L (section heads) | Cormorant Garamond 600 | 46/52 | 34/40 |
| Heading (cards) | Cormorant Garamond 600 | 28/34 | 24/30 |
| English caps line | Cormorant Garamond 600, caps, +0.035em | 50/52 | 30/34 |
| Body L (all running copy) | Source Serif 4 400 | 19/31 | 17/28 |
| Body (cards, FAQ) | Source Serif 4 400 | 17/28 | 17/27 |
| Caption | Source Serif 4 400 | 14/21 | 14/21 |
| Mono label / spec | IBM Plex Mono 500/600, caps, +0.12em | 14 | 12 |
| Calligraphy (the saying) | Noto Serif SC 900 + print filter | 100 | 56 to 64 |
| Brush column (2 to 4 chars) | Ma Shan Zheng | 42 | 32 |
| Chinese labels | Noto Serif SC 600 | 15 | 15 |
| Logo, small caps labels | Cinzel 600 (only inside the logo files and tiny labels) | | |

- Running text max 62 characters per line. `text-wrap: balance` on headings.
- Chinese longer than six characters is always Noto Serif SC, never brush.
- Vertical Chinese: `writing-mode: vertical-rl`.
- Self-host the fonts for production (latin subsets plus only the CJK glyphs used); Google Fonts is fine for the prototype.

## Layout

- Container 1200 px, gutter 16 px mobile, 24 px desktop. Sections breathe: 72 px vertical padding desktop, 48 px mobile.
- Breakpoints: 390 (design), 768, 1024, 1440 (design).
- Paper is square: cards radius 0, buttons and inputs 3 px, product images 8 px, pills 999 px.
- Borders are thin ink or `--line` hairlines, often doubled (outer rule, inner rule 6 px in), like a printed plate. No coloured left-border cards.
- Shadows: `--shadow-paper` for lifted cards and the product only; `--shadow-cta` for the cinnabar button.

## Components (in design/components.css, prefix `mf-`)

| Component | Use on this page |
| --- | --- |
| `mf-btn` (cinnabar) | The single Add to cart (step 5). The sticky bar button uses `mf-btn` too |
| `mf-title` | Titles with a vertical Chinese column (steps 10d 古方本草, 18 口碑) |
| `mf-saying` | 百草皆药 / 人人会医 couplet, step 8b (optional, `toggles.saying_band`) |
| `mf-chapter` | The four chapters of the secret with numeral discs (step 8a) |
| `mf-promise` | The round promise seal with 诺 (step 15) |
| `mf-review` | Review cards with photos (step 18, real only) |
| `mf-tag` | Small fact tags |
| `mf-trim` | The Miao trim divider, max once per screen |

New components you will build (keep the same token discipline): pack selector cards (steps 5 and 16, synced), sticky bar, loop diagram (7), pill vs plaster diagram (8c), evidence box (8d), plaster layer diagram (10b), then/now panels (10c), before/after day table (11), certificate wall (12), the spec ruler (13), value stack (16), batch line (17), accordion FAQ (19).

**The spec ruler** (signature of the modern layer): a 1.5 px indigo baseline with small ticks every 13 px and tall ticks every 65 px, then a mono caps line under it with cinnabar middle dots. See `.nt-spec` in `reference/visual-reference/index.html`.

**The print frame** (signature of the ancestral layer): 2.4 px cinnabar rules inset 31 px, with `fret-corner.svg` mirrored into the four corners. Used on the first screen (steps 1 to 5) only. Carved leaves sit behind the first screen and step 13 only.

**Specimen label** (under every engraving): 1.4 px vertical ink rule, Chinese name vertical (Noto Serif SC 600, 15 px), English name (Cormorant 600, 19 to 21 px), optional literal meaning in italic.

## Motion

Slow and physical: a seal pressed (scale 1.06 to 1, 200 ms), ink fading in (opacity 0 to 1, 300 ms), the sticky bar sliding up (280 ms). Respect `prefers-reduced-motion`. No bouncing, no parallax, no auto-playing carousels.

## Accessibility

- Visible focus: 2 px gap in the ground colour, then a 2 px indigo ring.
- Touch targets 44 px minimum. Pack cards are real radio inputs with labels.
- All engravings have alt text ("Engraving of eucommia bark"); purely decorative ornaments `alt=""`.
- Chinese text has `lang="zh-Hans"`.
- The FAQ uses `<details>`/`<summary>`. Tabs use proper roles or are accordions on mobile.
- The comparison table scrolls inside its own container on mobile; the page body never scrolls sideways.
