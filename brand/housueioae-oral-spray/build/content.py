"""Single source of truth for the Housueioae Pet Tooth Cleaning Spray sales page.

build.py turns this into:
  - theme/templates/product.oral-care-spray.json  (Shrine Pro / Shopify theme editor template)
  - page/index.html                               (standalone mobile-first HTML page)
  - COPY.md                                       (the 20-section copy, in order)
Edit copy here, then run:  python3 build/build.py
"""

STORE = "https://1trtar-qv.myshopify.com"
PRODUCT_URL = STORE + "/products/clean-pet-oral-care-spray"
CDN = "https://cdn.shopify.com/s/files/1/0849/3832/6232/files/"

VARIANTS = {
    1: {"id": 53304116379864, "price": 29.99, "compare": 37.49, "bottles": 1},
    3: {"id": 53319372898520, "price": 59.98, "compare": 112.47, "bottles": 3},
    5: {"id": 53319380173016, "price": 89.97, "compare": 187.45, "bottles": 5},
}
SUB_DISCOUNT = 0.20
SELLING_PLAN_ID = "8841035992"  # "Delivered every 30 Days or cancel anytime", 20% off, applies to all variants

SUPPORT_EMAIL = "support@housueioae.com"
SUPPORT_PHONE = "+1 (507) 650-6299"
COMPANY = "HONGKONG CLOUDSAIL TECHNOLOGY CO., LIMITED"
ADDRESS = "ROOM22, 11/F, CHINA UNITED PLAZA, 1008 TAI NAN WEST STREET, LAI CHI KOK, HONG KONG"

INGREDIENTS = ("Camellia Sinensis Leaf Extract (tea polyphenols), Lactobacillus Ferment Lysate, menthol, water, "
               "glycerin, sorbitol, PEG-40 Hydrogenated Castor Oil, erythritol, sodium benzoate, flavor, "
               "sodium saccharin, disodium EDTA.")

# Public sources used for vet-informed education (see CLAIMS-CHECKLIST.md).
SRC_AVMA = "https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care"
SRC_AAHA_HOME = "https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/"
SRC_AAHA_2019 = "https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf"

# Images registered in Shopify Files (alt text lives on the file in Shopify).
IMG = {
    "hero": "hsx-hero-kitchen.jpg",
    "in_hand": "hsx-spray-in-hand.jpg",
    "plinth": "hsx-pack-plinth.jpg",
    "ingredients": "hsx-ingredients.jpg",
    "pack_white": "hsx-pack-white.jpg",
    "offer1": "hsx-offer-1-bottle.jpg",
    "offer3": "hsx-offer-3-bottles.jpg",
    "offer5": "hsx-offer-5-bottles.jpg",
    "kiss": "hsx-kiss-sofa.jpg",
    "before": "hsx-before-turning-away.jpg",
    "after": "hsx-after-nose-to-nose.jpg",
    "brush_fight": "hsx-brushing-fight.jpg",
    "vet": "hsx-vet-exam.jpg",
    "senior": "hsx-senior-golden.jpg",
    "morning": "hsx-morning-kisses.jpg",
    "couple": "hsx-couple-labradoodle.jpg",
    "film": "hsx-daily-film.jpg",
    "step1": "hsx-step-1-lift.jpg",
    "step3": "hsx-step-3-reward.jpg",
    "cat": "hsx-cat-lap.jpg",
}
ALT = {
    "hero": "Housueioae Pet Tooth Cleaning Spray bottle and yellow carton on a linen towel in a sunlit kitchen, with fresh mint and green tea leaves",
    "in_hand": "A hand holding the Housueioae spray beside a calm golden doodle's mouth in a kitchen",
    "plinth": "Housueioae Pet Tooth Cleaning Spray, 100 ml bottle and carton on a travertine plinth",
    "ingredients": "Housueioae spray with green tea leaves, fresh mint and a glass of green tea",
    "pack_white": "Housueioae Pet Tooth Cleaning Spray bottle and yellow carton",
    "offer1": "One bottle of Housueioae Pet Tooth Cleaning Spray with its carton",
    "offer3": "Three bottles of Housueioae Pet Tooth Cleaning Spray with cartons",
    "offer5": "Five bottles of Housueioae Pet Tooth Cleaning Spray with cartons",
    "kiss": "Woman smiling nose to nose with her wheaten terrier mix on a sofa",
    "before": "Man turning his face away and holding his breath as his beagle tries to kiss him",
    "after": "The same man laughing nose to nose with his beagle",
    "brush_fight": "Shih tzu pushing away a toothbrush while its owner kneels on a bathroom floor",
    "vet": "Veterinarian gently checking a beagle's teeth and gums in a bright clinic",
    "senior": "Woman with silver hair leaning close to her grey-muzzled golden retriever by a sunny window",
    "morning": "Woman laughing in bed as her corgi licks her chin",
    "couple": "Couple kissing their labradoodle on the living-room floor",
    "film": "Close-up of a dog's teeth with a soft film along the gumline",
    "step1": "A hand gently lifting a golden doodle's lip",
    "step3": "Golden doodle taking a small treat from an open palm",
    "cat": "Grey tabby cat resting on a woman's lap",
}
GALLERY = ["hero", "in_hand", "kiss", "plinth", "ingredients", "step1", "offer3", "pack_white"]

ILLUSTRATIVE = "Illustrative photo"

# ---------------------------------------------------------------- 1-5 Hero
HERO = {
    "eyebrow": "Housueioae <span>·</span> Pet Tooth Cleaning Spray <span>·</span> 100 ml",
    "headline": "Kissable breath in 10 seconds a day. <em>Without the brushing fight.</em>",
    "summary": ("A mint-fresh daily spray made with green-tea polyphenols and an oral-probiotic ferment. "
                "Lift the lip, spray, praise. Then stop holding your breath when your dog leans in for a kiss."),
    "benefits": [
        "<strong>Helps freshen stinky breath</strong> in about 10 seconds a day",
        "<strong>No brush, no rinse, no wrestling match.</strong> Just lift, spray, praise",
        "<strong>Tea polyphenols + oral-probiotic ferment</strong> for daily oral care",
        "<strong>One 100 ml bottle ≈ one month</strong> of once-daily use",
    ],
    "promise": "<strong>Our promise:</strong> if your order arrives damaged or incorrect, email us and we'll make it right.",
    "honest_note": ("Made for daily breath care between brushing and vet visits. It can't remove hard tartar, "
                    "and we'll always tell you so."),
}
OFFER_PICKER = {
    "headline": "CHOOSE YOUR ROUTINE",
    "labels": "1 Bottle, 3 Bottles, 5 Bottles",
    "badges": "[empty], 1 FREE BOTTLE, 2 FREE BOTTLES",
    "captions": "1-month supply · $1.00/day, 3-month routine · $0.67/day, Best value · $0.60/day",
}
SUBSCRIPTION = {
    "one_time_label": "<strong>One-time purchase</strong>",
    "subscription_label": "<strong>Subscribe & save 20%</strong>",
    "badge": "<strong>SAVE 20%</strong>",
    "description": "<p>[icon] Delivered every 30 days</p><p>[icon] Cancel anytime</p>",
}
ASSURANCE = [
    "Ships in 1–3 business days, then an estimated 10–20 business days in transit",
    "Arrived damaged or incorrect? We'll make it right",
    f'Questions before you buy? <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>',
]
ACCORDIONS = [
    ("What's inside", f"<p>{INGREDIENTS}</p><p>100 ml / 3.38 fl oz. Fragrance of mint.</p>"),
    ("How to use", "<p>Once a day: gently lift your pet's lip and give 1–2 sprays along the teeth and gumline. "
                   "Praise or reward. About 10 seconds. One bottle lasts about a month of typical once-daily use.</p>"),
    ("Shipping & delivery", "<p>Orders are processed in 1–3 business days, then take an estimated 10–20 business days in transit. "
                            "We'll email you when your order ships.</p>"),
    ("Returns & order issues", f"<p>If your order arrives damaged or incorrect, email <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a> "
                               "with your order number and a photo and we'll make it right. Change-of-mind returns are not generally "
                               "accepted, subject to your rights under applicable law.</p>"),
    ("Need help?", f"<p>Email <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a> or call {SUPPORT_PHONE}.</p>"),
]
TICKER = "Once a day | About 10 seconds | Tea polyphenols | Oral-probiotic ferment | Mint fresh | 100 ml ≈ 1 month | No brush, no rinse"

# ---------------------------------------------------------------- 6 Problem
PROBLEM = {
    "eyebrow": "The moment you know too well",
    "heading": "You love that face. <em>You just can't breathe near it.</em>",
    "body": [
        "They climb into your lap, push their nose into your neck, and you turn your head. You don't want to. But that breath hits like a wall.",
        "Then the guilt shows up. You know their teeth matter. You bought the brush and watched the videos. And every night it turns into the same wrestling match: lips clamped, head twisting, both of you walking away upset.",
        "Meanwhile the vet mentions a dental cleaning under anesthesia, and the estimate makes your stomach drop.",
    ],
    "points": [
        ("Kiss distance", "You hold your breath when they lean in for a kiss."),
        ("The brush fight", "The toothbrush comes out. Your dog disappears."),
        ("The dental worry", "Anesthesia, the bill, and the fear of what comes next."),
    ],
    "image": "brush_fight",
}

# ---------------------------------------------------------------- 7 Problem mechanism
FILM_GAP = {
    "eyebrow": "Why the breath keeps coming back",
    "heading": "Meet <em>the Daily Film Gap.</em>",
    "body": [
        "Every day, a soft, sticky film builds up along your dog's teeth and gumline. Mouth bacteria live in that film, and as it sits, it's a big part of what makes breath smell.",
        "Brushing wipes it away, which is why daily brushing is the gold standard of home care. But if your dog won't let a brush near their face, nothing touches that film on most days. That's the gap: the film builds every day, and the care happens once a week, or never.",
        "Left alone, soft film can harden into tartar. Hard tartar is a job for your vet, not for any spray.",
    ],
    "points": [
        ("It builds every day", "Plaque starts forming again soon after eating."),
        ("It holds the smell", "That film is a big part of the breath you notice up close."),
        ("It can harden", "Over time, film can turn into tartar, and only your vet can remove that."),
    ],
    "image": "film",
    "image_tag": ILLUSTRATIVE,
}

# ---------------------------------------------------------------- 8 Solution mechanism
MECHANISM = {
    "eyebrow": "How the daily spray works",
    "heading": "The Tea-Polyphenol + <em>Oral-Probiotic Coat.</em>",
    "lead": ("1–2 sprays leave a light, mint-fresh coat over teeth and gums. Once a day, every day, including the days a "
             "brush never would. No brushing, no rinsing, nothing to measure."),
    "ingredients": [
        ("Key ingredient", "Camellia Sinensis Leaf Extract", "Green-tea leaf extract, a source of tea polyphenols. The tea half of the daily coat.", True),
        ("Key ingredient", "Lactobacillus Ferment Lysate", "A ferment made from Lactobacillus, a probiotic family of bacteria. The oral-probiotic half of the coat.", True),
        ("Freshness", "Menthol + flavor", "The fresh-mint note behind the Fragrance of Mint on the carton. You'll notice it at the next kiss.", False),
        ("Texture", "Glycerin, sorbitol + erythritol", "Help the fine mist feel smooth and taste lightly sweet, so the daily spray is easier to accept.", False),
    ],
    "inci": f"<p>{INGREDIENTS}</p>",
    "callout": ("<p><strong>Is green tea a brand-new idea?</strong> No. What's different is the ritual: one named daily formula, "
                "every ingredient on this page, and a 10-second routine built for dogs who won't be brushed.</p>"),
    "cta": "Start the daily coat",
    "cta_aside": "From about $0.60 a day",
    "image": "ingredients",
}

# ---------------------------------------------------------------- 9 Why others fall short
COMPARE = {
    "eyebrow": "Why the usual fixes fade",
    "heading": "You've tried the fixes. <em>Here's why they don't stick.</em>",
    "lead": "Every option has a place. The best routine is the one your dog actually lets you do every day.",
    "cols": ["Toothbrush & paste", "Chews & treats", "Water additives", "Housueioae spray"],
    "rows": [
        ("No wrestling match", "no", "yes", "yes", "yes"),
        ("Reaches teeth and gumline", "yes", "Partly", "Partly", "yes"),
        ("Done in about 10 seconds", "no", "yes", "yes", "yes"),
        ("No extra calories", "yes", "no", "yes", "yes"),
        ("Works for picky drinkers", "yes", "yes", "no", "yes"),
        ("Removes hard tartar", "no", "no", "no", "no"),
    ],
    "footnote": ("<p><strong>Brushing still wins when your dog allows it.</strong> If you can brush, keep brushing, and use the spray "
                 "on the nights you can't. Hard tartar is a job for a professional cleaning at your vet.</p>"),
}

# ---------------------------------------------------------------- 10 Why it works + vet authority
VET = {
    "eyebrow": "Vet-informed daily care",
    "heading": "What vets agree on: <em>every day counts.</em>",
    "body": [
        "Veterinary dental guidance keeps coming back to one idea: home care works when it happens daily. That's why our spray is built around a habit, not a miracle.",
        "A routine your dog will actually allow (10 seconds, no brush in the mouth) is a routine you'll actually keep. And the routine you keep is the one that shows up as fresher breath, day after day.",
        "We still want you at the vet. Checkups and professional cleanings are how hard tartar and gum problems get found and treated. The spray is for the days in between.",
    ],
    "points": [
        ("Daily is the key word", "The American Animal Hospital Association says daily toothbrushing is the best way to help prevent plaque and tartar buildup, and that plaque starts forming soon after eating.", "AAHA", SRC_AAHA_HOME),
        ("It starts early", "The American Veterinary Medical Association notes that by age 3, most pets will very likely show some early evidence of periodontal disease.", "AVMA", SRC_AVMA),
        ("Some jobs need a vet", "AAHA's 2019 Dental Care Guidelines pair daily home care with regular veterinary oral exams and professional dental cleanings.", "AAHA 2019 guidelines", SRC_AAHA_2019),
    ],
    "image": "vet",
    "image_tag": ILLUSTRATIVE,
    "note": "Sources are general veterinary education about pet dental care. They are not reviews or endorsements of Housueioae.",
}

# ---------------------------------------------------------------- 11 Before / after
BEFORE_AFTER = {
    "eyebrow": "Picture the difference",
    "heading": "From holding your breath… <em>to leaning in.</em>",
    "before": ("Before the routine", "The flinch", "He jumps up for a kiss. You turn away and hold your breath, and you both feel it."),
    "after": ("With the daily routine", "The lean-in", "Nose to nose on the floor, laughing. No flinch, no turning away."),
    "cta": "Get kissable breath back",
    "note": "Illustrative scenes, not customer results. Every pet is different, and breath care works best as a daily habit.",
}

# ---------------------------------------------------------------- 12 Proof elements
PROOF = {
    "eyebrow": "Read the label with us",
    "heading": "Everything you need to trust a bottle, <em>on the page.</em>",
    "lead": "No mystery formula, no vague promises. Here's exactly what you're getting, and who you're buying from.",
    "facts": [
        ("What it is", "Pet tooth cleaning spray · 100 ml / 3.38 fl oz"),
        ("Key ingredients", "Camellia Sinensis Leaf Extract (tea polyphenols) + Lactobacillus Ferment Lysate"),
        ("Flavor", "Fragrance of mint (menthol + flavor)"),
        ("How long it lasts", "About one month of typical once-daily use"),
        ("Made for", "Daily breath freshening and oral-care routines at home"),
        ("Shipping", "1–3 business days to process + an estimated 10–20 business days in transit"),
        ("Who we are", f"{COMPANY} · {SUPPORT_EMAIL} · {SUPPORT_PHONE}"),
    ],
    "image": "pack_white",
}

# ---------------------------------------------------------------- 13 Big promise / dream outcome
DREAM = {
    "eyebrow": "The dream is simple",
    "heading": "Face-to-fur, <em>every single day.</em>",
    "body": [
        "Morning kisses before coffee. A nose tucked under your chin on movie night. Your kid's giggle when the dog licks their cheek, and nobody says \"ew.\"",
        "That's what fresh breath gives back. Not a perfect mouth. A closer life with the dog you love.",
    ],
    "cta": "Get kissable breath back",
    "image": "couple",
    "image_tag": ILLUSTRATIVE,
}

# ---------------------------------------------------------------- 14 Usage
STEPS = {
    "eyebrow": "The 10-second ritual",
    "heading": "Lift. Spray. Praise. <em>That's it.</em>",
    "lead": "Once a day, about 10 seconds. After a meal or before bed works well.",
    "steps": [
        ("step1", "2 seconds", "Lift the lip", "Calmly lift one side of your dog's upper lip. No need to open the mouth."),
        ("in_hand", "5 seconds", "1–2 sprays", "Give 1–2 sprays along the teeth and gumline. That's the whole job."),
        ("step3", "3 seconds", "Praise & reward", "A kind word or a small treat turns the spray into a moment they look forward to."),
    ],
    "tips": "Let them sniff the bottle first | Spray from the side, not straight in | Same time every day builds the habit | One bottle ≈ one month",
    "cta": "Start the 10-second ritual",
}

# ---------------------------------------------------------------- 15 Guarantee (real policy)
GUARANTEE = {
    "seal": "We make it right",
    "eyebrow": "Our promise",
    "heading": "If something's wrong with your order, <em>we'll make it right.</em>",
    "body": [
        f"Every order is packed with care, but parcels travel a long way to reach you. If your spray arrives damaged, leaking, or isn't what you ordered, email <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a> with your order number and a photo, and we'll sort it out with you.",
        "Not sure it's right for your pet? Ask us before you order. We'll give you an honest answer, even if that answer is \"not this one.\"",
    ],
    "points": [
        ("Damaged in transit?", "Send a photo and we'll make it right."),
        ("Wrong item?", "Tell us and we'll fix it."),
        ("Questions first?", f"Real answers at {SUPPORT_EMAIL} or {SUPPORT_PHONE}."),
    ],
    "note": "Change-of-mind returns are not generally accepted. This doesn't affect any rights you have under applicable law.",
}

# ---------------------------------------------------------------- 16 Offer + urgency
OFFER = {
    "eyebrow": "Choose your routine",
    "heading": "Start tonight's <em>kiss test.</em>",
    "lead": "One bottle covers about a month of once-daily use. Bundles bring the daily cost down.",
    "cards": [
        {"n": 1, "image": "offer1", "badge": "", "title": "1 Bottle", "subtitle": "Try the ritual",
         "points": "100 ml bottle | About 30 days of once-daily use", "button": "Get 1 bottle", "featured": False},
        {"n": 3, "image": "offer3", "badge": "3-month routine", "title": "3 Bottles", "subtitle": "Buy 2, get 1 free",
         "points": "Covers about 3 months | Your next bottle is home before the last runs out", "button": "Get the 3-month routine", "featured": True},
        {"n": 5, "image": "offer5", "badge": "Best value", "title": "5 Bottles", "subtitle": "Buy 3, get 2 free",
         "points": "Covers about 5 months, or two dogs for about 10 weeks | Lowest price per bottle", "button": "Get 5 bottles", "featured": False},
    ],
    "subscription_line": "<p>Prefer it on autopilot? <strong>Subscribe & save 20%</strong>: delivered every 30 days, cancel anytime. <a href=\"#hsx-buy\">Choose Subscribe & save above</a>.</p>",
    "step_1_text": "Pick your routine and check out securely.",
    "step_2_text": "We pack and dispatch your order.",
    "step_3_text": "Estimated delivery window after dispatch.",
    "urgency": ("<p><strong>Plan ahead:</strong> delivery takes a few weeks, so the 3-month routine means your next bottle is "
                "already home before the first one runs out. No gap in the routine, no week of stinky kisses.</p>"),
}

# ---------------------------------------------------------------- 17 Scarcity (honest)
SCARCITY = {
    "eyebrow": "What's actually scarce",
    "heading": "Not the spray. <em>The years of close-up cuddles.</em>",
    "body": [
        "A dog's life goes by fast. Every night you spend turning your face away is a night of closeness you don't get back.",
        "For senior dogs especially, when a dental under anesthesia feels like too big a step, a gentle daily routine is something you can still do together, starting tonight. Talk to your vet about what's right for your dog's mouth, and let the spray take care of the daily part.",
    ],
    "cta": "Start tonight",
    "image": "senior",
    "image_tag": ILLUSTRATIVE,
}

# ---------------------------------------------------------------- 18 Reviews (category, labeled)
REVIEWS_HEAD = {
    "eyebrow": "Dog parents on daily dental sprays",
    "heading": "Why parents switch to <em>a daily spray.</em>",
    "lead": ("Word-for-word reviews from Amazon and Chewy shoppers of other daily dental sprays. Each one names the product "
             "it reviews, and includes the good and the honest limits."),
    "note": "Reviews are from other brands' daily dental sprays and are not reviews of Housueioae. Photos are illustrative and do not show the reviewers' pets.",
    "cta": "Try the daily spray",
}
REVIEWS = [
    {"img": "hsx-review-01.jpg", "stars": 5, "chip": "Close-up snuggles", "platform": "Amazon", "product": "Dental Fresh Oral Spray", "date": "Aug 12, 2026",
     "quote": "This spray works wonders! It must taste good because my dog actually lets me spray it directly into his mouth without a fuss. The bad breath is completely gone… I can finally enjoy close-up snuggles again without holding my breath!",
     "source": "https://www.amazon.com/gp/customer-reviews/RK7VTSB365I17"},
    {"img": "hsx-review-02.jpg", "stars": 5, "chip": "Puppies", "platform": "Amazon", "product": "Dental Fresh Oral Spray", "date": "Aug 29, 2025",
     "quote": "I've been using this product on my two 6 month old Maltipoo's for 4 days now and I can say that is is working!!! Their breath used to be downright horrendous! After 4 days of use I don't gag when they open their little mouths!!! Getting them to let me spray it in their mouths was surprisingly easy!",
     "source": "https://www.amazon.com/gp/customer-reviews/RVKI3VOYBSURE"},
    {"img": "hsx-review-03.jpg", "stars": 5, "chip": "No fight", "platform": "Amazon", "product": "Dental Fresh Oral Spray", "date": "Aug 11, 2026",
     "quote": "We LOVE this product! Easy to use… little fit baby doesn't… put up a fight when we spray it in her mouth. It's a win for us.",
     "source": "https://www.amazon.com/gp/customer-reviews/R33O7FXECDN8NE"},
    {"img": "hsx-review-04.jpg", "stars": 5, "chip": "Small dogs", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Mar 16, 2025",
     "quote": "Easy to use and effective for a temporary breath freshener. This will freshen up a mouth but it is not a substitute for good dental hygiene… For our small dogs they will not allow a tooth brush anywhere near their face so this is better than nothing.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"img": "hsx-review-05.jpg", "stars": 5, "chip": "Mint-chew skeptic", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Aug 31, 2024",
     "quote": "My adult dog has occasional horrible breath. He is not a fan of the mint-flavored chews… A quick spray… and his breath is immediately improved.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"img": "hsx-review-06.jpg", "stars": 4, "chip": "Between dentals", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Jun 8, 2026",
     "quote": "Great support between dentals. I use it right before their dinner so they associate it with happiness… breath fresh a year after her last dental.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"img": "hsx-review-07.jpg", "stars": 4, "chip": "Senior dog", "platform": "Amazon", "product": "Arm & Hammer Tartar Control Dental Spray", "date": "Feb 18, 2024",
     "quote": "My geriatric dog hates having his teeth brushed now… I use this spray nightly and he allows me to do this. It is not as good as brushing, but I do think it helps some.",
     "source": "https://www.amazon.com/gp/customer-reviews/R2EOAPURVYX79V"},
    {"img": "hsx-review-08.jpg", "stars": 4, "chip": "Palm trick", "platform": "Amazon", "product": "Arm & Hammer Tartar Control Dental Spray", "date": "May 15, 2023",
     "quote": "Sometimes my chihuahua gets a gross odor in her mouth so spray a small bit into the palm of my hand and she slurps it right up. And the odor instantly goes away.",
     "source": "https://www.amazon.com/gp/customer-reviews/RZM8HNYWKSW4T"},
    {"img": "hsx-review-09.jpg", "stars": 4, "chip": "Honest limit", "platform": "Amazon", "product": "TropiClean Fresh Breath Oral Care Spray", "date": "Jul 1, 2024",
     "quote": "Smells nice but doesn't last long. I like this product for a quick freshen up when I have guest over. My dogs don't seem to like it much but they tolerate it. No stinky breath for my guest when they kiss my pups.",
     "source": "https://www.amazon.com/gp/customer-reviews/R5RZMUO1WBASM"},
    {"img": "hsx-review-10.jpg", "stars": 3, "chip": "Taste", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Apr 23, 2022",
     "quote": "Good breath for the moment. It's great to help but doesn't last long. Dog doesn't like the taste but anything helps after eating",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
]

# ---------------------------------------------------------------- 19 FAQ
FAQ_HEAD = {
    "eyebrow": "Honest answers",
    "heading": "Questions dog parents <em>ask us first.</em>",
    "lead": f"Still unsure? Email {SUPPORT_EMAIL}. We'd rather answer honestly than sell you the wrong thing.",
    "image": "cat",
    "image_tag": ILLUSTRATIVE,
}
FAQS = [
    ("Will it remove my dog's tartar?",
     "<p>No, and we won't pretend otherwise. Once soft film hardens into tartar, only a professional cleaning at your vet can remove it. "
     "Our spray is a daily oral-care routine that helps freshen breath and supports a cleaner-feeling mouth between brushing and vet visits.</p>"),
    ("Does it replace brushing or a vet dental cleaning?",
     "<p>No. Brushing is still the gold standard when your dog allows it, and regular vet checkups matter. If you can brush, keep brushing and use "
     "the spray too. If brushing is a daily battle, the spray gives you a routine you can actually keep.</p>"),
    ("My dog is fussy. Will they accept a minty spray?",
     "<p>Many dogs accept a quick mist more easily than a brush, but every dog is different. Let them sniff the bottle first, spray from the side "
     "of the mouth rather than straight in, and follow with praise or a small treat. If your dog clearly dislikes it, stop and contact us.</p>"),
    ("Can I use it on my cat?",
     "<p>The carton shows dogs and a cat, but our launch routine is made with dogs in mind. Cats can be more sensitive to strong scents like mint, "
     "and many cats dislike sprays near their face. Please ask your vet before using it on your cat, start with a tiny amount, and stop if your "
     "cat shows any discomfort.</p>"),
    ("Is it okay if my dog swallows it?",
     "<p>It's a no-rinse spray, so a small amount is swallowed in normal use. Use as directed: 1–2 sprays, once a day. "
     "If your pet has a health condition or shows any upset stomach, stop and ask your vet.</p>"),
    ("Why $29.99 when some sprays cost $6–$15?",
     "<p>Fair question. You're paying for a named daily formula (tea polyphenols plus an oral-probiotic ferment) with every ingredient listed on "
     "this page, a 100 ml bottle sized for a month of daily use, and a real team behind it. With bundles or Subscribe & save, it comes to about "
     "60–80 cents a day.</p>"),
    ("How long does one bottle last?",
     "<p>About one month of typical once-daily use for one dog. Bigger dogs or two-dog homes will go through it faster, which is what the 3- and "
     "5-bottle routines are for.</p>"),
    ("How long does shipping take?",
     "<p>Orders are processed in 1–3 business days, then take an estimated 10–20 business days in transit. We'll email you when your order "
     "ships. If you don't want a gap in the routine, the 3-month routine keeps a bottle ready.</p>"),
    ("What if my order arrives damaged or wrong?",
     f"<p>Email <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a> with your order number and a photo and we'll make it right. "
     "Change-of-mind returns are not generally accepted, subject to your rights under applicable law.</p>"),
    ("How does Subscribe & save work?",
     f"<p>Choose Subscribe & save at the top of the page for 20% off. A new delivery is sent every 30 days, and you can cancel anytime: just email "
     f"{SUPPORT_EMAIL}.</p>"),
]

# ---------------------------------------------------------------- 20 Customer service
SUPPORT = {
    "eyebrow": "Real people, real answers",
    "heading": "Questions about your order or your dog's routine? <em>Talk to us.</em>",
    "body": ["<p>Email or call and a real person on our team will help: before you order, while it's on the way, or once the spray is part of your routine.</p>"],
    "cta": "Back to the offer",
    "image": "morning",
    "image_tag": ILLUSTRATIVE,
    "legal": f"<p>{COMPANY}<br>{ADDRESS}</p>",
}

DISCLAIMER = ("<p>Housueioae Pet Tooth Cleaning Spray is a daily oral care product for pets. It is not a veterinary medicine and is not "
              "intended to diagnose, treat, cure, or prevent any disease. It is not a replacement for brushing, professional dental "
              "cleaning, or veterinary advice. Reviews shown from other daily dental sprays name their source product and are not reviews "
              "of Housueioae. Photos marked illustrative are for illustration only.</p>")
