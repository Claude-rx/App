# 08 · Claims and compliance

Working rules for the team, not legal advice. A US regulatory consultant confirms the label and the claims before launch.

## What the product is in the US

- A plaster sold to relieve pain is an **over-the-counter (OTC) drug**, under the FDA's external analgesic monograph (M017).
- Its active ingredients can only be ones the monograph allows, at the strengths it allows. In this formula those are **camphor** and **menthol**. The eight herbs and borneol are **inactive** ingredients on the US label.
- Before selling: the maker and the US labeler need FDA establishment registration; the product needs a drug listing (NDC); the box and each pouch need the Drug Facts label, net quantity, the US distributor's name and address, "Made in China", lot number and expiry date.
- The Chinese filing (贵州健字号) is not valid in the US and never appears as a claim.
- **Open with the supplier:** exact camphor, menthol and borneol percentages, full ingredient list with amounts, certificate of analysis, stability data, FDA registration status. Until then, `{camphor_pct}` and `{menthol_pct}` stay placeholders and the Drug Facts panel stays a placeholder box.

## The claim we make

> For the temporary relief of minor aches and pains of muscles and joints.

Allowed around it: "temporary relief of minor back aches", "cool then warm", "worn up to 24 hours", "no heat needed", "eleven botanicals", the heritage facts in docs/09, what people feel (the cool of menthol, the warmth after).

## Never, anywhere on the page or in alt text

- cure, heal (as a verb about the product), fix, repair, rebuild, reverse, restore, permanent, "never again", detox
- a disease as a target: sciatica, arthritis, osteoarthritis, herniated or slipped disc, stenosis, fibromyalgia, neuropathy
- "FDA approved", "FDA cleared", "doctor approved", "clinically proven", "recommended by doctors"
- any statistic we cannot source ("9 out of 10", "95 percent feel relief")
- that Chinese elders never get back pain, that this is the exact ancient or imperial recipe, that emperors, millionaires or celebrities used it
- that grandmothers make each plaster by hand, or that the maker is "licensed", "GMP" or "FDA registered" before Zed has the documents
- that the "secret" is a hidden ingredient (we print all eleven), or that this exact formula is thousands of years old (the tradition is believed to be; say so)
- an invented doctor or narrator who "discovered" or "rebuilt" the formula. The hero of the story (step 6, all nine acts, since v9) is the real founder, told in the third person, unnamed, with no medical title and only the facts Zed gave (docs/09); his name, his portrait and his own words stay off until they are real (`toggles.narrator`). The journey may be acted by a labelled model (Dramatization · Model, plus the disclosure line); a model is never dressed or captioned as a doctor, and an AI face never stands in as a physician. Zed asked twice for a doctor as the hero (10 Dec 2026); a doctor appears only with a real name and a real licence. **The doctor version of step 6 is built as a SAMPLE** (Zed, 10 Dec 2026, docs/14): behind `toggles.doctor` (off), every fact a [bracketed] placeholder and eleven AI stand-in photos (v9) with SAMPLE burned into the pixels, made only so Zed can show the real doctor the finished chapter. The stand-ins never reach the live page, the published store or an ad: since v7 they show only on the unpublished preview theme (`tcm_preview` reads `theme.role`; publishing switches them off, and a test checks it); the store shows the doctor only once a real, licensed doctor has filled every field and chosen eleven real photos. A doctor on the page is an expert endorsement: his own words and real experience, his connection disclosed, and no claim the brand could not make itself (FTC Endorsement Guides, 16 CFR Part 255; docs/14 A6)
- a painted figure presented as a real person: the classical paintings in steps 6 to 8 (v5) are tagged Illustration, never named, never quoted and never called a healer, doctor or customer of ours
- a classical quote that the source does not say, or a herb fact without its source: every Neijing line, saying, date and herb fact on the page is in docs/09 with its source, and herbs are never said to do anything in this plaster
- invented reviews, ratings, review counts, doctors, testimonials, before/after photos; AI people presented as real customers
- reviews of another product or listing shown as ours: reviews copied from Tmall, 1688, Amazon or any other shop, even of the same formula, are fake reviews under the FTC rule (16 CFR Part 465, in force 21 Oct 2024). v6 (Zed: "take them from Tmall and 1688") builds a SAMPLE review layout instead (step 18, bracketed fields, review build only). A translated review of the same formula from the same factory sold in China may appear only if it is real, says it is translated, names the platform, shop and date, says it is about the Chinese product, and a lawyer has signed off
- "FDA approved", "FDA certified", "FDA registered" as a badge, or the FDA logo. Step 12's paperwork panel (v6, `toggles.certificates`) may say "Listed as an over-the-counter drug" with the real NDC and "Made in a registered drug facility" with the real FEI, always with the line "FDA registration and listing are not FDA approval" (21 CFR 207.77). GMP and lab lines only with the certificate or report in hand
- a price, a "free" or a struck price that is not true: "get 1 free" and "as single boxes $78" are true only while a single box sells at its regular $39 (FTC 16 CFR 251 and 233). The bigger pack is never called "best value" while it costs more a plaster
- fake scarcity or urgency: countdowns, resetting deadlines, invented "only X left", "selling out", "price goes up tonight". Steps 16 and 17 use only a real shipping cutoff, a real end date, real Shopify inventory or a true restock time (docs/02)
- telling people to stop or skip their medicine or their doctor
- em dashes and en dashes (house style)

The honest negatives are allowed and wanted ("Relief is temporary", "This will not change your spine", "We can't promise that, and we won't").

## Required on the page

- The red-flag line in steps 10 (honest limit), 14 (usage) and 19 (FAQ).
- The use line in the footer and under the buy box.
- "Model" on any photo of a person who is not a verified customer. "Dramatization" on any acted story.
- Any payment or free product given to a reviewer or practitioner disclosed next to their words.

## Safety words (draft, replace with the final label)

Do not use on wounds or damaged, broken or irritated skin. Do not use with a heating pad. Do not bandage tightly. Avoid contact with the eyes. Stop use and get medical help right away if you have pain, swelling or blistering where it was applied. Stop use and ask a doctor if redness or irritation develops, or if pain gets worse or lasts more than 7 days. Ask a doctor before use if pregnant or breastfeeding, or for children under 12. Keep out of reach of children.

Why these lines matter: on 13 Sep 2012 the FDA warned about rare cases of serious (first- to third-degree) chemical burns where OTC muscle and joint pain relievers containing menthol, methyl salicylate or capsaicin were applied, and advised anyone with pain, swelling or blistering of the skin there to stop using the product and seek medical attention immediately. "Do not use with a heating pad" and "do not bandage tightly" are standard external-analgesic label warnings; keep them visible. Source: FDA Drug Safety Communication, 13 Sep 2012 (copy at drugs.com).

## Persona-specific limits (from docs/07)

The research behind the persona is about sciatica: nerve pain down the leg, often from a disc. This plaster is not for that, and the page never says it is. It speaks to their **situations** (sitting, driving, nights, flare days, tired of pills) and stays inside the claim above.

## Platform notes

- Meta and Google: no before/after bodies, no "you" + health condition phrasing in ads ("Do you have back pain?" in ads can be rejected), no implied knowledge of a condition. The page can use the persona pill; ads should phrase it as a situation.
- Shopify: native checkout only.

## v8 rules (10 Dec 2026): the name, the offer, the gifts and the samples

- **The name.** The product is a **gāoyào (膏药), the Chinese herbal plaster**; "patch" is only for other products ("a
  drugstore patch"). The comparison in step 9 compares what can be checked: layers, the eleven botanicals, the size,
  the wear time on each label ("8 to 12 hours" is what common drugstore patch labels say; no brand is named). It never
  says the plaster reaches deeper, works faster or works better than another product: that would need tests we do not
  have.
- **The doctor explains, as tradition.** "In Miao and Chinese medicine, X is used to…" is fine; "X does Y in this
  plaster" is not. Camphor and menthol are the US actives; the claim stays the label claim.
- **Relief, never cure.** Zed asked for "cure" and "fully cured" (10 Dec 2026). A cure claim turns an OTC external
  analgesic into an unapproved new drug (FD&C Act 201(g), 505) and is a deceptive claim to the FTC; Meta, TikTok and
  Google reject it. The emotional arc stays: the pain, the first night, the life back, in relief language.
- **"Free" and "worth".** Buy N Get N Free is true only while a single box sells at the regular $39 (16 CFR 251). A
  gift's "worth $X" is shown only once Norolax really sells that gift at $X; until then the values are
  `needs_confirmation` and the kit stays off the live store (16 CFR 233). The mystery gift states its minimum value and
  always ships; it is never empty, never a sample of the plaster.
- **No "most popular" or "best value"** without sales data or a lower unit price: the cards say "Recommended" and
  "Most gifts".
- **Samples.** The SAMPLE reviews, the SAMPLE rating line, the SAMPLE certificate pictures (AI stand-ins) and the
  SAMPLE doctor are design mock-ups: they render only in the review builds and on the unpublished preview theme
  (`tcm_preview`), stamped SAMPLE in the pixels, and never reach the live store. Reviews copied from Amazon, Taobao or
  any other listing never appear as Norolax reviews (16 CFR 465.2: review hijacking); no Trustpilot name, logo or
  colours (it would suggest a verification that did not happen).
