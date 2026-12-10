# Norolax TCM · sales page kit

Everything Claude Code needs to build the sales page for the **Norolax Herbal Back Plaster** (Traditional Chinese Medicine line), in one folder.

**How to use it:** unzip, open the folder in Claude Code, and say:

> Paste the whole of PROMPT.md (or say: Read CLAUDE.md and build the sales page. Follow the 20-step structure in docs/02 exactly.)

Claude Code reads `CLAUDE.md` automatically. It points to the twelve docs, the design tokens, the assets and the config.

## What's inside

| Folder | Contents |
| --- | --- |
| `CLAUDE.md` | The brief and the rules (start here) |
| `docs/` | 01 brief · 02 page structure (the 20-step Long Landing Page Structure) · 03 final copy · 04 brand · 05 design system · 06 art direction · 07 buyer persona · 08 claims and compliance · 09 story and sources · 10 assets manifest · 11 build and Shopify · 12 QA · **13 copy edit pass** (proposals for Zed, most applied in copy v2; §0 is the formula blocker). 03 is generated from the page since v2; 03-copy-v1 is the kit's first deck |
| `design/` | `tokens.css` (colours, type, spacing) and `components.css` (ready components) |
| `config/` | `page.config.json` (product, prices, guarantee, toggles) and `ingredients.json` |
| `assets/` | New Norolax logo set, product photography (`photo/`, web sizes in `web/photo/`), 11 engraved herbs in 3 inks and print ornaments (archive since v4, the page uses still-life photos), patterns, placement map, packaging concept, key visual, botanicals plate |
| `reference/` | A working page in the right look (open `reference/visual-reference/index.html`), screenshots, the four logo proposal boards, the two persona research files, and a moodboard that must never be published |
| `tools/` | `build_sections.py` (assembles the page), `qa_check.py` (structure, CTA, claims and accessibility checks), `shoot.mjs` (screenshots at 5 widths), `test_page.mjs` (36 prototype tests), `export_copy.py` (writes docs/03 from the page), `port_shopify.py` (Shopify port), `render_shopify.mjs` + `test_shopify.mjs` (theme render and 31 tests), `make_slides.mjs` (the square gallery slides), photo, asset and font makers. See `BUILD.md` |
| `site/` | The built prototype (`index.html` is generated; edit `sections/`, `page.css`, `page.js`) |
| `shopify/` | The generated theme files (sections, snippets, layout, template, assets) |
| `BUILD.md` | How to build, test, port and upload; the exact Shopify state; known issues |

## Defaults to confirm (Zed)

Logo = Proposal 01 The Seal House · Chinese name 诺络舒 (native-speaker check) · the offer Buy 1 Get 1 Free ($39, 2 boxes), Buy 2 Get 2 Free ($78, 4 boxes) and Buy 3 Get 3 Free ($117, 6 boxes), a single box $39, the Welcome Kit gifts and their real prices, and the Shopify variants to match (docs/13 v8) · guarantee name The 90-Night Promise · camphor and menthol strengths from the supplier COA · the formula itself (docs/13 §0) · real product photos to replace the AI-made ones · Drug Facts label.

Change any of them in `config/page.config.json` and the page follows. Run everything with `npm run check` (see `BUILD.md`).
