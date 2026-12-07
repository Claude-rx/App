"""White Fabric Mildew Stain Spray: sales page content (v7). Facts: the product listing; experts: research/v7-sources.md §7.
Guardrails: stain wording only (never "kills", "prevents", "controls" or "disinfects" mildew); white fabrics the labels permit only;
no complete-removal guarantee; dose and contact time only "as the label directs", then the washing or rinsing step;
no health or respiratory claims."""
from .common import SHIP_FACT, WHO_FACT, SHIPPING_ROW, RETURNS_ROW, FAQ_SHIPPING, FAQ_DAMAGED, guarantee

SRC_MU = "https://extension.missouri.edu/publications/gh5928"
SRC_UF = "https://ask.ifas.ufl.edu/publication/FY796/pdf"
SRC_FTC = "https://www.ftc.gov/business-guidance/resources/clothes-captioning-complying-care-labeling-rule"

P = {
    "slug": "fabric-mildew", "handle": "clean-white-fabric-mildew-stain-spray", "suffix": "clean-fabric-mildew",
    "title": "White Fabric Mildew Stain Spray", "product_id": 10453460058328, "variant_id": 53304117592280,
    "white": "clean-22-white.png", "unit": "bottle", "units": "bottles",
    "badge": "Unscented|300 ml",
    "subscribe_default": True,
    "hero": {
        "eyebrow": "Housueioae <span>·</span> White Fabric Mildew Stain Spray <span>·</span> 300 ml",
        "headline": "Grey mildew spots on your whites? <em>Treat them before the wash.</em>",
        "summary": ("An unscented liquid spray for mildew-related stains on compatible white fabrics. Check the care label, patch-test, "
                    "spray the spots with the labelled dose, wait the labelled time, then wash or rinse as directed."),
        "benefits": [
            "<strong>Made for whites:</strong> compatible white fabrics, not mixed colours",
            "<strong>Unscented</strong> 300 ml spray with a sprayer for targeted spots",
            "<strong>Pre-wash treatment:</strong> dose and contact time are on the label",
            "<strong>Check both labels</strong> (the spray's and the garment's) and patch-test first",
            "<strong>Honest scope:</strong> results vary with fabric and stain age",
        ],
        "laurel_text": "Mildew loves damp laundry. Here's what university extension experts and the FTC's care-label rule say.",
    },
    "picker": {"headline": "HOW MANY BOTTLES?", "captions": ["One bottle to start", "Laundry + linen cupboard", "Stock the laundry room"],
               "badges": ["", "LAUNDRY + LINEN", ""]},
    "accordions": [
        ("Specifications", "<p>Format: liquid spray. Volume: 300 ml. Scent: unscented. Quantity: 1 bottle per unit.</p>"),
        ("How to use", "<p>Check that the fabric is white and permitted by both the spray's label and the garment's care label, then patch-test a concealed area. "
                       "Apply to the stained area using the labelled dose and contact time. Complete the washing or rinsing directions.</p>"),
        ("Safety", "<p>Do not mix with bleach or any other cleaner. Do not use on coloured items unless the label explicitly permits it. "
                   "Keep the bottle away from children and pets.</p>"),
        SHIPPING_ROW, RETURNS_ROW,
    ],
    "ticker": "For white fabrics | Unscented | 300 ml spray | Check the care label | Patch-test first | Then wash as directed",
    "problem": {
        "eyebrow": "Sound familiar?",
        "heading": "You forgot the wash in the machine. <em>Now your white towel has spots.</em>",
        "body": ["A load left damp overnight, a towel at the bottom of the hamper, a shirt packed away before it was fully dry.",
                 "Then you find them: small grey-black spots on something white you actually like."],
        "image_tag": "Forgotten load",
    },
    "root": {
        "eyebrow": "Why it happens",
        "heading": "Mildew loves <em>damp laundry.</em>",
        "body": ["Mildew is a growth produced by mold, and damp fabric gives it exactly what it needs. Spots show up fastest, and most obviously, on whites.",
                 "The stain is what you see. The damp is what caused it."],
        "points": [
            ("Mildew is mold growth", "University of Missouri Extension describes mildew as a thin, black or sometimes white growth produced by mold.", "MU Extension", SRC_MU),
            ("Damp clothing invites it", "UF/IFAS Extension notes that mildew grows well on damp clothing, in bathrooms and other moist places.", "UF/IFAS Extension", SRC_UF),
        ],
        "image_tag": "Up close",
    },
    "solution": {
        "eyebrow": "The simple fix",
        "heading": "A targeted spray <em>before the wash.</em>",
        "body": ["Our White Fabric Mildew Stain Spray is an unscented 300 ml liquid spray made for mildew-related stains on compatible white fabrics. "
                 "Spray the spots with the labelled dose, allow the labelled contact time, then wash or rinse as directed.",
                 "It's a pre-wash step for the whites worth saving, used alongside the garment's own care label."],
        "cta": "Get the mildew stain spray",
        "image_tag": "Pre-wash",
    },
    "mech": {
        "eyebrow": "How it works",
        "heading": "Label-led, <em>step by step.</em>",
        "lead": "Two labels decide everything: the spray's and the garment's.",
        "steps": [
            ("Check both labels", "Make sure the fabric is white and permitted by the spray's label and the garment's care label."),
            ("Patch-test", "Try it on a concealed area of the same garment first."),
            ("Spray the spots", "Apply the labelled dose to the stained area and allow the labelled contact time."),
            ("Wash or rinse", "Complete the washing or rinsing directions on the label."),
        ],
        "details_title": "What you're getting",
        "details": [
            ("Format", "Liquid spray", "For mildew-related stains on compatible white fabrics.", "detail", True),
            ("Size", "300 ml bottle", "With a sprayer for controlled application on selected areas.", "plinth", True),
            ("Scent", "Unscented", "No added fragrance on your whites.", "step2", False),
            ("Finish", "Wash or rinse", "Every treatment ends with the label's washing or rinsing step.", "step3", False),
        ],
        "callout": ("<p><strong>Honest scope:</strong> it's for whites only, unless the label says otherwise. Results vary with the fabric, the age of the stain "
                    "and its care history, and we make no complete-removal guarantee. Old, set-in marks may only lighten.</p>"),
        "cta": "Get the mildew stain spray",
    },
    "benefits": {
        "eyebrow": "Why you'll like it",
        "heading": "Give your whites <em>a second chance.</em>",
        "lead": "What a dedicated pre-wash spray adds to laundry day.",
        "items": [
            ("mist", "Targeted spray", "Treat the spots, not the whole garment."),
            ("leaf", "Unscented", "No added fragrance on shirts, towels or sheets."),
            ("flask", "Label-led", "Dose and contact time are printed on the bottle."),
            ("shield", "Care-label first", "Used only where the garment's care label allows."),
            ("drop", "Made for whites", "Designed for compatible white fabrics, not mixed colours."),
            ("calendar", "Pre-wash habit", "A quick step before the whites go in."),
        ],
        "cta": "Get the mildew stain spray",
    },
    "ba": {
        "eyebrow": "Before & after",
        "heading": "From spotted collar <em>to a white you'll wear.</em>",
        "before": ("Before", "Mildew spots on the collar", "A white cotton shirt with grey-black mildew spots on the collar and shoulder."),
        "after": ("After", "Same shirt, treated and washed", "What a pre-wash treatment aims for. Illustrative photos; results vary with the fabric, the stain's age and its care history."),
        "cta": "Rescue your whites",
    },
    "steps": {
        "eyebrow": "How to use",
        "heading": "Check. Spray. <em>Wash.</em>",
        "lead": "Read the spray's label and the garment's care label first.",
        "steps": [
            ("First", "Check the care label", "Make sure the item is white and its care label allows the treatment. Patch-test a hidden spot."),
            ("Then", "Spray the spots", "Apply the labelled dose to the stained area and wait the labelled contact time."),
            ("Finally", "Wash or rinse", "Wash or rinse the item as the label directs."),
        ],
        "tips": "Whites only, unless the label says otherwise | Never mix with bleach or other cleaners | Dry laundry fully before the hamper | Don't leave wet loads in the machine",
        "cta": "Get the mildew stain spray",
    },
    "compare": {
        "eyebrow": "Compared",
        "heading": "Where a pre-wash spray <em>fits in.</em>",
        "lead": "Every option has its place. Here's an honest look.",
        "cols": ["Normal wash only", "Sun-drying", "Throwing it out"],
        "rows": [
            ("Made for mildew-related stains", "no", "no", "no", "yes"),
            ("Targets the spots before washing", "no", "no", "no", "yes"),
            ("Keeps the garment", "yes", "yes", "no", "yes"),
            ("No product needed", "yes", "yes", "yes", "no"),
            ("Guaranteed complete removal", "no", "no", "no", "no"),
        ],
        "footnote": ("<p><strong>Honest note:</strong> no option guarantees every old mark comes out. The best fix is prevention: "
                     "dry laundry fully and don't leave wet loads sitting.</p>"),
    },
    "experts": {
        "eyebrow": "What the experts say",
        "heading": "Mildew starts <em>with damp.</em>",
        "body": ["University extension services agree on where mildew comes from, and the FTC's care-label rule is why we tell you to check the garment's label first."],
        "points": [
            ("Mildew is mold growth", "University of Missouri Extension describes mildew as a thin, black or sometimes white growth produced by mold.", "MU Extension", SRC_MU),
            ("Damp clothing invites it", "UF/IFAS Extension notes that mildew grows well on damp clothing, in bathrooms and other moist places.", "UF/IFAS Extension", SRC_UF),
            ("Don't leave laundry damp", "UF/IFAS advises not leaving damp or wet clothes lying around, and making sure they're dry before they go in the hamper.", "UF/IFAS Extension", SRC_UF),
            ("Follow the care label", "The FTC's Care Labeling Rule requires care instructions on clothing, so check them before any treatment.", "FTC", SRC_FTC),
        ],
        "image_tag": "Read the label",
    },
    "facts": {
        "eyebrow": "Product facts",
        "heading": "Nothing hidden. <em>Here's exactly what you get.</em>",
        "lead": "Everything to check before it goes near your whites, and who you're buying from.",
        "facts": [
            ("What it is", "Liquid spray for mildew-related stains on compatible white fabrics"),
            ("Volume", "300 ml"),
            ("Scent", "Unscented"),
            ("In the box", "1 bottle with sprayer per unit"),
            ("Directions", "Labelled dose and contact time, then wash or rinse"),
            ("Not for", "Coloured items, unless the label explicitly permits it"),
            ("Shipping", SHIP_FACT),
            ("Who we are", WHO_FACT),
        ],
    },
    "dream": {
        "eyebrow": "Picture this",
        "heading": "White sheets <em>glowing on the line.</em>",
        "body": ["A sunny afternoon, crisp white sheets and shirts on the line, and nothing you need to hide at the back of the cupboard.",
                 "Not brand-new linen. Just whites you're happy to use again."],
        "cta": "Get the mildew stain spray",
        "image_tag": "Washing day",
    },
    "kit_box_line": "The spray itself",
    "kit_box_text": "A 300 ml bottle of unscented white-fabric mildew stain spray with a sprayer. Dose and contact time are on the label.",
    "offer": {
        "eyebrow": "Choose your quantity",
        "heading": "Ready to rescue <em>your whites?</em>",
        "lead": "One bottle to start, or extras for the linen cupboard. The same price per bottle, whatever you choose.",
        "cards": [
            {"qty": 1, "badge": "", "title": "1 bottle", "subtitle": "Start with one", "points": "1 × 300 ml unscented spray | Check, spray, wash", "button": "Get 1 bottle", "featured": False},
            {"qty": 2, "badge": "Laundry + linen", "title": "2 bottles", "subtitle": "Shirts and towels", "points": "2 × 300 ml | One in the laundry, one spare", "button": "Get 2 bottles", "featured": True},
            {"qty": 3, "badge": "", "title": "3 bottles", "subtitle": "Stock the laundry room", "points": "3 × 300 ml | For the whole household's whites", "button": "Get 3 bottles", "featured": False},
        ],
        "urgency": "<p><strong>Plan ahead:</strong> delivery takes a few weeks, so if you have a pile of whites waiting, order enough now.</p>",
    },
    "guarantee": guarantee(("The Ask-First Promise", "Not sure it suits your fabric? Email us the care label before you order and we'll give you an honest answer.")),
    "scarcity": {
        "eyebrow": "What's actually scarce",
        "heading": "Not stain spray. <em>The whites you love.</em>",
        "body": ["The shirt you wore to the interview. The towels from your wedding list. Some whites aren't easy to replace.",
                 "Treat the spots early, before they've had time to set."],
        "cta": "Get the mildew stain spray",
        "image_tag": "Worth saving",
    },
    "faqs": [
        ("Can I use it on coloured clothing?", "It's intended for compatible white fabrics. Don't use it on coloured items unless the label explicitly permits it."),
        ("Is it scented?", "No. This 300 ml spray is unscented."),
        ("Will it work on every old mildew mark?", "Results vary with the fabric, the stain's age and its care history. We make no complete-removal guarantee."),
        ("Does it kill mildew?", "We describe it only as a stain spray, for mildew-related stains on white fabrics. We make no claim that it kills or prevents mildew."),
        ("Can I add bleach?", "No. Don't mix it with bleach or any other cleaner. Follow the label and the garment's care label."),
        ("What's included?", "1 bottle of unscented white-fabric mildew stain spray, 300 ml, per unit. Accessories and display props are not included."),
        FAQ_SHIPPING, FAQ_DAMAGED,
    ],
    "slides": {
        "why": ("A pre-wash spray for whites", ["For white fabrics", "Unscented, 300 ml", "Dose + timing on the label", "Then wash or rinse"]),
        "how": "Check. Spray. Wash.",
        "specs_note": "Whites only, unless the label says otherwise. Patch-test first.",
    },
    "alts": {
        "hero": "White Fabric Mildew Stain Spray on a light-oak laundry shelf beside folded white towels and a jar of clothespins",
        "inuse": "A man in a grey T-shirt and blue gloves spraying mildew spots on the collar of a white shirt laid on a washer",
        "problem": "A woman in a mustard cardigan holding up a damp white towel with grey mildew spots, pulled from the washer",
        "macro": "Close-up of small grey-black mildew spots on white cotton",
        "before": "The collar and shoulder of a white cotton shirt with grey-black mildew spots",
        "after": "The same white shirt collar and shoulder, now clean",
        "step1": "Hands turning out the care label of a white cotton shirt to read the symbols",
        "step2": "A gloved hand spraying a light mist on mildew spots on a white shirt collar",
        "step3": "Two hands placing a white cotton shirt into a front-loading washer",
        "dream": "A mother and daughter laughing as they hang white sheets on a sunny clothesline",
        "plinth": "White Fabric Mildew Stain Spray on a travertine stone plinth",
        "detail": "Close-up of the orange-and-blue sprayer head releasing a fine mist",
        "white": "White Fabric Mildew Stain Spray 300 ml bottle on a white background",
    },
}
