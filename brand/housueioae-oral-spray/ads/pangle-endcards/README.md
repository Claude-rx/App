# Pangle end cards: Housueioae Pet Oral Care Spray

Seven end cards, each testing a different **concept, angle, title, CTA, image and design**. Every card is built for the Brushing-Battle / Kiss-Distance dog parent (see `STRATEGY.md`). They are built **one at a time**: the owner approves each card before the next one is made.

| # | Concept / angle | Title | Offer | CTA | Status |
|---|---|---|---|---|---|
| 01 | **Kiss distance.** Pain: you turn away from the kiss. Dream: you're close again. **Interactive gift** (v2) | Kissable breath in 10 seconds a day | Buy 2, Get 1 Free: 3 bottles, $59.98, about $0.67 a day, plus 3 free guides | Get My Free Bottle → Claim My Gifts | **Approved** (v2, interaction + gift) |
| 02 | **No brush, no fight + spin to win.** A prize wheel in the format of the owner's reference (`2freetea_v3`), made faster and in our brand | Spin to unlock your fresh-breath bonus → You won 2 FREE bottles! | Buy 3, Get 2 Free: 5 bottles, $89.97, about $0.60 a day, plus 3 free guides and a mystery gift | Shop Fresh Breath → Claim My 2 Free Bottles | **Approved** (v2, game spin) |
| 03 | **The product, hands on: tap to spray.** The real bottle on a dark stage. Each tap sprays it, clears the bad-breath cloud and reveals what's inside (green tea, Lactobacillus ferment, mint) | Tap the bottle. Spray the stink away. → Kissable breath in 10 seconds. | 1 bottle, $29.99, about $1.00 a day, plus the free No-Fight Spray Method guide (included with every order) | Get My Bottle → Get It + Free Guide | **Approved** |
| 04 | **Brush vs spray: the 10-second switch.** The persona's core pain, the nightly toothbrush wrestling match, as a fight-poster **versus slider** over the store's own photos. Drag the VS divider (or tap the photo): the scoreboard flips row by row, a "FIGHT'S OVER!" stamp lands and the Autopilot toggle switches on | Still wrestling a toothbrush every night? → The brush fight is over. | **Subscribe & save 20%**: 1 bottle $23.99, about $0.80 a day, delivered every 30 days, skip or cancel anytime (or $29.99 one time), plus the free No-Fight Spray Method guide | Switch & Save 20% → End the Brush Fight | **Approved** |
| 05 | **Simple promise, v2 (premium).** The store's studio shot (bottle and carton on a travertine plinth, leaf shadows, mint and green tea) feathered into a warm sand background with a light sweep and drifting leaf shade; a rotating **90-DAY MONEY-BACK GUARANTEE** seal; an **IN EVERY ORDER** value grid: 100 ml (about 30 days), **FREE** No-Fight Spray Method guide (PDF, real cover), **FREE** standard shipping, 90-day money-back guarantee. **No price**: the whole card is one link | Fresh Breath, No Brushing | **No price.** Free standard shipping + 90-day money-back guarantee + the free guide every order gets | Shop Now | **Built, waiting for approval. HOLD: don't run until the 90-day refund policy is live** (`check_live_claims.py`) |
| 06 | **The owner's video + our brand.** The owner's 3.8 s clip (golden retriever, lip lifted, spray, foam) loops full screen, muted, with a story progress bar. On top: the logo, a headline, three benefit chips popping in turn, a shining CTA and a tapping hand. **No product image** (owner's call: the clip carries it). **No price** | No brush. Just spray. | No price. Free standard shipping (live) | Get Fresh Breath | **Built, waiting for approval** |
| 07 | **Before / the goal.** The owner's collage photos (the supplier's two teeth pairs, already on the product page), each in a frame where a divider sweeps across, wiping between **Before** and **The goal**, the second half a beat later. Framed the way the product page frames them | Get there with your vet. Stay there with 10 seconds a day. | No price. Free standard shipping (live) | Start the Daily Spray | **Built, waiting for approval** |
| 08 | **Lift. Spray. Done.** A new photo of a calm beagle getting the spray (the real yellow bottle), with the routine looping over it: **1 Lift the lip → 2 Spray** (a mint mist puffs from the nozzle) **→ 3 Praise** (a heart pops), 3.6 s a beat, and an "About 10 sec" chip | Lift. Spray. Done. | No price. Free standard shipping (live) | Try the 10-Second Spray | **Built, waiting for approval** |
| 09 | **Why dog parents switch.** The product page's slide 11 as an end card: three real reviews of daily dental sprays (from Amazon and Chewy; Amazon not named on the card), word for word, dropping in one by one, a yellow highlighter sweeping the key phrase in each ("without a fuss", "no problem", "associate it with happiness"), then each card glows in turn | Why dog parents switch to a daily spray. | No price. Free standard shipping (live) | Try the Daily Spray | **Built, waiting for approval. Legal review advised (CLAIMS-CHECKLIST B2)** |
| 10 | **Kissable breath, the owner's image.** The owner's own picture (a smiling woman holding the yellow bottle by a happy golden retriever, the three label ingredients baked in), used as supplied. The misspelled baked header and the "Veterinary Care" sign are covered by a soft wall-coloured panel; our live header sits there instead: logo, a bold name, a hand-written line with a yellow swoosh that draws itself. A glint on the bottle, a heart floating up from the dog | Pet Tooth Spray for Fresh Breath | No price. Free standard shipping (live) | Get Kissable Breath | **Built, waiting for approval** |

Row 07 is the plan. The "know the signs + what vets say" idea first planned for 05 is in the backlog. Each one changes when the owner reviews the card before it.

## Files per card

```
ads/pangle-endcards/01-kiss-distance/
  housueioae-endcard-01-kiss-distance.html           upload to the HTML slot (self-contained, ~340 KB)
  housueioae-endcard-01-kiss-distance-640x1138.jpg         upload to the image slot (9:16, 640x1138)
  housueioae-endcard-01-kiss-distance-640x1138-gifts.jpg   second image option: the gift sheet open
  preview-390x844.png / preview-390x844-revealed.png       how the HTML looks on an iPhone-size screen
  demo-interaction.mp4                                     8 s screen recording of the interaction
```

## Card 01 interaction (v2, owner's brief "add some interaction and gift")

| Moment | What happens | Clicks out? |
|---|---|---|
| Card appears | The panel slides up. The photo slowly zooms, hearts float up from the kiss, the 3 ritual steps (Lift, Spray, Praise) light up in turn, and a shine sweeps the CTA | no |
| 2 s idle | A hand appears over the wiggling, glowing gift box ("Tap to open your **gift**") | no |
| Tap the gift | The lid pops, brand-colour confetti bursts, and a sheet slides up: **3rd bottle FREE** (a $29.99 bottle on us) **+ 3 free guides** with their real covers (No-Fight Spray Method, 30-Day Kiss Test Tracker, Vet-Visit Ready Card), "Digital PDFs, emailed with your order", the price, and **Claim My Gifts** | **no**: the gift carries `data-noclick` |
| First 450 ms of the sheet | Taps are ignored, so a double tap on the gift can't turn into an accidental click-out | no |
| Tap anywhere on the sheet, or Claim My Gifts | `mraid.open(url)` | **yes** |
| Tap × (Back) | The sheet closes and you're back on the card, now with "Claim My Gifts" on the CTA | no |
| 6 s with no touch | The gift opens by itself (`AUTO_GIFT_MS` in `build_endcards.py`; set it to 0 to turn this off). It never clicks out by itself | no |
| Tap anywhere else on the card | `mraid.open(url)` | **yes** |

The gifts are exactly what the store gives with the 3-bottle bundle (`build/content.py`). There is no mystery gift (that's 5 bottles only) and no made-up dollar value on the guides. `prefers-reduced-motion` turns every animation off. The JPG stills are rendered with all motion frozen, and the bubble then reads "Free gifts inside" instead of "Tap to open".


## Card 02 interaction: spin to win (a real little game)

Built from the owner's reference end card. That card is a React app (3.8 MB): its logo drops in, a prize wheel idles, a pulsing hand points at SPIN, the wheel spins 5 turns to a fixed prize, confetti and sound play, and 2 s later an end screen appears. Ours keeps that flow in plain HTML at **142 KB**, in the Housueioae brand (yellow sunburst, ink rings, Poppins, red pin). **v2** follows the owner's note "make the spin like a game when I click, and always give me the win":

| Moment | What happens | Clicks out? |
|---|---|---|
| Card appears | The logo drops in, the headline pops, the wheel grows in and idles, the bulbs chase and the rays turn. SPIN beats with a pressing hand: "Tap SPIN to play" | no |
| 3.5 s with no tap | **Nudge:** the wheel wobbles and the hand presses faster. It **never spins by itself**; the player plays (`AUTO_SPIN_MS = 0`, which can be turned back on) | no |
| Tap the wheel or SPIN | **The game spin:** a 0.28 s wind-back, then a 6-turn whip with motion blur and fast bulbs. The pin flicks at every segment with a click sound. The hub says "··· GOOD LUCK", the wheel slows with suspense, overshoots a hair and settles back (about 3.2 s in all) | **no** (`data-noclick`) |
| Landing (always on **2 FREE bottles**) | A **YOU WIN!** stamp slams onto the wheel, the winning segment glows, confetti falls, a 4-note chime plays and the phone gives a short vibration (Android, tap only). The headline becomes "You won 2 FREE bottles!" | no |
| +0.65 s | The prize card rises: **Buy 3, Get 2 FREE**, the 5-bottle kit, $89.97, about $0.60 a day, + 3 free guides + a mystery gift | no |
| First 450 ms of the prize | Taps are ignored (no accidental click-out) | no |
| Tap the prize, its CTA, the wheel or anywhere | `mraid.open(url)` | **yes** |
| Before playing, tap anywhere but the wheel | `mraid.open(url)` (the "Shop Fresh Breath" CTA) | **yes** |

The spin runs on `requestAnimationFrame` with its own easing, not a CSS transition, so it looks the same in every ad WebView. Sound uses WebAudio and starts only from the player's tap, at low volume. **It always wins.** The verifier spins 5 wheels in parallel and checks that every one stops with segment 0 under the pin.

**The wheel is honest.** Every segment is a real offer anyone can choose on the store today: 2 FREE bottles (Buy 3, Get 2), 1 FREE bottle (Buy 2, Get 1), 20% OFF (subscribe & save), a FREE guide (every order), 3 FREE guides (3 and 5 bottles) and the mystery gift (5 bottles). The card says **"Every spin wins a real store offer"**. The wheel always lands on the 5-bottle bundle, which is also the best value per day, so nobody is shown a prize they can't get. `tests/test_endcards.py` checks the segments, the disclosure and the landing angle. The JPG still shows the won state (the YOU WIN! stamp and the prize).

## Card 03 interaction: tap to spray

Owner's brief: "product and offer, with interactive animation of the product and the CTA". The product is the real pack, cut out of the store's own photo (`hsx-pack-white.jpg`, background removed with Recraft via Kie.ai) and split into **pump head**, **bottle body** and **carton** (`assets/cut-*.png`). The pump really presses. The design is a deliberately different look from cards 01 and 02: a dark ink stage, a yellow spotlight and the yellow-framed offer.

| Moment | What happens | Clicks out? |
|---|---|---|
| Card appears | The bottle slides in from the left and the carton from the right. A green **"Bad breath"** cloud floats by the nozzle, a hand presses the pump and "TAP 3×" shows 3 empty dots. **The offer (1 bottle $29.99) and the CTA are on screen from the first frame** | no |
| Tap the bottle (each time) | The pump head presses down and the bottle squashes a little. A **mint mist** puffs toward the cloud with a soft "psst" (WebAudio white noise, tap only) and a small vibration. The cloud flinches and shrinks, a dot fills, and an ingredient card **flips** open: Green tea (polyphenols), then Lactobacillus (ferment), then Fresh mint (menthol) | **no** (`data-noclick`) |
| 3rd spray | The cloud is gone with a burst of stars, a **"Kissable!"** stamp lands, a chime plays, and the headline becomes "Kissable breath in 10 seconds." The offer's locked line ("Spray 3× to reveal your bonus") **unlocks**: FREE guide included, The No-Fight Spray Method, with its cover. The CTA bounces to **"Get It + Free Guide"** | no |
| First 450 ms after the unlock | Taps are ignored (no accidental click-out) | no |
| More taps on the bottle | More sprays, just for fun | no |
| Tap the CTA, the offer or anywhere else | `mraid.open(url)` | **yes** |
| No tap for 2.6 s | The bottle wiggles and the hand presses again. **It never plays by itself** | no |

**The CTA is animated too:** a mini bottle inside the button puffs mist every 2 s, a shine sweeps across it, it squashes when pressed, and it bounces and pulses once the bonus is unlocked.

**Honesty.** The guide comes with every order (so "unlocked" only reveals it; nothing is withheld from people who don't play). The ingredient names match the label and the product page. The "Bad breath" cloud and "Kissable!" stamp are illustrations of the brand promise, not a measured result. The "#1" claims guard in the tests caught a first draft that labelled the slots "Spray #1"; they now read "Spray 1".

## Card 04 interaction: brush vs spray (drag to switch)

Owner's brief: "another concept and another angle, always for our buyer persona". The angle is the persona's core pain, the **Brushing Battle**: lips clamped, head twisting, both of you upset, every night. The look is a fight poster (ink header with a notched edge, yellow hazard stripes, a red **VS** knob), different from 01 (photo + white panel), 02 (yellow sunburst) and 03 (dark stage). Both photos are the store's own: `hsx-brushing-fight.jpg` (a shih tzu shoving the toothbrush away, mirrored so the dog stays on the brush side of the split) and `hsx-v4-step-2-spray.jpg` (a calm labrador getting the spray, the real bottle in hand).

| Moment | What happens | Clicks out? |
|---|---|---|
| Card appears | The header drops in. The photo frame rises with the divider at 82%: mostly **THE BRUSH FIGHT**, a sliver of **THE 10-SEC SPRAY**. The VS knob beats, "← DRAG" and a hand sit on it. **The offer and the CTA are on screen from the first frame** | no |
| 1.4 s with no touch | **Ghost drag:** the hand pulls the divider to 64% and lets it spring back, every 3.6 s. It never completes the switch by itself | no |
| Drag the divider left | The spray photo is revealed. The scoreboard flips one row at a time with a tick sound and a tiny vibration: **Fight** (Lips clamped, head twisting → No wrestling match) at 72%, **Steps** (Brush + paste, every night → Lift, spray, praise) at 52%, **Time** (A nightly wrestling match → About 10 seconds) at 32% | **no** (`data-noclick`) |
| Release left of 75%, or just tap the photo | The divider glides to 0. A **"FIGHT'S OVER!"** stamp slams on, stars burst, a 4-note chime plays. The headline becomes "The brush fight is over." The **Autopilot** toggle switches ON and the CTA bounces to **"End the Brush Fight"** | no |
| Release right of 75% (a tiny drag) | The divider springs back to the start | no |
| First 450 ms after the switch | Taps are ignored. The click that ends a drag is ignored too (350 ms), even if the finger left the photo | no |
| After the switch: tap the photo, the CTA or anywhere | `mraid.open(url)` | **yes** |
| Before the switch: tap anywhere but the photo | `mraid.open(url)` ("Switch & Save 20%") | **yes** |

**The offer is the store's live Subscribe & save plan** (selling plan 8841035992, "Delivered every 30 Days or cancel anytime", 20% off; 1 bottle $29.99 → $23.99, checked against `/products/clean-pet-oral-care-spray.js` on 2026-12-07). The landing page already opens with Subscribe & save selected, so the click lands on the same offer. The card states the recurring terms next to the price ("Delivered every 30 days. Skip or cancel anytime.") and shows the one-time price ($29.99) as the alternative. The free No-Fight Spray Method guide comes with every order. The scoreboard wording comes from the product page's comparison table and problem copy. No other dog-care product is named. `tests/test_endcards.py` checks the terms, the one-time price, the daily figure and the scoreboard source.

**Two JPG stills:** the main one is the split itself (divider at 60%, the first row flipped). It's rendered by the card's own `window.hsxSplit()`, which the verifier calls through `<meta name="hsx:stills" content="hsxSplit:split,reveal:switched">`. `-switched.jpg` is the finished state.

## Card 05: simple promise (no price)

Owner's briefs: (1) "a simple one with just the product and the CTA, no price, just free shipping and the 90-day guarantee, like the attached, under our branding"; (2) **v2**: "make this one with better bg and more perceived value". HTML **222 KB**.

| Element | v2 |
|---|---|
| Background | Warm sand radial gradient (the studio shot's own colours), a soft sun glow top right, a slowly drifting leaf shade and white sparkles twinkling |
| Headline | **Fresh Breath, / No Brushing** (ink and red), and an ink pill: "The **10-second** daily spray for dogs" |
| Product | The store's studio photo (`hsx-pack-plinth.jpg`: bottle and carton on a travertine plinth, leaf shadows, mint and green tea), feathered into the background, breathing slowly, with a light sweep every 4.5 s |
| Seal (left of the bottle) | Red ring "90-DAY MONEY-BACK GUARANTEE •" turning around **90 DAYS** ♥, stamping in at 0.7 s |
| **In every order** (perceived value, no price) | Four tiles, on screen from the start: **100 ml**, about 30 days of daily use (the product page's figure) · **Bonus guide** No-Fight Spray Method (PDF), with its real cover and a **FREE** tag · **Shipping**, standard, every order, **FREE** · **90 days** money-back guarantee |
| CTA | **Shop Now →**: yellow pill, pulse and shine |
| Fine print | "**Free standard shipping** on every order · **90-day money-back guarantee**: email us within 90 days of delivery for a full refund · Guide emailed with your order" |

**Everything is on screen from the first frame** (owner: "display everything directly"): no headline, tile or button waits behind an entrance animation, so the card reads the same in a viewer that turns motion off. Only decoration moves: the seal turns, the photo breathes and catches a light sweep, the tile icons nudge in turn, sparkles twinkle, the CTA pulses and shines. The verifier now checks every card for this (2g): any text that shows during playback must also show with motion off.

Everything in the value grid is something every order really gets: the guide is the one gift on every order ("Every order: The No-Fight Spray Method", `build/content.py`), and the test allows "guide" on a no-price card only for that guide, said as emailed. v1 (the cutout bottle and carton, leaves, rays and a FREE SHIPPING sticker) is in git history.

A tap anywhere opens the product page with `mraid.open()`. There is no interaction to play, by design ("simple"). No price, bundle or gift is named, and the tests check that.

### The two claims, and when this card may run

- **Free shipping: live.** The store's delivery profile charges US Standard **$0.00** (Express is $5.97, so the fine print says "free *standard* shipping"). Checked in the Shopify admin on 2026-12-07.
- **90-day money-back guarantee: not live yet.** The published refund policy (updated Nov 30, 2026) says "Our standard policy does not offer change-of-mind returns". The 90-day guarantee is in the v9 refund policy (`build/policies.py`, `shopPolicyUpdate REFUND_POLICY`), which is waiting for the owner's go-ahead. **Don't upload card 05 to Pangle until that policy is published.** An ad may only promise what the store honours, and Pangle's review compares the ad with the landing page and policies. `python3 ads/pangle-endcards/check_live_claims.py` reads the live refund policy and prints **HOLD** or **OK** (exit 1 or 0).
- Every other card still may not say "free shipping" or "guarantee". A card unlocks those words only by declaring the claim (`"claims": ("free_shipping", "guarantee_90")`). `test_declared_claims_are_backed` checks that each declared claim is sourced in `build/content.py` and `build/policies.py`, that the fine print states the terms, and that the card is listed as on hold until the policy is live.

## Card 06: the owner's video, with our animation and CTA

Owner's brief: "use this one with animation and CTA", with a 3.8 s, 720x1280 clip: a golden retriever's lip lifted, a spray, a thick foam on the teeth that melts away.

| Layer | What it does |
|---|---|
| The clip | Re-encoded to 576x1024 H.264 (main profile, no audio, 251 KB; `assets/vid-06-spray-clip-576.mp4`) and embedded in the HTML as the `<video>`'s own `src` (a base64 `data:` URL), so **it plays even where scripts are blocked** (e.g. a sandboxed preview). If a WebView refuses `data:` video, the script replays the same bytes from a **Blob URL**. Underneath it sits the same clip as a **looping animated WebP** (`assets/vid-06-spray-loop.webp`, 504x896, 20 fps, 939 KB), so the clip still loops in a viewer that blocks video altogether; the video is only shown once it is really playing, so a blocked one never paints black over the loop. It autoplays **muted, inline and looping** (the combination every iOS and Android WebView allows) and pauses when the card is hidden. A yellow story progress bar runs along the top |
| Poster | The clip's frame at 1.3 s (`assets/vid-06-poster.jpg`): shown until the clip plays, when autoplay is refused, with reduced motion, and in the JPG still |
| Top | Logo, a "● 10-SEC ROUTINE" chip, **No brush. / Just spray.**, "Helps freshen dog breath in about 10 seconds a day" |
| Bottom | **No brush · No rinse · Mint fresh** chips pop up in a row at 0.9/1.3/1.7 s (the product page's own words); **Get Fresh Breath →** pulses with a shine, and a hand taps it from 3 s; "Free standard shipping on every order · Xylitol-free" |

A tap anywhere opens the product page with `mraid.open()`. The HTML is 1.7 MB (limit 5 MB). The verifier checks that the clip really plays (time advancing, embedded source, muted, inline), that it still plays with scripts blocked, that the looping image takes over when video is blocked (with and without scripts), that it loops past 3.8 s, that the progress bar moves, that a tap on the video clicks out exactly once, and that with reduced motion it stays on the poster.

**Owner's decision (2026-12-07): the clip is used as supplied.** It shows a different bottle (white and orange, "PET ORAL CARE SPRAY", not the yellow Housueioae pack) and a foam, while the product page describes a fine mist. The owner was told and chose to keep it. Our overlay makes no cleaning, plaque or tartar claim. **Owner's second decision (same day): no product image on this card**; the video carries the product, so the overlay is copy, chips and CTA only, and more of the clip stays visible. The banned-claims test runs on this card like every other. The JPG still uses the 1.3 s frame, so the other bottle isn't in the static image.

## Pangle specs and how each is met

| Spec | How it's met | Checked by |
|---|---|---|
| HTML: `.html`, ≤ 5 MB | One file of about 340 KB. Photos are inlined as JPEG data URIs and Poppins as inlined WOFF2 (latin subset, 4 weights) | `tests/test_endcards.py`, and `build_endcards.py` refuses to write a card over 5 MB |
| Click to the landing page must use `mraid.open()` | Tapping anywhere on the card (except the interactive gift and the × button), or on a CTA, calls `mraid.open(url)`. When the container is still `loading`, the card waits for MRAID `ready`. A second tap within 700 ms is ignored, so one tap opens one page. With no MRAID (a desktop preview), it falls back to `window.open` | `render_and_verify.js` in Chromium with a mock MRAID: the loading→ready path, the CTA path, the fallback path, plus every interactive step: card 01's gift (tap opens without clicking out, the guard, Back, the sheet CTA, idle auto-open) and card 02's wheel (idles, SPIN doesn't click out, the game spin lands on the prize 5 out of 5 times, the guard, the prize CTA, an idle card waits for the player with a nudge) and card 03's spray game (pump press, mist, 3 ingredients, the cloud clears, the bonus unlocks, the guard, the CTA, idle wiggle) |
| No external requests | None at all, not even `<script src="mraid.js">`: Pangle's uploader rejects it ("Embed all images, fonts, scripts, and media in the HTML file. Detected: external script reference: mraid.js") because its WebView injects `window.mraid` itself. The click code looks `mraid` up at tap time, so it works whether the SDK injects it before or after the page loads, and falls back to `window.open` in a plain browser | Both the test and the verifier list every request |
| Image: `.jpg/.jpeg/.png`, ≤ 10 MB, 9:16, min 270×480, recommended 640×1138 | A JPEG rendered from the same HTML at exactly 640×1138, 160–190 KB (card 01 also has a gift-sheet variant). Each card's `<meta name="hsx:stills">` says which states are rendered | `tests/test_endcards.py` |
| Fits every screen | The layout uses a `--u` unit (1% of a 9:16 stage), so it scales on any phone. Taller phones get more photo, and wider screens centre the stage | The verifier tests 640×1138, 390×844, 360×640 and 768×1024 for overflow |

**Landing URL.** Every card opens `https://housueioae.com/products/clean-pet-oral-care-spray`, tagged `?utm_source=pangle&utm_medium=endcard&utm_campaign=pangle-endcards&utm_content=ec<NN>-<slug>`. That lets Shopify analytics show which card sold.

**The Lark guide.** The ByteDance Lark guide the owner linked (`bytedance.larkoffice.com/wiki/AZ6cwcpBfinkztklyX2cVf81ntc`) needs a Lark login, so it couldn't be read from here. The specs above come from the owner's brief and the MRAID 2.0 standard. If the guide has extra rules, such as a required close button, a safe area or forbidden words, paste them in and every card will be updated.

## Claims rules (same as the store)

- Prices are only what the store charges today: $29.99, $59.98 for 3 and $89.97 for 5, plus subscribe & save 20% at $23.99. This was checked against the live product JSON on 2026-12-07. Per-day figures assume 30 days a bottle. There are no former prices and no "SAVE %" anchors.
- Banned: "vet recommended", free shipping, a guarantee (both still need v9 plus the policies to go live), "cure", "removes tartar", review counts or stars, sold counts, countdowns, "limited", "Made in USA" and "clinically proven". `tests/test_endcards.py` fails the build on any of these.
- Breath and oral-care benefits use the store's wording: "kissable breath", "fresher", "supports". No medical outcome is claimed.

## Build, render, verify

```bash
python3 ads/pangle-endcards/build_endcards.py          # writes the .html files
node ads/pangle-endcards/render_and_verify.js          # JPGs + click/layout checks in Chromium
python3 -m unittest tests.test_endcards -v             # spec, claims and reproducibility tests
```

Brand assets used: `logo/housueioae-logo.svg`, and the store photos copied into `ads/pangle-endcards/assets/` (the same files as on the Shopify CDN). Poppins is from Google Fonts under the SIL Open Font License, which allows embedding.

## Card 07: Before / the goal

Owner's brief: "make a new one with before and after", with `pet-oral-comparison-collage.avif`. The collage's two before/after pairs are the **supplier's photos**, the same ones on the product page (`hsx-goal`, v8), cropped here into `assets/hsx-07-pair*-{before,goal}.jpg`.

| Element | What it does |
|---|---|
| Header | Logo and an ink chip "THE GOAL FOR THEIR TEETH" |
| Headline | **Get there with your vet.** / Stay there with **10 seconds a day.** (the product page's own heading) |
| Two frames | Before on the left, The goal on the right, split by a white divider with a yellow knob. From 1.2 s the divider sweeps to show nearly all goal, then nearly all before, then rests at the middle (5 s loop; the second frame starts 0.6 s later). The JPG still is the middle split |
| Bottom | **Start the Daily Spray →** with a shine; fine print: "Supplier photos, not results of this spray. Hardened tartar needs a professional cleaning; the spray is the daily part. · Free standard shipping" |

**Why "The goal", not "After".** Each "after" is visibly the same photo cleaned up (same fingers, same lips), and a spray can't take off hardened tartar. Labelled "After" next to our product, it would read as the spray's result: a false performance claim under FTC Act §5, and a likely Pangle/TikTok ad-review rejection. So the card keeps the product page's framing: the goal is reached with a **vet cleaning**, and the spray is the daily habit that keeps it. `tests/test_endcards.py` checks the framing and the disclosure, and fails if the card says "after", "whiter" or a timeline.

The whole card is one link. HTML 280 KB.

## Card 08: Lift. Spray. Done.

Owner's brief: "now with an image of a dog using the spray".

**The photo** (`assets/hsx-08-beagle-spray.jpg`) is a new AI scene: Nano Banana 2 via Kie.ai, with the store's pack photo (`hsx-pack-white.jpg`) as the reference so the bottle is ours. A calm beagle on a cream sofa, the owner's hand lifting its lip, the yellow Housueioae bottle spraying toward the teeth. Like the other AI scenes (CLAIMS-CHECKLIST, v4), it shows how the routine is done, not a measured result. The label's brand name wraps around the bottle, so it reads "…SUEIOAE".

| Element | What it does |
|---|---|
| Header | Logo, **Lift. Spray. Done.**, "No brush, no wrestling match. Fresher breath in about 10 seconds a day." (the product page's own words) |
| Steps | 1 Lift the lip, 2 Spray, 3 Praise. Each lights up yellow in turn (3.6 s a beat, 10.8 s loop) |
| On the photo | During "Spray" a mint mist puffs from the nozzle to the teeth; during "Praise" a red heart pops by the dog's head; a fixed "About 10 sec" chip |
| Bottom | **Try the 10-Second Spray →** with a shine; "Free standard shipping on every order · Xylitol-free" |

The photo keeps its own proportions and is cropped only at the sides on taller screens, so the mist and heart stay on the nozzle and the dog at every size. The JPG still shows step 2 lit. The whole card is one link. HTML 284 KB.

## Card 09: Why dog parents switch (category reviews)

Owner's brief: "another one with review concept", with the product page's slide 11 as the reference.

**Housueioae has no reviews of its own yet**, so, exactly like slide 11 and section 16 of the product page, the card quotes real reviews of **other brands'** daily sprays:

| Card | Reviewer's stars | Platform · year | Product reviewed | Source |
|---|---|---|---|---|
| "…my dog actually lets me spray it directly into his mouth **without a fuss**… I can finally enjoy close-up snuggles again without holding my breath!" | 5 | Amazon · 2026 | Dental Fresh Oral Spray | `content.REVIEWS[0]` |
| "Took my dog about 3 days to get used to this spray. Now she let's me spray her teeth **no problem**. She likes the taste and it helps her bad breath." | 5 | Amazon · 2026 | Arm & Hammer Complete Care Dog Dental Spray | `content.REVIEWS[3]` |
| "Great support between dentals. I use it right before their dinner so they **associate it with happiness**…" | 4 | Chewy · 2026 | TropiClean Fresh Breath Oral Care | `content.REVIEWS[8]` |

Every quote is pulled from `build/content.py` at build time (sources and full text in `research/review-sources.csv`), with "…" marking each cut; the build fails if an excerpt isn't verbatim. Each card names the product it reviews and shows that reviewer's real stars. **Owner's call (2026-12-07): no "Amazon" on the card**, so the Amazon quotes show only the year and "Review of …"; the Chewy quote still says "Chewy". The sources stay in `build/content.py` and `research/review-sources.csv`. The eyebrow says "Real reviews of daily dental sprays" and the fine print says "Word-for-word reviews of other brands' sprays, not of Housueioae." `tests/test_endcards.py` checks all of it (`test_category_reviews_are_verbatim_and_disclosed`); "review" and star ratings are allowed only on a card that declares `category_reviews`.

**Before running it:** this carries the same open item as the product page (CLAIMS-CHECKLIST **B2**: legal review of using other brands' reviews, and their brand names, in an ad). Ad review may also reject competitor brand names. Once Housueioae has its own reviews, swap them in here.

Motion: the cards drop in at 0.5/1.1/1.7 s, the highlighter sweeps at 1.2/1.8/2.4 s, then each card glows in turn (7.2 s loop). The whole card is one link. HTML 72 KB.

## Card 10: Kissable breath, the owner's image

Owner's brief, in two steps: "generate another one with this image" (an AI image of a woman in **vet scrubs with a stethoscope**, under a "Veterinary Care" sign, holding the bottle next to a golden retriever, with baked-in text "HOUSEUEIOAE", "Pet Tooth Cleaning Spray", "Keep Your Pet's Smile Healthy!" and three ingredient icons). A first version regenerated the scene at home; the owner then asked: **"use our image"**. So the card now uses `assets/hsx-10-owner-vet-image.jpg` exactly as supplied (1254x1254, placed full width).

**What is covered, and why.** One wall-coloured SVG path (`#eee9e6`, sampled from the image, blurred so it has no edge) hides two things without redrawing anything:

* the baked header: "HOUSEUEIOAE" misspells the brand, and "Keep your pet's smile healthy!" is a health claim. Our live header replaces it;
* the "Veterinary Care" sign, traced around her hair.

**The risk the owner accepted.** Scrubs and a stethoscope next to the product can still read as a veterinary endorsement nobody has given (FTC Endorsement Guides, 16 CFR 255; CLAIMS-CHECKLIST "Vet authority"). The owner chose this image knowing that. What we control: no vet, clinic, doctor, "recommended" or "healthy" word anywhere on the card, and the clinic sign out of the frame. The at-home version stays in git history if the network or legal pushes back.

| Element | What it does |
|---|---|
| Header | Logo, **Pet Tooth Spray / for Fresh Breath**, the hand-written line *"Closer kisses, no brushing!"* with a yellow swoosh that draws itself |
| Photo | The owner's image; its three baked ingredient icons (green tea polyphenols, Lactobacillus ferment, fresh mint menthol: the label's own) stay. A white glint on the bottle, a red heart floating up from the dog |
| Bottom | Chips *Xylitol-free · No brushing · About 10 sec a day*, **Get Kissable Breath →** with a pulse and a shine, "Free standard shipping on every order" |

Every word is on screen from the first frame (only the swoosh, glint, heart and CTA move). A test keeps vet, clinic, doctor, "recommend" and "healthy" off this card and checks the cover is in place. The whole card is one link. HTML 311 KB.

