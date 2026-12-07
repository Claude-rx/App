"""Copy shared by the 7 store sales pages (v7). Product pages import this; the spray page does not.

Rules every page follows (see CLAIMS-CHECKLIST.md, "v7 store pages"):
- Describe only what the product listing and its label say. No invented results, numbers, reviews,
  ratings, sales counts, awards, endorsements, countdowns or "as seen in".
- Experts are quoted only from research/v7-sources.md, and every source line says the source did
  not test or endorse the product.
- Before/after photos are always captioned as illustrative, with results that vary.
- One price per unit ($29.99), no compare-at price, no "save" claim, no free-shipping claim.
- The refund promise covers damaged, leaking or incorrect items reported within 7 days of delivery.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import content as C  # noqa: E402  (the spray page's content: support details and company only)

STORE = C.STORE
CDN = C.CDN
SUPPORT_EMAIL = C.SUPPORT_EMAIL
SUPPORT_PHONE = C.SUPPORT_PHONE
COMPANY = C.COMPANY
ADDRESS = C.ADDRESS
PRICE = 29.99
MAIL = f'<a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>'

SHIP_FACT = "1–3 business days to process + an estimated 10–20 business days in transit"
WHO_FACT = f"{COMPANY} · {SUPPORT_EMAIL} · {SUPPORT_PHONE}"

ASSURANCE = [
    "Ships in 1–3 business days, then an estimated 10–20 business days in transit",
    "One simple price per item. No subscription to cancel",
    "Arrived damaged, leaking or wrong? We'll make it right",
    f"Questions before you buy? {MAIL}",
]
PRICE_ASIDE = f"${PRICE:.2f} each · one simple price · no subscription"
PROMISE = ("<strong>Our promise:</strong> damaged, leaking or wrong? Send a photo within 7 days of delivery "
           "and we'll make it right.")

SHIPPING_ROW = ("Shipping & delivery", "<p>Orders are processed in 1–3 business days, then take an estimated 10–20 business days "
                "in transit. Destinations, shipping charges and final delivery details are shown at checkout. See our <a href=\"/pages/shipping-policy\">Shipping Policy</a>. "
                "We'll email you when your order ships.</p>")
RETURNS_ROW = ("Returns & order issues", f"<p>If your order arrives damaged, leaking or incorrect, email {MAIL} within 7 days of "
               "delivery with your order number and a photo and we'll make it right with a replacement or a refund. "
               "Change-of-mind returns are not generally accepted, subject to your rights under applicable law. "
               'See our <a href="/pages/return-policy">Return Policy</a>.</p>')

FAQ_SHIPPING = ("When will my order arrive?", "Processing normally takes 1–3 business days, followed by an estimated 10–20 business "
                "days in transit. Destinations, shipping charges and final delivery details are shown at checkout.")
FAQ_DAMAGED = ("What if my order arrives damaged or incorrect?", f"Email {MAIL} within 7 days of delivery with your order number and "
               "a photo, before returning anything, and we'll make it right with a replacement or a refund. Change-of-mind "
               "returns are not generally accepted, subject to your rights under applicable law.")


def guarantee(ask_first):
    return {
        "seal": "Promises we keep",
        "eyebrow": "Our promise",
        "heading": "Promises we'll <em>actually keep.</em>",
        "body": [
            "Plenty of brands bury their promises in small print. We'd rather make a few we can keep every time, and tell you plainly what they cover.",
            "Not sure it's right for your home? Ask us before you order. We'll give you an honest answer, even if that answer is \"not this one.\"",
        ],
        "points": [
            ("The Make-It-Right Promise", "Arrives damaged, leaking or wrong? Email a photo within 7 days of delivery and we'll make it right with a replacement or a refund."),
            ask_first,
            ("Questions first?", f"Real answers at {SUPPORT_EMAIL} or {SUPPORT_PHONE}."),
        ],
    }


OFFER_STEPS = {
    "step_1_title": "Order today",
    "step_1_text": "Choose how many and check out securely.",
    "step_2_text": "We pack and dispatch your order.",
    "step_3_text": "Estimated delivery window after dispatch.",
}

FAQ_HEAD = {
    "eyebrow": "Honest answers",
    "heading": "Questions people <em>ask us first.</em>",
    "lead": f"Still unsure? Email {SUPPORT_EMAIL}. We'd rather answer honestly than sell you the wrong thing.",
    "image_tag": "Ask us anything",
}

SUPPORT = {
    "eyebrow": "Real people, real answers",
    "heading": "Questions about your order or how to use it? <em>Talk to us.</em>",
    "body": ["<p>Email or call and a real person on our team will help: before you order, while it's on the way, or once it's part of your routine.</p>"],
    "cta": "Back to the offer",
    "image_tag": "Real people",
    "legal": f"<p>{COMPANY}<br>{ADDRESS}</p>",
}

KIT_HEAD = {
    "eyebrow": "What you get",
    "heading": "Exactly what's in your order. <em>Nothing hidden.</em>",
    "lead": "No upsells behind the button and no surprise add-ons. Here's everything your order includes.",
    "note": "Only the items listed are included. Props in our photos are not.",
    "cta": "Choose your quantity",
}


def kit_items(p):
    """The three 'what you get' cards: the product itself, email help, and the Make-It-Right promise."""
    return [
        {"key": "white", "tier": "In the box", "solves": p["kit_box_line"], "name": f"1 × {p['title']} per unit",
         "text": p["kit_box_text"], "mystery": False},
        {"key": "detail-sq", "tier": "Every order", "solves": "For “am I doing this right?”", "name": "Real help by email",
         "text": f"Questions about fit, use or your order? Email {SUPPORT_EMAIL} and a real person on our team answers.", "mystery": False},
        {"key": "plinth", "tier": "Every order", "solves": "For “what if it arrives broken?”", "name": "The Make-It-Right Promise",
         "text": "Arrives damaged, leaking or wrong? Email a photo within 7 days of delivery and we'll replace or refund it.", "mystery": False},
    ]


REVIEWS_BODY = [
    "{title} is new in our range, so there are no customer reviews to show you yet. We'd rather show you nothing than invent them.",
    "Bought one? Email us how it went, good or bad. Real feedback is how we decide what stays in the range.",
]

EXPERTS_NOTE = ("None of these sources tested, reviewed or endorsed our product. We quote them for the facts behind the "
                "problem it's designed for.")
