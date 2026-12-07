"""Wall Mold Stain Remover: sales page content (v7). Facts: the product listing; experts: research/v7-sources.md §6.
Guardrails: stain wording only (never "kills", "prevents", "controls", "eliminates" or "disinfects" mold); no promise of a full
restore; moisture is fixed separately; surfaces, ventilation, protection, dose and contact time only "as the label directs";
no health or respiratory claims."""
from .common import SHIP_FACT, WHO_FACT, SHIPPING_ROW, RETURNS_ROW, FAQ_SHIPPING, FAQ_DAMAGED, guarantee

SRC_EPA = "https://www.epa.gov/sites/default/files/2016-10/documents/moldguide12.pdf"
SRC_CDC = "https://www.cdc.gov/mold-health/communication-resources/8-tips-to-clean-mold.html"

P = {
    "slug": "wall-mold", "handle": "clean-wall-mold-stain-remover", "suffix": "clean-wall-mold",
    "title": "Wall Mold Stain Remover", "product_id": 10453459894488, "variant_id": 53304117461208,
    "white": "clean-20-white.png", "unit": "bottle", "units": "bottles",
    "badge": "500 ml|spray",
    "subscribe_default": True,
    "hero": {
        "eyebrow": "Housueioae <span>·</span> Wall Mold Stain Remover <span>·</span> 500 ml",
        "headline": "Black stains in the corner? <em>Treat the marks, then fix the damp.</em>",
        "summary": ("A liquid spray cleaner for visible mold-related staining on wall surfaces its label allows. Patch-test, open a window, "
                    "gear up as the label directs, spray the stain, wipe as directed. Then deal with the moisture behind it."),
        "benefits": [
            "<strong>Made for visible staining</strong> on compatible wall surfaces",
            "<strong>500 ml bottle</strong> with a spray head for targeted application",
            "<strong>Label-led:</strong> ventilation, protection, dose and contact time",
            "<strong>Patch-test first</strong>, especially on painted finishes",
            "<strong>Honest scope:</strong> it treats the stain; leaks and condensation need fixing separately",
        ],
        "laurel_text": "The EPA's first rule for mold is moisture control. Here's what the EPA and CDC advise, and where our spray fits.",
    },
    "picker": {"headline": "HOW MANY BOTTLES?", "captions": ["One room to treat", "Bathroom + bedroom", "The whole house"],
               "badges": ["", "TWO ROOMS", ""]},
    "accordions": [
        ("Specifications", "<p>Format: liquid spray. Volume: 500 ml. Package includes: 1 bottle and spray head.</p>"),
        ("How to use", "<p>Confirm on the label that your wall surface is compatible and patch-test a concealed area. Open windows and wear the protection "
                       "the label lists. Apply the stated dose to the stained area and allow the labelled contact time. Complete the cleanup directions on the label.</p>"),
        ("Safety", "<p>Never mix with bleach, ammonia or any other cleaning product. Keep the bottle away from children and pets. Address leaks, "
                   "condensation or other moisture sources separately.</p>"),
        SHIPPING_ROW, RETURNS_ROW,
    ],
    "ticker": "Wall stain spray | 500 ml | For visible mold-related staining | Patch-test first | Open a window | Fix the damp too",
    "problem": {
        "eyebrow": "Sound familiar?",
        "heading": "You look up in the shower <em>and there it is again.</em>",
        "body": ["Black spots creeping across the ceiling corner, the edge of the window frame, behind the wardrobe on the outside wall.",
                 "You clean the room every week, and the stain still makes it look grubby."],
        "image_tag": "That corner",
    },
    "root": {
        "eyebrow": "Why it happens",
        "heading": "Damp comes first. <em>The stain shows up after.</em>",
        "body": ["Showers, cooking, drying laundry and cold outside walls all add moisture. Where it lingers, on window frames and in corners, "
                 "mold can grow and leave dark staining behind.",
                 "That's why the stain is only half the job. The other half is the damp."],
        "points": [
            ("Moisture control is the key", "The EPA says the key to mold control is moisture control.", "EPA", SRC_EPA),
            ("Watch the humidity", "The EPA advises keeping indoor humidity below 60%, ideally between 30% and 50%.", "EPA", SRC_EPA),
        ],
        "image_tag": "Up close",
    },
    "solution": {
        "eyebrow": "The simple fix",
        "heading": "A spray for the stain. <em>A plan for the damp.</em>",
        "body": ["Our Wall Mold Stain Remover is a 500 ml liquid spray with a spray head, made for visible mold-related staining on wall surfaces its label allows. "
                 "Patch-test, open a window, wear the protection on the label and apply it to the stained area.",
                 "Then tackle the moisture: ventilate after showers, fix leaks and keep the humidity down. The spray takes care of the marks; the damp needs its own fix."],
        "cta": "Get the stain remover",
        "image_tag": "Gear on",
    },
    "mech": {
        "eyebrow": "How it works",
        "heading": "Label-led, <em>step by step.</em>",
        "lead": "The label on the bottle sets the surfaces, the protection, the dose and the timing.",
        "steps": [
            ("Check the surface", "Confirm the wall is a surface the label allows, then patch-test a hidden spot."),
            ("Ventilate and protect", "Open windows and put on the protection the label lists."),
            ("Spray the stain", "Apply the stated dose to the visibly stained area only."),
            ("Wait, then clean up", "Allow the labelled contact time, then follow the cleanup directions."),
        ],
        "details_title": "What you're getting",
        "details": [
            ("Format", "Liquid spray", "For visible mold-related staining on compatible wall surfaces.", "detail", True),
            ("Size", "500 ml bottle", "With a spray head for targeted application on selected areas.", "plinth", True),
            ("Method", "Targeted spray", "Applied to the stained area, as the label directs.", "step2", False),
            ("Cleanup", "Wipe as directed", "Finish with the label's cleanup steps, window open.", "step3", False),
        ],
        "callout": ("<p><strong>Honest scope:</strong> this is a stain treatment, not a cure for damp. A faint trace may remain on some finishes, "
                    "and if the moisture isn't fixed, staining can come back. Large areas or damp behind the wall need a professional.</p>"),
        "cta": "Get the stain remover",
    },
    "benefits": {
        "eyebrow": "Why you'll like it",
        "heading": "Clean-looking walls, <em>an honest plan.</em>",
        "lead": "What a dedicated wall-stain spray adds to your routine.",
        "items": [
            ("mist", "Targeted spray", "The spray head puts the cleaner on the stain, not the whole wall."),
            ("flask", "Label-led", "Surfaces, protection, dose and contact time are printed on the bottle."),
            ("shield", "Safety first", "Used with the window open and the protection the label lists."),
            ("drop", "Made for walls", "Designed for visible staining on compatible wall surfaces."),
            ("leaf", "Part of a plan", "Treat the marks, then fix the moisture that caused them."),
            ("calendar", "Routine upkeep", "A spray to keep with your supplies for when spots return."),
        ],
        "cta": "Get the stain remover",
    },
    "ba": {
        "eyebrow": "Before & after",
        "heading": "From black corner <em>to a lighter, cleaner wall.</em>",
        "before": ("Before", "Staining in the corner", "Black mold-related staining spreading from the corner by a window."),
        "after": ("After", "Same corner, treated", "Much lighter, with a faint trace left in the very corner. Illustrative photos; results vary with the surface, the stain and the damp behind it."),
        "cta": "Treat your walls",
    },
    "steps": {
        "eyebrow": "How to use",
        "heading": "Test. Spray. <em>Wipe.</em>",
        "lead": "Read the full label first: it sets the surfaces, protection, dose and contact time.",
        "steps": [
            ("First", "Patch-test", "Gloves on and the window open, test one light spray on a hidden spot of the same wall."),
            ("Then", "Spray the stain", "Hold the bottle about 20 cm away and apply the stated dose to the stained area."),
            ("Finally", "Wipe as directed", "After the labelled contact time, complete the cleanup steps, window still open."),
        ],
        "tips": "Never mix with bleach, ammonia or other cleaners | Wear gloves, a mask and goggles | Keep humidity below 60% | Fix leaks and condensation separately",
        "cta": "Get the stain remover",
    },
    "compare": {
        "eyebrow": "Compared",
        "heading": "Where a wall-stain spray <em>fits in.</em>",
        "lead": "Every option has its place. Here's an honest look.",
        "cols": ["Painting over it", "Detergent + water", "Doing nothing"],
        "rows": [
            ("Made for visible wall staining", "no", "Partly", "no", "yes"),
            ("Targeted spray application", "no", "no", "no", "yes"),
            ("Directions on the label", "Partly", "no", "no", "yes"),
            ("Deals with the stain, not just hides it", "no", "yes", "no", "yes"),
            ("Fixes the damp behind it", "no", "no", "no", "no"),
        ],
        "footnote": ("<p><strong>Honest note:</strong> nothing on this list fixes damp. That takes ventilation, lower humidity and repaired leaks. "
                     "For hard surfaces, the EPA also recommends scrubbing with detergent and water, then drying completely.</p>"),
    },
    "experts": {
        "eyebrow": "What the experts say",
        "heading": "Clean the stain. <em>Control the moisture.</em>",
        "body": ["The EPA and CDC agree on the basics: deal with moisture, clean carefully, protect yourself and never mix products."],
        "points": [
            ("Moisture control first", "The EPA says the key to mold control is moisture control.", "EPA", SRC_EPA),
            ("Scrub, then dry", "The EPA advises scrubbing mold off hard surfaces with detergent and water, then drying completely.", "EPA", SRC_EPA),
            ("Never mix bleach and ammonia", "The CDC warns that mixing bleach and ammonia can create toxic vapours.", "CDC", SRC_CDC),
            ("Wear protection", "The CDC advises gloves, a mask and goggles to protect your eyes, nose, mouth and skin, with doors and windows open.", "CDC", SRC_CDC),
        ],
        "image_tag": "Gloves, mask, goggles",
    },
    "facts": {
        "eyebrow": "Product facts",
        "heading": "Nothing hidden. <em>Here's exactly what you get.</em>",
        "lead": "Everything to check before it goes near your walls, and who you're buying from.",
        "facts": [
            ("What it is", "Liquid spray for visible mold-related staining on compatible wall surfaces"),
            ("Volume", "500 ml"),
            ("Format", "Liquid spray"),
            ("In the box", "1 bottle and spray head per unit"),
            ("Directions", "Surfaces, ventilation, protection, dose and contact time are on the label"),
            ("Not for", "Fixing leaks, condensation or damp; surfaces the label doesn't allow"),
            ("Shipping", SHIP_FACT),
            ("Who we are", WHO_FACT),
        ],
    },
    "dream": {
        "eyebrow": "Picture this",
        "heading": "Clean white walls <em>and an open window.</em>",
        "body": ["A quiet morning with a cup of tea, a light breeze in the curtain, and walls you're not trying not to look at.",
                 "Not a show home. Just rooms that look as cared for as they are."],
        "cta": "Get the stain remover",
        "image_tag": "Quiet mornings",
    },
    "kit_box_line": "The spray itself",
    "kit_box_text": "A 500 ml bottle of wall stain remover with a spray head. Surfaces, protection, dose and contact time are on the label.",
    "offer": {
        "eyebrow": "Choose your quantity",
        "heading": "Ready to treat <em>those corners?</em>",
        "lead": "One bottle for one room, or enough for every damp-prone corner. The same price per bottle, whatever you choose.",
        "cards": [
            {"qty": 1, "badge": "", "title": "1 bottle", "subtitle": "One room", "points": "1 × 500 ml wall stain remover | Patch-test, spray, wipe", "button": "Get 1 bottle", "featured": False},
            {"qty": 2, "badge": "Two rooms", "title": "2 bottles", "subtitle": "Bathroom + bedroom", "points": "2 × 500 ml | For the usual damp spots", "button": "Get 2 bottles", "featured": True},
            {"qty": 3, "badge": "", "title": "3 bottles", "subtitle": "The whole house", "points": "3 × 500 ml | Ready for when spots return", "button": "Get 3 bottles", "featured": False},
        ],
        "urgency": "<p><strong>Plan ahead:</strong> delivery takes a few weeks, and damp seasons don't wait. If you have more than one problem room, add a second bottle now.</p>",
    },
    "guarantee": guarantee(("The Ask-First Promise", "Not sure it suits your wall finish, or whether you need a professional? Email us before you order and we'll tell you honestly.")),
    "scarcity": {
        "eyebrow": "What's actually scarce",
        "heading": "Not stain remover. <em>A dry season.</em>",
        "body": ["Damp months come round every year, and every one is a chance for the corners to darken again.",
                 "Treat the marks while you fix the moisture, and get ahead of the next one."],
        "cta": "Get the stain remover",
        "image_tag": "Before winter",
    },
    "faqs": [
        ("Can I use it on every wall finish?", "No. Check the label for permitted surfaces and patch-test first, especially on painted or delicate finishes."),
        ("Does it kill mold?", "We describe it only as a stain remover, for visible mold-related staining. We make no claim that it kills or prevents mold."),
        ("Will it fix recurring mold?", "No. It targets visible staining. Leaks, condensation and other moisture sources need separate attention."),
        ("Will the stain disappear completely?", "Not always. A faint trace may remain on some finishes, and results vary with the surface and the stain."),
        ("Can I mix it with bleach or another cleaner?", "Never mix cleaning products. Follow the label for ventilation and protective equipment."),
        ("What's included?", "1 bottle, 500 ml, with spray head, per unit. Accessories and display props are not included."),
        FAQ_SHIPPING, FAQ_DAMAGED,
    ],
    "slides": {
        "why": ("A spray for wall stains", ["For visible staining", "500 ml + spray head", "Dose + timing on the label", "Fix the damp separately"]),
        "how": "Test. Spray. Wipe.",
        "specs_note": "Never mix with other cleaners. Fix moisture separately.",
    },
    "alts": {
        "hero": "Wall Mold Stain Remover spray bottle on a white bathroom windowsill beside a small fern and a folded towel",
        "inuse": "A woman in a headscarf, goggles, a mask and yellow gloves spraying the stain remover on a stained bathroom wall, window open",
        "problem": "A man in a hoodie looking up at black mold staining in the ceiling corner above a shower",
        "macro": "Close-up of black and grey mold staining on a white wall beside a window frame with condensation droplets",
        "before": "The upper corner of a white bathroom wall by a window with black mold staining",
        "after": "The same wall corner, much lighter, with a faint trace left in the very corner",
        "step1": "A gloved hand test-spraying a hidden spot low on a white wall behind a door",
        "step2": "A gloved hand holding the spray bottle about 20 cm from staining in a white wall corner",
        "step3": "A gloved hand wiping a white wall corner with a damp cloth beside an open window",
        "dream": "A woman with short silver hair reading in an armchair by an open window in a bright bedroom",
        "plinth": "Wall Mold Stain Remover spray bottle on a travertine stone plinth",
        "detail": "Close-up of the white trigger sprayer releasing a fine mist",
        "white": "Wall Mold Stain Remover 500 ml spray bottle on a white background",
    },
}
