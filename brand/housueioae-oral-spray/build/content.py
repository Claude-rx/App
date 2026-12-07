"""Single source of truth for the Housueioae Pet Tooth Cleaning Spray sales page (v4).

build.py turns this into:
  - theme/templates/product.oral-care-spray.json  (Shrine Pro / Shopify theme editor template)
  - page/index.html                               (standalone mobile-first HTML page)
  - COPY.md                                       (the section-by-section copy, in order)
visuals.py and slides.py turn it into the brand images and the 12-slide hero carousel.
Edit copy here, then run:  python3 build/build.py

Page story (v4): problem -> root problem -> solution -> why it works -> benefits -> before/after
-> how to use -> us vs them -> what the experts say -> formula facts -> reviews -> dream -> kit
-> offer -> promise -> scarcity -> FAQ -> support.

v8 (owner's brief, 2026-12-07): a coded vet-guidance card over the first gallery slide replaces the laurel strip
in the buy box; the problem section gains the eight signs a sore mouth leaves (sections/hsx-signs); the smell
before/after gains the supplier's teeth photos, shown as "the goal" with a plain disclosure (sections/hsx-goal);
the formula facts gain the factory paperwork exactly as it is (sections/hsx-docs); and the copy leans into what
the dog goes through and the closeness the owner wants back (persona report, 2026-12-05).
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
SUBSCRIBE_BY_DEFAULT = True  # the store's yx widget starts ticked (selling plan description defaultOpen "true")

SUPPORT_EMAIL = "support@housueioae.com"
SUPPORT_PHONE = "+1 (507) 650-6299"
# The footer's company block, word for word as the owner set it in the theme editor on the live theme
# (sections/hsx-footer-group.json at 09:14Z and sections/footer-group.json at 09:08Z on 2026-12-07). It replaced
# HONGKONG CLOUDSAIL TECHNOLOGY CO., LIMITED (Lai Chi Kok, Hong Kong). v9 (owner): the company name and address show
# in the footer only, not in the sales page's sections. Don't edit this to tidy it: it is the owner's legal text.
COMPANY = "JANNISTER INTERNATION INC"
ADDRESS = "3154 GLENDALE BLVD STE 1097, LOS ANGELES, CA 90039"
FOOTER_COMPANY = ("<p>Website operator & payment processing entity:<br/>JANNISTER INTERNATION INC<br/>"
                  "3154 GLENDALE BLVD STE 1097, LOS ANGELES, CA 90039<br/>Company email: service@jannister.com<br/>"
                  "Company phone: (+1)209 790 0039</p>")
# The entity the 7 v7 store pages were built and deployed with (their "Who we are" fact and support block). Those
# templates are not assigned to any product yet; they keep this until the owner decides how they should read.
PREVIOUS_COMPANY = "HONGKONG CLOUDSAIL TECHNOLOGY CO., LIMITED"
PREVIOUS_ADDRESS = "ROOM22, 11/F, CHINA UNITED PLAZA, 1008 TAI NAN WEST STREET, LAI CHI KOK, HONG KONG"

# v9 (owner's decisions, 2026-12-07). The page states these two policies and nothing beyond them; build/policies.py
# writes the same terms into the store's Refund Policy, Return Policy and Shipping Policy pages, and a test checks
# that every guarantee or shipping line on the page matches them.
FREE_SHIPPING = "Free shipping on every order"
GUARANTEE_DAYS = 90
GUARANTEE_NAME = "90-day money-back guarantee"
GUARANTEE_TERMS = ("Not happy for any reason? Email us within 90 days of delivery with your order number and we'll refund "
                   "the full price you paid to your original payment method. No need to send the bottle back.")

INGREDIENTS = ("Camellia Sinensis Leaf Extract (tea polyphenols), Lactobacillus Ferment Lysate, menthol, water, "
               "glycerin, sorbitol, PEG-40 Hydrogenated Castor Oil, erythritol, sodium benzoate, flavor, "
               "sodium saccharin, disodium EDTA.")

# Public sources (see CLAIMS-CHECKLIST.md). Each is linked where its fact appears.
SRC_AVMA = "https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care"
SRC_AAHA_HOME = "https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/"
SRC_AAHA_2019 = "https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf"
SRC_VCA = "https://vcahospitals.com/know-your-pet/halitosis-in-dogs"
SRC_LODHIA = "https://pubmed.ncbi.nlm.nih.gov/18388413/"
SRC_FDA_XYLITOL = "https://www.fda.gov/consumers/consumer-updates/paws-xylitol-its-dangerous-dogs"

# Images registered in Shopify Files (alt text lives on the file in Shopify and in ALT below).
IMG = {
    "hero": "hsx-hero-kitchen.jpg",
    "plinth": "hsx-pack-plinth.jpg",
    "brush_fight": "hsx-brushing-fight.jpg",
    "couple": "hsx-couple-labradoodle.jpg",
    "senior": "hsx-senior-golden.jpg",
    "morning": "hsx-morning-kisses.jpg",
    "cat": "hsx-cat-lap.jpg",
    "faq_dog": "hsx-v5-faq-dog-lap.jpg",
    "vet": "hsx-vet-exam.jpg",
    "pack": "hsx-pack-white.jpg",
    "cover_method": "hsx-bonus-no-fight-method.jpg",
    "cover_tracker": "hsx-bonus-kiss-test-tracker.jpg",
    "cover_vet": "hsx-bonus-vet-visit-card.jpg",
    "cover_mystery": "hsx-bonus-mystery.jpg",
    # v4 photos (Kie.ai, art/kie-prompts.json generations_v4); the bottle label is the real one (tools/restore_label.py)
    "before": "hsx-v5-before-pinch.jpg",
    "after": "hsx-v4-after-porch.jpg",
    "step1": "hsx-v4-step-1-lift.jpg",
    "step2": "hsx-v4-step-2-spray.jpg",
    "step3": "hsx-v4-step-3-reward.jpg",
    # v4 brand art (build/art.py + build/visuals.py)
    "ing_tea": "hsx-v5-ing-green-tea.jpg",
    "ing_ferment": "hsx-v5-ing-ferment.jpg",
    "ing_mint": "hsx-v5-ing-mint-menthol.jpg",
    "ing_glycerin": "hsx-v5-ing-glycerin-sorbitol.jpg",
    "mstep1": "hsx-v5-step-1-mist.jpg",
    "mstep2": "hsx-v5-step-2-green-tea.jpg",
    "mstep3": "hsx-v5-step-3-ferment.jpg",
    "mstep4": "hsx-v5-step-4-fresh.jpg",
    "mstep5": "hsx-v5-step-5-dinner.jpg",
    # Review-card photos (illustrative; each card says so on the photo). 01-10 from v1, the rest v5.
    **{f"rev{i:02d}": f for i, f in enumerate([
        "hsx-review-01.jpg", "hsx-review-02.jpg", "hsx-review-03.jpg", "hsx-rev-04-beagle.jpg", "hsx-review-09.jpg",
        "hsx-rev-06-labradoodle.jpg", "hsx-review-05.jpg", "hsx-review-04.jpg", "hsx-review-06.jpg", "hsx-rev-10-poodle-shih-tzu.jpg",
        "hsx-review-07.jpg", "hsx-rev-12-maltese.jpg", "hsx-review-08.jpg", "hsx-rev-14-boxer.jpg", "hsx-rev-15-corgi.jpg",
        "hsx-rev-16-french-bulldogs.jpg", "hsx-rev-17-pit-bull.jpg", "hsx-rev-18-aussie.jpg", "hsx-rev-19-havanese.jpg", "hsx-review-10.jpg"], start=1)},
    "root_cause": "hsx-v4-root-cause.jpg",
    "solution": "hsx-v4-meet-the-spray.jpg",
    "experts": "hsx-v4-what-experts-say.jpg",
    "formula": "hsx-v4-formula-facts.jpg",
    "tier1": "hsx-tier-1-bottle.jpg",
    "tier3": "hsx-tier-3-bottles.jpg",
    "tier5": "hsx-tier-5-bottles.jpg",
    "offer1": "hsx-offer-kit-1-bottle.jpg",
    "offer3": "hsx-offer-kit-3-bottles.jpg",
    "offer5": "hsx-offer-kit-5-bottles.jpg",
    # v4 hero carousel (build/slides.py)
    "slide1": "hsx-v8-slide-01-kissable-breath.jpg",
    "slide2": "hsx-v5-slide-02-kiss-distance.jpg",
    "slide3": "hsx-v5-slide-03-root-problem.jpg",
    "slide4": "hsx-v5-slide-04-meet-the-spray.jpg",
    "slide5": "hsx-v5-slide-05-why-it-works.jpg",
    "slide6": "hsx-v5-slide-06-benefits.jpg",
    "slide7": "hsx-v5-slide-07-how-to-use.jpg",
    "slide8": "hsx-v5-slide-08-before-after.jpg",
    "slide9": "hsx-v5-slide-09-compare.jpg",
    "slide10": "hsx-v5-slide-10-experts.jpg",
    "slide11": "hsx-v5-slide-11-reviews.jpg",
    "slide12": "hsx-v5-slide-12-offer.jpg",
    # v8: the signs a sore mouth leaves (Kie, from the owner's reference cards; see art/kie-prompts.json)
    "sign_breath": "hsx-v8-sign-breath.jpg",
    "sign_bleeding": "hsx-v8-sign-bleeding.jpg",
    "sign_drool": "hsx-v8-sign-drool.jpg",
    "sign_noeat": "hsx-v8-sign-noeat.jpg",
    "sign_noplay": "hsx-v8-sign-noplay.jpg",
    "sign_loose": "hsx-v8-sign-loose.jpg",
    "sign_swelling": "hsx-v8-sign-swelling.jpg",
    "sign_tartar": "hsx-v8-sign-tartar.jpg",
    # v8: the supplier's teeth photos, cropped from its composite as they are (no retouching by us)
    "goal1_before": "hsx-v8-supplier-1-before.jpg",
    "goal1_after": "hsx-v8-supplier-1-after.jpg",
    "goal2_before": "hsx-v8-supplier-2-before.jpg",
    "goal2_after": "hsx-v8-supplier-2-after.jpg",
    # v8: the factory paperwork the supplier sent, as received
    "doc_pony": "hsx-v8-doc-pony.jpg",
    "doc_vcrp": "hsx-v8-doc-vcrp.jpg",
    "doc_ecm": "hsx-v8-doc-ecm.jpg",
    # v8: the product's first image in the store (home page, collection cards, link previews)
    "home_pack": "hsx-v8-home-pack-kitchen.jpg",
}
ALT = {
    "hero": "Housueioae Pet Tooth Cleaning Spray bottle and yellow carton on a linen towel in a sunlit kitchen, with fresh mint and green tea leaves",
    "plinth": "Housueioae Pet Tooth Cleaning Spray, 100 ml bottle and carton on a travertine plinth",
    "brush_fight": "Shih tzu pushing away a toothbrush while its owner kneels on a bathroom floor",
    "couple": "Couple kissing their labradoodle on the living-room floor",
    "senior": "Woman with silver hair leaning close to her grey-muzzled golden retriever by a sunny window",
    "morning": "Woman laughing in bed as her corgi licks her chin",
    "cat": "Grey tabby cat resting on a woman's lap",
    "faq_dog": "Woman reading her phone on the sofa at night with her cavapoo asleep on her lap",
    "vet": "Veterinarian gently checking a beagle's teeth and gums in a bright clinic",
    "pack": "Housueioae Pet Tooth Cleaning Spray bottle and yellow carton",
    "cover_method": "Cover of The No-Fight Spray Method, a 14-day plan PDF from Housueioae",
    "cover_tracker": "Cover of The 30-Day Kiss Test Tracker, a printable PDF from Housueioae",
    "cover_vet": "Cover of The Vet-Visit Ready Card, a printable PDF from Housueioae",
    "cover_mystery": "A red gift box with a question mark: the digital mystery bonus",
    "before": "Woman in a burgundy hoodie on a couch at night, pinching her nose shut as her wheaten terrier mix leans in for a kiss",
    "after": "The same woman in a denim shirt on sunny porch steps, laughing as her dog kisses her cheek",
    "step1": "Close-up of a thumb gently lifting the side of a calm yellow labrador's lip",
    "step2": "Over-the-head close-up of a hand misting the Housueioae spray onto a labrador's side teeth while the other hand lifts the lip",
    "step3": "A yellow labrador taking a small treat from an open palm on a wooden kitchen floor",
    "ing_tea": "A fresh green tea sprig and dry rolled green tea leaves on a sunflower-yellow background",
    "ing_ferment": "A small glass flask of pale, milky ferment on a sunflower-yellow background",
    "ing_mint": "Fresh peppermint sprigs and a dish of menthol crystals on a sunflower-yellow background",
    "ing_glycerin": "A glass dropper releasing a slow drop of clear glycerin beside fine white sorbitol crystals on a sunflower-yellow background",
    "mstep1": "Close-up of a fine mist reaching a calm golden retriever's back teeth while a thumb lifts the side of the lip",
    "mstep2": "A glass cup of steeped green tea with fresh and dry tea leaves on a linen cloth",
    "mstep3": "A gloved hand with a pipette over a small flask of milky ferment in a formulation lab",
    "mstep4": "A woman crouching cheek to cheek with her wheaten terrier mix in the kitchen as the dog licks its lips",
    "mstep5": "A border collie mix eating dinner from a steel bowl while a hand sets a white spray bottle beside it",
    **{f"rev{i:02d}": "Illustrative photo: " + a for i, a in enumerate([
        "man taking a selfie with his mixed-breed dog", "two Maltipoo puppies on a rug", "Jack Russell terrier sitting on a bed",
        "beagle mix sitting on a kitchen floor", "two Cavalier King Charles spaniels by a front door", "apricot labradoodle on a backyard lawn",
        "black Labrador lying on a kitchen floor", "a Yorkie and a Pomeranian on a sofa blanket", "two dogs waiting beside their dinner bowls",
        "a toy poodle and a Shih Tzu on a couch", "senior dachshund on a plaid dog bed", "white Maltese on a pink blanket",
        "chihuahua licking the palm of a hand", "boxer resting its head on its owner's knee", "corgi chewing a dental chew on a wooden floor",
        "two French bulldogs on a grey sofa", "smiling pit bull mix on a front porch", "Australian shepherd lying in the grass",
        "Havanese on a bathroom mat beside a dog toothbrush", "silky terrier pulling a funny face on a couch"], start=1)},
    "root_cause": "The root problem in four steps: every meal leaves bits behind, a sticky film forms, bacteria in the film give off smelly sulfur gases, and when brushing gets skipped the smell stays. Sources: AAHA and VCA Animal Hospitals.",
    "solution": "The Housueioae spray bottle with six callouts: green-tea polyphenols, Lactobacillus ferment, menthol and mint, a fine mist for teeth and gumline, no brush and no rinse, 100 ml lasts about 30 days.",
    "experts": "What the experts say: AAHA on plaque and daily care, AVMA on early periodontal disease, VCA Animal Hospitals on the sulfur compounds behind bad breath, and a published study of green tea and breath.",
    "formula": "Formula facts: xylitol-free, no ethanol, paraben-free, no rinse, mint fresh, about 30 days per 100 ml bottle.",
    "tier1": "One bottle of Housueioae spray with a free gift",
    "tier3": "Three bottles of Housueioae spray, one free, with free gifts",
    "tier5": "Five bottles of Housueioae spray, two free, with free gifts",
    "offer1": "One bottle of Housueioae spray with The No-Fight Spray Method guide",
    "offer3": "Three bottles of Housueioae spray with three free digital guides",
    "offer5": "Five bottles of Housueioae spray with three free digital guides and a mystery gift",
    "slide1": "Housueioae Pet Tooth Cleaning Spray: kissable breath in 10 seconds a day. No brush, no rinse, no fight. Made with tea polyphenols, Lactobacillus ferment and mint.",
    "slide2": "A woman pinching her nose as her dachshund leans in to lick her face: holding your breath when they lean in for a kiss?",
    "slide3": "The root problem: food bits, a sticky film on the teeth, bacteria in the film giving off smelly sulfur gases, and a brush your dog won't allow.",
    "slide4": "Meet the 10-second daily spray: green-tea polyphenols, Lactobacillus ferment, menthol and mint, a fine mist for teeth and gumline, no brush and no rinse.",
    "slide5": "What's in every spray: green-tea polyphenols, Lactobacillus ferment, menthol and mint, glycerin and sorbitol, each with its job. Xylitol-free, no ethanol, paraben-free, no rinse.",
    "slide6": "Six benefits: kissable breath, 10 seconds a day, reaches teeth and gumline, no wrestling match, not another chew, xylitol-free formula.",
    "slide7": "How to use in three close-ups: lift the lip, give 1 to 2 sprays along the back teeth and gumline, then praise and reward.",
    "slide8": "Before and after: pinching her nose as her dog leans in for a kiss on the couch at night, then laughing as the dog kisses her cheek on a sunny porch.",
    "slide9": "Comparison of the Housueioae spray with a toothbrush, dental chews and water additives on fighting, reach, time, chews and picky drinkers.",
    "slide10": "What the experts say about daily dental care: AAHA, AVMA, VCA Animal Hospitals and the AAHA 2019 dental care guidelines.",
    "slide11": "Word-for-word Amazon and Chewy reviews of daily dental sprays, each labelled with the product it reviews.",
    "sign_breath": "A woman on her couch pinching her nose and wincing as her scruffy terrier mix leans in to lick her face",
    "sign_bleeding": "Close-up of a hand lifting a golden retriever's lip to show red, sore-looking gums along the teeth",
    "sign_drool": "A chocolate labrador with a string of drool hanging from its mouth as a hand reaches in with a cloth",
    "sign_noeat": "A grey tabby cat sitting beside a full food bowl while its worried owner kneels on the kitchen floor",
    "sign_noplay": "A golden retriever lying flat on a rug beside its rope toy while its owner kneels next to it, worried",
    "sign_loose": "Close-up of hands lifting a dog's lip to show red gums and a loose, out-of-line tooth",
    "sign_swelling": "A woman gently touching the swollen cheek under her senior golden retriever's eye",
    "sign_tartar": "Close-up of hands lifting a dog's lip to show yellow-brown tartar on the back teeth at the gumline",
    "goal1_before": "Supplier photo: a dog's upper teeth with yellow-brown tartar and red gums, the lip held back by two fingers",
    "goal1_after": "Supplier photo, the goal: the same view with white teeth and pink gums",
    "goal2_before": "Supplier photo: a dog's lower teeth with brown tartar on the canine and a front tooth",
    "goal2_after": "Supplier photo, the goal: the same view with clean white teeth",
    "doc_pony": "Certificate of Registration from PONY Testing International Group: Guangzhou Haishi Biological Technology Co., Ltd. complies with ISO 22716:2007 cosmetics good manufacturing practices. Certificate K136165851, issued 6 December 2018, valid until 5 December 2021.",
    "doc_vcrp": "Voluntary Cosmetic Registration Program Form 2511 document: Guangzhou Haishi Biological Technology Co., Ltd., registration number 1010147, status registered. It states it is only notice that the establishment registration was filed and makes no other representations.",
    "doc_ecm": "ECM Certificate of Compliance for Guangzhou Haishi Biological Technology Co., Ltd., product: hand sanitizer, standards EN 1499 and EN 1500. Issued 30 March 2020, expiry 29 March 2025.",
    "home_pack": "Housueioae Pet Tooth Cleaning Spray bottle and yellow carton on a sunny oak kitchen counter, a golden retriever watching",
    "slide12": "Pick your routine: buy 1, buy 2 get 1 free, or buy 3 get 2 free, at Subscribe and save prices with the cost per day, and 1, 3 or 4 free digital gifts, including a mystery gift at 5 bottles. Skip or cancel anytime.",
}
GALLERY = [f"slide{i}" for i in range(1, 13)]  # 12 slides; alt text for each lives in ALT

# ---------------------------------------------------------------- 1-5 Hero
HERO = {
    "eyebrow": "Housueioae <span>·</span> Pet Tooth Cleaning Spray <span>·</span> 100 ml",
    "headline": "Kissable breath in 10 seconds a day. <em>Without the brushing fight.</em>",
    "summary": ("They don't know why you turn your face away. They just keep leaning in. "
                "A mint-fresh, 10-second daily spray with green-tea polyphenols and a Lactobacillus ferment, "
                "so the next kiss is one you lean into too."),
    "benefits": [
        "<strong>Helps freshen stinky breath</strong> in about 10 seconds a day",
        "<strong>No brush, no rinse, no wrestling match.</strong> Just lift, spray, praise",
        "<strong>Tea polyphenols + Lactobacillus ferment</strong>, xylitol-free",
        "<strong>One 100 ml bottle ≈ one month</strong> of once-daily use",
        "<strong>Free gifts with every order:</strong> up to 3 guides and a mystery gift",
    ],
    "promise": "<strong>90-day money-back guarantee:</strong> not happy for any reason? Email us within 90 days of delivery for a full refund. No need to send it back.",
}
# v8: the card coded over the first gallery slide (the owner's reference: a laurel label, one bold line, three round
# avatars, an underlined link and a close button), in place of the laurel strip that sat in the buy box. It names
# published guidance from veterinary associations; it never claims they reviewed, approved or chose this spray.
# The avatars are icons, not faces: there is no panel of vets behind this brand.
HERO_CARD = {
    "label": "Vet|Guidance",
    "text": "<strong>Vet associations agree:</strong> daily home dental care counts. <em>This is the 10-second version.</em>",
    "icons": ["tooth", "stethoscope", "paw"],
    "link": "See what AAHA & AVMA say",
    "target": "s14_experts",
}
OFFER_PICKER = {
    "headline": "CHOOSE YOUR ROUTINE",
    # Shrine splits these lists on commas, so a label can't contain one.
    "labels": "Buy 1, Buy 2 + Get 1 Free, Buy 3 + Get 2 Free",
    "badges": "[empty], 3-MONTH ROUTINE, BEST VALUE",
    # The per-day figure is rewritten live by the gifts block (one-time or Subscribe & save price / 30 days per bottle).
    # These defaults are the Subscribe & save figures, which is how the page opens.
    "captions": "1 bottle · $0.80/day · 1 free gift, 3 bottles · $0.53/day · 3 free gifts, 5 bottles · $0.48/day · 4 free gifts",
}
# The gifts strip under the picker (theme block hsx-pdp-gifts). Unlocks follow the selected bottle count.
GIFTS = {
    "heading": "Free gifts with your order",
    "items": [
        ("cover_method", "No-Fight Spray Method", 1),
        ("cover_tracker", "Kiss Test Tracker", 3),
        ("cover_vet", "Vet-Visit Ready Card", 3),
        ("cover_mystery", "Mystery gift", 5),
    ],
    "digital": "Digital, sent by email",
}
ASSURANCE = [
    FREE_SHIPPING,
    "Free digital gifts by email with every order",
    "90-day money-back guarantee, no return needed",
    f'Questions before you buy? <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>',
]
ACCORDIONS = [
    ("Free gifts with your order", "<p><strong>Every order:</strong> The No-Fight Spray Method, a 14-day plan from first sniff to the 10-second ritual. "
                                   "<strong>3 bottles:</strong> also the 30-Day Kiss Test Tracker and the Vet-Visit Ready Card. "
                                   "<strong>5 bottles:</strong> everything, plus a mystery gift. All are digital PDFs, sent by email after you order.</p>"),
    ("Subscribe & save", "<p>Subscribe & save is selected for you: 20% off, and the same order arrives every 30 days. Skip or cancel anytime by "
                         f"emailing <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a>. Prefer a one-time order? Untick Subscribe & save before you pay.</p>"),
    ("What's inside", f"<p>{INGREDIENTS}</p><p>100 ml / 3.38 fl oz. Fragrance of mint. Xylitol-free, no ethanol, paraben-free.</p>"),
    ("How to use", "<p>Once a day: gently lift your pet's lip and give 1–2 sprays along the teeth and gumline. "
                   "Praise or reward. About 10 seconds. One bottle lasts about a month of typical once-daily use.</p>"),
    ("Shipping & delivery", "<p>Shipping is free on every order. Orders are processed in 1–3 business days, then take an estimated 10–20 business days in transit. "
                            "We'll email you when your order ships.</p>"),
    ("90-day money-back guarantee", f"<p>Not happy for any reason? Email <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a> within 90 days of delivery "
                                    "with your order number and we'll refund the full price you paid to your original payment method. No need to send the bottle back. "
                                    "Arrived damaged, leaking or wrong? Send a photo and we'll replace it or refund you, whichever you prefer.</p>"),
]
TICKER = "Once a day | About 10 seconds | Vet associations: daily care counts | Tea polyphenols | Lactobacillus ferment | Xylitol-free | Mint fresh | No brush, no rinse"

# ---------------------------------------------------------------- Sales-page header (layout hsx, header group hsx-header-group)
HEADER = {
    "announcement": "Free shipping on every order + free gifts",
    "announcement_2": "Subscribe & save 20% · cancel anytime",
    # label, template section key the link scrolls to
    "nav": [("Why it works", "s09_why"), ("How to use", "s12_how_to"), ("Free gifts", "s18_kit"), ("Reviews", "s16_reviews"), ("FAQ", "s22_faq")],
    "button": "Buy now",
}

# ---------------------------------------------------------------- 6 Problem
PROBLEM = {
    "eyebrow": "The moment you know too well",
    "heading": "They lean in for love. <em>You turn your face away.</em>",
    "body": [
        "They climb into your lap, tail going, nose pushed into your neck. And you flinch. You don't want to. But that breath hits like a wall, and they see you turn away.",
        "Here's the part that stings: bad breath is often the first thing you notice when a mouth needs care. Dogs hide discomfort well. They keep wagging, keep leaning in, keep forgiving you for the brush you can't get past their lips.",
        "So you try. Brushes, finger brushes, chews, water additives. Every night it's the same wrestling match: lips clamped, head twisting, both of you walking away upset. Then the vet mentions a dental under anesthesia, and the estimate makes your stomach drop.",
    ],
    "points": [
        ("Kiss distance", "You hold your breath when they lean in. They notice."),
        ("The brush fight", "The toothbrush comes out. Your dog disappears under the bed."),
        ("The quiet worry", "Is their mouth sore? Are you letting them down? The guilt follows you to bed."),
    ],
    "image": "brush_fight",
    "image_tag": "The nightly brush fight",
}

# ---------------------------------------------------------------- 6b The signs a sore mouth leaves (v8, sections/hsx-signs)
# From the owner's eight reference cards, redrawn as realistic photos in the brand frame. Only bad breath is the
# spray's daily job; the other seven send the reader to a vet, never to a product. VCA Animal Hospitals lists
# dropping food, chewing with discomfort and excessive drooling among the signs of dental disease in dogs.
SRC_VCA_DENTAL = "https://vcahospitals.com/know-your-pet/dental-disease-in-dogs"
SIGNS = {
    "eyebrow": "Know the signs",
    "heading": "They can't tell you their mouth hurts. <em>So it leaves signs.</em>",
    "lead": ("Dogs are wired to hide pain. They keep wagging, keep showing up for dinner, keep bringing you the toy. "
             "So the signs show up quietly: in their breath, their bowl and their bed. Here are eight to watch for."),
    "daily_label": "Daily care",
    "vet_label": "Call your vet",
    "items": [
        ("sign_breath", "Bad breath", "The first sign most of us notice: a smell that hits at kiss distance. It comes from bacteria in the film on their teeth.", "daily"),
        ("sign_bleeding", "Bleeding gums", "Pink on the chew toy, or red along the gumline. Gums that bleed are sore gums.", "vet"),
        ("sign_drool", "Drooling", "More drool than usual, or drool that smells, can mean the mouth is uncomfortable.", "vet"),
        ("sign_noeat", "Not eating", "Dropping food, chewing on one side, walking away from a full bowl. Eating hurts, so they stop trying.", "vet"),
        ("sign_noplay", "Not playing", "The favorite toy sits untouched. A sore mouth can make a happy dog quiet.", "vet"),
        ("sign_loose", "Loose teeth", "A tooth that moves, or sits out of line, needs a vet's eyes. Don't wait it out.", "vet"),
        ("sign_swelling", "Facial swelling", "A puffy cheek or a lump under the eye can come from a tooth. Call the vet today.", "vet"),
        ("sign_tartar", "Yellow teeth & tartar", "Brown-yellow crust at the gumline is film that has hardened. A spray can't remove it; a vet cleaning can.", "vet"),
    ],
    "callout": ("<p><strong>Bad breath on its own?</strong> That's where 10 seconds a day comes in. <strong>Any of the other seven?</strong> "
             "Please call your vet first, not another product. We'd rather lose a sale than have your dog wait. Once their mouth has been "
             "checked, ask whether a daily spray fits their home care.</p>"),
    "source": ("VCA Animal Hospitals: signs of dental disease in dogs", SRC_VCA_DENTAL),
    "cta": "Start the daily care",
}

# ---------------------------------------------------------------- 7 Root problem
ROOT_CAUSE = {
    "eyebrow": "The root problem",
    "heading": "It's not your dog. <em>It's the film on their teeth.</em>",
    "body": [
        "Every time your dog eats, a soft, sticky film called plaque starts building on the teeth and along the gumline. You can't see much of it. But you can smell it.",
        "Mouth bacteria live in that film. As they feed on what's left of the last meal, they give off smelly sulfur compounds: the rotten-egg note you catch at kiss distance.",
        "Brushing wipes the film away, which is why daily brushing is the gold standard. But when your dog fights the brush, the film sits there day after day, and so does the smell. Left long enough, it can harden into tartar. We call that space between the film that builds every day and the brushing that doesn't happen the <strong>Daily Film Gap</strong>.",
    ],
    "points": [
        ("It starts after every meal", "Plaque starts forming on teeth soon after eating.", "AAHA", SRC_AAHA_HOME),
        ("Bacteria make the smell", "Bad breath comes from bacteria in the mouth that create smelly sulfur compounds.", "VCA Animal Hospitals", SRC_VCA),
        ("Skipped days add up", "Film nobody touches keeps building, and over time it can harden into tartar."),
    ],
    "image": "root_cause",
}

# ---------------------------------------------------------------- 8 Solution
SOLUTION = {
    "eyebrow": "The solution",
    "heading": "A 10-second daily spray <em>that goes where the film builds.</em>",
    "body": [
        "Housueioae Pet Tooth Cleaning Spray puts daily care exactly where it's missing: on the teeth and gumline, every single day, without forcing a brush into a mouth that dreads it.",
        "Lift the lip, give 1–2 sprays from the side, praise. A fine mint mist with green-tea polyphenols and a Lactobacillus ferment coats the teeth and gumline, and your dog gets on with dinner.",
    ],
    "points": [
        ("Made for the daily part", "The film comes back after every meal. A 10-second spray is a routine you'll actually keep, every day."),
        ("Built for dogs who fight the brush", "No brush, no paste, no rinse. Just a quick mist from the side of the mouth."),
        ("Mint fresh at kiss distance", "Menthol and mint give the clean, fresh feel you notice the next time they lean in."),
    ],
    "image": "solution",
    "cta": "Start the daily spray",
}

# ---------------------------------------------------------------- 9 Why it works (mechanism + science)
MECHANISM = {
    "eyebrow": "Why it works",
    "heading": "The science behind <em>every spray.</em>",
    "lead": ("We call it the Tea + Ferment Daily Coat. Bad breath is a sulfur problem that starts in the film. Each ingredient has a job against it, "
             "and the 10-second routine makes sure that job gets done every day."),
    "steps": [
        ("The mist reaches the film", "Sprayed from the side, the fine mist lands on the back teeth and gumline: where plaque collects, and where a brush would have to go."),
        ("Tea polyphenols take on the smell", "Green-tea leaf extract is rich in tea polyphenols. In a published study of human breath, green tea gave the largest immediate drop in smelly sulfur compounds of the products tested.",
         "Lodhia et al., 2008", SRC_LODHIA),
        ("The ferment joins the coat", "Lactobacillus ferment lysate, made by fermenting a probiotic family of bacteria, supports a cleaner-feeling mouth as part of the daily coat. The bottle holds the ferment, not live bacteria."),
        ("It stays, then it freshens", "Glycerin and sorbitol give the mist body, so it coats the teeth instead of running straight off. Menthol and mint add the cool, clean feel you notice at kiss distance."),
        ("Again tomorrow", "Plaque starts forming again soon after eating, so the spray works as a daily habit. Tie it to dinner and it sticks.", "AAHA", SRC_AAHA_HOME),
    ],
    "ingredients": [
        ("Key ingredient", "Camellia Sinensis Leaf Extract", "Green-tea leaf extract, rich in tea polyphenols: the compounds studied for their effect on the sulfur smell in breath.", True, "ing_tea"),
        ("Key ingredient", "Lactobacillus Ferment Lysate", "A ferment of Lactobacillus, a probiotic family of bacteria. The other half of the daily coat. No live bacteria.", True, "ing_ferment"),
        ("Freshness", "Menthol + mint flavor", "The cool, clean note behind the Fragrance of Mint on the carton. You'll notice it at the next kiss.", True, "ing_mint"),
        ("Texture", "Glycerin + sorbitol", "Give the mist body so it coats the teeth, with a light sweetness that makes the daily spray easier to accept.", False, "ing_glycerin"),
    ],
    "step_images": ["mstep1", "mstep2", "mstep3", "mstep4", "mstep5"],
    "inci": f"<p>{INGREDIENTS}</p>",
    "callout": ("<p><strong>Why it has to be daily:</strong> the film starts again after every meal. One spray won't undo last month. "
                "A 10-second habit keeps up with today, and tomorrow, and the day after.</p>"),
    "cta": "Start the daily coat",
    "cta_aside": "From about $0.48 a day with Subscribe & save",
}

# ---------------------------------------------------------------- 10 Benefits
BENEFITS = {
    "eyebrow": "What you get",
    "heading": "Fresh breath, <em>minus the fight.</em>",
    "lead": "What changes, for both of you, when 10 seconds a day replaces the nightly wrestling match.",
    "items": [
        ("breath", "Kissable breath", "A mint-fresh mouth right after the spray, right at kiss distance."),
        ("clock", "10 seconds a day", "Lift, spray, praise. Done before the food bowl hits the floor."),
        ("mist", "Reaches teeth + gumline", "The fine mist gets to the back teeth, where film builds and brushes struggle."),
        ("heart", "No more wrestling match", "No brush, no paste, no rinse. A routine your dog will actually allow."),
        ("bone", "Not another chew", "Nothing new for the food bowl. Just a quick mist after dinner."),
        ("shield", "Xylitol-free formula", "No xylitol, no ethanol, no parabens. Every ingredient is listed on this page."),
    ],
    "cta": "Get kissable breath back",
}

# ---------------------------------------------------------------- 11 Before / after
BEFORE_AFTER = {
    "eyebrow": "Picture the difference",
    "heading": "From turning away… <em>to leaning in.</em>",
    "before": ("Before the routine", "The grimace", "She leans in for a kiss and you flinch, hold your breath and hope it's over fast. She doesn't understand why."),
    "after": ("With the daily spray", "The lean-in", "Sunshine, a sloppy cheek kiss, and you're laughing instead of pulling away. She gets all of you again."),
    "cta": "Get kissable breath back",
}

# ---------------------------------------------------------------- 11b The goal for their teeth (v8, sections/hsx-goal)
# The owner's before/after teeth photos come from the supplier. Each "after" is visibly the same photo cleaned up
# (same fingers, same lips), so they are shown as the goal a vet cleaning gets you to, never as a result of the spray.
GOAL = {
    "eyebrow": "The goal for their teeth",
    "heading": "Get there with your vet. <em>Stay there with 10 seconds a day.</em>",
    "lead": ("Left: the crust and red gums that make a mouth sore. Right: the clean, pink, comfortable mouth every dog deserves. "
             "Hardened tartar like this needs a professional cleaning. What keeps the film from piling back up is what you do every day after."),
    "before_label": "Before",
    "after_label": "The goal",
    "chip": "",
    "pairs": [
        ("goal1_before", "goal1_after", "Upper teeth and gums"),
        ("goal2_before", "goal2_after", "Lower teeth"),
    ],
    "disclosure": "",
    "cta": "Keep the clean feeling every day",
}

# ---------------------------------------------------------------- 12 How to use
STEPS = {
    "eyebrow": "How to use",
    "heading": "Lift. Spray. Praise. <em>10 seconds.</em>",
    "lead": "Once a day, at the same time. Right after dinner works best.",
    "steps": [
        ("step1", "2 seconds", "Lift the lip", "Calmly lift the side of the upper lip with your thumb. No need to open the mouth."),
        ("step2", "5 seconds", "1–2 sprays", "Hold the bottle about 3 cm from the side of the mouth and mist the back teeth and gumline."),
        ("step3", "3 seconds", "Praise & reward", "A kind word or a small treat from your palm, and spray time becomes a good thing."),
    ],
    "tips": "Let them sniff the bottle first | Spray from the side, not straight in | Same time every day builds the habit | One bottle ≈ one month",
    "cta": "Start the 10-second ritual",
}

# ---------------------------------------------------------------- 13 Us vs them
COMPARE = {
    "eyebrow": "Us vs. the usual fixes",
    "heading": "You've tried the fixes. <em>Here's why they don't stick.</em>",
    "lead": "Every option has a place. The best routine is the one your dog actually lets you do every day.",
    "cols": ["Toothbrush & paste", "Chews & treats", "Water additives", "Housueioae spray"],
    "us_first": True,  # the Housueioae column renders first, and stays in view on phones while the rest scroll
    "us_image": "pack",
    "swipe_hint": "Swipe to compare →",
    "rows": [
        ("No wrestling match", "no", "yes", "yes", "yes"),
        ("Reaches teeth and gumline", "yes", "Partly", "Partly", "yes"),
        ("Done in about 10 seconds", "no", "yes", "yes", "yes"),
        ("Not another chew or treat", "yes", "no", "yes", "yes"),
        ("Works for picky drinkers", "yes", "yes", "no", "yes"),
        ("Mint fresh right away", "Partly", "Partly", "no", "yes"),
    ],
    "footnote": ("<p><strong>Already brushing?</strong> Keep it up, and use the spray on the nights you can't. "
                 "<strong>Can't brush at all?</strong> This is the daily care your dog will actually allow.</p>"),
}

# ---------------------------------------------------------------- 14 What the experts say (authority)
EXPERTS = {
    "eyebrow": "What the experts say",
    "heading": "Vet associations agree: <em>daily care counts.</em>",
    "body": [
        "Veterinary dental guidance keeps coming back to one idea: home care works when it happens every day. That's the gap a 10-second spray is built to close.",
        "A routine your dog will actually allow is a routine you'll actually keep. Pair it with regular checkups, and the spray takes care of the days in between.",
    ],
    "points": [
        ("Daily is the key word", "The American Animal Hospital Association says daily toothbrushing is the best way to help prevent plaque and tartar buildup, and that plaque starts forming soon after eating.", "AAHA", SRC_AAHA_HOME),
        ("It starts early", "The American Veterinary Medical Association notes that by age 3, most pets will very likely show some early evidence of periodontal disease.", "AVMA", SRC_AVMA),
        ("Bad breath has a cause", "VCA Animal Hospitals explains that bad breath comes from bacteria in the mouth that create smelly sulfur compounds.", "VCA", SRC_VCA),
        ("Home care plus checkups", "AAHA's 2019 Dental Care Guidelines pair daily home care with regular veterinary oral exams and professional dental cleanings.", "AAHA 2019 guidelines", SRC_AAHA_2019),
    ],
    "image": "vet",
    "image_tag": "Checkups + daily care",
}

# ---------------------------------------------------------------- 15 Formula facts (what's in it, what's not)
FACTS = {
    "eyebrow": "Formula facts",
    "heading": "Nothing hidden. <em>Read the label with us.</em>",
    "lead": "Everything you'd want to check before a daily spray goes near your dog's mouth, and how to reach us.",
    "facts": [
        ("What it is", "Pet tooth cleaning spray · 100 ml / 3.38 fl oz"),
        ("Key ingredients", "Green-tea leaf extract (tea polyphenols) + Lactobacillus ferment lysate"),
        ("Xylitol", "None. The FDA warns xylitol is dangerous for dogs, so it isn't in our formula"),
        ("Ethanol and parabens", "None. Preserved with sodium benzoate"),
        ("Flavor", "Fragrance of mint (menthol + flavor)"),
        ("How long it lasts", "About 30 days of once-daily use"),
        ("Shipping", "Free on every order · 1–3 business days to process + an estimated 10–20 business days in transit"),
        ("Talk to us", f"{SUPPORT_EMAIL} · {SUPPORT_PHONE}"),
    ],
    "image": "formula",
}

# ---------------------------------------------------------------- 15b The factory paperwork (v8, sections/hsx-docs)
# The owner asked for "the certification of our product". What the supplier sent are three factory documents: none
# is a certificate for this spray, two have expired, and one covers a different product. They are shown as received,
# with each one's real scope, number and dates read off the document, so nobody mistakes them for product approval.
MAKER = "Guangzhou Haishi Biological Technology Co., Ltd."
DOCS = {
    "eyebrow": "The factory paperwork",
    "heading": "No shiny badges. <em>The real documents, as they are.</em>",
    "lead": ("Plenty of pet products wear a row of seals. We'd rather show you the paperwork our supplier sent us for its factory, "
             f"{MAKER}, and say plainly what each document does and doesn't mean."),
    "items": [
        {"key": "doc_pony", "name": "ISO 22716 good manufacturing practices", "issuer": "PONY Testing International Group",
         "scope": "Registers the factory's cosmetics manufacturing practices for liquid products and creams; the listed scope includes mouthwash.",
         "ref": "Certificate K136165851", "dates": "", "status": "", "kind": "expired"},
        {"key": "doc_vcrp", "name": "Cosmetic establishment registration (Form 2511)", "issuer": "Filed under FDA's former Voluntary Cosmetic Registration Program",
         "scope": "Notice that the factory filed a voluntary cosmetic establishment registration. In its own words it makes no other representations. It is not an FDA approval.",
         "ref": "Registration 1010147", "dates": "", "status": "", "kind": "info"},
        {"key": "doc_ecm", "name": "CE certificate of compliance", "issuer": "ECM (Ente Certificazione Macchine)",
         "scope": "Covers the factory's hand sanitizer against EN 1499 and EN 1500. It does not cover this spray.",
         "ref": "Product: hand sanitizer", "dates": "", "status": "", "kind": "expired"},
    ],
    "callout": ("<p><strong>The honest summary:</strong> none of these is a certificate for this spray, and two have expired. "
             "What we stand behind is on this page: every ingredient, how to use it, what it can't do, and a real person "
             f"at {SUPPORT_EMAIL} if you want to ask anything before you order.</p>"),
    "view": "View full size",
}

# ---------------------------------------------------------------- 16 Reviews (category reviews, each card names its product)
REVIEWS_HEAD = {
    "eyebrow": "Real reviews of daily dental sprays",
    "heading": "What dog parents say <em>about a daily spray.</em>",
    "lead": ("Word-for-word Amazon and Chewy reviews of the daily dental sprays dog parents already use. "
             "Every card names the product it reviews."),
    "cta": "Try the daily spray",
    # The average of the cards below, labelled as theirs. The product's own rating comes from the reviews app.
    "average_label": "average across these [count] Amazon & Chewy reviews",
    # Review-card photos are not the reviewers' own, so each says so on the photo.
    "photo_note": "Illustrative photo",
}
REVIEWS = [
    {"stars": 5, "chip": "Close-up snuggles", "platform": "Amazon", "product": "Dental Fresh Oral Spray", "date": "Aug 12, 2026",
     "quote": "This spray works wonders! It must taste good because my dog actually lets me spray it directly into his mouth without a fuss. The bad breath is completely gone… I can finally enjoy close-up snuggles again without holding my breath!",
     "source": "https://www.amazon.com/gp/customer-reviews/RK7VTSB365I17"},
    {"stars": 5, "chip": "Puppies", "platform": "Amazon", "product": "Dental Fresh Oral Spray", "date": "Aug 29, 2025",
     "quote": "I've been using this product on my two 6 month old Maltipoo's for 4 days now and I can say that is is working!!! Their breath used to be downright horrendous! After 4 days of use I don't gag when they open their little mouths!!! Getting them to let me spray it in their mouths was surprisingly easy!",
     "source": "https://www.amazon.com/gp/customer-reviews/RVKI3VOYBSURE"},
    {"stars": 5, "chip": "No fight", "platform": "Amazon", "product": "Dental Fresh Oral Spray", "date": "Aug 11, 2026",
     "quote": "We LOVE this product! Easy to use… little fit baby doesn't… put up a fight when we spray it in her mouth. It's a win for us.",
     "source": "https://www.amazon.com/gp/customer-reviews/R33O7FXECDN8NE"},
    {"stars": 5, "chip": "3 days to adjust", "platform": "Amazon", "product": "Arm & Hammer Complete Care Dog Dental Spray", "date": "Nov 3, 2026",
     "quote": "Took my dog about 3 days to get used to this spray. Now she let's me spray her teeth no problem. She likes the taste and it helps her bad breath.",
     "source": "https://www.amazon.com/gp/customer-reviews/R39SO2O0PW9JHN"},
    {"stars": 5, "chip": "Small dogs", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Mar 16, 2025",
     "quote": "Easy to use and effective for a temporary breath freshener. This will freshen up a mouth but it is not a substitute for good dental hygiene… For our small dogs they will not allow a tooth brush anywhere near their face so this is better than nothing.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 5, "chip": "Daily use", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Jun 29, 2024",
     "quote": "No More Bad Breath. It works, if used daily. Love my labradoodle’s fresh breath!!!",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 5, "chip": "Mint-chew skeptic", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Aug 31, 2024",
     "quote": "My adult dog has occasional horrible breath. He is not a fan of the mint-flavored chews… A quick spray… and his breath is immediately improved.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 4, "chip": "Yorkie", "platform": "Amazon", "product": "TropiClean Fresh Breath Oral Care Spray", "date": "Jan 26, 2025",
     "quote": "Minty Fresh. This product works great, one spray a day and my yorkie has the freshest breath all day!",
     "source": "https://www.amazon.com/gp/customer-reviews/R2FY758AUYZ2EV"},
    {"stars": 4, "chip": "Between dentals", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Jun 8, 2026",
     "quote": "Great support between dentals. I use it right before their dinner so they associate it with happiness… breath fresh a year after her last dental.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 5, "chip": "Small dogs", "platform": "Amazon", "product": "Arm & Hammer Complete Care Dog Dental Spray", "date": "Oct 7, 2026",
     "quote": "Easy to use & dogs don’t hate it. Mint flavored, incredibly easy to use, and my 10-lb dogs don’t mind it at all—which is honestly a win by itself! It definitely freshens their breath…",
     "source": "https://www.amazon.com/gp/customer-reviews/RWWSIKE58WD8Y"},
    {"stars": 4, "chip": "Senior dog", "platform": "Amazon", "product": "Arm & Hammer Tartar Control Dental Spray", "date": "Feb 18, 2024",
     "quote": "My geriatric dog hates having his teeth brushed now… I use this spray nightly and he allows me to do this. It is not as good as brushing, but I do think it helps some.",
     "source": "https://www.amazon.com/gp/customer-reviews/R2EOAPURVYX79V"},
    {"stars": 5, "chip": "Maltese", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Sep 11, 2025",
     "quote": "Stinky mouth. This works wonders for her breath Maltese are known for bad breath really helps",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 4, "chip": "Palm trick", "platform": "Amazon", "product": "Arm & Hammer Tartar Control Dental Spray", "date": "May 15, 2023",
     "quote": "Sometimes my chihuahua gets a gross odor in her mouth so spray a small bit into the palm of my hand and she slurps it right up. And the odor instantly goes away.",
     "source": "https://www.amazon.com/gp/customer-reviews/RZM8HNYWKSW4T"},
    {"stars": 5, "chip": "Nasty breath", "platform": "Amazon", "product": "Dental Fresh Oral Spray", "date": "Apr 18, 2026",
     "quote": "Dental fresh for dogs and cats. This products works great for my dog. Really gets rid of the nasty doggie bad breath.",
     "source": "https://www.amazon.com/gp/customer-reviews/R1URC3H8MGO2E9"},
    {"stars": 5, "chip": "With chews or paste", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "May 30, 2026",
     "quote": "Breath. This is a great product and really helps as a supplement to dental chews or toothpaste.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 4, "chip": "Honest limit", "platform": "Amazon", "product": "TropiClean Fresh Breath Oral Care Spray", "date": "Jul 1, 2024",
     "quote": "Smells nice but doesn't last long. I like this product for a quick freshen up when I have guest over. My dogs don't seem to like it much but they tolerate it. No stinky breath for my guest when they kiss my pups.",
     "source": "https://www.amazon.com/gp/customer-reviews/R5RZMUO1WBASM"},
    {"stars": 5, "chip": "Easy to use", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Jul 6, 2025",
     "quote": "Stinky breath no more.. Ease of use. Really freshens breath.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 5, "chip": "Likes the taste", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Sep 10, 2024",
     "quote": "Like that is easy to use.. Can use with or without toothbrush. She likes the taste and makes breath fresh.",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 5, "chip": "Between brushings", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Nov 13, 2026",
     "quote": "Good breath freshner in-between brushings!",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
    {"stars": 3, "chip": "Taste", "platform": "Chewy", "product": "TropiClean Fresh Breath Oral Care", "date": "Apr 23, 2022",
     "quote": "Good breath for the moment. It's great to help but doesn't last long. Dog doesn't like the taste but anything helps after eating",
     "source": "https://www.chewy.com/tropiclean-fresh-breath-oral-care-dog/product-reviews/184898"},
]

# ---------------------------------------------------------------- 17 Big promise / dream outcome
DREAM = {
    "eyebrow": "The dream is simple",
    "heading": "Face-to-fur, <em>every single day.</em>",
    "body": [
        "Morning kisses before coffee. A nose tucked under your chin on movie night. Your kid's giggle when the dog licks their cheek, and nobody says \"ew.\"",
        "No more flinching. No more guilt at bedtime. No more \"I'll try the brush again tomorrow.\" Just ten calm seconds after dinner, a wagging tail, and a dog you can hold close for every year you get together.",
        "That's what fresh breath gives back. Not a perfect mouth. A closer life with the dog you love.",
    ],
    "cta": "Get kissable breath back",
    "image": "couple",
    "image_tag": "Face-to-fur",
}

# ---------------------------------------------------------------- 18 The kit (bonus stack, Hormozi offer; see OFFER.md)
KIT = {
    "eyebrow": "Free with your order",
    "heading": "The No-Fight Fresh Breath <em>Kit.</em>",
    "lead": "The spray takes 10 seconds. These guides make sure those 10 seconds actually happen, every day, without a fight.",
    "bonuses": [
        {"key": "cover_method", "tier": "Every order", "name": "The No-Fight Spray Method", "solves": "For “my dog will never let me”",
         "text": "A 14-day plan from first sniff to a calm 10-second ritual, with a fix for every reaction: sneezing, running off, clamped mouths.", "mystery": False},
        {"key": "cover_tracker", "tier": "3 & 5 bottles", "name": "The 30-Day Kiss Test Tracker", "solves": "For “I'll forget” and “is it working?”",
         "text": "A printable fridge chart. Tick the spray at dinner, score the kiss test, and watch the habit stick.", "mystery": False},
        {"key": "cover_vet", "tier": "3 & 5 bottles", "name": "The Vet-Visit Ready Card", "solves": "For “am I missing something?”",
         "text": "A 30-second lip-lift check, the signs that mean call your vet (from the AVMA), and what to ask at your next dental exam.", "mystery": False},
        {"key": "cover_mystery", "tier": "5 bottles", "name": "The mystery gift", "solves": "Sealed until you order",
         "text": "A digital surprise that makes spray time the best part of dinner. Revealed in your order email.", "mystery": True},
    ],
    "note": "All gifts are digital PDFs and arrive by email with your order.",
    "cta": "Choose your routine",
}

# ---------------------------------------------------------------- 19 Offer + urgency
OFFER = {
    "eyebrow": "Choose your routine",
    "heading": "Start tonight's <em>kiss test.</em>",
    "lead": "One bottle covers about a month of once-daily use. Bundles bring the daily cost down, and Subscribe & save takes 20% off on top.",
    "cards": [
        {"n": 1, "image": "offer1", "badge": "", "title": "Buy 1", "subtitle": "1 bottle · try the ritual",
         "points": "100 ml bottle | About 30 days of once-daily use", "bonus": "Free: The No-Fight Spray Method (PDF)", "button": "Get 1 bottle", "featured": False},
        {"n": 3, "image": "offer3", "badge": "3-month routine", "title": "Buy 2, get 1 free", "subtitle": "3 bottles · about 3 months",
         "points": "Covers about 3 months | Your next bottle is home before the last runs out", "bonus": "Free: Method + Kiss Test Tracker + Vet-Visit Ready Card", "button": "Get the 3-month routine", "featured": True},
        {"n": 5, "image": "offer5", "badge": "Best value", "title": "Buy 3, get 2 free", "subtitle": "5 bottles · about 5 months",
         "points": "Covers about 5 months, or two dogs for about 10 weeks | Lowest price per bottle", "bonus": "Free: all 3 guides + the mystery gift (digital)", "button": "Get 5 bottles", "featured": False},
    ],
    "subscription_line": "",
    "show_timeline": False,
    "step_1_text": "Pick your routine and check out securely.",
    "step_2_text": "We pack and dispatch your order.",
    "step_3_text": "Estimated delivery window after dispatch.",
    "urgency": "",
}

# ---------------------------------------------------------------- 20 Our promise (real policy)
# v9 (owner, 2026-12-07): a 90-day money-back guarantee, refund with no return, written into the store's Refund Policy
# and Return Policy by build/policies.py (scoped there to this spray). The 14-Day Kiss Test idea from OFFER.md is retired.
GUARANTEE = {
    "seal_number": str(GUARANTEE_DAYS),
    "seal": "Day money-back guarantee",
    "eyebrow": "Our 90-day guarantee",
    "heading": "Try it for 90 days. <em>Love the kisses, or get every cent back.</em>",
    "body": [
        "Give the 10-second routine a real chance: three months of close-up cuddles. If it isn't for you, for any reason, "
        "you get a full refund. No need to send the bottle back, no forms, no hoops.",
        "Not sure it's right for your pet? Ask us before you order. We'll give you an honest answer, even if that answer is \"not this one.\"",
    ],
    "points": [
        ("The 90-Day Money-Back Guarantee", f"Email {SUPPORT_EMAIL} within 90 days of delivery with your order number and we'll refund the full price "
                                            "you paid to your original payment method. Keep the bottle."),
        ("The Make-It-Right Promise", "Arrives damaged, leaking or wrong? Email a photo and we'll send a replacement or refund you, whichever you prefer."),
        ("The No-Fight Help Promise", f"Dog won't take the spray? Email {SUPPORT_EMAIL} and tell us what happens at spray time. We'll coach you through the No-Fight Method, one-on-one."),
    ],
}

# ---------------------------------------------------------------- 21 Scarcity (honest)
SCARCITY = {
    "eyebrow": "What's actually scarce",
    "heading": "Not the spray. <em>The years of close-up cuddles.</em>",
    "body": [
        "A dog's life goes by fast. Every night you spend turning your face away is a night of closeness you don't get back.",
        "For senior dogs especially, when a dental under anesthesia feels like too big a step, a gentle daily routine is something you can still do together, starting tonight. Talk to your vet about what's right for your dog's mouth, and let the spray take care of the daily part.",
    ],
    "cta": "Start tonight",
    "image": "senior",
    "image_tag": "Every day counts",
}

# ---------------------------------------------------------------- 22 FAQ
FAQ_HEAD = {
    "eyebrow": "Honest answers",
    "heading": "Questions dog parents <em>ask us first.</em>",
    "lead": f"Still unsure? Email {SUPPORT_EMAIL}. We'd rather answer honestly than sell you the wrong thing.",
    "image": "faq_dog",
    "image_tag": "Ask us anything",
}
FAQS = [
    ("Will it remove my dog's tartar?",
     "<p>No, and we won't pretend otherwise: a spray can't remove hard tartar. Once soft film hardens into tartar, only a professional cleaning at your vet can remove it. "
     "Our spray is a daily oral-care routine that helps freshen breath and supports a cleaner-feeling mouth between brushing and vet visits.</p>"),
    ("Does it replace brushing or a vet dental cleaning?",
     "<p>No. Brushing is still the gold standard when your dog allows it, and regular vet checkups matter. If you can brush, keep brushing and use "
     "the spray too. If brushing is a daily battle, the spray gives you a routine you can actually keep. It's not a replacement for brushing, it's the daily part that actually happens.</p>"),
    ("My dog has bleeding gums, a loose tooth or a swollen face. Will the spray help?",
     "<p>Not with that, and we won't pretend it can. Bleeding gums, loose teeth, facial swelling, heavy drooling or going off food "
     "are signs your vet needs to see. Please book that visit first. Once their mouth has been checked, ask whether a daily "
     "no-rinse spray fits their home care.</p>"),
    ("Is the spray FDA approved? What are the documents on this page?",
     "<p>No, it isn't, and you won't see an \"FDA approved\" badge from us. The documents in the paperwork section are the ones our "
     "supplier sent for its factory: an expired ISO 22716 manufacturing registration, a filing under FDA's former voluntary cosmetic "
     "registration program (a filing, not an approval) and an expired certificate for the factory's hand sanitizer. None of them "
     "certifies this spray. We show them as they are so you can judge for yourself.</p>"),
    ("My dog is fussy. Will they accept a minty spray?",
     "<p>Many dogs accept a quick mist more easily than a brush, but every dog is different. Let them sniff the bottle first, spray from the side "
     "of the mouth rather than straight in, and follow with praise or a small treat. If your dog clearly dislikes it, stop and contact us.</p>"),
    ("Is it xylitol-free?",
     f"<p>Yes. There's no xylitol in the formula. <a href=\"{SRC_FDA_XYLITOL}\">The FDA warns</a> that xylitol is dangerous for dogs, so we left it out. The light sweetness comes from "
     f"sorbitol, erythritol and sodium saccharin. The full ingredient list is on this page.</p>"),
    ("Can I use it on my cat?",
     "<p>The carton shows dogs and a cat, but our launch routine is made with dogs in mind. Cats can be more sensitive to strong scents like mint, "
     "and many cats dislike sprays near their face. Please ask your vet before using it on your cat, start with a tiny amount, and stop if your "
     "cat shows any discomfort.</p>"),
    ("Is it okay if my dog swallows it?",
     "<p>It's a no-rinse spray, so a small amount is swallowed in normal use. Use as directed: 1–2 sprays, once a day. "
     "If your pet has a health condition or shows any upset stomach, stop and ask your vet.</p>"),
    ("How does Subscribe & save work?",
     f"<p>It's selected for you at the top of the page: 20% off, and the same order (1, 3 or 5 bottles) arrives every 30 days. Skip or cancel anytime "
     f"by emailing {SUPPORT_EMAIL}. Want a single order instead? Untick Subscribe & save before you pay.</p>"),
    ("Why $29.99 when some sprays cost $6–$15?",
     "<p>Fair question. You're paying for a named daily formula (tea polyphenols plus a Lactobacillus ferment) with every ingredient listed on "
     "this page, a 100 ml bottle sized for a month of daily use, free guides, and a real team behind it. With bundles and Subscribe & save, it comes to about "
     "48–80 cents a day.</p>"),
    ("How long does shipping take?",
     "<p>Shipping is free on every order. Orders are processed in 1–3 business days, then take an estimated 10–20 business days in transit. We'll email you when your order "
     "ships. If you don't want a gap in the routine, the 3-month routine keeps a bottle ready.</p>"),
    ("What are the free gifts and the mystery gift?",
     "<p>Every order includes The No-Fight Spray Method, a 14-day plan for dogs who resist. The 3-bottle routine adds the 30-Day Kiss Test Tracker "
     "and the Vet-Visit Ready Card. The 5-bottle routine adds a mystery gift too. They're all digital PDFs, sent by email after you order.</p>"),
    ("My dog won't take the spray. Now what?",
     f"<p>Start with the No-Fight Spray Method that comes with your order: it goes from sniffing the bottle to the full ritual in small, rewarded steps. "
     f"Still stuck? Email <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a> with your dog's age and what happens at spray time, and we'll "
     "help you one-on-one. If your dog seems unwell after a spray, stop and call your vet.</p>"),
    ("What's the 90-day money-back guarantee?",
     f"<p>Not happy for any reason? Email <a href=\"mailto:{SUPPORT_EMAIL}\">{SUPPORT_EMAIL}</a> within 90 days of delivery with your order number "
     "and we'll refund the full price you paid to your original payment method. You don't need to send the bottle back. On Subscribe & save, "
     "each delivery has its own 90 days. If an order arrives damaged, leaking or wrong, send a photo and we'll replace it or refund you.</p>"),
]

# ---------------------------------------------------------------- 23 Customer service
SUPPORT = {
    "eyebrow": "Real people, real answers",
    "heading": "Questions about your order or your dog's routine? <em>Talk to us.</em>",
    "body": ["<p>Email or call and a real person on our team will help: before you order, while it's on the way, or once the spray is part of your routine.</p>"],
    "cta": "Back to the offer",
    "image": "morning",
    "image_tag": "Real people",
    "legal": "",
}

# ---------------------------------------------------------------- Footer (sections/hsx-footer-group.json, sales page only)
FOOTER = {
    "cta_heading": "Kissable breath in 10 seconds a day. <em>Without the brushing fight.</em>",
    "cta": "Start the daily habit",
    "tagline": ("A mint-fresh daily spray for the dogs who won't sit still for a brush, "
                "and the people who want to be close to them again."),
    "badges": "Xylitol-free | No brush, no rinse | About 10 seconds a day",
    "page_links": [("Why it works", "s09_why"), ("How to use", "s12_how_to"), ("Us vs. the usual fixes", "s13_compare"),
                   ("Reviews", "s16_reviews"), ("Free gifts", "s18_kit"), ("FAQ", "s22_faq")],
    "help_menu": "footer",  # the store's Customer Care menu (it already links the policy pages)
    # Customer Care, as it stands on the store (menus > footer, read 2026-12-06). The standalone page mirrors it.
    "help_links": [("About Us", "/pages/about-us"), ("Contact Us", "/pages/contact"), ("FAQ", "/pages/faq"),
                   ("Privacy Notice", "/pages/privacy-notice"), ("Return Policy", "/pages/return-policy"),
                   ("Shipping Policy", "/pages/shipping-policy"), ("Terms of Purchase", "/pages/terms-of-purchase"),
                   ("Terms of Use", "/pages/terms-of-use")],
    # On: the owner switched Shopify's own policy list on in the live theme editor (2026-12-07, before 09:13Z), so the
    # footer links the store's policies (/policies/...) as well as the Customer Care pages. Shopify lists them in this
    # order; the standalone page mirrors it. (Built off in v6 because the menu's pages read as a repeat.)
    "show_policies": True,
    "policy_links": [("Privacy policy", "/policies/privacy-policy"), ("Contact information", "/policies/contact-information"),
                     ("Refund policy", "/policies/refund-policy")],  # as the live footer renders them (2026-12-07)
    "contact_heading": "Talk to a real person",
    "contact_note": "Before you order, while it's on the way, or once the spray is part of your routine.",
}
