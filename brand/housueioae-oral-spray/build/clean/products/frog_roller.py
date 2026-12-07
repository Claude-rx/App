"""Frog Lint Roller: sales page content (v7). Facts: the product listing; experts: research/v7-sources.md §2.
Guardrail: no allergy or dander claims; never rolled on a pet."""
from .common import SHIP_FACT, WHO_FACT, SHIPPING_ROW, RETURNS_ROW, FAQ_SHIPPING, FAQ_DAMAGED, guarantee

SRC_ACI_PETS = "https://www.cleaninginstitute.org/cleaning-tips/parents-and-caregivers/pets-and-clean-home"
SRC_ACI_ROOMS = "https://www.cleaninginstitute.org/cleaning-tips/home/room-guide"
SRC_UKY = "https://fcs.mgcafe.uky.edu/sites/fcs.mgcafe.uky.edu/files/Clothing%20Textiles%20Resource%20List.pdf"

P = {
    "slug": "frog-roller", "handle": "clean-frog-lint-roller", "suffix": "clean-frog-roller",
    "title": "Frog Lint Roller", "product_id": 10453458747608, "variant_id": 53304111005912,
    "white": "clean-04-white.png", "unit": "roller", "units": "rollers",
    "badge": "No sticky|sheets",
    "subscribe_default": False,
    "hero": {
        "eyebrow": "Housueioae <span>·</span> Frog Lint Roller <span>·</span> reusable",
        "headline": "Roll up loose pet hair. <em>No sticky sheets to peel.</em>",
        "summary": ("A frog-shaped manual lint roller for sofas, throws and bedding. Roll it back and forth over suitable fabric and "
                    "loose hair and lint gather in its built-in compartment. Open it, empty it, roll again."),
        "benefits": [
            "<strong>Collects loose hair and lint</strong> from suitable fabrics",
            "<strong>Built-in compartment</strong> holds what it picks up",
            "<strong>Reusable:</strong> no sticky sheets or refills to buy",
            "<strong>No batteries, no cord.</strong> Just roll by hand",
            "<strong>A cute green frog</strong> in plastic and nylon",
        ],
        "laurel_text": "Cleaning experts call shed pet hair the biggest challenge for pet owners. Here's what they recommend.",
    },
    "picker": {"headline": "HOW MANY ROLLERS?", "captions": ["For the sofa", "Living room + bedroom", "One for every room"],
               "badges": ["", "UPSTAIRS + DOWN", ""]},
    "accordions": [
        ("Specifications", "<p>Design: frog-shaped manual lint roller with a collection compartment. Material: plastic and nylon. "
                           "Colour: green. Quantity: 1 piece per unit.</p>"),
        ("How to use", "<p>Check the fabric is suitable and test a hidden area first. Roll gently back and forth without pressing hard. "
                       "Open the collection compartment and empty the lint after use. Never roll it on your pet.</p>"),
        ("What's included", "<p>1 green frog lint roller per unit. Display props and other items in the photos are not included.</p>"),
        SHIPPING_ROW, RETURNS_ROW,
    ],
    "ticker": "Reusable lint roller | No sticky sheets | Built-in collection compartment | No batteries | Sofas, throws, bedding | Test a hidden area first",
    "problem": {
        "eyebrow": "Sound familiar?",
        "heading": "You love the pets. <em>Your clothes and sofa show it.</em>",
        "body": ["You're heading out the door and your coat is wearing half the cat. Sit down in dark trousers and stand up covered in dog hair. "
                 "The throw you washed on Sunday is furry again by Tuesday.",
                 "And the sticky roller in the drawer? Out of sheets, again."],
        "image_tag": "Every day",
    },
    "root": {
        "eyebrow": "Why it keeps happening",
        "heading": "Shedding never stops. <em>Fabric holds on to it.</em>",
        "body": ["Dogs and cats shed every day, and woven upholstery and wool grip loose hair. A quick swipe of the hand just moves it around.",
                 "Sticky rollers do work, but every sheet gets used once and thrown away, and they always run out at the wrong moment."],
        "points": [
            ("The biggest challenge", "The American Cleaning Institute says managing shed pet hair around the home is the biggest challenge for pet owners.", "ACI", SRC_ACI_PETS),
            ("Sheets add up", "Every sticky sheet is used once, then binned. A reusable roller has nothing to peel."),
        ],
        "image_tag": "Up close",
    },
    "solution": {
        "eyebrow": "The simple fix",
        "heading": "Roll, collect, <em>empty, repeat.</em>",
        "body": ["The Frog Lint Roller is a manual roller with a built-in collection compartment. Roll it back and forth over suitable fabric "
                 "and loose hair and lint gather inside.",
                 "When you're done, open the compartment, empty it into the bin, and it's ready for next time. No sheets, no refills, no batteries."],
        "cta": "Get the frog roller",
        "image_tag": "Couch, cleared",
    },
    "mech": {
        "eyebrow": "How it works",
        "heading": "Simple by design. <em>Here's how it collects.</em>",
        "lead": "No adhesive, no motor. Just a roller, a compartment and your hand.",
        "steps": [
            ("Roll it forward and back", "Short back-and-forth strokes over the fabric, without pressing hard."),
            ("The roller picks up loose hair", "As it moves, it's designed to gather loose hair and lint from suitable fabric."),
            ("It ends up in the compartment", "What it collects goes into the built-in compartment, not onto your hands."),
            ("Empty it and go again", "Open the compartment over the bin, empty it, and close it for next time."),
        ],
        "details_title": "What it's made of",
        "details": [
            ("Body", "Frog-shaped plastic body", "Green, with frog-ear details and an easy-grip handle.", "plinth", True),
            ("Collection", "Built-in compartment", "Holds the hair and lint you collect until you empty it.", "detail", True),
            ("Roller", "Plastic and nylon", "A reusable roller made for repeated fabric touch-ups.", "step2", False),
            ("Power", "Fully manual", "No batteries, no cord, no charging.", "hero", False),
        ],
        "callout": ("<p><strong>What it's not:</strong> a pet grooming tool. Never roll it on your pet. On delicate or snag-prone fabrics, "
                    "test a hidden area first, or skip it.</p>"),
        "cta": "Get the frog roller",
    },
    "benefits": {
        "eyebrow": "Why you'll like it",
        "heading": "Fur-free seats. <em>Nothing to throw away.</em>",
        "lead": "What a reusable roller changes in a home with pets.",
        "items": [
            ("heart", "Made for pet homes", "Built for the loose hair that lands on sofas, throws, coats and beds."),
            ("leaf", "Reusable", "No sticky sheets to buy, peel or throw away."),
            ("clock", "Quick touch-ups", "A few strokes before guests sit down or before you head out."),
            ("shield", "No batteries", "Fully manual. Nothing to charge, nothing to plug in."),
            ("gift", "Cute enough to leave out", "A green frog, not a utility gadget."),
            ("calendar", "Every day", "Keep it by the sofa and use it as often as you like."),
        ],
        "cta": "Get the frog roller",
    },
    "ba": {
        "eyebrow": "Before & after",
        "heading": "From furry to <em>sit-down ready.</em>",
        "before": ("Before", "A cushion after a week of shedding", "Loose golden dog hair across a charcoal sofa cushion."),
        "after": ("After", "Same cushion, rolled", "What we're aiming for on suitable fabric. Illustrative photos; results vary with the fabric, the hair and how much there is."),
        "cta": "Clear your sofa",
    },
    "steps": {
        "eyebrow": "How to use",
        "heading": "Test. Roll. <em>Empty.</em>",
        "lead": "Test a hidden area first, especially on delicate fabric.",
        "steps": [
            ("First", "Test a hidden spot", "Check the fabric is suitable by rolling a small hidden area, like the underside of a cushion."),
            ("Then", "Roll gently", "Back and forth in short strokes, without pressing hard."),
            ("After", "Empty the compartment", "Open it over the bin, tip out the hair and lint, and close it."),
        ],
        "tips": "Shake throws out first | Short strokes work best | Never roll it on your pet | Empty it after every use",
        "cta": "Get the frog roller",
    },
    "compare": {
        "eyebrow": "Compared",
        "heading": "How it stacks up <em>against the usual fixes.</em>",
        "lead": "Every option has its place. Here's an honest look.",
        "cols": ["Sticky sheet roller", "Vacuum attachment", "Damp rubber glove"],
        "rows": [
            ("Reusable", "no", "yes", "yes", "yes"),
            ("No sheets or refills", "no", "yes", "yes", "yes"),
            ("No power needed", "yes", "no", "yes", "yes"),
            ("Collects into a compartment", "no", "yes", "no", "yes"),
            ("Quick to grab for touch-ups", "yes", "no", "Partly", "yes"),
            ("Deep-cleans upholstery", "no", "yes", "no", "no"),
        ],
        "footnote": ("<p><strong>Keep vacuuming too.</strong> The American Cleaning Institute recommends vacuuming upholstery regularly. "
                     "The roller is for the touch-ups in between.</p>"),
    },
    "experts": {
        "eyebrow": "What the experts say",
        "heading": "Living with pets means <em>living with hair.</em>",
        "body": ["Cleaning experts are clear that shed hair is part of life with pets, and they have simple advice for keeping fabrics looking their best."],
        "points": [
            ("Shedding is the big one", "The American Cleaning Institute calls managing shed pet hair around the home the biggest challenge for pet owners.", "ACI", SRC_ACI_PETS),
            ("Upholstery needs regular care", "ACI recommends vacuuming upholstery regularly to remove small soil and food particles that work into the fabric.", "ACI room guide", SRC_ACI_ROOMS),
            ("Shake off hair first", "University of Kentucky Extension suggests shaking off excess dirt, debris or pet hair before washing.", "UK Extension", SRC_UKY),
            ("Test a hidden area", "ACI advises always testing on a hidden area before use.", "ACI", SRC_ACI_PETS),
        ],
        "image_tag": "Test first",
    },
    "facts": {
        "eyebrow": "Product facts",
        "heading": "Nothing hidden. <em>Here's exactly what you get.</em>",
        "lead": "Everything to check before it meets your sofa, and who you're buying from.",
        "facts": [
            ("What it is", "Manual, reusable lint roller"),
            ("Design", "Frog-shaped, with a collection compartment"),
            ("Materials", "Plastic and nylon"),
            ("Colour", "Green"),
            ("In the box", "1 frog lint roller per unit"),
            ("Not for", "Rolling on pets, or delicate fabrics that snag"),
            ("Shipping", SHIP_FACT),
            ("Who we are", WHO_FACT),
        ],
    },
    "dream": {
        "eyebrow": "Picture this",
        "heading": "Sit anywhere. <em>Stay as long as you like.</em>",
        "body": ["Evenings on the sofa without checking the cushion first. Friends who sit down without hovering. A dog curled up beside you and nobody minds.",
                 "Not a hair-free home. A home where the hair is a five-second job."],
        "cta": "Get the frog roller",
        "image_tag": "Sofa time",
    },
    "kit_box_line": "The roller itself",
    "kit_box_text": "A green, frog-shaped manual lint roller in plastic and nylon, with a built-in collection compartment.",
    "offer": {
        "eyebrow": "Choose your quantity",
        "heading": "Ready for <em>a fur-free seat?</em>",
        "lead": "One for the sofa, or one for every room the pets love. The same price per roller, whatever you choose.",
        "cards": [
            {"qty": 1, "badge": "", "title": "1 roller", "subtitle": "For the sofa", "points": "1 frog lint roller | Reusable, no sheets", "button": "Get 1 roller", "featured": False},
            {"qty": 2, "badge": "Upstairs + down", "title": "2 rollers", "subtitle": "Living room + bedroom", "points": "2 frog lint rollers | One where the shedding happens most", "button": "Get 2 rollers", "featured": True},
            {"qty": 3, "badge": "", "title": "3 rollers", "subtitle": "One for every room", "points": "3 frog lint rollers | Sofa, bedroom and hallway coats", "button": "Get 3 rollers", "featured": False},
        ],
        "urgency": "<p><strong>Plan ahead:</strong> delivery takes a few weeks, so if you'd like one for each room, add them now in one order.</p>",
    },
    "guarantee": guarantee(("The Ask-First Promise", "Not sure it suits your sofa fabric? Email us a photo of the fabric and its care label before you order and we'll give you an honest answer.")),
    "scarcity": {
        "eyebrow": "What's actually scarce",
        "heading": "Not lint rollers. <em>Sofa time with your pets.</em>",
        "body": ["The years of a dog or cat curled up beside you on the couch go by fast.",
                 "Spend them with the pet, not with a roll of tape. Keep the roller handy and let the fur be a five-second problem."],
        "cta": "Get the frog roller",
        "image_tag": "Every day counts",
    },
    "faqs": [
        ("Can it clean sofa cushions?", "Use it on suitable fabric surfaces and test a hidden area first. Avoid delicate materials that snag."),
        ("Can I roll it on my pet?", "No. It's a fabric lint roller, not a pet grooming tool."),
        ("Where does the collected hair go?", "Into the built-in collection compartment. Empty it after each use."),
        ("Does it need sheets, batteries or charging?", "No. It's a manual, reusable roller."),
        ("Will it pick up every hair?", "Results depend on the fabric and the hair. It's designed for loose hair and lint on suitable fabrics; hair worked deep into upholstery may need a vacuum."),
        ("What's included?", "1 green frog lint roller per unit. Accessories and display props are not included."),
        FAQ_SHIPPING, FAQ_DAMAGED,
    ],
    "slides": {
        "why": ("Roll up loose hair. No sheets.", ["Reusable, no refills", "Built-in compartment", "No batteries", "Sofas, throws, coats"]),
        "how": "Test. Roll. Empty.",
        "specs_note": "Test a hidden area first. Never roll it on pets.",
    },
    "alts": {
        "hero": "Green Frog Lint Roller on a charcoal sofa cushion next to a knit throw and a dog toy",
        "inuse": "A woman kneeling by a charcoal sofa rolling the Frog Lint Roller over dog hair while a golden retriever watches",
        "problem": "A man at his front door looking down at cat hair all over his charcoal coat",
        "macro": "Close-up of golden pet hair on a charcoal woven sofa cushion",
        "before": "A charcoal sofa cushion covered in golden dog hair",
        "after": "The same charcoal sofa cushion with the dog hair gone",
        "step1": "Hands testing the Frog Lint Roller on the hidden underside of a sofa cushion",
        "step2": "A hand rolling the Frog Lint Roller across dog hair on a sofa cushion, leaving a clean stripe",
        "step3": "Hands tipping collected pet hair from the roller's open compartment into a bin",
        "dream": "An older couple laughing on a clean charcoal sofa with mugs of tea",
        "plinth": "The green Frog Lint Roller on a travertine stone plinth",
        "detail": "The Frog Lint Roller with its compartment open, showing a wad of collected pet hair",
        "white": "Green Frog Lint Roller on a white background",
    },
}
