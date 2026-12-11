# 12 · QA checklist (all must pass before hand-back)

Run `python3 tools/qa_check.py site/index.html` first; it covers the items marked (auto).

## Structure
- [ ] (auto) The 20 steps of the Long Landing Page Structure (minus toggled-off step 18), in the exact order of docs/02, each with `data-section`
- [ ] Steps 1 to 5 all inside the first screen; on desktop they are visible without scrolling
- [ ] Step 8 explains TCM before the product is discussed; step 10 is where the product and the 24-Hour Herb Layer appear
- [ ] Every step does its one job (read docs/02 next to the screenshot)
- [ ] (auto) Exactly one element with `data-cta="primary"` (Add to cart) and one with `data-cta="sticky"`; no other buy links or buttons
- [ ] Sticky bar: hidden on the first screen, appears after the buy box, hides while Add to cart is visible, scrolls to the buy box

## Copy
- [ ] Matches docs/03 word for word (shortened only where layout forced it, never added to)
- [ ] (auto) No unresolved `{placeholders}` except the two strength placeholders until the label exists
- [ ] (auto) No banned words: cure, heal (verb), fix, repair, rebuild, reverse, permanent, detox, approved, cleared, clinically, sciatica, arthritis, stenosis, herniated, fibromyalgia, neuropathy, miracle, guaranteed results, countdown, hurry
- [ ] (auto) No em dashes or en dashes in visible text
- [ ] (auto) No "Mifang" anywhere
- [ ] (auto) Red-flag line present in steps 10, 14 and 19
- [ ] Urgency and scarcity show only true data (no timers, no invented counts); [VERIFY] lines are not on the page
- [ ] Every photo of a person who is not a verified customer says "Model"
- [ ] (auto) Step 6 (v9, the nine acts): the live build shows the founder in the acts and carries nothing of the doctor sample (no `sample-dr-`, "Sample photo", `data-sample`); the review build `site/preview-doctor.html` shows the eleven stand-ins in story order, each tagged "Sample photo · replace"; on the published theme no SAMPLE part renders, on the unpublished preview theme the stand-ins show, and the storefront shows the real doctor only with every fact free of [brackets] and all eleven real photos (docs/14)
- [ ] (auto) Step 6 story: nine acts in order with the story index, every act with a picture, the loop of the root problem, the three ways, the painted plates; step 8 keeps the answer, the eleven botanicals and why it works
- [ ] (eye) Every photo that shows the plaster shows its real shape (wide and rounded, with a dome at the top and bottom and a lobe at each end)
- [ ] (auto) v6 offer: "free" and the struck price only while a single box sells at its regular price; the bigger pack never called "best value" while it costs more a plaster; the offer slide matches the config packs and prices (`npm run slides` after any change) and shows on Shopify only while the variants match
- [ ] (auto) v6 slides: every line is on the page, the alt text holds every word, no banned word, no dash; the SAMPLE reviews slide and the doctor stand-in are in the samples build only
- [ ] (auto) v6 paperwork and reviews: SAMPLE stamps and [brackets] only in `site/preview-samples.html`; never "FDA approved" or the FDA logo; the 21 CFR 207.77 line under the paperwork; no review copied from another listing (Tmall, 1688, Amazon)
- [ ] Before `toggles.doctor` goes on: the paperwork in docs/14 B1 is signed, the licence is checked on the state board, and the doctor has signed off the chapter word for word

## Brand and design
- [ ] Logo files used as supplied, never retyped; seal alone below 140 px
- [ ] (auto) Colours only via tokens (no raw hex in page CSS outside tokens.css)
- [ ] One cinnabar primary button per screen; no cinnabar backgrounds larger than a button
- [ ] Body 19 px desktop / 17 px mobile; running text max 62 ch
- [ ] Print frame on the first screen only; carved leaves only behind the first screen and step 13; trim max once per screen

## Accessibility
- [ ] (auto) Every `<img>` has `alt` (empty only for decoration)
- [ ] (auto) Chinese text wrapped with `lang="zh-Hans"`
- [ ] (auto) One `<h1>`; headings in order
- [ ] Keyboard: pack selector, Add to cart, tabs, FAQ, sticky bar all reachable with visible focus
- [ ] Contrast checks pass (tokens are pre-checked; re-check anything custom)
- [ ] `prefers-reduced-motion` respected

## Responsive and performance
- [ ] No horizontal scroll at 360, 390, 768, 1024, 1440 (shoot.mjs reports scrollWidth)
- [ ] Lighthouse mobile: Performance 85+, Accessibility 95+, Best practices 95+, SEO 95+
- [ ] LCP under 2.5 s (4G), CLS under 0.05
- [ ] First gallery image preloaded; everything below the fold lazy

## Hand-back
- [ ] Screenshots at 390 and 1440 (full page)
- [ ] QA output
- [ ] List of open items: logo choice, Chinese name check, prices, guarantee terms, active strengths, photography, Drug Facts label
