"""Dinosaur Toilet Freshener: sales page content (v7). Facts: the product listing; experts: research/v7-sources.md §5.
Guardrails: the cute shape is the risk the sources describe, so the page says plainly, more than once, that it is not a toy;
no germ, disinfecting or odour-elimination claims; no promised lifespan; never combined with other tank treatments or bleach;
placement only "as the package directs". The product carries the store tag needs-ip-review (raised with the owner)."""
from .common import SHIP_FACT, WHO_FACT, SHIPPING_ROW, RETURNS_ROW, FAQ_SHIPPING, FAQ_DAMAGED, guarantee

SRC_PC_TOILET = "https://www.poison.org/articles/toilet-bowl-cleaner-automatic"
SRC_APC = "https://poisoncenters.org/news-alerts/9202120"
SRC_ACI_POISON = "https://www.cleaninginstitute.org/prevent-poisoning-home"

P = {
    "slug": "dino-freshener", "handle": "clean-dinosaur-toilet-freshener", "suffix": "clean-dino-freshener",
    "title": "Dinosaur Toilet Freshener", "product_id": 10453459730648, "variant_id": 53304116412632,
    "white": "clean-18-white.png", "unit": "freshener", "units": "fresheners",
    "badge": "Peach|scent",
    "subscribe_default": True,
    "hero": {
        "eyebrow": "Housueioae <span>·</span> Dinosaur Toilet Freshener <span>·</span> Peach",
        "headline": "Peach-fresh flushes, <em>from inside the tank.</em>",
        "summary": ("A pink dinosaur-shaped container holding a peach-scented solid cleaning and freshening refill for compatible toilet tanks. "
                    "Lift the lid, place it exactly as the package directs, close the lid. It works out of sight, with the flush."),
        "benefits": [
            "<strong>Peach scent</strong> from a solid freshening refill",
            "<strong>Sits inside the tank,</strong> out of sight once the lid is on",
            "<strong>200 g</strong> in a container about 7.1 × 7.1 × 11.5 cm",
            "<strong>Placed in seconds</strong>, exactly as the package directs",
            "<strong>Not a toy:</strong> store it up, away and out of children's sight",
        ],
        "honest_note": ("<strong>Please read:</strong> it looks cute, but it's a household cleaning product, not a toy. "
                        "Keep it up, away and out of sight of children and pets, and never combine it with other tank treatments."),
        "laurel_text": "Poison centres warn that bright cleaning products can look like toys to children. Here's what they advise.",
    },
    "picker": {"headline": "HOW MANY FRESHENERS?", "captions": ["One bathroom", "Main + guest bathroom", "Every bathroom"],
               "badges": ["", "MAIN + GUEST", ""]},
    "accordions": [
        ("Specifications", "<p>Colour: pink. Scent: peach. Net content: 200 g. Approximate dimensions: 7.1 × 7.1 × 11.5 cm (L × W × H). Quantity: 1 piece per unit.</p>"),
        ("How to use", "<p>Check toilet-tank compatibility and the package's placement instructions. Prepare and place the product exactly as directed, "
                       "clear of the flush valve and the float. Close the tank lid.</p>"),
        ("Safety", "<p>Not a toy. Store it up, away and out of sight of children and pets. Do not combine with other tank treatments, bleach or any other "
                   "cleaning product. If it is swallowed, contact your local poison control centre right away.</p>"),
        SHIPPING_ROW, RETURNS_ROW,
    ],
    "ticker": "Peach scent | Works from inside the tank | 200 g | Place it as the package directs | Not a toy | Store up and away",
    "problem": {
        "eyebrow": "Sound familiar?",
        "heading": "The doorbell rings. <em>You run for the bathroom window.</em>",
        "body": ["Guests are on the doorstep and you're opening windows, waving the air and hunting for the room spray.",
                 "The bathroom is clean. It just doesn't smell like you'd like it to when someone else walks in."],
        "image_tag": "Guests at the door",
    },
    "root": {
        "eyebrow": "Why it happens",
        "heading": "Room sprays work in the air. <em>The flush starts in the tank.</em>",
        "body": ["A room spray only helps when someone remembers to use it, and it goes into the air rather than where the water comes from.",
                 "Every flush sends water from the tank into the bowl. That's why tank fresheners sit there, working with each flush instead of on demand."],
        "points": [
            ("On demand vs. every flush", "A spray needs a hand on the can. A tank freshener is already in place when the handle is pressed."),
            ("Out of sight, not out of mind", "A tank product still needs handling with care: it's a cleaning product, wherever it sits."),
        ],
        "image_tag": "Inside the tank",
    },
    "solution": {
        "eyebrow": "The simple fix",
        "heading": "A peach-scented helper <em>that lives in the tank.</em>",
        "body": ["The Dinosaur Toilet Freshener is a pink container holding a solid, peach-scented cleaning and freshening refill. "
                 "Lift the tank lid, place it exactly as the package directs, and close the lid.",
                 "From then on it sits in the tank, out of sight, adding its peach scent as you flush. No spraying in a hurry when the doorbell rings."],
        "cta": "Get the toilet freshener",
        "image_tag": "In the tank",
    },
    "mech": {
        "eyebrow": "How it works",
        "heading": "Simple by design. <em>Here's what happens in the tank.</em>",
        "lead": "No batteries, no sprays, no timers. Just a solid refill in the tank water.",
        "steps": [
            ("It sits in the tank", "Placed as the package directs, clear of the flush valve and the float."),
            ("Water surrounds the refill", "The solid peach-scented refill sits in the tank's clear water."),
            ("Every flush carries it", "When you flush, tank water flows into the bowl with a peach scent."),
            ("The lid stays closed", "It works out of sight, and out of reach, inside a closed tank."),
        ],
        "details_title": "What you're getting",
        "details": [
            ("Scent", "Peach", "A peach-scented solid cleaning and freshening refill.", "detail", True),
            ("Size", "200 g · 7.1 × 7.1 × 11.5 cm", "The approximate size of the dinosaur-shaped container.", "plinth", True),
            ("Placement", "Inside the tank", "Lowered by its cord loop, clear of the flush valve and the float.", "step2", False),
            ("Care", "Not a toy", "Stored up, away and out of sight of children and pets before use.", "hero", False),
        ],
        "callout": ("<p><strong>It looks cute. It is not a toy.</strong> Poison centres warn that brightly coloured cleaning products can look like toys "
                    "or candy to children. Keep it out of sight and reach before use, and if any is swallowed, contact your local poison control centre right away.</p>"),
        "cta": "Get the toilet freshener",
    },
    "benefits": {
        "eyebrow": "Why you'll like it",
        "heading": "One less thing <em>to think about before guests arrive.</em>",
        "lead": "What a tank freshener adds to bathroom upkeep.",
        "items": [
            ("leaf", "Peach scent", "A peach-scented refill instead of a hurried blast of room spray."),
            ("drop", "Works with the flush", "It sits in the tank water, so it's in place every time the handle is pressed."),
            ("shield", "Out of sight", "Inside a closed tank, not on a shelf or the back of the toilet."),
            ("clock", "Seconds to place", "Lid off, place it as directed, lid on."),
            ("heart", "A little cheerful", "A pink dino in the tank, even if only you know it's there."),
            ("calendar", "Part of the routine", "One small step in your regular bathroom upkeep."),
        ],
        "cta": "Get the toilet freshener",
    },
    "ba": {
        "eyebrow": "Before & after",
        "heading": "From last-minute panic <em>to ready for guests.</em>",
        "before": ("Before", "The five-minute scramble", "Spraying the air, towel on the floor, window fogged up."),
        "after": ("After", "Calm before the doorbell", "What a settled bathroom routine looks like. Illustrative photos; scent is personal and results vary with the toilet and household."),
        "cta": "Get ready for guests",
    },
    "steps": {
        "eyebrow": "How to use",
        "heading": "Lid off. Place it. <em>Lid on.</em>",
        "lead": "Check the package's compatibility and placement instructions first.",
        "steps": [
            ("First", "Lift the lid", "Lift the tank lid off and set it down safely on a folded towel."),
            ("Then", "Place it as directed", "Lower it by its cord loop into the tank, exactly as the package directs, clear of the flush valve and the float."),
            ("Finally", "Close the tank", "Put the lid back on. Store any spares up, away and out of children's sight."),
        ],
        "tips": "Never combine with other tank treatments | Never mix with bleach or other cleaners | Not a toy: store up and away | Wash your hands after placing it",
        "cta": "Get the toilet freshener",
    },
    "compare": {
        "eyebrow": "Compared",
        "heading": "Where a tank freshener <em>fits in.</em>",
        "lead": "Every option has its place. Here's an honest look.",
        "cols": ["Aerosol room spray", "Toilet rim block", "Scented candle"],
        "rows": [
            ("Works with every flush", "no", "yes", "no", "yes"),
            ("Out of sight once placed", "no", "no", "no", "yes"),
            ("No open flame", "yes", "yes", "no", "yes"),
            ("Scents the whole room on demand", "yes", "no", "Partly", "no"),
            ("Needs safe storage away from children", "yes", "yes", "yes", "yes"),
        ],
        "footnote": ("<p><strong>Honest note:</strong> every one of these needs storing safely. A tank freshener works with the flush; "
                     "for scenting a room on demand, a spray or candle does a different job. Never combine tank products.</p>"),
    },
    "experts": {
        "eyebrow": "What the experts say",
        "heading": "Fun shape, <em>serious storage.</em>",
        "body": ["Poison centres and the cleaning industry agree: the cuter a cleaning product looks, the more carefully it needs storing. We'd rather tell you that up front."],
        "points": [
            ("Up, away and out of sight", "Poison Control says to keep all types of toilet bowl cleaners up, away and out of sight of children.", "Poison Control", SRC_PC_TOILET),
            ("Bright packaging attracts kids", "America's Poison Centers warns that, to a naturally curious child, brightly coloured cleaning products can resemble candy and toys.", "America's Poison Centers", SRC_APC),
            ("Containers are not toys", "The American Cleaning Institute reminds families that cleaning product containers are not toys.", "American Cleaning Institute", SRC_ACI_POISON),
            ("Don't combine products", "Poison Control says not to combine toilet bowl cleaner and bleach.", "Poison Control", SRC_PC_TOILET),
        ],
        "image_tag": "Store it safely",
    },
    "facts": {
        "eyebrow": "Product facts",
        "heading": "Nothing hidden. <em>Here's exactly what you get.</em>",
        "lead": "Everything to check before it goes in your tank, and who you're buying from.",
        "facts": [
            ("What it is", "Dinosaur-shaped container with a solid cleaning and freshening refill for compatible toilet tanks"),
            ("Scent", "Peach"),
            ("Colour", "Pink"),
            ("Net content", "200 g"),
            ("Size", "About 7.1 × 7.1 × 11.5 cm (L × W × H)"),
            ("In the box", "1 dinosaur toilet freshener per unit"),
            ("Safety", "Not a toy. Store up and away from children and pets; never combine with other tank treatments"),
            ("Shipping", SHIP_FACT),
            ("Who we are", WHO_FACT),
        ],
    },
    "dream": {
        "eyebrow": "Picture this",
        "heading": "Dinner with friends, <em>nothing to worry about.</em>",
        "body": ["Pasta on the table, glasses topped up, someone heading to the bathroom mid-story, and you don't give it a second thought.",
                 "Not a perfect home. Just one where the bathroom is quietly ready."],
        "cta": "Get the toilet freshener",
        "image_tag": "Dinner party",
    },
    "kit_box_line": "The freshener itself",
    "kit_box_text": "A pink dinosaur-shaped container with a peach-scented solid refill and a cord loop for placing it, 200 g.",
    "offer": {
        "eyebrow": "Choose your quantity",
        "heading": "Ready for <em>your next guests?</em>",
        "lead": "One for your bathroom, or one for every toilet in the house. The same price per freshener, whatever you choose.",
        "cards": [
            {"qty": 1, "badge": "", "title": "1 freshener", "subtitle": "One bathroom", "points": "1 × 200 g peach toilet freshener | Placed as the package directs", "button": "Get 1 freshener", "featured": False},
            {"qty": 2, "badge": "Main + guest", "title": "2 fresheners", "subtitle": "Two bathrooms", "points": "2 × 200 g | Main bathroom and guest toilet", "button": "Get 2 fresheners", "featured": True},
            {"qty": 3, "badge": "", "title": "3 fresheners", "subtitle": "Every bathroom", "points": "3 × 200 g | Store spares up and away", "button": "Get 3 fresheners", "featured": False},
        ],
        "urgency": "<p><strong>Plan ahead:</strong> delivery takes a few weeks, so if you're hosting soon, order now. Store any spares up, away and out of children's sight.</p>",
    },
    "guarantee": guarantee(("The Ask-First Promise", "Not sure it suits your toilet tank? Email us before you order and we'll help you check the placement instructions.")),
    "scarcity": {
        "eyebrow": "What's actually scarce",
        "heading": "Not fresheners. <em>Relaxed evenings.</em>",
        "body": ["Nobody wants to spend the minutes before guests arrive spraying the bathroom.",
                 "Let the tank take care of the peach scent, and spend those minutes on the people coming over."],
        "cta": "Get the toilet freshener",
        "image_tag": "Evenings",
    },
    "faqs": [
        ("Is this a toy or a decoration?", "No. Despite its shape, it's a household toilet-care product. Keep it up, away and out of sight of children and pets."),
        ("What size is it?", "About 7.1 × 7.1 × 11.5 cm (L × W × H), with 200 g net content."),
        ("Can I use it in any toilet tank?", "Check compatibility and the package's placement directions first, and keep it clear of the flush valve and the float."),
        ("Can I use it with a bleach tablet or another tank product?", "No. Never combine it with other tank treatments, bleach or any other cleaning product."),
        ("How long does it last?", "We don't promise a number of weeks or flushes. It depends on your toilet, how often it's flushed and your water."),
        ("What's included?", "1 pink dinosaur-shaped toilet freshener, peach scent, 200 g, per unit. Accessories and display props are not included."),
        FAQ_SHIPPING, FAQ_DAMAGED,
    ],
    "slides": {
        "why": ("Peach-scented, inside the tank", ["Peach scent", "Works with every flush", "Out of sight once placed", "200 g refill"]),
        "how": "Lid off. Place it. Lid on.",
        "specs_note": "Not a toy. Store up, away and out of children's sight.",
    },
    "alts": {
        "hero": "Pink Dinosaur Toilet Freshener on a white bathroom shelf beside rolled peach towels and a trailing plant",
        "inuse": "A woman in a sage-green T-shirt lowering the pink dinosaur freshener by its cord loop into an open toilet tank",
        "problem": "A man opening a bathroom window and waving the air as guests arrive",
        "macro": "Looking down into an open, clean white toilet tank with clear water, the flush valve and the float",
        "before": "A small bathroom with a crumpled towel on the floor, a fogged window and a hand spraying an aerosol",
        "after": "The same bathroom with the towel hung on the rail and the window open to morning light",
        "step1": "Two hands lifting a toilet tank lid onto a folded towel, the dinosaur freshener waiting on the closed seat",
        "step2": "A hand lowering the dinosaur freshener by its pink cord loop into the clear water of a toilet tank",
        "step3": "The dinosaur freshener resting in a back corner of the tank as two hands close the lid",
        "dream": "Four friends laughing around a dinner table with pasta and wine in warm evening light",
        "plinth": "Pink Dinosaur Toilet Freshener on a travertine stone plinth",
        "detail": "Close-up of the pink dinosaur freshener's smiling face and cord loop on a white tiled shelf",
        "white": "Pink Dinosaur Toilet Freshener on a white background",
    },
}
