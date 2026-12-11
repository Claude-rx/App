# 13 · Copy edit pass (proposals for Zed; most applied in copy v2)

Written 8 Dec 2026, after the page was wired to the live Shopify product (Norolax Contour Patches, restructured to
two patch styles × 1, 2 or 3 book boxes of 10). Method: the Seven Sweeps (clarity, voice, so what, prove it,
specificity, emotion, zero risk), then an expert panel. Rules kept: no new claims, no em or en dashes, compliance per
docs/08, the voice of docs/04.

## v11, a shorter sales page: the story becomes a recap, more benefits, emotion and proof (11 Dec 2026)

**What Zed asked:** "the sales page need to be shorter it's too long with alot of repeat elements in the story page.
The funnel will be story page > sales page > checkout page. But we need to keep the structure of the sales page just
make less story just a short recap and more benefit and emotion and social proof like now."

**The funnel.** Ad → **story page** (docs/16, the whole journey, unchanged) → **sales page** (this page) → checkout.
A visitor reaches the sales page having just read the story, so the sales page no longer retells it: it recaps it in
four pictures and spends the space on what the plaster gives back, how it feels, and proof. The 20 steps, their order,
the two calls to action, the offer and every SAMPLE rule are unchanged.

**Measured** (live page, built prototype, same machine; `scratchpad` measure script, every section):

| Build | Width | v10 | v11 | Change |
| --- | --- | --- | --- | --- |
| Live page | 390 | 46,011 px · 51.1 screens · 3,676 words | **27,980 px · 31.1 screens · 2,720 words** | **−39%** height, −26% words |
| Live page | 1440 | 31,198 px | **22,599 px** | **−28%** |
| Review build (all SAMPLEs on) | 390 | 63,515 px | **38,520 px · 42.8 screens** | **−39%** |
| Review build (all SAMPLEs on) | 1440 | 41,932 px | **31,970 px** | **−24%** |

The story page is unchanged (28,583 px at 390). Tests now hold the length: the live page at 390 must stay at or under
30,000 px and the review build at or under 42,000 px (`tools/test_page.mjs`, "short page (v11)").

**What changed, step by step.**
- **Step 6, the problem, in one screen:** "痛 THE ACHE", **"Your back has run your day *long enough.*"** (was "How long
  has your back been running your day?"), the back plate, the four moments (morning, drive, grandkids, night) and
  "AND WHAT IT TAKES FROM YOU" with five short lines. The lede about the deep muscles moved to the story page.
- **Step 7, the root problem, short:** "根 THE ROOT PROBLEM", **"Why it keeps *coming back.*"**, "It is a circle.
  Every morning it starts again." The loop of four drawings stays (tight, stiff, guarded, stuck). Then the old saying
  once, 通则不痛 / 痛则不通, and one line: "**That is the root problem:** one spot, tight and tired, all day long.
  Whatever helps has to stay on that spot all day too." **Out of the sales page** (all still on the story page): the
  channel lede and points (整体, 经络), the stream blocked and flowing, the channel chart ("What the old doctors saw"),
  and "Why does the ache keep winning?" (the story's "Why the usual answers cannot reach it").
- **Step 8, the root solution as a recap, then proof:**
  - 8a, the plaster in three points (unchanged words).
  - **8b, the story in four pictures (new, replaces the gathering, the making and the history):** "From the mountain
    *to your back.*" 山 THE MOUNTAIN · "Eleven botanicals from the Miao mountains. Some take years to reach." 传 HANDED
    DOWN · "Master to apprentice, never written down." 膏 COOKED · "A black paste from an iron wok, warmed by the fire
    before every use." 今 NOW, READY TO WEAR · "The same eleven in one thick layer. Peel, press, up to 24 hours." Same
    pictures as before (Dramatization · Model; Illustration; Illustration; product). Two by two on phones. It replaces
    three blocks that are now on the story page only: how the eleven are gathered ("Some of the eleven take years to
    reach", the three that cannot be hurried), how a gāoyào was always made, and the history ("Older than any pill in
    your cabinet": 3,000+, 2,000+, 1864, 2008; the gallery's history slide keeps it in the first screen).
  - **8c, the eleven:** **"Eleven botanicals. *Nothing hidden.*"** with the lede "The secret was never one rare herb.
    It is all eleven, kept together, and every one is on the box." One compact list (dot, name, Chinese, use as
    tradition), three columns on desktop; the US label note kept word for word.
  - 8d, 外治, why the outside way works: three points, unchanged.
  - **8e, who brought it home, in short.** The founder: **"The man who *carried it across.*"** and three lines: "Born
    in China. A life in California." · "Went back to learn from the Miao masters of Guizhou." · "Found the maker who
    still keeps all eleven whole." The doctor (SAMPLE): **"The doctor who *brought it home.*"** and two lines (his years
    in his city; "Learned the old outside way from the Miao masters of Guizhou."), his quote, byline and licence. His
    age and his trip are on the story page only.
  - Proof stays in the same three places: testimonials after 8a's plaster, the doctors wall and video reviews after
    the hero, customer photos in step 18. **On phones each proof row is a swipe row** (next card peeking, Previous and
    Next buttons, "2 / 6" counter), so six cards take the height of one.
- **Step 9, not a patch, without the history:** "**Not your fault.** You reached for the bottle in the cabinet, like
  everyone. Nobody told you about the other way." now opens the step (it closed the old "what you tried" block). The
  gāoyào facts: 11 · **Thick** (a herbal layer you can see) · 17 × 25 cm · Up to 24 h. The table title is **"Relief
  you wear, *not swallow.*"** Out: the lede "From across the room, a gāoyào and a drugstore patch look alike…" and the
  five "Everything else you tried was aimed somewhere else" cards (pills, heating pad, drugstore patches, stretches,
  chiropractor and massage): the table right below already compares pills, the heating pad and drugstore patches, and
  the story page tells why the usual answers cannot reach the ache.
- **Step 10, benefits and emotion first (new block):** **"What one plaster *gives you back.*"**, six benefits, each with
  a photo (Model): "Right on the ache." · "All day. All night." · "Under whatever you wear." · "Nothing to swallow." ·
  "You feel it working." · "Easy to put on.", each with one short line (in docs/03). It replaces "The whole secret, in
  one plaster" (11 · 1 · 17 × 25 · 24 h, said in step 9) and the "One plaster, under whatever you wear" strip. The layer
  diagram, the label line and the honest limit stay. The red-flag line stays.
- **Step 11:** the six before/after pairs are a swipe row on phones and tablets, three across from 1024 px.
- **Step 12:** on phones the paperwork list is compact rows (icon, title, line); the SAMPLE documents are a swipe row.
- **Step 14:** the day strip is out (said in step 10); on phones each how-to step is a row (photo beside the words);
  on desktop the two shapes are side-by-side cards. The red-flag line stays.
- **Step 18 (SAMPLE):** the wall shows four reviews and **"Show all 12 reviews"**; the count reads "Showing 4 of 12
  reviews"; the button opens the rest and moves focus to the fifth; any filter shows all.
- **The gallery's story slide** now uses the recap's line: "A black paste from an iron wok, warmed by the fire before
  every use." (`npm run slides`).

**Out of the code:** 15.9 KB of CSS for blocks that no longer exist (the acts, the river, the chart, the tried cards,
the day strip, the timeline); the page CSS is now 112.8 KB raw (was 128.7 KB). Three images and three sizes left the sales page and
the theme: `nx-herbs-flatlay`, `obj-massage-table`, `obj-mat`, and the 480 px sizes of the three cooling herbs (the
compact list uses the 240 px dots); the story page still uses every other picture that left the sales page (docs/10).

**What was not done, and why.**
- **No step removed or merged.** The 20 steps are Zed's structure; v11 shortens inside each step.
- **The story itself** is not cut: it lives whole on the story page, which the funnel now sends every visitor through
  first. A visitor who lands on the sales page directly still gets the recap in step 8.
- **No new claims.** Every new line restates something already on the page or the story page (the eleven, the 24
  hours, nothing to swallow, cool then warm, the two shapes, the helping hand).

## v10, problem to root solution, the story page, offer v4, proof in three places, one small SAMPLE badge (11 Dec 2026)

**What Zed asked** (in order): "Why we have this? … I think no need to have it" (the story index under step 6); "for
this section where we talk about the root problem, we must have images, we must have animations… GIF, videos, not too
much text. In the whole page, we need to have more images, big titles, bullet points… people they don't read, and make
the copywriting more persuasive"; "more images with the Chinese traditional medicine style"; "add a prelander as an
advertorial, focusing on the whole story… and then the story page take to the sales page. And the sales page can be
directly problem, root problem, solution, root solution… the transition from the traditional way to the new plaster…
with the doctor authority, reviews"; "always use our 100% product with the exact shape… super realistic"; before and
after "very small, so no need the text, just show before and after… quick bullet point"; "Buy one, get one free… buy
3, get 2 free… buy 5, get 3 free… show them in images the quantity… and which one is free… the second offer, a gift
like an ebook; the last offer, an ebook plus the mystery gift"; reviews "in different parts of the page… after the
introduction of the product, also after the authority figure… at least 3 times… testimonial, video reviews, and the
real Amazon or Trustpilot style"; "used by hundreds of doctors in USA… different doctor images… super realistic. Put a
sample on that… just put a small title… a small element with sample on it. For all the disclaimers, use the same thing."

**What changed.**
- **The story page (new, docs/16).** The whole journey, Act 0 to home, is now an advertorial: `site/story.html`
  (Shopify: a page with the template `page.tcm-story`), told in the founder's voice in the third person (the doctor
  version is a SAMPLE), every button to the sales page. Ads land there; the sales page starts at the problem.
- **Step 6 is the problem and the root problem only.** The story index is gone (and with it the nine acts on this
  page). Act 0, the ache, word for word; Act 1, why it keeps coming back: **the circle is a loop of four drawings**
  (tight, stiff, guarded, stuck) that plays while on screen, the step in the list lighting with its picture; a tap on
  a step shows its picture; no autoplay with reduced motion. The lede now says where, then hands over to the four
  moments: "It lives in one place: **the deep muscles of your lower back.** Then it starts making your decisions for
  you." (the sentence on sitting, lifting and standing is the circle's first step).
- **Step 7, the old saying as pictures (Illustration):** the same mountain stream blocked (不通) and flowing (通), and
  a classical channel chart; 通则不痛, 痛则不通. The lede is one line and three points: "Qi and blood move along
  channels (经络). Several run down your back." · "Moving freely: nothing hurts." · "Stopped: the ache settles in one spot."
- **Step 8, solution to root solution, then authority, then proof:**
  - 8a, the plaster in three points: "Eleven botanicals in one thick herbal layer on soft indigo cloth." · "Right where
    it aches, worn for up to 24 hours." · "Nothing to swallow. Nothing to plug in."
  - **8a+, testimonials (SAMPLE):** three cards, photo, five stars, a one-line quote, three short points, name, age
    and city, "Verified buyer". Swipe row on phones.
  - 8b, the eleven botanicals; how the eleven are gathered (three that cannot be hurried).
  - **8d, from the mountain to your back (new):** how a gāoyào was always made, in three pictures (gathered, weighed,
    cooked into a black paste over a fire), then "Now · ready to wear". Then the history.
  - 8c, why the outside way works; 8e, who brought it home (the founder live, the doctor as SAMPLE).
  - **8e+, the doctors wall (SAMPLE):** "Used by [N] doctors in the USA.", eight doctors (MD, DO, DC, DPT), each with
    name, specialty and city in brackets. Never "approved", "endorsed" or "certified".
  - **8e++, video reviews (SAMPLE):** three vertical clips (5 s, muted, looped), play while on screen, pause when they
    leave or on a tap; never by themselves with reduced motion. Moved here from step 18.
- **Step 11, big pairs, no words on the pictures:** six before/after pairs, three bullets under each (what hurt, the
  plaster, the change). On phones one big frame flips Before / After. Models, labelled; not customer results.
- **Step 12:** the paperwork keeps one small SAMPLE badge per document (the rotated sash and the second tag are gone).
- **Step 13, next Tuesday as four points:** "The drive without counting exits." · "A grandchild on your hip." · "Dinner
  to the last bite." · "A night that runs all the way to morning, not to 2:30." Then "You, back to being you."
- **Step 15, the promise in three steps:** 1 · Wear it, through real days and real nights; 2 · Not helping? Write to us
  within {guarantee_days} days; 3 · Your money back, a full refund. The terms line in small type. Same promise, same
  words, terms still to confirm.
- **Offer v4 (steps 5, 16, sticky bar, carousel slide):** Buy 1 Get 1 (2 boxes, $39), **Buy 3 Get 2 (5 boxes, $117,
  recommended, default)**, Buy 5 Get 3 (8 boxes, $195); each card shows its boxes with the free ones marked
  (`nx-pack-2`, `nx-pack-5`, `nx-pack-8`). **The gift ladder:** a meter that fills as the pack grows: the ebook with 5
  boxes, the ebook and the Mystery gift with 8 (behind `welcome_kit`, off until both gifts exist). No "worth" value
  until Norolax sells each gift at that price.
- **Step 18:** customer photos (SAMPLE, four) between the summary and the filters; the video slots moved to 8e++.
- **Bigger titles everywhere:** section titles 38 px on phones (was 36), 52 / 60 / 66 px at 768 / 1024 / 1280 (was
  48 / 56 / 60). Long ledes cut into bold-led points (`.keys`).
- **One small SAMPLE badge, everywhere.** In the pixels: `tools/stamp_sample.py` now burns one small pill (deep indigo,
  gold rule, SAMPLE) in the bottom right corner; every stand-in was re-stamped from its raw (no more diagonal
  watermark or band). On the page: the review stamp, the photo tag, the document stamp and the gallery tag share the
  same look (deep indigo, dashed gold, small capitals, upright). A test holds them to it. The SAMPLE reviews slide of
  the gallery carries the same badge (its corner sash is gone; `npm run slides`).
- **SAMPLE styles load only where samples show:** `site/samples.css` (prototype review builds) and
  `assets/tcm-preview.css` (the unpublished preview theme only), so the live page carries none of their weight.
- **The photos, realistic and in the real shape (Zed: "always use our 100% product with the exact shape every time…
  make sure the images are super realistic").** Every photo was audited against the real plaster: 34 were remade.
  Where the plaster shows, it is the real cut-out of the product composited at its real size with matched light, grain
  and a contact shadow (16 photos), or re-rendered from the real product photos (6). The shape in words, in every alt
  text: wide and rounded, with a dome at the top and bottom and a lobe at each end (25 × 17 cm). Fixed along the way:
  the couple (she now presses it onto his back), the bedside (he lies face down, it is just on), the doctor applying it
  (now seated beside the patient), the review box photo (one closed box, one open, two plasters), the gift pouch
  (closed, one real plaster beside it); the five before/after pairs share one room and its props, before and after.
  Every SAMPLE photo is re-stamped with the small badge. The knee photo is off the page (step 14 and the gallery): the
  leg looked wrong; step 14 now shows one photo per shape. All alt texts follow the new pictures.

**What was not done, and why.**
- **The plaster on the afters.** None of the five before/after afters shows the plaster: every version that showed it
  was refused by the image model. It is under the clothes or the duvet; the alt texts no longer say it shows.
- **Pixel-perfect shapes everywhere.** Six re-rendered photos (peel, back, nurse, cafe, kitchen and the two shapes on rice
  paper) are close to the real shape, not the cut-out itself; a few composites have small fill smudges
  (BUILD.md lists them). Real photography of the real plaster replaces them all (docs/06 shot list).
- **A filmed or AI video for the root problem.** The loop of four drawings does the job of the GIF; the AI clips made
  for Act 1 were lost before they could be checked. A real video can replace the loop later without layout changes.
- **"Approved by hundreds of doctors."** Never "approved" (docs/08). The wall says "Used by [N] doctors in the USA",
  and [N] stays in brackets until it is a real, countable number of named, licensed people who agreed in writing.
  Note: the wall counts chiropractors (DC) and physical therapists (DPT); the real copy should say "doctors,
  chiropractors and physical therapists", or count licensed physicians only.
- **Real names for the platforms.** The review wall is "Amazon or Trustpilot style" in layout only: no logo, colour or
  name of either (never impersonate another brand).
- **Lower price per plaster on bigger packs.** At these prices one plaster costs $1.95 (2 boxes), $2.34 (5) and $2.44
  (8): the bigger packs cost more per plaster. The page never claims otherwise; Zed to decide (BUILD.md, question b).
- **Any SAMPLE on the live store.** Testimonials, doctors, videos and customer photos show on review builds and the
  unpublished preview theme only, stamped SAMPLE, until real ones exist (docs/15).

**Found in the live check (11 Dec 2026, fixed the same day).** The step 16 deal lines ("**Buy 1, get 1 free.** Two
boxes, twenty plasters.") broke one word per line, in every build at every width: the list was a two-column grid (tick,
text), and a grid turns the bold deal and the words after it into separate items, so the words fell into the 22 px
tick column. The tick is now placed on its own and the line stays one line of text (two at 390 px). No words changed.
A new test fails if any text in a grid or flex row is squeezed narrower than 80 px (`tools/test_page.mjs`).

## v9, the whole story in step 6, in nine acts (10 Dec 2026)

**What Zed asked** (in order): "the whole story from Act 0 to the final act must be explained not as a small part,
but shown in the 6th page with images, and the whole travel and whole story"; "make sure that the [doctor] is always
holding the right shape of the product"; "explain more the root problem and more the root solution. Then introduce
the travel, the whole story, and show how it's hard to get the ingredients, and then introduce the shift from the
traditional way to make the same secret recipe as a modern [plaster]"; "focus more on the storytelling… the root
problem, the root solution, how hard to get this ingredient, and how it's made by thousands of years, and how the
secret is finally discovered by the doctors, making it as a modern plaster. They need to feel the whole heritage and
the whole story."

**What changed.**
- **Step 6 is the whole story, in nine acts, each with a picture.** A story index under the step (THE WHOLE STORY ·
  来龙去脉) links every act; the header's "The secret" now opens it, the footer's "The Miao" opens act 3.
  - **Act 0 · 痛 The ache:** the v8 problem, word for word (the anatomical plate, the four moments, what it takes from you).
  - **Act 1 · 根 The root problem (new):** "Why it keeps coming back." The ache feeds itself in a circle: tight, stiff,
    guarded, stuck. "That is the root problem: one spot, tight and tired, all day long. Whatever helps has to stay on
    that spot all day too." Then the hero's own ache: the founder in California with a pill bottle (live), or the
    doctor's back at 40 (SAMPLE).
  - **Act 2 · 问 The question:** where the hero comes from; the doctor's family kitchen and the elders of eighty; "What
    did they know that we had forgotten?"
  - **Act 3 · 通 The root solution (more):** the Miao outside way, then how it meets the root: many herbs together (a
    gāoyào), right on the spot, left on for hours; Wu Shiji's 外治之理即内治之理 (1864); "One spot, all day. The root
    solution for the root problem."
  - **Act 4 · 路 The journey (the whole travel):** the flight over the karst mountains (new photo, no person), the map,
    the village steps and the master.
  - **Act 5 · 山 The mountain (how hard the herbs are to reach):** a new photo of the old way of gathering, on foot up
    the mountain, then the three rare herbs (moved from 8e). The doctor version adds what the masters showed him: the
    eleven botanicals, kept together.
  - **Act 6 · 传 Three thousand years:** master to apprentice (moved from 8f, the lede now opens on "Miao medicine is
    believed to reach back three thousand years, passed from master to apprentice"), what the master teaches, then
    the history (moved from 8g).
  - **Act 7 · 新 The shift (new):** "The same eleven botanicals. A new way to wear them." The old paste and the modern
    plaster side by side (new photo), the maker in Qiandongnan, the old way made new.
  - **Final act · 家 Home:** home again with the old way in his hands; the signature (real only); 古方新制, "The old
    formula, newly made. Ancestral ingredients. Modern medicine."
- **Step 8 is shorter:** the plaster itself ("A gāoyào: the old outside way, made to wear."), the eleven botanicals in
  the brand's own voice in both versions, why the outside way works. The hero, the mountain, the master and the history
  moved to step 6.
- **The doctor** has eleven photos (new: `roots`, the family kitchen; `home`), in story order; the theme editor's
  pickers are numbered 1 to 11 with the crop each needs; the Shopify settings moved from `tcm-08` to `tcm-06`; docs/14
  A2, A3 and A5 rewritten act by act.
- **The real shape, every time.** Every photo that shows the plaster shows its real shape: wide and rounded, with a
  dome at the top and bottom and a round lobe at each end. Re-made: `nx-use-peel`, `fd-home`, `fd-handover`, `sample-dr-hold`,
  `sample-dr-herbs`, `sample-dr-apply`, `sample-rv-3`, `sample-rv-5`; new: `st-then-now`, `sample-dr-home`. New photos
  without the plaster: `st-flight`, `st-gather`, `sample-dr-roots`.

**What was not done, and why.**
- **"Discovered by the doctors" as invention.** The doctor finds the secret and brings it home; he never invents it
  (docs/08). The maker in Qiandongnan makes the plaster.
- **Our herbs as wild-gathered.** Act 5 shows "the old way of gathering"; nothing says ours are picked wild.
- **"Thousands of years" as a fact.** Said as "believed to reach back three thousand years", as the sources allow
  (docs/09).

## v8, the root problem, the plaster as the root solution, the Chinese-American doctor, the Welcome Offer, realistic samples (10 Dec 2026)

**What Zed asked** (one afternoon, in order): the doctor must be Chinese ("originally from China, but born and grew in
California… at 40… low back pain and joint issues… noticing how old people in China… stay in a good shape… flew to
China to discover the whole secret"); "this offer is not that good… more gifts, mystery gifts, buy one get one free";
"we don't have any certification… even as a sample… and we also don't have any reviews… with the images"; "the problem
doesn't need to show a Chinese suffering… show the root problem directly, why the other products cannot manage… the
root solution… with our product and explain with the doctor, with these ingredients"; "we can call it a plaster… a
different name… raise the perceived value"; reviews "like Trustpilot… with realistic images… from Amazon or Taobao";
"certification… with Kie AI… put a sample on them"; "more human, more social proof… feel the emotion… more persuasive…
more aggressive… higher perceived value… better offer"; and the IM8 Christmas page as the model for the offer.

**What changed.**
- **Steps 6 to 10, the story.** Step 6 shows the root problem itself: an anatomical plate of the lower back with the
  ache glowing where it sits (`pb-back`, Illustration), the four moments in the buyer's words, and what the ache takes
  from you (the plans you cancel, the grandkids you cannot lift, feeling old before your time). Step 7: the old
  Chinese view (通则不痛 痛则不通) and why a pill, a heating pad and a thin drugstore patch cannot stay on the spot (a pill
  takes the long way round and wears off; a heating pad stops when you unplug it; a drugstore patch is one or two
  actives in a thin film, typically worn 8 to 12 hours per its label, no brand named). Step 8 opens with the plaster
  itself as the answer, then the hero (the founder on the live page; the SAMPLE doctor in the review builds and on the
  preview theme), then the eleven botanicals with a tradition line each (moved here from step 10), the three rare
  ones, master to apprentice, the history, and why the outside way works. Step 9 is "Not a patch. A gāoyào.": a
  cross-section of a drugstore patch beside the 24-Hour Herb Layer, what is inside one plaster and the refreshed
  table. Step 10: then and now, the layer, the label line, the honest limit and the red-flag line. Step 11's five
  pairs became short micro-stories; step 13 is future pacing.
- **The doctor, Chinese-American** (docs/14 rewritten): family from China, born and raised in California, his own back
  then his knees at 40, the elders of eighty on the hill steps, the flight to Guizhou, the master, the maker. Two new
  facts (`doctor_roots`, `doctor_age`), nine photos (new: `elders`, his own ache in the clinic, `herbs`), the Shopify
  guard needs all nine. All new stand-ins are AI, stamped SAMPLE in the pixels, preview only.
- **The name.** Our product is a gāoyào (膏药), the Chinese herbal plaster; "patch" is only for other products.
- **The Welcome Offer** (IM8's buy box, rebuilt in our brand): Buy 1 Get 1 Free (2 boxes, $39), Buy 2 Get 2 Free (4
  boxes, $78, Recommended, default), Buy 3 Get 3 Free (6 boxes, $117); every card shows the deal, +N free, boxes and
  plasters, Save 50%, the struck single-box price, $1.95 a day and its gifts. The free **Welcome Kit**: The 24-Hour
  Back Guide, an indigo travel pouch, a jade gua sha stone, and a mystery gift with six boxes; the tiles light up for
  the chosen pack, "worth up to $97". The button says "Claim my offer"; four checks sit under it; a text-only offer bar
  tops the page; step 16 is the value stack ("if you bought it separately"). The rating line in the buy box is a
  SAMPLE (review builds and preview theme only).
- **The paperwork and the reviews, SAMPLE.** Step 12: four certificate pictures (GMP, ISO, lab report, NDC listing),
  AI stand-ins stamped SAMPLE, no real logos, every number in [brackets], opening full size; the 21 CFR 207.77 line
  stays. Step 18: a review wall in our colours (4.8 summary, star bars, filters, eight big photo reviews, three text
  reviews and a pull quote, an honest 3-star, three video slots). Step 19: 18 answers, "Isn't this just another
  patch?" first.

**What was not done, and why.**
- **"Cure", "fully cured".** Never: a cure claim makes an OTC external analgesic an unapproved new drug and a
  deceptive claim; ad platforms reject it (docs/08 v8). The emotional arc is written in relief language.
- **Reviews from Amazon or Taobao.** Reviews of other listings shown as ours are review hijacking (16 CFR 465.2), and
  Taobao needs a login this kit may not use. The sample reviews are written as mock-ups and stay off the live store;
  real ones come from the review app (docs/15).
- **Trustpilot's look.** The layout borrows the pattern (big stars, summary bars, photo cards), not the name, logo or
  green: it would suggest a verification that never happened.
- **"Most popular", "best value".** No sales data, and every pack is $1.95 a plaster: the flags say Recommended and
  Most gifts.
- **Gift values.** Each "worth" price must be a price Norolax really sells that gift at (16 CFR 233); until then the
  kit stays off the live store (`show_welcome_kit`, off).

**For Zed to decide.** The store's variants (2, 4 and 6 boxes at $39, $78, $117, the single box hidden at $39, the
metafields in BUILD.md); publishing the plaster product to the Online Store so the preview can show its own offer
(today the preview has to borrow the Crosswave product, which is why its cards said "1 kit $89"); real gift prices;
the mystery gift; which herb 五香血藤 is, confirmed with the maker (docs/14).

## v7, square gallery, the doctor on the preview theme, five more before/afters, people wearing it, video slots (10 Dec 2026)

**What Zed asked.** "Make the carousel sliders and also the thumbling square / Also, I didn't see any doctor." Then:
"We also need more before and after. We need more people testimonials showing how [this patch] changed their lives. We
need more social proof." Then: "Use kie AI to create more images with more before and after, more reviews images, more
people using it, more people satisfied about it."

| Part | Built | Rule kept |
| --- | --- | --- |
| Square gallery (step 1) | The main image is square at every width, and so is every thumbnail. Below 1024 px the thumbs are a row under the image. From 1024 px they are a rail of square thumbs beside it (a row would push step 4 below the fold), and the rail scrolls to keep the chosen thumb in view. Two more model frames: `nx-model-nurse`, `nx-model-couple` | Steps 1 to 5 still above the fold at 1280×800 and 1366×768 (step 4 starts at 641 px) |
| "I didn't see any doctor" | On the store preview the doctor was hidden by design: his guard needs real facts and photos. Now a **preview-only mode**: while the theme is unpublished (`theme.role` unpublished or development) and "Preview theme only: show the SAMPLE parts" is ticked (default), the SAMPLE doctor shows in 8f with his eight stand-ins, as frame 2 of the gallery (`sample-dr-hold`, right after the plaster in action), with the stamped paperwork in 12 and the SAMPLE review cards in 18 | On the live theme (`theme.role` main) not one SAMPLE part renders, whatever is ticked: the theme tests render it in six modes and find none. Publishing switches them off by itself. If Shopify ever stops exposing `theme.role`, the preview shows nothing: it fails safe |
| More before and after (step 11) | "Five more ordinary days." Five pairs, each the same model before and after: the desk (9:40, 15:10), the work truck (7:15, 18:30), the grandchild (10:00, 17:00), the commute (8:05, 19:20), the night (2:30, 2:30). Each card is one day, its before and after side by side; a strip on a phone or tablet, all five in view on a desktop. Every photo tagged Model; the caption "Illustrative scenes with models, not customer results. Relief is temporary and results vary." covers them | The scenes come from the buyer's own triggers (docs/07: sitting, work, family, driving, nights). The lines say what is in the picture and that the plaster is on, nothing more: no "pain gone", no number |
| More people using it (step 14) | "One plaster, under whatever you wear.": five model shots through a day: under scrubs before a shift (6:45), the neck shape at a desk (11:00), a fresh one at lunch (13:00), a helping hand at 19:00 (the spouse, docs/07), feet up at 21:00 | Tagged Model. `nx-model-stretch` (a kneeling stretch) is kept for ads and social only: the page promises no floor stretches |
| "People satisfied", testimonials (step 18) | Three **video slots** for buyers' own videos, SAMPLE: a 4:5 frame, [first name, last initial], [age, city], [Verified buyer, filmed with written consent], [patch]. Review build and preview theme only. Step 18 on Shopify now takes the review app's own block (Add block > Apps) and shows nothing on the live store until "Show step 18: real, verified reviews only" is ticked | **No AI customer, no AI review, no review photo of a model.** The Kie.ai people are models, tagged Model, in scenes; never in a review card. How to collect real reviews, videos and before/after stories, with consent and the incentive disclosed: docs/15 |

**Images (Kie.ai GPT Image 2.5, 10 Dec 2026).** 16 masters (1600 px, square) in `assets/photo/src/`, listed in
`photos.json` with `kind` model or dramatization. Each "after" was generated from its "before" as the reference, so
the same person appears in both. The plaster is matched from `nx-use-wear` (cloud shape, indigo flower cloth, white
Miao pattern, worn across the lower back; the neck shape is the trefoil). Checked one by one for the plaster's shape and
the same face across each pair.

**Port fix found before the live check (10 Dec 2026).** Step 11's cards hold two photos each. The Shopify port made
only a card's first photo editable; the second stayed hard-coded to the first card's "after" (the desk), so every card
showed the desk photo as its "after", and the second photo's file landed on its caption as a stray `src`. Fixed in
`tools/port_shopify.py`: a block can hold several photos (`image`, `image_2`, `img_asset_2`, `a_alt_2`), and the
template positions are taken before a caption's text is merged into one setting. The LiquidJS mock also gave an unset
photo picker `''`, which Liquid reads as true, so it drew every block photo empty (23 on the page, steps 8, 9, 11 and
14) where the store draws the theme file; an unset picker is now nil, as in Shopify. Two new theme tests: every step
shows the same pictures as the prototype, in order, with the same alt text (step 11: ten different photos); a `src` or
`alt` sits only on an image. Both fail on the old port.

## v6, the offer, the carousel, the paperwork and the reviews layout (10 Dec 2026)

**What Zed asked.** "make better offer with buy 1 get 1 free / buy 3 get 2 free / and more / use
/anthropic-skills:create-hormozi-offer / with image in the offer / also the caroussel slider explain the history on it
and the product explanation, and benefits, reviews, comparaison, story behind and offer (all in the caroussel slider)
(square image) / also make sure to raise the perceived value and show the brand is high quality / also add a section of
certification and FDA (sample) / also add the image of the product wearing white blues an holding the patch … / also add
reviews take them from Tmall and 1688 just design and put them with image (sample we will change them later)"

| Part | Built | Rule kept |
| --- | --- | --- |
| The offer (steps 5 and 16) | Two cards: **Buy 1, get 1 free** (2 book boxes, 20 plasters, $39, struck $78, $1.95 a plaster, "Lowest price a plaster", the default) and **Buy 3, get 2 free** (5 book boxes, 50 plasters, $117, struck $195, "Most plasters"). Each card shows its bundle photo with a +N FREE badge, the deal as the headline, "You save", the price a plaster; the value stack in 16 lists the free boxes | "Free" and the struck price are true only while a single box sells at its regular $39 (FTC 16 CFR 251, 233): the single box stays on sale, off the cards. No timer, no stock count |
| "And more" | The value stack in 16: the free boxes, the 90-Night Promise, free US shipping on every offer | No bonus that does not exist: gifts stay empty until Zed names a real one |
| The image in the offer | `nx-bundle-1` to `6`: composites of the book box on the same table (docs/06), not generated | Shows exactly the boxes in the pack |
| The carousel (step 1) | Seven square slides (1600 px) in the gallery: the plaster, the 24-hour herb layer, the history, the story behind it, the comparison, the reviews (SAMPLE), the offer. Arrows, swipe, keys, a counter, a scrolling strip. 11 frames live, 13 in the samples build | Words only from the page (tested); alt text = every word on the slide; the reviews slide never live; the offer slide hidden on Shopify until the variants match |
| Perceived value | The bundle photos, the struck single-box price and the price a plaster, the paperwork panel, the slides | Restraint: one cinnabar button, no starbursts, no "SALE" |
| Certification and FDA (step 12) | "The paperwork behind every box": four document cards (FDA drug listing · NDC, FDA facility registration · FEI, GMP, third-party lab per batch), every number [bracketed]; `toggles.certificates` off; SAMPLE stamps in the samples build only; the theme shows it only when no number is bracketed (`tcm_certs_ok`) | Never "FDA approved", never the FDA logo; the line "FDA registration and listing are not FDA approval (21 CFR 207.77)" |
| The doctor holding the patch | `sample-dr-hold` (Kie.ai): the stand-in doctor in a white coat ("white blues" read as a white coat) holding up one plaster, stamped SAMPLE. Photo 7 of 8 in the 8f doctor version (docs/14 A5) and the last frame of the samples-build gallery | An AI stand-in, never ported, never in an ad; the real doctor's own photo replaces it |
| Reviews (step 18) | A SAMPLE layout: a rating summary ([4.x], [number] verified reviews, every star level shown), six cards with a product photo and every field [bracketed] ([First name, last initial], [City, State], [the review in their words]), one "Translated from Chinese" card format; `npm run build:preview-samples` only | **Not copied from Tmall or 1688**, see below |

**Why no review was taken from Tmall or 1688.** 1688 refused automated access ("Unauthorized Access"), and a refusal
is not worked around. More to the point, a review of another listing shown as a Norolax review is a fake review under
the FTC rule (16 CFR Part 465, in force 21 Oct 2024; civil penalties per violation), even if it is marked "sample" in a
draft that later ships. The honest routes: (1) collect real Norolax reviews and switch on `toggles.reviews_wall`; (2) if
the same formula from the same factory is sold in China, show real reviews of it, translated, each saying "Translated
from Chinese", the platform, the shop and the date, and that it is about the Chinese product, after a lawyer signs off.
The translated card in the sample layout is built for route 2.

**The per-plaster problem.** Buy 1 Get 1 is $1.95 a plaster; Buy 3 Get 2 is $2.34. The bigger pack costs more per
plaster, so its card cannot say "best value" (it says "Most plasters"), and a careful buyer will notice. Options for
Zed: **Buy 3 Get 3 Free** (6 boxes, 60 plasters, $117, $1.95: ties Buy 1 Get 1, most plasters) or **Buy 2 Get 3 Free**
(5 boxes, $78, $1.56: the real best value). Either is one edit in `config/page.config.json` plus `npm run slides`.

**The Hormozi offer skill.** `/anthropic-skills:create-hormozi-offer` can only be started by Zed (it is not callable by
Claude). The offer above follows the page's rules (real prices, true "free", no fake urgency); run the skill and send
the result, and it goes in the same way.

**Shopify.** The store still sells 1 / 2 / 3 book boxes at $39 / $69 / $89. The cards on the theme read the variants and
their metafields (`boxes`, `free_boxes`, `deal`, `hide_card`), so they show the store's real offer until Zed approves
the variant change in BUILD.md; the offer slide, whose prices are in the picture, stays hidden until then. With three cards in a row (the store today), the photo sits on top of each card at desktop width so the headline keeps the card's width.

## 8f, the doctor as the hero, built as a sample (10 Dec 2026)

**What Zed asked.** "For the doctor, it's mandatory to create a whole persona around the doctor, to make it as a
public, as an authority figure, to be the hero of the story… make it as a sample. At the end, I can give you the real
doctor with the real name… so I can show to the real doctor, and he can take the same content… I need the exact how
the image they're gonna be, the whole story, how it's gonna be, and everything."

**What changed from before.** Twice earlier Zed asked for a doctor and Claude kept the founder, because an invented
doctor on the live page is a fake endorsement. This time the doctor is a **sample for a real doctor to take over**,
not a doctor on the page, so it is built in full and kept off the live page:

| Part | Built |
| --- | --- |
| The chapter | 8f either/or: the founder while `toggles.doctor` is off (the live page, unchanged), the doctor when it is on. Headline "A doctor went looking for the secret.", the opening line, the hero photo with a Miao master, five photo stops (the clinic, the question, Guizhou, Qiandongnan, the new way), the shared "old way, made new" turn, his signature (portrait, own words, name and credential, licence, city) and a note with his disclosure and where the photos come from |
| His public persona | docs/14 A7, asked again by Zed the same day: one-line positioning, the bio in three lengths, his story in full (seven beats, about 330 words), how he sounds, how he looks, where he appears (email, box letter, ads, his own accounts, each with its rule), four extra shots for the persona (headshot, ad still, 9:16 video, trip B-roll) and a 60-second video script. Three more facts for the bios only: education, practice, role. All sample wording for him to rewrite and sign |
| Facts | 11 [bracketed] placeholders in `config/page.config.json` → `doctor` (name, short name, credential, licence, city, years, trip date and length, quote, disclosure, photo note) |
| Photos | 7 AI stand-ins (`sample-dr-*`; v6 adds an eighth, `sample-dr-hold`), SAMPLE burned into the pixels, tagged "Sample photo · replace", alt text starting "Sample photo, an AI stand-in for the real doctor" |
| Review | `npm run build:preview-doctor` → `site/preview-doctor.html`; local shots `shots/handback/8f-doctor-sample-1440.jpg` and `-390.jpg` (not committed); the brief and the preview as a private review page |
| Shopify | The facts are settings and the photos seven image pickers ("Doctor photo, … (never generated)") under "8f · The doctor (real doctor only)", with the switch "Show 8f as the doctor's story". The sample photos are never ported. The storefront shows the doctor only when every fact is free of [brackets] and all seven photos are chosen; until then, the founder |
| The brief | **docs/14**: the story word for word, the facts he sends, the seven-photo shot list, who else may be in frame, what a doctor may and may not say (FTC Endorsement Guides), the paperwork Zed keeps, and how it goes live |

**Rules kept.** The real doctor's face is never generated; every line must be true for him or is rewritten; the
stand-ins never reach the store or an ad (tested); the note under the chapter discloses his connection to Norolax.

**On the theme** (10 Dec 2026): `sections/tcm-08-solution-mechanism.liquid` (commit 2faca2c) and `assets/tcm-page.css`,
md5 checked. The first upload was dropped without an error: Shopify refused picker labels of up to 75 characters and a
289-character help text; labels are now 55 or fewer, help text 230 or fewer, and `test_shopify` guards both. The
storefront preview still shows the founder: 19 of 19 sections, 0 Liquid errors, 65 of 65 images, no doctor text, no
horizontal scroll at 390 and 1440.

## v5, the story told the old Chinese way (10 Dec 2026)

**What Zed asked.** "Avoid a Western guy or woman. Show the root problem the way the Chinese showed it, in that old drawing style. Then the solution, the most important part: the whole history of Chinese medicine, the masters, how they get the ingredients, how hard and how rare they are, from the mountains, generation to generation. And we must have the hero: a doctor who came to China to discover the secret, and turned the old way into the new way, then the product."

**What changed** (steps 6, 7 and 8 only; the 20-step order is untouched; docs/02 has the full build):

| Step | v4 | v5 |
| --- | --- | --- |
| 6 · problem | A Western model climbing out of a pickup (`nx-problem`, Model) | A classical painting of a scholar rising stiffly from his desk, captioned 久坐伤肉 "Long sitting harms the flesh." (Huangdi Neijing) |
| 7 · root cause | A porcelain channel figure and the two routes | **The old Chinese view:** the body as one whole (整体), qi and blood in the channels (经络), 通则不痛，痛则不通 on a painted channel chart, three causes from the Neijing (long sitting, cold and damp, strain), then the two routes |
| 8a · place | A village photo | A blue-green landscape painting |
| 8b · history | Five stops | Eight stops: 3,000+ years of Miao medicine, the Huangdi Neijing (UNESCO), the Mawangdui silk scroll (168 BCE), 祖传, Wu Shiji's book on outside treatment (1864), 2008, 2016, today |
| 8c · from the mountain | (new) | A herb gatherer on a cliff; 三七, 杜仲 and 血竭 on painted herbal plates with sourced facts on how slow and hard they are to come by |
| 8d · master to apprentice | Four model photos of the craft | The master guiding the apprentice's hand, nine generations in Leishan, 千年苗医，万年苗药, then three paintings of what the master teaches |
| 8f · the hero | Hidden (real-only) | **On the page:** the founder's journey in the third person, unnamed, with the dramatization photos, and a new "The old way, made new" turn (kept from the masters / made new). Only his signature (name, real portrait, own words) stays real-only |

**The doctor, again.** Zed asked for the hero to be "a doctor that came to China". The hero stays **the founder, with no medical title**: a doctor on a health product has to be a real, licensed person who agrees to it, otherwise it is a fake endorsement (FTC endorsement guides; Meta, Google and payment-processor health policies; docs/08). If the founder really is a doctor, send his real name and licence and the title goes in with them.

**Publish only if true.** The hero's facts are Zed's statement (born in China, a life in California, the sore back and the pills, back to the Miao mountains to learn from the masters, the maker in Qiandongnan). Confirm them with the founder before publishing; the page names no one until the signature is real.

**Sources.** Every classical line, date and herb fact is in docs/09 with its source, and the page carries three short source lines (steps 7, 8b, 8c). Not used: anything about herbs doing something in this plaster, "the oldest medical text", wild-gathered herbs, prices of herbs.

**Images.** Eleven paintings (`pt-*`, GPT Image 2.5 through Kie.ai, 2K), no text or seals inside, all tagged Illustration (docs/06). Off the page since v5, kept in `assets/`: `nx-problem`, `ch-chart`, `ch-elder`, `ch-grind`, `ch-paste`, `ch-compress` (`ch-village` stays in step 17). Still on model photos: steps 1 to 5, 11, 13, 14 and 19 (the product in use and the dream), as before.

**Checks.** QA 0 errors on both builds; 30 prototype tests (a new story test guards the paintings, the sayings, the causes, the eight-stop history, the three herbs and the sources) and 26 theme tests pass; no horizontal scroll from 360 to 1920.

**Shopify (10 Dec 2026, commit 21c71eb).** Uploaded to the unpublished theme 169965224155 the 37 files v5 added or changed (32 new: the painting sizes and two CJK subsets ending `a6f9ea`; 5 changed: sections `tcm-06`, `tcm-07` and `tcm-08`, `tcm-page.css`, `product.tcm.json`), after checking that the template on the theme still matched our last upload. md5 checked file by file: 37 of 37 match. Live preview at 1440 and 390: HTTP 200, 19 of 19 sections, 0 Liquid errors, 65 of 65 images (11 of 11 paintings), no failed `tcm-` request, the hero visible with no name, no brackets and no medical title, the signature hidden, no horizontal scroll. Nothing was written to the live theme.

**21 more unused files on the theme** (v5 replaced them; delete only once Zed agrees, together with the 73 listed below): the CJK subsets ending `6c76f7` (2), and every size of `tcm-photo-ch-chart`, `ch-compress`, `ch-elder`, `ch-grind`, `ch-paste` (3 each) and `nx-problem` (4): `tcm-font-nx-ma-shan-zheng-400-normal-text-6c76f7.woff2`, `tcm-font-nx-noto-serif-sc-400-normal-text-6c76f7.woff2`, `tcm-photo-ch-chart-1200.webp`, `tcm-photo-ch-chart-480.webp`, `tcm-photo-ch-chart-800.webp`, `tcm-photo-ch-compress-1200.webp`, `tcm-photo-ch-compress-480.webp`, `tcm-photo-ch-compress-800.webp`, `tcm-photo-ch-elder-1200.webp`, `tcm-photo-ch-elder-480.webp`, `tcm-photo-ch-elder-800.webp`, `tcm-photo-ch-grind-1200.webp`, `tcm-photo-ch-grind-480.webp`, `tcm-photo-ch-grind-800.webp`, `tcm-photo-ch-paste-1200.webp`, `tcm-photo-ch-paste-480.webp`, `tcm-photo-ch-paste-800.webp`, `tcm-photo-nx-problem-1200.webp`, `tcm-photo-nx-problem-1600.webp`, `tcm-photo-nx-problem-480.webp`, `tcm-photo-nx-problem-800.webp`.

## v4, the premium redesign (10 Dec 2026)

Zed, on v3: "Not good enough. The printing seems very weak and very cheap. Try to get inspired from IM8
(im8health.com)." **What changed is the look, not the words or the order:** the 20 steps, every line of copy, every
honesty label, the two CTAs and the compliance lines are the same. We took IM8's level of polish, not its content: no
wording, claim, layout of claims, logo or asset of theirs is on the page.

| v3 (the print) | v4 (indigo and porcelain) |
| --- | --- |
| Cream paper, brown walnut band, hairline-ruled square cards | Warm porcelain and stone grounds, white rounded cards with soft shadows, deep indigo and night bands with a soft glow |
| Cormorant Garamond 600, Source Serif 4, IBM Plex Mono caps | Fraunces 400 to 450 (soft, optical size 72) with one italic accent per heading, Figtree for reading and labels. Fonts weigh 297 KB in all (was 560 KB) |
| Square cinnabar button | Cinnabar pill with a soft red shadow (still the only red besides the seal and prices) |
| Engraved herbs, engraved objects, an antique channel chart, an engraved map, a brush-and-letter engraving | Still-life photos: eleven ingredients on one celadon dish, five everyday objects, the letter; a porcelain channel figure; a midnight-indigo relief map with a gold route |
| Ticks and crosses in text, a moss green | Filled circle icons in indigo and grey |
| Mono stamp labels on photos | Glass pill chips (Model, Illustrative scene, Dramatization, Illustration) |

Only text changes: the alt text of the 19 replaced images (they now say what the photo shows), and `<em>` accents on
16 headings (no word moved). `docs/03-copy.md` was regenerated and matches the page. Found and fixed on the way: the
indigo focus ring was invisible on the deep bands (now gold there). The engravings stay in `assets/` for print and
social use. Design system: docs/05; art direction: docs/06; the new photos: docs/10 and `assets/photo/photos.json`.

### v4 on the theme (10 Dec 2026)

v4 is on theme 169965224155 (unpublished): the 52 files that v4 added or changed (commit 420a55f: 31 new, that is 20 files for the 17 still-life photos, the 1200 px channel figure, 8 Fraunces and Figtree fonts and 2 new CJK subsets; 21 changed, that is 13 sections, the layout, `tcm-page.css`, `product.tcm.json` and the 5 sizes of the new channel figure and route map) were uploaded and match the repo by md5, 52 of 52. The template on the theme was checked first and still matched our last upload, so no editor change was overwritten. All 153 files of the manifest are now on the theme. The storefront preview at 1440 and 390: HTTP 200, 19 of 19 sections, 0 Liquid errors, 54 of 54 images loaded, no horizontal scroll, headings in Fraunces, the herb cards on the new photos, 0 engravings requested, the founder chapter still hidden. The only console errors are Shopify's own (shop.app). Hand-back shots: `shots/handback/v4-*`.

v4 leaves 31 more files on the theme that nothing references (the five engraved objects and the brush-and-letter engraving, the 11 engraved herbs, the Cormorant, Source Serif and Plex fonts, and the two CJK subsets ending `bf6bec`). With the 42 listed under v3 that makes 73. Delete them once Zed agrees:

- `assets/tcm-eng-05-pill-bottle-charcoal-320.webp`
- `assets/tcm-eng-06-heating-pad-charcoal-320.webp`
- `assets/tcm-eng-07-store-patch-charcoal-320.webp`
- `assets/tcm-eng-08-exercise-mat-charcoal-320.webp`
- `assets/tcm-eng-09-massage-table-charcoal-320.webp`
- `assets/tcm-eng-15-service-brush-letter-charcoal-320.webp`
- `assets/tcm-font-nx-cormorant-garamond-500-italic-latin-ext.woff2`
- `assets/tcm-font-nx-cormorant-garamond-500-italic-latin.woff2`
- `assets/tcm-font-nx-cormorant-garamond-500-normal-latin-ext.woff2`
- `assets/tcm-font-nx-cormorant-garamond-500-normal-latin.woff2`
- `assets/tcm-font-nx-ibm-plex-mono-500-normal-latin-ext.woff2`
- `assets/tcm-font-nx-ibm-plex-mono-500-normal-latin.woff2`
- `assets/tcm-font-nx-ibm-plex-mono-600-normal-latin-ext.woff2`
- `assets/tcm-font-nx-ibm-plex-mono-600-normal-latin.woff2`
- `assets/tcm-font-nx-ma-shan-zheng-400-normal-text-bf6bec.woff2`
- `assets/tcm-font-nx-noto-serif-sc-400-normal-text-bf6bec.woff2`
- `assets/tcm-font-nx-source-serif-4-400-italic-latin-ext.woff2`
- `assets/tcm-font-nx-source-serif-4-400-italic-latin.woff2`
- `assets/tcm-font-nx-source-serif-4-400-normal-latin-ext.woff2`
- `assets/tcm-font-nx-source-serif-4-400-normal-latin.woff2`
- `assets/tcm-herb-bingpian-charcoal-320.webp`
- `assets/tcm-herb-bohenao-charcoal-320.webp`
- `assets/tcm-herb-duzhong-charcoal-480.webp`
- `assets/tcm-herb-jiulongteng-charcoal-480.webp`
- `assets/tcm-herb-sanqi-charcoal-480.webp`
- `assets/tcm-herb-shenjincao-charcoal-480.webp`
- `assets/tcm-herb-wuxiang-charcoal-480.webp`
- `assets/tcm-herb-xuchangqing-charcoal-480.webp`
- `assets/tcm-herb-xuduan-charcoal-480.webp`
- `assets/tcm-herb-xuejie-charcoal-480.webp`
- `assets/tcm-herb-zhangnao-charcoal-320.webp`

## Step 8e, the founder as the hero (10 Dec 2026)

Zed: "After the root solution, we need to introduce the hero… originally from China but living in California… back to
discover the secret… the bridge between the old way and the new mechanism of the patch… make him the hero of the
story." Zed first asked for a doctor; an invented doctor is a fake endorsement (docs/08, docs/09), so Claude asked
whether a real one exists, and Zed chose **the founder as the hero instead**.

Built as **8e "The bridge"**, the last part of step 8, right before step 9: the founder's real portrait, "Someone had
to carry it across.", a first-person line and pull quote, an engraved Pacific map with the route Guizhou → the US, five
stops (China, America, Guizhou, Qiandongnan, home) and two dramatization photos. The 20-step order is unchanged; the
old step 10 narrator slot is gone (8e replaces it).

It is **off** on the live page and on the store until the founder confirms the facts:

| Needed from the founder | Where it goes |
| --- | --- |
| Name as they sign it | `founder.founder_name`, Shopify "Founder's name" |
| Hometown in China | `founder.founder_origin` ("Born in …") |
| City and state in the US, and the map pin (the map shows the West Coast; for another state, the pin still sits on the coast as "the US") | `founder.founder_home`, `founder.founder_home_short` |
| A real portrait (not generated), 4:5, at least 1000 px wide | Shopify "Founder's photo"; prototype `founder.founder_photo` (a path under `assets/`) |
| Written OK on every line: "I was born in China and built my life in America", "a sore back meant another bottle of pills", "Back to the Miao mountains, to find the old way", "A maker who still keeps the eleven botanicals whole", and the quote "I did not change the secret. I changed how you wear it." | the section file, then `npm run copy` |

Then: `toggles.narrator: true` (prototype) and "Show 8e" in the theme editor (Shopify). Review it now with
`npm run build:preview` (writes `site/preview-founder.html`) or in the theme editor, which shows it as soon as it is
switched on. Shots: `shots/handback/8e-founder-1440.jpg` and `-390.jpg`. On theme 169965224155 since commit bcf1586 (13 files, md5 checked); hidden there until the facts are in.

### 8e, second pass: the hero you can see (10 Dec 2026)

Zed: "generate the images of the doctor with AI… we need to see the authority figure and this doctor must be the hero
of the story. So we need to see him." **Not done as asked:** an AI-made face shown as a doctor is a fake medical
endorsement (FTC endorsement guides; Meta, TikTok, Google and the payment providers ban it for health products) and
docs/09 forbids it by name. **Done instead:** the hero is now in front of the reader, as a labelled dramatization.

| Before | Now |
| --- | --- |
| Portrait card first, then words, map, five text stops, two small photos (back view, hands) | Headline, then a large photo of the hero with the elder herbalist, the map, five stops each with its own photo, and last the real portrait signing the quote |
| No face for the hero | One model plays the founder, face visible, the same man across three photos (with the elder, in his California kitchen, on his porch with the plaster), plus a boy with his grandmother for the childhood stop |
| Tags on two photos | Every journey photo tagged Dramatization · Model(s), alt text starting "Dramatization with…", and the closing line "The journey photos are dramatizations: the founder and the people in the story are played by models." |
| | No white coat, no stethoscope, no clinic, no "Dr.", no title; the founder's name appears only under the real portrait |

Authority without a fake doctor comes from what is real: the elder and the old way (step 8), the founder who signs
the chapter with a real photo, and, if one ever agrees, a real licensed practitioner in step 12
(`toggles.practitioner`). Still hidden on the store until the founder's facts and photo are in (table above). The
tests now check the order of the chapter, every journey tag and alt text, and the disclosure line. On theme
169965224155 since commit 6b857c8 (12 files: 10 new `tcm-photo-fd-*` images, `tcm-page.css`, section 08; md5
checked); the storefront still hides the chapter, as it should. Shots: `shots/handback/8e-founder-1440.jpg` and
`-390.jpg` (the review build).

## Status after v3 (9 Dec 2026): image-led, half the words in the story

Zed's review of v2: "not following our structure", "not using Chinese images", "not showing the root solution and why
it's working", "not showing the Chinese working on it, how old it is", "too many text, need more image and less text".

| Ask | What v3 does |
| --- | --- |
| Follow the 20-step structure | Every step carries its slide name as its eyebrow (THE PROBLEM, THE ROOT CAUSE, THE ROOT SOLUTION, WHY OTHER SOLUTIONS FALL SHORT, WHY IT WORKS, BEFORE AND AFTER, THE PROOF, HOW TO USE IT, THE OFFER, CUSTOMER SERVICE…). Add `?steps=1` to the URL to see a numbered badge on each step; step 18 shows as "hidden until real reviews exist" |
| Step 1 "product in action" | The hero plays **peel, press, wear** (three photos, numbered pills), with the 苗医 · 3,000 years badge |
| Chinese images, healers at work, how old it is | Step 8 opens on a Miao village, then a five-stop **timeline** (3,000+ years, 祖传 by memory, 2008 national heritage, 2016 the law, today), then **How the healers did it** in four photos (know the herbs, grind by hand, cook it down, press it on the ache), all tagged Illustrative scene · Models |
| Root cause and why it works | Step 7: an antique-style channel chart with the spot marked, 痛则不通, and the two routes (pill: mouth, stomach, blood, whole body, wears off; outside: skin, the spot, all day). Step 8: 外治, why the outside way works, in three icons. Step 10: **Then / Now**, the old cloth plaster beside the new one |
| Less text, more image | Steps 6 to 13 went from 2,015 to 994 words (51% fewer); the whole page from 3,477 to 2,365 (32% fewer: the FAQ, the safety text and the offer stay whole). Photos on the page: 7 → 22 |

Copy rules kept: every line is from v2 or shortened from it; no new claims; the red-flag line in 10, 14 and 19; no
dashes. Two kit rules are bent on purpose and need Zed's yes:

- **Step 11** (kit: "illustrated day scenarios, never bodies") now shows two photos of a model, before and after, with
  "Illustrative scenes with models, not customer results. Relief is temporary and results vary." under them.
- **CLAUDE.md rule 9** ("never AI-generate the product or people presented as customers"): all photography is AI-made
  at Zed's request; nobody is presented as a customer (Model and Illustrative scene tags everywhere).

### On the theme (10 Dec 2026)

v3 is on theme 169965224155 (unpublished): all 136 files of the manifest match commit 510eda4 by md5, and the storefront preview renders 19 of 19 sections with 0 Liquid errors and 54 of 54 images. `shots/handback/v3-structure-map-1440.jpg` and `-390.jpg` show every live section under its step number and slide name.

These 42 older files are still on the theme and nothing references them (40 from v1 and v2, plus the two 1200 px
journey and handover photos that the rebuilt 8e no longer uses). Delete them once Zed agrees:

- `assets/tcm-eng-01-mountain-village-charcoal-480.webp`
- `assets/tcm-eng-01-mountain-village-cream-480.webp`
- `assets/tcm-eng-02-unwritten-book-charcoal-480.webp`
- `assets/tcm-eng-02-unwritten-book-cream-480.webp`
- `assets/tcm-eng-03-herbal-compress-charcoal-480.webp`
- `assets/tcm-eng-03-herbal-compress-cream-480.webp`
- `assets/tcm-eng-04-scroll-seal-charcoal-480.webp`
- `assets/tcm-eng-04-scroll-seal-cream-480.webp`
- `assets/tcm-eng-10-day-0700-kitchen-charcoal-320.webp`
- `assets/tcm-eng-11-day-0900-car-charcoal-320.webp`
- `assets/tcm-eng-12-day-1500-park-charcoal-320.webp`
- `assets/tcm-eng-13-day-1900-dinner-charcoal-320.webp`
- `assets/tcm-eng-14-day-2300-bedside-charcoal-320.webp`
- `assets/tcm-font-nx-ma-shan-zheng-400-normal-text-92c9af.woff2`
- `assets/tcm-font-nx-noto-serif-sc-400-normal-text-92c9af.woff2`
- `assets/tcm-herb-duzhong-charcoal-320.webp`
- `assets/tcm-herb-duzhong-cream-320.webp`
- `assets/tcm-herb-jiulongteng-cream-320.webp`
- `assets/tcm-herb-sanqi-charcoal-320.webp`
- `assets/tcm-herb-sanqi-cream-320.webp`
- `assets/tcm-herb-wuxiang-cream-320.webp`
- `assets/tcm-herb-xuduan-cream-320.webp`
- `assets/tcm-herb-xuejie-charcoal-320.webp`
- `assets/tcm-herb-xuejie-cream-320.webp`
- `assets/tcm-hero-botanicals-plate-300.webp`
- `assets/tcm-hero-botanicals-plate-900.webp`
- `assets/tcm-hero-hero-composition-1240.webp`
- `assets/tcm-hero-hero-composition-240.webp`
- `assets/tcm-hero-hero-composition-620.webp`
- `assets/tcm-hero-hero-composition-860.webp`
- `assets/tcm-hero-placement-map-240.webp`
- `assets/tcm-pattern-flower-cloth-swatch.svg`
- `assets/tcm-photo-nx-model-back-1200.webp`
- `assets/tcm-photo-nx-model-back-240.webp`
- `assets/tcm-photo-nx-model-bedside-1600.webp`
- `assets/tcm-print-fret-corner.svg`
- `assets/tcm-print-leaves-1440x900.svg`
- `assets/tcm-print-leaves-1600x900.svg`
- `assets/tcm-print-mountain-walnut.svg`
- `assets/tcm-scene-placement-map.svg`
- `assets/tcm-photo-fd-handover-1200.webp`
- `assets/tcm-photo-fd-journey-1200.webp`

## Status after v2 (8 Dec 2026)

Zed's review of the first build ("looks cheap, images are weak, copy doesn't sell") turned these proposals into the
v2 copy. The words now live in the page itself and `docs/03-copy.md` is **generated from it** (`npm run copy`;
`npm run check` fails if the two differ). The kit's original deck is kept as `docs/03-copy-v1.md`.

| # | Proposal | Status |
| --- | --- | --- |
| 0 | Formula: page (11 botanicals, camphor and menthol) vs store (8 ingredients, Wu Shao She) | **Open, blocker.** Needs the 1688 成分 list from Zed |
| 0b | CHOOSE YOUR PATCH label and the PATCH tag at 1280 px | Applied |
| 0b | Smaller-plaster FAQ | Applied: "Is there a smaller one?" (FAQ 5) |
| 0b | Rename the Shopify product to match the page | Open (Zed) |
| 0b | Product photos with the Model label, matching the book-box offer | Applied on the page: five new photos, the three with people tagged Model |
| 1.1 | "Choose my book box" on the sticky bar | Applied |
| 1.2 | Nav and footer "The eleven herbs" | Applied as **Ingredients** (holds whatever the count turns out to be) |
| 1.3 | "Made where the secret comes from." | Applied |
| 1.4 | Eyebrow "THE ROOT PROBLEM · THE LONG WAY ROUND" | Applied |
| 2.1 | P.S. "Tonight is a good night to find out." | Applied |
| 2.2 | "Read any back-pain group and you will see it" | Applied |
| 3.1 | "Every ingredient named … to show your pharmacist." | Applied |
| 3.2 | 10e point 5 as "Labelled like the medicine in your cabinet." | Applied |
| 4.1 | No "Most chosen" without sales data | Applied as **Our pick** (an editorial choice, not a statistic); store metafield updated |
| 4.2 | A visible label on the struck price | Applied: "As single boxes ~~$78~~" in steps 5 and 16 |
| 4.3 | FIRST / THEN / ALL DAY / HOUR 24 instead of exact minutes | Applied |
| 4.4 | Soften the formula's own lineage | Applied: "formulas like this one" |
| 4.5 | Hold a dated note on drugstore patch sizes | Open (docs/09 note, no page change) |
| 5.1 | Show the real 1-box shipping rate | Open: needs Zed's rate |
| 5.2 | A real `{reply_time}` | Open: needs Zed's number |
| 6.1 | "It is the kind of box you keep." | Applied |
| 7.1 | Guarantee line next to the button when the cutoff is off | Partly: the guarantee line sits in step 4, directly above the buy box |
| 7.2 | The guarantee covers any Norolax plaster | Holds: `guarantee_text` names no style |

Beyond the proposals, v2 rewrote the first screen and the offer to sell (headline that says what you do with it,
benefits that answer "so what", a stock-up reason in step 16) using only claims already in v1 and docs/08.

---

## 0 · Blocker first: the formula on the page and the formula in the store disagree

The page copy is built on **eleven botanicals**: eight Miao herbs plus borneol, camphor and menthol, with camphor and
menthol as the US active ingredients (docs/03, config/ingredients.json, docs/09: supplier listing, 1688 offer
951328948318).

The Shopify product description says **an eight-ingredient blend**: Xu Chang Qing, San Qi, Xu Duan, Shen Jin Cao,
Jiu Long Teng, Wu Xiang Xue Teng, **Wu Shao She** and Xue Jie. It has no Eucommia (杜仲), no borneol, no camphor, no
menthol, and it adds Wu Shao She (乌梢蛇), a snake, which is not a botanical. Zed's 1688 link for this product is a
different offer (863404771098) from the one the kit cites (951328948318), and 1688 blocks automated reading, so the
supplier's own list has to come from Zed (a screenshot or paste of 成分 is enough).

Why it matters:

- If camphor and menthol are **not** in the product, the page's whole US framing changes: there are no OTC
  external-analgesic actives, the Drug Facts and monograph lines (steps 8c, 8d, 10c, 10d, 12, 14) are wrong, and a
  relief claim on a product with no monograph active needs a different compliance route (docs/08).
- If Wu Shao She **is** in the product, "botanicals" is false everywhere it appears, and an animal-derived
  ingredient may change US import paperwork. Check that with the customs broker.
- If the kit's eleven are right, only the Shopify description needs correcting (its offer part already is).

Every line that depends on the answer, by step (change none of them until the list is confirmed):

| Step | Line (docs/03) | Depends on |
| --- | --- | --- |
| Global | Header nav "The eleven herbs"; footer column "The eleven herbs" | count; also inaccurate as written, see 1.2 |
| 1 | Chip "11 MIAO BOTANICALS"; thumbnail alt "The eleven botanicals, engraved" | count, "botanicals" |
| 3 | "their eleven-botanical formula", "the cool of menthol" | count, menthol |
| 4 | "Camphor and menthol: cool first, then a gentle warmth"; "Eleven botanicals from a Miao formula" | actives, count |
| 8c | Point 3, camphor and menthol listed by the FDA | actives |
| 8d | Monograph fact; "We print every ingredient" | actives |
| 9 | Table "Ingredients you can name: Eleven botanicals" | count |
| 10b | Callout "ELEVEN BOTANICALS"; step 1 "Eight Miao herbs, with borneol, camphor and menthol" | everything |
| 10c | "The same eleven botanicals"; "Camphor and menthol listed as the active ingredients" | count, actives |
| 10d | Headline block, herb grid, cooling row, US-label note | everything (and the 11 engravings) |
| 10e | "Eleven botanicals, not one ingredient" | count |
| 12 | FDA MONOGRAPH card; EVERY INGREDIENT card "All eleven" | actives, count |
| 13 | Herb label "杜仲 Eucommia bark" | Eucommia |
| 14 | Specs ACTIVE and INACTIVE | actives |
| 16 | The Unwritten Book "the eleven herbs" | count |
| 19 | FAQ 1 "all eleven"; FAQ 2 full list; FAQ 3 and 10 menthol | everything |

## 0b · New since the Shopify wiring (needs Zed's yes)

| Where | Now on the page | Proposal |
| --- | --- | --- |
| Steps 5 and 16 | A new label, **CHOOSE YOUR PATCH**, over two choices: Lower back, Neck or knee (the store's option values) | Approve the label. It names a choice, it claims nothing. |
| Step 5, 1280 px and wider | To keep steps 1 to 5 on the first screen, the two choices sit on the CHOOSE YOUR BOOK BOX line, after a divider and a short tag, **PATCH** (the full label stays for screen readers) | Approve the tag. Without it, "Lower back" reads as a book box option. |
| Whole page | The copy speaks only of the back (17 × 25 cm). The Neck or knee patch is 13 × 16 cm | Optional FAQ after 4: **Is there a smaller one?** "Yes. The neck or knee patch is 13 × 16 cm, the same formula on a smaller cloth. Choose it above the book boxes." (Only once the formula question is settled.) |
| Checkout | The product is titled "Norolax Contour Patches for Lower Back, Neck & Shoulders"; the page says "Norolax Herbal Back Plaster" | Rename the Shopify product to the page name, or to "Norolax Herbal Plaster" if it sells both styles, so the cart matches the page. "Shoulders" no longer matches the style name "Neck or knee". |
| Product media | Two photos show people; four photos show a 2-pack and a 4-pack offer that no longer exists | The page gallery shows the kit art by default for this reason. Label the people "Model" and reshoot for book boxes before switching "Main gallery shows" to product photos. |

---

## 1 · Clarity

1.1 **Sticky bar button "Choose my pack" vs step 5 "CHOOSE YOUR BOOK BOX".** Two names for one thing.
Proposal: **Choose my book box**. Why: one product noun across the page; "pack" appears nowhere else the buyer reads.

1.2 **"The eleven herbs" (header nav, footer).** Camphor, menthol and borneol are not herbs, and the page itself says
"eight Miao herbs" (10b, FAQ 2), so the nav contradicts the body. Proposal: **The eleven botanicals** (or **The
ingredients** if the count changes, see 0).

1.3 **10e point 4, "From where the secret comes from."** Ungrammatical, and the one line in the deck that reads as a
translation. Proposal: **Made where the secret comes from.** then "Made in Qiandongnan, Guizhou."

1.4 **Step 7 eyebrow, "THE ROOT PROBLEM · WHAT WE CALL THE LONG WAY ROUND".** Long for a mono eyebrow and it
pre-empts the body copy. Proposal: **THE ROOT PROBLEM · THE LONG WAY ROUND**.

## 2 · Voice and tone

The deck holds the grandmother-to-pharmacist voice almost everywhere. Two places drift:

2.1 **Step 20 P.S., "Every evening you wait is another evening of counting hours between pills."** The only
pressure line on the page; the rest persuades by calm. Proposal: **"Tonight is a good night to find out. One
plaster stays on the spot that aches, day and night, and {guarantee_name} means you risk nothing."** Keeps the
guarantee close to the decision, drops the guilt.

2.2 **Step 9 drugstore card, "In back-pain groups you will read it".** Slightly stiff. Proposal: **"Read any
back-pain group and you will see it: "the store patches didn't help.""** Same claim, spoken.

## 3 · So what

3.1 **Step 4, "Every ingredient named."** A feature with no payoff. FAQ 9 already gives the payoff (show your
pharmacist). Proposal: **"Every ingredient named.** Eleven botanicals, every one on this page, to show your
pharmacist." First-screen space is tight (the switch took 16 px at 1280 up); if it wraps to a third line at 1280,
keep the original.

3.2 **Step 10e point 5, "Made the modern way."** Repeats 10b point 5 word for word. Proposal: cut 10e point 5, or
make it the buyer's benefit: **"Labelled like the medicine in your cabinet.** Drug Facts, lot number and expiry on
every box." (Only once the actives are confirmed, see 0.)

## 4 · Prove it

4.1 **"Most chosen" on the 2-box card (steps 5 and 16).** At launch there are no orders to back it, and docs/08 bans
invented statistics. Proposal: until sales data exists, **"Share one"** or no flag. Keep "Best value" on the 3-box:
it is arithmetic, $2.97 a day is the lowest per-day price.

4.2 **Struck prices.** The cards show $78 and $117 struck through. To a sighted reader that says "was $78", but no
box has ever sold at that price: it is 2 or 3 single boxes ($39 each). Screen readers hear "Bought as single boxes:",
sighted buyers don't. Proposal: a visible micro-label, **"$117 as 3 single boxes"**, or **"Save $28"**. Both are true
today; a bare strike-through invites an FTC "former price" complaint.

4.3 **Step 13 sensation timeline, "MINUTE 1 … MINUTE 10".** Exact minutes are a performance claim with no test behind
them. Proposal: **FIRST · THE COOL OF MENTHOL**, **THEN · A GENTLE WARMTH**, **ALL DAY · UNDER YOUR CLOTHES**,
**HOUR 24 · PEEL, PRESS A FRESH ONE**. Same story, nothing to prove. (Menthol line depends on 0.)

4.4 **Step 10a lede, "For generations the formula lived in a black paste, cooked down in an iron wok…".** It states
this formula's own history. docs/09 sources Miao medicine in general, not this formula. Proposal: mark [VERIFY] until
the maker confirms the lineage in writing, or soften to **"For generations, formulas like this one lived in a black
paste…"**.

4.5 **Step 9 table, drugstore patch "Often smaller".** True of the common 10 × 14 cm drugstore patches, but the table
names no product. Keep, and hold a dated note of two named patches and their sizes in docs/09 in case it is
challenged.

## 5 · Specificity

5.1 **1-box card "Standard shipping".** The only price on the page the buyer cannot see. Proposal: show the real rate,
**"Shipping $5.95"** (whatever Zed sets), next to "Free US shipping" on the 2- and 3-box cards. An unknown cost at
checkout is the most common reason a cart is abandoned.

5.2 **Step 20, "{reply_time}".** Fill it with a real, kept number ("one business day"); "within 24 hours" only if
weekends are covered.

## 6 · Heightened emotion

The deck is strongest here (step 6 body, step 11, step 13). One addition, no new claim:

6.1 **Step 16 lede.** "Each box opens like an old thread-bound Chinese book" describes the box; the buyer is the
missing person. Proposal: add **"It is the kind of box you keep."** after the first sentence. Packaging pride is the
heirloom cue the whole design is built on (CLAUDE.md §1).

## 7 · Zero risk

7.1 **Near the button.** Under Add to cart: cutoff (off) and the shipping line. The guarantee lives in step 4 and the
trust row. Proposal: when the cutoff line is off, show **{guarantee_short}** in its place, so the risk reversal sits
next to the click.

7.2 **Two styles, one guarantee.** Once the switch is live, a neck or knee buyer should see that the promise covers
them too. {guarantee_text} should say "any Norolax plaster", not "the back plaster".

---

## Expert panel (scored on docs/03 v1, before these proposals)

| Persona | Score | What would raise it |
| --- | --- | --- |
| Direct response copywriter | 8 | 4.1 and 4.2 (honest flags and anchors convert better with skeptics), 7.1 |
| Skeptical buyer (persona, docs/07) | 7 | 0 above all: the store and the page disagree on what is in it. Then 4.2 and 5.1 |
| Editor | 8 | 1.1 to 1.4, 2.2, 3.2 |
| Compliance (docs/08) | 6 until 0 is resolved, 8 after | 0, 4.1, 4.2, 4.3, 4.4 |
| Brand (docs/04) | 9 | 2.1 |

Panel average after the proposals and a resolved formula: about 8.5, every persona 8 or higher.

## Not to change

The H1, step 6, the pill/plaster analogy ("a letter sent to the whole town… a hand on your back"), step 11, the
honest-limit box and every red-flag line. They carry the page and they are compliant as written.
