"""Offers, subscriptions and persuasion copy per product (Zed's brief of 13 Dec 2026).

One source for three outputs:
  make_decks.py        -> headline, subhead, section 13 (dream outcome), section 16 (offer stack + plan), FAQ objections
  build_sales_page.py  -> the offer card (gailc-sp-offer) and the subscribe-and-save box in the buy box (gailc-pdp)
  make_offers_doc.py   -> docs/OFFERS.md, with prices pulled from docs/PRICING.xlsx

Method: Hormozi's value equation (dream outcome up, likelihood up, time and effort down), a MAGIC-named offer,
a stack of real items, a risk-reversal promise, and a subscription matched to how fast the product is used.

Rules that keep this honest (Part 6):
  * A stack item is something that is really in the parcel (the supplier includes it today) or a service GAILC
    controls. Anything that still needs a yes from the supplier or Zed carries a [CONFIRM: ...] marker, which the
    theme shows only on preview themes.
  * No invented dollar values for bonuses, no fake "was" prices, no timers, no invented stock.
  * Oral care: no plaque, tartar, gum or disease claims; breath results only in buyers' own words (section 18).
  * Odor care: no kill / eliminate / germs / bacteria words. Care line on every odor page.
  * Probiotic and ear care: no health claims.
"""

# Brand-wide risk reversal (proposal; days and terms are Zed's call: LAUNCH_TODO A10).
GUARANTEE = {
    "name": "The GAILC Promise",
    "line": "If it is not right for your pet, email us within 30 days and we refund you. No need to send it back.",
    "todo": "[CONFIRM: The GAILC Promise: 30 days, refund without a return (proposal, A10)]",
}

# What every subscription gives, once a subscriptions app creates the selling plans (gate 5).
PROMISE = ("perk", "The GAILC Promise", GUARANTEE["line"] + " " + GUARANTEE["todo"])     # marker stays until Zed confirms A10

PLAN_PERKS = [
    "Subscriber price on every delivery",
    "Skip, pause, change or cancel from your account",
    "A reminder email before each delivery ships",
]
PLAN_TODO = "[CONFIRM: subscriptions app and selling plans (gate 5); account portal supports skip, pause and cancel]"

O = {}

# ------------------------------------------------------------------------------------------------ oral care
O["gailc-cat-dental-water"] = dict(
    who="Cat owners who gave up on brushing after the scratches, and feel guilty every time their cat yawns close by.",
    feel="You know mouth care matters. You also know your cat will never sit still for a brush. So nothing happens, and the guilt stays.",
    dream="Mouth care that happens every single day, at the water bowl, without catching your cat, and without the guilt.",
    headline="Mouth care your cat never has to fight",
    subhead="A few pumps in the water bowl. No brush, no towel wrap, no scratches. A routine that finally happens.",
    s13=("The guilt goes. The routine stays.", "Picture it: you fill the bowl, press the pump three times and walk away. Your cat drinks. That is the whole routine."),
    offer="The No-Fight Fresh Bowl Kit",
    lead="Everything you need to make mouth care part of the water bowl, starting with the first refill.",
    stack=[
        ("included", "Cat Dental Water", "A cat-only formula with a pump: 3 to 6 pumps per 100 mL of water."),
        ("included", "A start-slow plan", "Begin at 3 pumps while your cat gets used to the taste, then raise it. It is printed right here, so nobody has to guess."),
        PROMISE,
        ("perk", "A person answers your email", "Questions about your cat go to support@gailcpet.com, and a person replies."),
    ],
    system="SYS-3",
    plan=dict(id="SUB-DW", name="Fresh Bowl Plan", every=8, ships="The bottle size you choose", why="A new supply lands before the last bottle runs out, so the routine never breaks."),
    faqs=[
        ("Why not just buy a cheaper bottle at the pet store?", "You can. GAILC is for people who want a cat-only formula, a clear pump measure and a person to email. If it is not right for your cat, The GAILC Promise covers you."),
        ("What if my cat refuses the bowl?", "Start at 3 pumps and keep a bowl of plain water beside it. Most of the routine is patience in the first days. If it still does not suit your cat, email us."),
        ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships."),
    ],
)
O["gailc-pet-dental-water"] = dict(
    who="Owners who want mouth care for a cat or dog without wrestling a brush into a mouth.",
    feel="Brushing turns into a chase, so it stops. Then every close moment comes with a small worry you cannot fix.",
    dream="Fill the bowl, measure once, done. Mouth care that rides on something your pet already does every day.",
    headline="Fill the bowl. Mouth care done.",
    subhead="10 mL in every 100 mL of water, in a formula made for your cat or your dog. Nothing to hold, nothing to chase.",
    s13=("One more step in filling the bowl, and that is all", "Imagine mouth care as easy as pouring water: measure, mix, set the bowl down. No brush, no struggle, no second person."),
    offer="The Fresh Bowl Starter",
    lead="A full 300 mL bottle in the formula for your pet, with the measure printed so it is right every time.",
    stack=[
        ("included", "Pet Dental Water, 300 mL", "A cat formula and a dog formula, each clearly marked."),
        ("included", "A millilitre measure", "10 mL per 100 mL of drinking water. No pump counting."),
        PROMISE,
    ],
    system="SYS-2",
    plan=dict(id="SUB-DW", name="Fresh Bowl Plan", every=8, ships="The formula you choose", why="The bowl routine only works if the bottle never runs dry."),
    faqs=[
        ("Is it worth more than a basic water additive?", "It is made in separate cat and dog formulas, measured in millilitres, by a brand that answers your email. If it is not right, you get your money back."),
        ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships."),
    ],
)
O["gailc-pet-toothpaste-and-brush-set"] = dict(
    who="Owners who tried brushing once, met a clamped jaw and a wriggling pet, and quietly stopped.",
    feel="You feel like you are failing at something simple. The brush sits in a drawer and every vet visit reminds you.",
    dream="Short, calm sessions that start with a taste your pet likes, so brushing becomes a habit instead of a fight.",
    headline="Brushing that starts with a taste they like, not a fight",
    subhead="Chicken-flavoured paste in a pump and a brush sized for your pet. Short sessions, calm pets, a habit that sticks.",
    s13=("From a fight to a habit, one short session at a time", "Imagine reaching for the pump and your pet coming over to see what it is, because the first thing they meet is a taste they like."),
    offer="The Happy Brush Starter Kit",
    lead="The paste, the right-size brush, and a start that keeps the first sessions short and easy.",
    stack=[
        ("included", "Toothpaste, 80 g", "Chicken flavour, in a pump that doses a pea-sized amount."),
        ("included", "A brush sized for your pet", "Small for cats and small dogs, large for bigger dogs."),
        ("bonus", "A finger cot in the paste-only pack", "The supplier packs one with every 80 g paste, for the first sessions before the brush."),
        PROMISE,
    ],
    system="SYS-2",
    plan=dict(id="SUB-PASTE", name="Paste Refill Plan", every=8, ships="Your toothpaste", why="A fresh tube arrives as the last one runs low, so the habit you built does not stall."),
    faqs=[
        ("My pet clamps shut. Is this a waste of money?", "Start with the paste alone on a finger: just the taste, no brush. Keep it under a minute. The GAILC Promise covers you if it does not suit your pet."),
        ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships."),
    ],
)
O["gailc-pet-oral-care-spray"] = dict(
    who="Owners who notice their pet's breath at close range and want something quick for after meals.",
    feel="You love the closeness. You notice the breath. You feel bad for noticing.",
    dream="A quick press after dinner, in your pocket wherever you go, so close moments stay easy.",
    headline="Two presses after dinner, wherever you are",
    subhead="A 10 mL twist-and-press spray for dogs and cats. Small enough for a pocket, quick enough for every day.",
    s13=None,
    offer="The Pocket Fresh Spray",
    lead="One 10 mL spray that lives in your pocket or bag.",
    stack=[
        ("included", "Pet Oral Care Spray, 10 mL", "Twist, press two or three times, twist closed."),
        PROMISE,
    ],
    system="SYS-2",
    plan=dict(id="SUB-ORAL", name="Pocket Spray Plan", every=4, ships="A fresh 10 mL spray", why="A spare is already in the drawer when the one in your pocket runs low. [CONFIRM: presses per bottle, which sets the rhythm; supplier cost, which sets the price]"),
    faqs=[("Is it a replacement for brushing or dental water?", "No. It is a quick step for after meals. Brushing and dental water are separate routines in the GAILC range.")],
)
O["gailc-pet-toothbrush"] = dict(
    who="Owners whose brushing sessions drag because the brush is too big for the mouth.",
    feel="Every session feels long and clumsy, so you skip it.",
    dream="A session short enough that your pet barely minds, with teeth you can actually see.",
    headline="A brush small enough to finish before they mind",
    subhead="A small shaped head on a slim handle, so you can see what you are brushing and keep it short.",
    s13=None,
    offer="Add a fresh brush",
    lead="Best added to a toothpaste order: the guide recommends a fresh head every month.",
    stack=[("included", "GAILC Pet Toothbrush", "Small shaped head, slim handle, replaceable head."), PROMISE],
    system="SYS-2",
    plan=None,
    faqs=[("Why is it sold as an add-on?", "Shipping one brush on its own costs more than the brush. Added to a paste order or the Fresh Breath System, it rides in the same parcel.")],
)

O["gailc-dog-dental-water"] = dict(
    O["gailc-cat-dental-water"],
    who="Dog owners who have tried brushing, lost the wrestle, and now feel a pang every time their dog leans in for a kiss.",
    feel="You know mouth care matters. Your dog clamps shut at the sight of a brush. So nothing happens, and the guilt stays.",
    dream="Mouth care that happens every day, at the water bowl, without a wrestle, and without the guilt.",
    headline="Mouth care your dog never has to fight",
    subhead="A few pumps in the water bowl. No brush, no wrestle, no second person. A routine that finally happens.",
    s13=("The guilt goes. The routine stays.", "Picture it: you fill the bowl, press the pump and walk away. Your dog drinks. That is the whole routine."),
    stack=[
        ("included", "Dog Dental Water", "A dog formula with a dosing pump, for the water bowl."),
        ("included", "A start-slow plan", "Begin at the low end of the label's dose while your dog gets used to the taste, then raise it."),
        PROMISE,
        ("perk", "A person answers your email", "Questions about your dog go to support@gailcpet.com, and a person replies."),
    ],
    system="SYS-2",
    faqs=[
        ("Why not just buy a cheaper bottle at the pet store?", "You can. GAILC is for people who want a dog-only formula, a clear pump measure and a person to email. If it is not right for your dog, The GAILC Promise covers you."),
        ("What if my dog will not drink from the bowl?", "Start at the low end of the dose and keep a bowl of plain water beside it. If it still does not suit your dog, email us."),
        ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships."),
    ],
)

# ------------------------------------------------------------------------------------------------ grooming
O["gailc-pet-ear-cleaner"] = dict(
    who="Owners who know ear care matters but dread the messy bottle and the head-shaking battle.",
    feel="You put it off, then feel bad when your pet scratches at an ear.",
    dream="Ear care that takes a minute and ends with a shake: one sealed vial, a short massage, done.",
    headline="Ear care in one minute, ending with a shake",
    subhead="One sealed vial per session. A few drops, a short massage, a shake and a wipe. No messy bottle.",
    s13=("Ear care that is over before anyone minds", "Picture it: snap a vial, a few drops, a 20-second massage, and your pet does the rest with one good shake."),
    offer="The One-Minute Ear Routine",
    lead="Sealed single-use vials for the pet you have, so every session starts clean.",
    stack=[
        ("included", "Sealed single-use vials", "3 mL vials for cats, 5 mL vials for dogs. Open one, use it, done."),
        ("included", "A four-step routine", "Drops, massage, shake, wipe, printed so anyone in the house can do it."),
        PROMISE,
    ],
    system="SYS-6",
    plan=dict(id="SUB-EAR-D", name="Ear Care Plan", every=12, ships="The pack you choose", why="Regular ear care only happens if there is always a sealed vial in the drawer."),
    faqs=[
        ("My pet hates having its ears touched. Will this work?", "Keep the first sessions short: a few drops and a gentle massage, then let your pet shake. If it is not right for your pet, The GAILC Promise covers you."),
        ("My pet's ear looks sore. Should I use it?", "No. Ask your veterinarian first."),
        ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships."),
    ],
)
O["gailc-waterless-bath-spray"] = dict(
    who="Owners of pets who hate the tub, and owners with no time for a full bath every week.",
    feel="Bath day is a production, so the gaps get long and the cuddles get shorter.",
    dream="A fresh coat on an ordinary evening: no tub, no towels, no wet-dog chase.",
    headline="A fresh coat between baths. No tub, no towels.",
    subhead="A no-rinse coat spray for the days in between. Apply, leave it on, get back to the sofa.",
    s13=None,
    offer="The Between-Baths Fresh Kit",
    lead="One 200 mL no-rinse spray for the days a full bath is too much.",
    stack=[("included", "Waterless Bath Spray, 200 mL", "Apply to the coat as the can directs and leave it on."), PROMISE],
    system="SYS-6",
    plan=dict(id="SUB-BATH", name="Between-Baths Plan", every=8, ships="A 200 mL spray", why="The next can arrives before this one is empty, so the gaps between baths stay fresh. [CONFIRM: uses per can, which sets the rhythm]"),
    faqs=[("Does it replace a bath?", "No. It is for the days between baths.")],
)
O["gailc-dog-shampoo-and-conditioner"] = dict(
    who="Dog owners who wash with whatever is under the sink and end up with a coat that fights the brush.",
    feel="Bath day feels rushed and the result never matches the effort.",
    dream="A bath day you do not dread: two proper steps, and a dog you want to bury your face in afterwards.",
    headline="Bath day, done properly in two steps",
    subhead="Wash, then condition. Pump bottles made for dogs, so bath day is a routine, not a race.",
    s13=None,
    offer="The Two-Step Bath Day Set",
    lead="The matching pair: 350 mL shampoo and 250 mL conditioner.",
    stack=[("included", "Shampoo, 350 mL", "Lather, massage 3 to 5 minutes, rinse."), ("included", "Conditioner, 250 mL", "Work through the coat for 5 minutes, rinse and dry."), PROMISE],
    system=None,
    plan=dict(id="SUB-COAT", name="Bath Day Plan", every=8, ships="Your shampoo", why="Bath day keeps its rhythm when the bottle is never empty."),
    faqs=[("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships.")],
)
O["gailc-pocket-grooming-wipes"] = dict(
    who="Dog walkers with muddy paws at the door, and cat owners whose cat will not see a bath.",
    feel="Every walk ends with a detour to the bathroom, or a muddy sofa.",
    dream="The walk ends at the door: one glove wipe, a quick wipe-down, and straight onto the sofa.",
    headline="From the front door to the sofa, no bathroom detour",
    subhead="A glove-shaped wipe that stays on your hand. Wipe the coat, toss it, done.",
    s13=None,
    offer="The Door-to-Sofa Wipe Pack",
    lead="Glove wipes in resealable pocket packs, so there is always one by the door and one in the car.",
    stack=[("included", "Glove wipes, 10 per pack", "Slip one on, wipe, discard. Reseal to keep the rest moist."), PROMISE],
    system=None,
    plan=dict(id="SUB-WIPES", name="Walk Wipes Plan", every=4, ships="Your glove wipes", why="A pack by the door and one in the car, refilled every four weeks."),
    faqs=[("Why buy the 3-pack plan instead of one pack?", "One pack covers about ten walks. Three packs a month keeps one by the door, one in the car and one spare, and a single parcel keeps the price per wipe down."), ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships.")],
)
O["gailc-pet-finger-wipes"] = dict(
    who="Owners who want to care for the small spots: eyes, ear flaps, paw pads, teeth.",
    feel="The big jobs get done; the little spots get forgotten.",
    dream="The small spots get the same care as the big ones, in seconds.",
    headline="The small spots, finally cared for",
    subhead="A wipe that slips over one finger, for around the eyes, the ear flaps, paw pads and teeth.",
    s13=None,
    offer="The Little Spots Care Box",
    lead="40 finger wipes in 20 sealed packets.",
    stack=[("included", "40 finger wipes", "Two per sealed packet, so each one is fresh."), PROMISE],
    system=None,
    plan=dict(id="SUB-FWIPES", name="Little Spots Plan", every=6, ships="A box of 40 finger wipes", why="A fresh box lands before the last packet, so the small spots never wait. [CONFIRM: supplier cost, which sets the price]"),
    faqs=[],
)

# ------------------------------------------------------------------------------------------------ home and odor
O["gailc-pet-bowl-cleaning-mousse"] = dict(
    who="Owners who rinse the bowl, feel the film on their fingers, and wonder what is really in there.",
    feel="Your pet eats from it every day and it only ever gets a rinse.",
    dream="Feeding time with nothing nagging at you: a bowl as properly washed as your own plate.",
    headline="They eat from it every day. Give it a real wash.",
    subhead="One pump of dense foam, a wipe, a thorough rinse. A proper routine for the bowl your pet uses most.",
    s13=None,
    offer="The Clean Bowl Ritual",
    lead="The mousse, a loofah scrubber, and a routine you will keep.",
    stack=[
        ("included", "Bowl Cleaning Mousse, 300 mL", "One pump of foam on a damp pad, wipe, rinse thoroughly."),
        ("bonus", "A loofah scrubber", "The supplier packs one with every mousse bottle."),
        PROMISE,
    ],
    system=None,
    plan=dict(id="SUB-MOUSSE", name="Bowl Refill Plan", every=12, ships="Mousse for your pump", why="Refills arrive before the pump runs dry; the supplier adds a fresh foam pump head to repeat refill orders."),
    faqs=[("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships.")],
)
O["gailc-pet-odor-pump-spray"] = dict(
    who="Owners who walk in the door and brace for the smell of a spot they have not found yet.",
    feel="You love your pet. You hate that guests might notice before you do.",
    dream="Opening the door and smelling nothing in particular. Just home.",
    headline="Treat the spot, not the whole room",
    subhead="A 300 mL hand pump for floors and carpet, in a cat-home or dog-home bottle. No batteries, no charging.",
    s13=None,
    offer="The Spot-Free Home Kit",
    lead="The pump spray for the home you have, with clear directions for hard floors and carpet.",
    stack=[("included", "Pet Odor Pump Spray, 300 mL", "Cat-home or dog-home bottle."), ("included", "Surface directions", "Hard floors: pump, wait 1 to 2 minutes, wipe. Carpet: apply, wait, blot."), PROMISE],
    system="SYS-5",
    plan=dict(id="SUB-PUMP", name="Fresh Home Refill Plan", every=8, ships="The bottle you choose", why="A spare bottle is always under the sink when the next spot happens."),
    faqs=[("Do I spray it on my pet?", "No. Mist surfaces, not pets. Keep pets away until the area is dry."), ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships.")],
)
O["gailc-pet-odor-mist-sprayer"] = dict(
    who="Owners with several problem spots who are tired of pumping a trigger room by room.",
    feel="Spots get skipped because covering them all is a chore.",
    dream="One walk round the house and every spot is done.",
    headline="Every spot in the house, in one walk round",
    subhead="A powered handheld mist. Point, press, move on. Mist surfaces, not pets.",
    s13=None,
    offer="The One-Walk Home Mist Kit",
    lead="The powered sprayer with matching bottles.",
    stack=[("included", "Powered mist sprayer", "Press to mist. No pumping."), ("included", "Matching 150 mL bottles", "[CONFIRM: US pack contents and scent]"), PROMISE],
    system="SYS-1",
    plan=dict(id="SUB-ODOR", name="Fresh Home Refill Plan", every=8, ships="Refill bottles for your sprayer", why="The sprayer is only useful with liquid in it. Refills arrive before you run out."),
    faqs=[("Do I spray it on my pet?", "No. Mist surfaces, not pets. Keep pets away until the area is dry."), ("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships.")],
)
O["gailc-dog-pee-pads"] = dict(
    who="New puppy owners, small-dog owners and owners of older dogs who cannot always make it outside.",
    feel="You come home and look at the floor before you say hello.",
    dream="Coming home and greeting your dog first, because the floor is not a worry any more.",
    headline="Come home and say hello before you check the floor",
    subhead="Extra-thick pads that lie flat and give your dog one consistent spot to learn.",
    s13=None,
    offer="The New Puppy Floor-Saver Kit",
    lead="A full pack of extra-thick pads, and a 5-pad trial pack if you want to test the spot first.",
    stack=[("included", "40 extra-thick pads, size M", "An absorbent top over a backing that lies flat."), ("included", "A three-step training routine", "Lay it flat, guide your dog to it, reward straight away."), PROMISE],
    system="SYS-5",
    plan=dict(id="SUB-PADS", name="Pad Drop", every=4, ships="Your pads", why="Running out is how accidents restart. Pads arrive every four weeks."),
    faqs=[("Can I change the delivery rhythm as my dog learns?", "Yes. Change, skip or pause from your account."), ("Can I stop the subscription?", "Yes. Cancel from your account before the next delivery ships.")],
)

# ------------------------------------------------------------------------------------------------ litter
O["gailc-mineral-clumping-cat-litter"] = dict(
    who="Cat owners tired of clumps that crumble on the scoop.",
    feel="You scoop twice and the tray still is not right.",
    dream="Scoop once, lift the clump out whole, done.",
    headline="Clumps that come out whole on the scoop",
    subhead="Sodium bentonite clay that gathers wet granules into a clump you can lift out in one go.",
    s13=None,
    offer="Not offered yet",
    lead="Mineral litter is heavier than the 2 kg parcel limit on GAILC's current shipping line, so it is held until it can ship from US stock.",
    stack=[],
    system="SYS-4",
    plan=None,
    faqs=[],
    hold="Over the 2 kg parcel limit: needs US stock before it can be offered (gate 3: keep listed as coming soon, or unpublish).",
)
O["gailc-folding-litter-box"] = dict(
    who="Cat owners who travel, visit family, or need a second tray in a small home.",
    feel="Packing a rigid tray is a pain, and your cat hates a strange setup.",
    dream="Arriving anywhere and setting up your cat's corner in a minute.",
    headline="Your cat's corner, set up anywhere in a minute",
    subhead="A litter tray that opens into a freestanding box and folds flat again, with a scoop included.",
    s13=None,
    offer="The Anywhere Litter Corner",
    lead="The folding tray in your size, with the scoop.",
    stack=[("included", "Folding litter box", "40 × 40 cm or 45 × 45 cm, 15 cm sides."), ("bonus", "A litter scoop", "Included in the box."), PROMISE],
    system="SYS-4",
    plan=None,
    faqs=[],
)
O["gailc-cat-litter-companion"] = dict(
    who="Cat owners who change the tray on schedule and want the fresh-change feeling to last.",
    feel="Loose powders are messy and easy to forget, so they get skipped.",
    dream="A litter change with one extra step that never gets forgotten, because it is already measured.",
    headline="One sachet per change. Nothing to measure.",
    subhead="Premeasured 100 g sachets of probiotics, baking soda and enzymes. Tip one in, mix, done.",
    s13=None,
    offer="The Fresh Change Box",
    lead="Five premeasured sachets: one for each full litter change.",
    stack=[("included", "5 × 100 g sachets", "A blend of probiotics, baking soda and enzymes."), PROMISE],
    system="SYS-4",
    plan=dict(id="SUB-LITTER", name="Fresh Change Plan", every=4, ships="A box of 5 sachets", why="One sachet per full litter change, five in a box, a new box every four weeks. [CONFIRM: change rhythm]"),
    faqs=[("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships.")],
)

# ------------------------------------------------------------------------------------------------ nutrition and treats
O["gailc-liquid-probiotic-for-pets"] = dict(
    who="Owners who want a daily supplement routine without scoops, tubs and guesswork.",
    feel="Tubs sit open on the counter and you are never sure you measured right.",
    dream="A routine that is obvious every day: one sealed vial, no measuring, no doubt.",
    headline="A daily routine with nothing to measure",
    subhead="Sealed single-use vials: 3 mL for cats, 6 mL for dogs. Open one, follow the box, done.",
    s13=None,
    offer="The Daily Vial Routine",
    lead="Sealed vials in the size made for your pet.",
    stack=[("included", "Sealed single-use vials", "3 mL for cats, 6 mL for dogs."), PROMISE],
    system="SYS-7",
    plan=dict(id="SUB-PROB-C", name="Daily Vial Plan", every=4, ships="The box you choose", why="A routine only works if the next box is already in the fridge. [CONFIRM: serving size, which sets the delivery rhythm]"),
    faqs=[("Can I stop the subscription?", "Yes. Skip, pause or cancel from your account before the next delivery ships.")],
)
for h, meat, unit in (("gailc-baked-chicken-dog-treats", "chicken", "slice"), ("gailc-baked-duck-dog-treats", "duck", "slice"), ("gailc-baked-duck-and-sweet-potato-dog-treats", "duck and sweet potato", "stick")):
    O[h] = dict(
        who="Dog owners who reward often and want to know the day's total.",
        feel="Everyone in the house gives a treat, and by evening nobody knows how many.",
        dream="Reward every good moment and still know exactly where the day stands.",
        headline="Reward every good moment, and still know the total",
        subhead=f"Slow-baked {meat}, counted by the {unit} against the chart on the canister.",
        s13=None,
        offer="Counted Rewards Canister",
        lead="One canister with a daily chart by weight.",
        stack=[("included", "Baked treats canister", "[CONFIRM: supplier cost and net weight]"), PROMISE],
        system=None,
        plan=dict(id="SUB-TREATS", name="Reward Jar Plan", every=4, ships="A pack of the flavour you choose", why="The jar is never empty on a training day. [CONFIRM: supplier cost and net weight, which set the price]"),
        faqs=[],
        hold="No supplier cost yet: cannot be priced.",
    )
