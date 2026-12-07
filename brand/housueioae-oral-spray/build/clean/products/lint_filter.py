"""Laundry Lint Filter: sales page content (v7). Facts: the product listing; experts: research/v7-sources.md §1.
Guardrail: never say it catches microfibres or microplastics, or that it replaces cleaning the dryer's lint screen."""
from .common import MAIL, SHIP_FACT, WHO_FACT, SHIPPING_ROW, RETURNS_ROW, FAQ_SHIPPING, FAQ_DAMAGED, guarantee

SRC_NAPPER = "https://pubmed.ncbi.nlm.nih.gov/27686821/"
SRC_UKY = "https://fcs.mgcafe.uky.edu/sites/fcs.mgcafe.uky.edu/files/Clothing%20Textiles%20Resource%20List.pdf"
SRC_CPSC = "https://www.cpsc.gov/s3fs-public/5022.pdf"
SRC_USFA = "https://www.usfa.fema.gov/prevention/home-fires/prevent-fires/basement-and-garage/"

P = {
    "slug": "lint-filter", "handle": "clean-laundry-lint-filter", "suffix": "clean-lint-filter",
    "title": "Laundry Lint Filter", "product_id": 10453458616536, "variant_id": 53304110874840,
    "white": "clean-02-white.png", "unit": "filter", "units": "filters",
    "badge": "Rinse &|reuse",
    "subscribe_default": False,
    "hero": {
        "eyebrow": "Housueioae <span>·</span> Laundry Lint Filter <span>·</span> floating mesh",
        "headline": "Give loose lint somewhere to go <em>in the wash.</em>",
        "summary": ("A pink floating filter for washing machines that allow one. It rides along with the load, and its "
                    "polyester mesh net gives loose lint and hair a place to collect during the cycle. Empty it, rinse it, use it again."),
        "benefits": [
            "<strong>Floating mesh net</strong> that rides along with the load",
            "<strong>Collects loose lint and hair</strong> during the wash cycle",
            "<strong>Empty, rinse, reuse.</strong> No sheets or refills to buy",
            "<strong>PP frame + polyester mesh</strong> in a soft pink",
            "<strong>Check first:</strong> for machines that allow floating accessories",
        ],
        "laurel_text": "Lint has to go somewhere. Here's what laundry and fire-safety experts say about it.",
    },
    "picker": {"headline": "HOW MANY FILTERS?", "captions": ["One for your machine", "One in the wash, one drying", "One per machine, or a spare"],
               "badges": ["", "SWAP & DRY", ""]},
    "accordions": [
        ("Specifications", "<p>Material: PP frame and polyester mesh bag. Colour: pink. Quantity: 1 piece per unit.</p>"),
        ("How to use", "<p>Check that your washing machine allows floating lint filters. Place and use the filter according to your "
                       "machine's instructions. After each cycle, empty the collected lint and rinse the mesh. Check it for damage before reuse.</p>"),
        ("What's included", "<p>1 pink laundry lint filter per unit. Display props and other items in the photos are not included.</p>"),
        SHIPPING_ROW, RETURNS_ROW,
    ],
    "ticker": "Floating mesh filter | Rides along with the load | Empty, rinse, reuse | No sheets to buy | PP frame + polyester mesh | Check your machine first",
    "problem": {
        "eyebrow": "Sound familiar?",
        "heading": "Clean laundry. <em>Fuzzy clothes.</em>",
        "body": ["You pull a load of darks out of the machine and they come out wearing everything else's lint: towel fluff on your leggings, "
                 "hair on your work trousers, little grey bits all over a black tee.",
                 "So you reach for the lint roller before you can wear something you just washed. Every single load."],
        "image_tag": "Every load",
    },
    "root": {
        "eyebrow": "Why it happens",
        "heading": "Lint comes loose in the wash. <em>Then it has to land somewhere.</em>",
        "body": ["Fabrics rub together in the drum and loose fibres come away. Towels and fleece give lint; corduroy, synthetics and darks pick it up and show it.",
                 "In the water, loose lint and hair drift around the drum. With nowhere else to collect, some of it settles back on your clothes."],
        "points": [
            ("Lint givers and receivers", "University of Kentucky Extension advises washing lint givers, like fleece or towels, apart from lint receivers, like corduroy or synthetics.", "UK Extension", SRC_UKY),
            ("Hair goes in too", "Hair left on clothes, towels and bedding goes into the wash with them."),
        ],
        "image_tag": "Up close",
    },
    "solution": {
        "eyebrow": "The simple fix",
        "heading": "A floating net <em>that rides along with the load.</em>",
        "body": ["The Laundry Lint Filter is a pink PP frame holding a polyester mesh bag. Add it to a compatible wash and it floats and tumbles with "
                 "your clothes, giving loose lint and hair a dedicated net to collect in.",
                 "When the cycle ends, take it out, empty it, give it a rinse, and it's ready for the next load. No sheets, no refills, nothing to throw away each time."],
        "cta": "Add one to your next wash",
        "image_tag": "In the wash",
    },
    "mech": {
        "eyebrow": "How it works",
        "heading": "Simple by design. <em>Here's what happens in the drum.</em>",
        "lead": "No motor, no chemicals. Just a floating net that's in the water while the loose lint is.",
        "steps": [
            ("It floats with the load", "The light frame lets the filter move with the water and the clothes through the cycle."),
            ("Water flows through the mesh", "As the drum turns, water passes through the polyester mesh bag."),
            ("Loose lint has a net to collect in", "Loose lint and hair carried in that water have somewhere to catch besides your clothes."),
            ("You empty it after the cycle", "Pull out what it collected, rinse the mesh and check it for damage before the next load."),
        ],
        "details_title": "What it's made of",
        "details": [
            ("Frame", "Pink PP frame", "A light, rigid plastic frame that holds the mesh bag open.", "plinth", True),
            ("Net", "Polyester mesh bag", "The collection space for loose lint and hair during the cycle.", "detail", True),
            ("Care", "Rinse and reuse", "Empty and rinse after every cycle. Nothing disposable to buy.", "step3", False),
            ("Fit", "Check your machine", "Only for washing machines that allow floating accessories. Check your manual first.", "hero", False),
        ],
        "callout": ("<p><strong>What it doesn't do:</strong> it doesn't replace your dryer's lint screen, and it isn't a brush for dry clothes. "
                    "Keep cleaning your dryer's own filter every time you use it.</p>"),
        "cta": "Get the lint filter",
    },
    "benefits": {
        "eyebrow": "Why you'll like it",
        "heading": "Less picking. <em>More wearing.</em>",
        "lead": "What a floating lint filter adds to laundry day.",
        "items": [
            ("drop", "Works in the water", "It floats with the load, right where loose lint is during the wash."),
            ("leaf", "Reusable", "Rinse and reuse. No disposable sheets or refills to buy."),
            ("clock", "Seconds to empty", "Pull out the lint, rinse the mesh, done."),
            ("heart", "Made for dark loads", "Designed for the loads where lint shows most: blacks, navies, leggings."),
            ("shield", "No chemicals", "It's a mesh filter, not a detergent. Nothing is added to your wash."),
            ("calendar", "Every load", "In with the clothes, out with the clothes. An easy habit."),
        ],
        "cta": "Add it to laundry day",
    },
    "ba": {
        "eyebrow": "Before & after",
        "heading": "From fuzzy to <em>ready to wear.</em>",
        "before": ("Before", "Lint all over the darks", "Leggings and a long-sleeve tee straight out of a mixed wash."),
        "after": ("After", "Same clothes, less fluff", "What we're aiming for when loose lint has somewhere else to go. Illustrative photos; results vary with fabrics, load and machine."),
        "cta": "Try it on your next load",
    },
    "steps": {
        "eyebrow": "How to use",
        "heading": "Drop it in. Wash. <em>Empty it.</em>",
        "lead": "First, check that your washing machine allows floating accessories.",
        "steps": [
            ("Before the wash", "Add it to the drum", "Place the filter in with the clothes, following your machine's instructions."),
            ("During the cycle", "Let it float", "Run your usual compatible cycle. The filter moves with the load."),
            ("After the cycle", "Empty and rinse", "Take it out, empty the lint, rinse the mesh and let it dry for next time."),
        ],
        "tips": "Wash lint givers apart from lint receivers | Check the mesh for damage before reuse | Still clean your dryer's lint screen every load | Not for brushing dry clothes",
        "cta": "Get the lint filter",
    },
    "compare": {
        "eyebrow": "Compared",
        "heading": "Where a floating filter <em>fits in.</em>",
        "lead": "Every option has its place. Here's an honest look at what each one does.",
        "cols": ["Sticky lint roller", "Picking by hand", "Doing nothing"],
        "rows": [
            ("Works during the wash", "no", "no", "no", "yes"),
            ("Reusable", "no", "yes", "yes", "yes"),
            ("Nothing to throw away", "no", "yes", "yes", "yes"),
            ("Hands-free while it works", "no", "no", "yes", "yes"),
            ("Fixes lint already on dry clothes", "yes", "yes", "no", "no"),
            ("Machine compatibility", "Any", "Any", "Any", "Check first"),
        ],
        "footnote": "<p><strong>Already using a lint roller?</strong> Keep it for touch-ups on dry clothes. The filter works earlier, in the wash itself.</p>",
    },
    "experts": {
        "eyebrow": "What the experts say",
        "heading": "Lint is laundry's <em>everyday side effect.</em>",
        "body": ["Washing loosens fibres, and laundry and fire-safety experts have practical advice for keeping lint under control at home.",
                 "One honest line from us: we don't claim the filter catches microfibres or microplastics. It's a mesh for the loose lint and hair you can see."],
        "points": [
            ("Washing sheds fibres", "A peer-reviewed study estimated that an average 6 kg wash load of acrylic fabric could release over 700,000 fibres.", "Napper & Thompson, 2016", SRC_NAPPER),
            ("Sort givers from receivers", "University of Kentucky Extension advises washing lint givers, like fleece or towels, apart from lint receivers, like corduroy or synthetics.", "UK Extension", SRC_UKY),
            ("Lint and dryer fires", "The U.S. Consumer Product Safety Commission notes that fires can occur when lint builds up in the dryer or its exhaust duct.", "CPSC", SRC_CPSC),
            ("Clean the dryer screen every time", "The U.S. Fire Administration says to clean lint filters every time you use the dryer. Our washer filter doesn't replace that step.", "USFA", SRC_USFA),
        ],
        "image_tag": "Laundry-room habits",
    },
    "facts": {
        "eyebrow": "Product facts",
        "heading": "Nothing hidden. <em>Here's exactly what you get.</em>",
        "lead": "Everything to check before it goes in your machine, and who you're buying from.",
        "facts": [
            ("What it is", "Floating laundry lint filter"),
            ("Materials", "PP frame + polyester mesh bag"),
            ("Colour", "Pink"),
            ("In the box", "1 laundry lint filter per unit"),
            ("Care", "Empty and rinse the mesh after each cycle"),
            ("Compatibility", "Washing machines that permit floating lint filters. Check your manual"),
            ("Shipping", SHIP_FACT),
            ("Who we are", WHO_FACT),
        ],
    },
    "dream": {
        "eyebrow": "Picture this",
        "heading": "Out of the machine <em>and straight on.</em>",
        "body": ["Black leggings that look black. A navy shirt you can button up and wear without a sticky roller first. A Saturday where laundry is done when it's done.",
                 "Not perfect clothes. Just one less thing between the wash and your day."],
        "cta": "Get the lint filter",
        "image_tag": "Laundry day, sorted",
    },
    "kit_box_line": "The filter itself",
    "kit_box_text": "A pink PP frame with a polyester mesh bag, ready for compatible washing-machine cycles.",
    "offer": {
        "eyebrow": "Choose your quantity",
        "heading": "Ready for <em>your next load?</em>",
        "lead": "One filter for your machine, or extras so one can dry while another works. The same price per filter, whatever you choose.",
        "cards": [
            {"qty": 1, "badge": "", "title": "1 filter", "subtitle": "For one machine", "points": "1 laundry lint filter | Empty and rinse after each cycle", "button": "Get 1 filter", "featured": False},
            {"qty": 2, "badge": "Swap & dry", "title": "2 filters", "subtitle": "One in the wash, one drying", "points": "2 laundry lint filters | Always a dry one ready", "button": "Get 2 filters", "featured": True},
            {"qty": 3, "badge": "", "title": "3 filters", "subtitle": "For a busy laundry room", "points": "3 laundry lint filters | One per machine, or keep a spare", "button": "Get 3 filters", "featured": False},
        ],
        "urgency": "<p><strong>Plan ahead:</strong> delivery takes a few weeks, so if you'd like a spare, add it now rather than waiting for the first one to wear out.</p>",
    },
    "guarantee": guarantee(("The Ask-First Promise", "Not sure your machine allows floating filters? Email us the make and model before you order and we'll help you check the manual.")),
    "scarcity": {
        "eyebrow": "What's actually scarce",
        "heading": "Not lint filters. <em>Your free time.</em>",
        "body": ["Every minute spent picking fluff off clean clothes is a minute of your weekend you don't get back.",
                 "Let the wash do a little more of the work, and spend that time on anything else."],
        "cta": "Get the lint filter",
        "image_tag": "Time back",
    },
    "faqs": [
        ("Does it fit every washing machine?", "No universal compatibility is claimed. Check your machine's instructions to make sure it allows floating lint filters before use."),
        ("Can I use it on dry clothes?", "No. It's designed for compatible washing-machine cycles, not for brushing dry fabric. For dry touch-ups, a lint roller is the better tool."),
        ("Does it replace my dryer's lint filter?", "No. Keep cleaning your dryer's lint screen every time you use the dryer, as fire-safety agencies advise."),
        ("Does it catch microfibres or microplastics?", "We don't make that claim. It's a mesh filter for loose lint and hair, and we only describe what it's designed for."),
        ("How do I keep it working?", "Empty the collected lint and rinse the mesh after each cycle. Inspect it for damage before reuse."),
        ("What's included?", "1 pink laundry lint filter per unit. Accessories and display props are not included."),
        FAQ_SHIPPING, FAQ_DAMAGED,
    ],
    "slides": {
        "why": ("A floating net for loose lint", ["Floats with the load", "Collects loose lint + hair", "Empty, rinse, reuse", "No sheets or refills"]),
        "how": "Drop it in. Wash. Empty it.",
        "specs_note": "Check that your machine allows floating accessories.",
    },
    "alts": {
        "hero": "Pink Laundry Lint Filter lying on folded dark T-shirts in a seagrass laundry basket",
        "inuse": "A woman with grey-streaked hair leaning over a top-loading washer to add the pink Laundry Lint Filter to the wash",
        "problem": "A man frowning at lint and fuzz all over a freshly washed navy hoodie",
        "macro": "Close-up of white lint specks and fuzz on a washed black T-shirt",
        "before": "Washed black leggings and a black long-sleeve top covered in lint, laid on a white duvet",
        "after": "The same black leggings and top with the lint gone, on the same duvet",
        "step1": "Two hands placing the Laundry Lint Filter onto the water in a top-loading washer",
        "step2": "The Laundry Lint Filter floating among dark clothes in a top-loading washer during the cycle",
        "step3": "Hands pinching a clump of grey lint out of the filter's mesh over a bin",
        "dream": "A man folding a clean, fuzz-free black sweater on a neatly made bed",
        "plinth": "The pink Laundry Lint Filter lying on its side on a travertine stone plinth",
        "detail": "A hand holding the Laundry Lint Filter by its pink bar, with grey lint collected in the mesh",
        "white": "Pink Laundry Lint Filter on a white background",
    },
}
