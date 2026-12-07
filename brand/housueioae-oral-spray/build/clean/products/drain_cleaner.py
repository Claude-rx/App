"""Foaming Drain Cleaner: sales page content (v7). Facts: the product listing; experts: research/v7-sources.md §3.
Guardrails: never "unclogs" or "septic safe"; dose and contact time only "as the label directs", never a number;
a complete blockage may need a plumber (the store's own instruction)."""
from .common import SHIP_FACT, WHO_FACT, SHIPPING_ROW, RETURNS_ROW, FAQ_SHIPPING, FAQ_DAMAGED, guarantee

SRC_EPA = "https://www.epa.gov/npdes/sanitary-sewer-overflow-sso-frequent-questions"
SRC_HOUSTON = "https://houstonpublicworks.org/protect-our-pipes"
SRC_PC_CLEAN = "https://www.poison.org/articles/spring-cleaning"
SRC_PC_DRAIN = "https://www.poison.org/articles/whats-in-drain-cleaner"

P = {
    "slug": "drain-cleaner", "handle": "clean-foaming-drain-cleaner", "suffix": "clean-drain-cleaner",
    "title": "Foaming Drain Cleaner", "product_id": 10453458845912, "variant_id": 53304111988952,
    "white": "clean-05-white.png", "unit": "bottle", "units": "bottles",
    "badge": "500 ml|foam",
    "subscribe_default": True,
    "hero": {
        "eyebrow": "Housueioae <span>·</span> Foaming Drain Cleaner <span>·</span> 500 ml",
        "headline": "You clean the sink every day. <em>Now give the drain a turn.</em>",
        "summary": ("A foaming cleaner in a 500 ml bottle, made for routine cleaning of compatible kitchen and bathroom drains. "
                    "Gloves on, invert the bottle over the drain, apply the dose on the label, wait the label's contact time, rinse. "
                    "Drain care becomes a planned job instead of a nasty surprise."),
        "benefits": [
            "<strong>Foam format</strong> for routine drain cleaning",
            "<strong>Wide foaming nozzle</strong> that sits over the drain opening",
            "<strong>500 ml bottle</strong> to keep with your cleaning supplies",
            "<strong>Label-led:</strong> the dose and contact time are printed on the bottle",
            "<strong>Maintenance, not plumbing:</strong> a full blockage may need a plumber",
        ],
        "laurel_text": "Poison Control's advice: gloves, goggles, follow the label and never mix cleaners. Here's what the experts say.",
    },
    "picker": {"headline": "HOW MANY BOTTLES?", "captions": ["One bottle to start", "Kitchen + bathroom", "Stock the cupboard"],
               "badges": ["", "KITCHEN + BATH", ""]},
    "accordions": [
        ("Specifications", "<p>Format: foam. Volume: 500 ml. Quantity: 1 bottle per unit.</p>"),
        ("How to use", "<p>Read the label and confirm your drain and fittings are compatible. Wear rubber gloves and eye protection and open a window. "
                       "Apply only the dose stated on the label and allow the contact time printed there. Complete the rinsing steps on the label.</p>"),
        ("Safety", "<p>Never mix with bleach, other drain cleaners or any other cleaning product. Keep the bottle away from children and pets. "
                   "A complete blockage or plumbing fault may need a plumber.</p>"),
        SHIPPING_ROW, RETURNS_ROW,
    ],
    "ticker": "Foaming drain cleaner | 500 ml | Kitchen + bathroom drains | Follow the label | Gloves + goggles | Never mix cleaners",
    "problem": {
        "eyebrow": "Sound familiar?",
        "heading": "The sink looks clean. <em>The drain says otherwise.</em>",
        "body": ["You wipe the basin every day, but the drain is where soap, toothpaste and grime collect. Lean over the sink in the morning and you notice it.",
                 "Most of us only think about drains once something's already wrong."],
        "image_tag": "Every morning",
    },
    "root": {
        "eyebrow": "Why it happens",
        "heading": "Drains collect <em>whatever goes down them.</em>",
        "body": ["Grease, soap, toothpaste and hair all head the same way. Some of it clings around the drain opening and the inside of the pipe.",
                 "A wipe of the basin never reaches it, so it builds up quietly between deep cleans."],
        "points": [
            ("Grease and household products", "The EPA lists educating the public on how fats, oils, grease and certain household products clog sewers as one way to reduce overflows.", "EPA", SRC_EPA),
            ("Hair", "Houston Public Works recommends sink strainers to keep food scraps and hair out of the drain.", "Houston Public Works", SRC_HOUSTON),
        ],
        "image_tag": "Up close",
    },
    "solution": {
        "eyebrow": "The simple fix",
        "heading": "Foam that goes <em>where the sponge can't.</em>",
        "body": ["Our Foaming Drain Cleaner comes in a 500 ml bottle with a wide foaming nozzle. Inverted over the drain, it lets you apply foam "
                 "right at the opening, as the label directs.",
                 "Follow the dose and contact time printed on the label, rinse as directed, and drain care becomes part of the routine instead of a once-a-year emergency."],
        "cta": "Get the drain cleaner",
        "image_tag": "Gloves on",
    },
    "mech": {
        "eyebrow": "How it works",
        "heading": "Label-led, <em>step by step.</em>",
        "lead": "No guesswork: the label on the bottle sets the dose and the timing.",
        "steps": [
            ("Check the drain", "Confirm on the label that your drain and fittings are compatible."),
            ("Protect yourself", "Gloves and eye protection on, a window open, and no other cleaners nearby."),
            ("Apply the foam", "Invert the bottle over the drain and apply the dose stated on the label."),
            ("Wait, then rinse", "Allow the contact time on the label, then complete the rinsing steps it lists."),
        ],
        "details_title": "What you're getting",
        "details": [
            ("Format", "Foaming cleaner", "Applied as foam right at the drain opening.", "detail", True),
            ("Size", "500 ml bottle", "Kept with your cleaning supplies for planned drain care.", "plinth", True),
            ("Nozzle", "Wide foaming nozzle", "Sits over the drain when the bottle is inverted.", "step2", False),
            ("Directions", "On the label", "Dose, contact time and rinsing steps are printed on the bottle.", "hero", False),
        ],
        "callout": ("<p><strong>Know its limits:</strong> this is for routine maintenance of compatible drains. A complete blockage or a "
                    "plumbing fault may need a plumber. Never mix it with bleach or another drain product.</p>"),
        "cta": "Get the drain cleaner",
    },
    "benefits": {
        "eyebrow": "Why you'll like it",
        "heading": "Drain care, <em>on your schedule.</em>",
        "lead": "What a foaming cleaner adds to your cleaning routine.",
        "items": [
            ("drop", "Foam format", "Foam you apply right where the grime collects: the drain opening."),
            ("calendar", "Routine maintenance", "Made for regular drain care, not just emergencies."),
            ("flask", "Label-led", "The dose and contact time are printed on the bottle. No guessing."),
            ("shield", "Safety first", "Used with gloves and eye protection, and never mixed with other cleaners."),
            ("clock", "Planned, not panicked", "A drain job you schedule before it becomes a problem."),
            ("mist", "Kitchen + bathroom", "For compatible kitchen and bathroom drains, as the label allows."),
        ],
        "cta": "Get the drain cleaner",
    },
    "ba": {
        "eyebrow": "Before & after",
        "heading": "From grimy ring <em>to clean drain.</em>",
        "before": ("Before", "Grime around the drain", "A bathroom basin drain with a grey ring of soap scum and buildup."),
        "after": ("After", "Same drain, cleaned", "What routine drain cleaning aims for. Illustrative photos; results vary with the drain, the buildup and how the label is followed."),
        "cta": "Start the routine",
    },
    "steps": {
        "eyebrow": "How to use",
        "heading": "Glove up. Foam. <em>Rinse.</em>",
        "lead": "Read the full label first: it sets the dose and the contact time.",
        "steps": [
            ("First", "Gloves and goggles", "Put on rubber gloves and eye protection, as Poison Control advises for drain cleaners."),
            ("Then", "Apply the foam", "Invert the bottle over the drain and apply the dose stated on the label."),
            ("Finally", "Rinse as directed", "After the label's contact time, rinse with water as the label directs."),
        ],
        "tips": "Never mix with other cleaners | Keep it away from children and pets | Use a sink strainer to keep hair out | A full blockage may need a plumber",
        "cta": "Get the drain cleaner",
    },
    "compare": {
        "eyebrow": "Compared",
        "heading": "Where a foaming cleaner <em>fits in.</em>",
        "lead": "Every option has its place. Here's an honest look.",
        "cols": ["Hot water only", "Plunger", "Doing nothing"],
        "rows": [
            ("Routine drain care", "Partly", "no", "no", "yes"),
            ("Foam right at the opening", "no", "no", "no", "yes"),
            ("Directions on the label", "no", "no", "no", "yes"),
            ("No chemicals", "yes", "yes", "yes", "no"),
            ("For a complete blockage", "no", "Partly", "no", "no"),
        ],
        "footnote": ("<p><strong>Honest note:</strong> for a complete blockage, a plunger or a plumber is the right call. "
                     "Our cleaner is for routine maintenance of compatible drains.</p>"),
    },
    "experts": {
        "eyebrow": "What the experts say",
        "heading": "Drain care is <em>prevention plus safety.</em>",
        "body": ["Water utilities and poison centres agree on two things: keep the wrong things out of your drains, and treat drain products with respect."],
        "points": [
            ("Grease and household products", "The EPA names educating the public on how fats, oils, grease and certain household products clog sewers as one way to reduce overflows.", "EPA", SRC_EPA),
            ("Strainers keep hair out", "Houston Public Works notes that sink strainers prevent food scraps, hair and other items from going down the drain.", "Houston Public Works", SRC_HOUSTON),
            ("Follow the label, never mix", "Poison Control says to always follow label directions and never mix household cleaning products.", "Poison Control", SRC_PC_CLEAN),
            ("Gloves and goggles", "Poison Control advises wearing protective gear, including goggles and rubber gloves, when using drain cleaners.", "Poison Control", SRC_PC_DRAIN),
        ],
        "image_tag": "Safety first",
    },
    "facts": {
        "eyebrow": "Product facts",
        "heading": "Nothing hidden. <em>Here's exactly what you get.</em>",
        "lead": "Everything to check before it goes near your drains, and who you're buying from.",
        "facts": [
            ("What it is", "Foaming cleaner for routine drain maintenance"),
            ("Volume", "500 ml"),
            ("Format", "Foam"),
            ("In the box", "1 bottle per unit"),
            ("Directions", "Dose and contact time are printed on the label"),
            ("Safety", "Gloves and eye protection; never mix with other cleaners; keep from children and pets"),
            ("Not for", "Complete blockages or plumbing faults"),
            ("Shipping", SHIP_FACT),
            ("Who we are", WHO_FACT),
        ],
    },
    "dream": {
        "eyebrow": "Picture this",
        "heading": "A kitchen <em>you're happy to linger in.</em>",
        "body": ["Doing the last of the dishes together, laughing, nobody wrinkling their nose at the sink.",
                 "Not a perfect kitchen. Just one where the drain is looked after, on your schedule."],
        "cta": "Get the drain cleaner",
        "image_tag": "After dinner",
    },
    "kit_box_line": "The cleaner itself",
    "kit_box_text": "A 500 ml bottle of foaming drain cleaner with a wide foaming nozzle. The dose and contact time are on the label.",
    "offer": {
        "eyebrow": "Choose your quantity",
        "heading": "Give your drains <em>a routine.</em>",
        "lead": "One bottle to start, or one for each sink you look after. The same price per bottle, whatever you choose.",
        "cards": [
            {"qty": 1, "badge": "", "title": "1 bottle", "subtitle": "Start the routine", "points": "1 × 500 ml foaming drain cleaner | Dose and timing on the label", "button": "Get 1 bottle", "featured": False},
            {"qty": 2, "badge": "Kitchen + bath", "title": "2 bottles", "subtitle": "One per room", "points": "2 × 500 ml | One under each sink", "button": "Get 2 bottles", "featured": True},
            {"qty": 3, "badge": "", "title": "3 bottles", "subtitle": "Stock the cupboard", "points": "3 × 500 ml | Ready for the next round", "button": "Get 3 bottles", "featured": False},
        ],
        "urgency": "<p><strong>Plan ahead:</strong> delivery takes a few weeks, so if you look after more than one drain, add a second bottle now.</p>",
    },
    "guarantee": guarantee(("The Ask-First Promise", "Not sure it suits your drain or pipes? Email us before you order and we'll tell you honestly, including when a plumber is the better call.")),
    "scarcity": {
        "eyebrow": "What's actually scarce",
        "heading": "Not drain cleaner. <em>Calm mornings.</em>",
        "body": ["Nobody wants to start the day leaning over a sink that smells off.",
                 "A planned, label-led drain routine is one small way to keep mornings about coffee, not plumbing."],
        "cta": "Get the drain cleaner",
        "image_tag": "Mornings",
    },
    "faqs": [
        ("Will it clear every blocked drain?", "No. It's for routine cleaning and maintenance. A complete blockage or plumbing fault may need a plumber."),
        ("How much do I use, and how long do I wait?", "Follow the dose and contact time printed on the label. Don't guess or exceed them."),
        ("Can I add bleach or another drain cleaner?", "No. Never mix cleaning products. Follow the label and keep the bottle away from children and pets."),
        ("Is it septic-safe?", "We don't make that claim. Check the label and your system's own guidance before use."),
        ("What should I wear?", "Rubber gloves and eye protection, as Poison Control advises for drain cleaners. Open a window while you work."),
        ("What's included?", "1 bottle of foaming drain cleaner, 500 ml, per unit. Accessories and display props are not included."),
        FAQ_SHIPPING, FAQ_DAMAGED,
    ],
    "slides": {
        "why": ("Foam for routine drain care", ["Foam at the opening", "500 ml bottle", "Dose + timing on the label", "Kitchen + bathroom"]),
        "how": "Glove up. Foam. Rinse.",
        "specs_note": "Never mix with other cleaners. A full blockage may need a plumber.",
    },
    "alts": {
        "hero": "Foaming Drain Cleaner bottle standing beside a white bathroom sink and chrome tap",
        "inuse": "A man in yellow rubber gloves holding the Foaming Drain Cleaner upside down over a kitchen sink drain, with foam rising",
        "problem": "A woman in a bathrobe pinching her nose over a bathroom sink in the morning",
        "macro": "Close-up of soap scum, hair and grime around a chrome bathroom sink drain",
        "before": "A white bathroom basin drain with a grey ring of soap scum and grime",
        "after": "The same bathroom basin drain, now clean",
        "step1": "Hands pulling on yellow rubber gloves beside a kitchen sink, with the drain cleaner on the counter",
        "step2": "A gloved hand holding the drain cleaner inverted over a kitchen drain as foam spreads around it",
        "step3": "Water from the tap rinsing the last foam into a clean kitchen drain, the capped bottle on the counter",
        "dream": "A mother and her teenage son laughing as they dry dishes at a clean kitchen sink",
        "plinth": "Foaming Drain Cleaner bottle on a travertine stone plinth",
        "detail": "Close-up of fine white foam around a chrome kitchen drain",
        "white": "Foaming Drain Cleaner 500 ml bottle on a white background",
    },
}
