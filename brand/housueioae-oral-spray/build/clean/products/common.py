"""Copy shared by the 7 store sales pages (v7). Product pages import this; the spray page does not.

Rules every page follows (see CLAIMS-CHECKLIST.md, "v7 store pages"):
- Describe only what the product listing and its label say. No invented results, numbers, reviews,
  ratings, sales counts, awards, endorsements, countdowns or "as seen in".
- Experts are quoted only from research/v7-sources.md, and every source line says the source did
  not test or endorse the product.
- Before/after photos are always captioned as illustrative, with results that vary.
- One price per unit ($29.99), no compare-at price and no free-shipping claim. The only discount is the store's
  real Subscribe & save plan (20% off, delivered every 30 days, skip or cancel anytime), named as exactly that.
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
# As deployed in v7. The owner moved the store to JANNISTER INTERNATION INC on 2026-12-07 (footers and policies);
# these unassigned templates still name the earlier entity until the owner says how they should read (README, v9).
COMPANY = C.PREVIOUS_COMPANY
ADDRESS = C.PREVIOUS_ADDRESS
PRICE = 29.99
MAIL = f'<a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>'

SHIP_FACT = "1–3 business days to process + an estimated 10–20 business days in transit"
WHO_FACT = f"{COMPANY} · {SUPPORT_EMAIL} · {SUPPORT_PHONE}"

# The store's own selling plan on every product ("Delivered every 30 Days or cancel anytime", 20% off).
# Consumables open on Subscribe & save, as the spray page does; reusable tools open on a one-time order,
# because few people want a second lint filter or roller every month (P["subscribe_default"]).
SUB_PCT = 20
SUB_PRICE = round(PRICE * (100 - SUB_PCT) / 100, 2)  # $23.99, the price Shopify charges on the plan


def money(x):
    return f"${x:,.2f}"


def assurance(p):
    sub = (f"Subscribe & save {SUB_PCT}% is selected: delivered every 30 days, skip or cancel anytime"
           if p["subscribe_default"] else
           f"One-time order selected. Subscribe & save ({SUB_PCT}% off, every 30 days) is optional")
    return [
        "Ships in 1–3 business days, then an estimated 10–20 business days in transit",
        sub,
        "Arrived damaged, leaking or wrong? We'll make it right",
        f"Questions before you buy? {MAIL}",
    ]


def price_aside(p):
    if p["subscribe_default"]:
        return f"{money(SUB_PRICE)} each with Subscribe & save · {money(PRICE)} one-time"
    return f"{money(PRICE)} each · or {money(SUB_PRICE)} with Subscribe & save"


def subline(p):
    """The line under the offer cards, as on the spray page."""
    if p["subscribe_default"]:
        return (f"<p><strong>Subscribe & save {SUB_PCT}%</strong> is selected at the top of the page: the same order every 30 days, "
                "skip or cancel anytime. Prefer a one-time order? <a href=\"#hsx-buy\">Untick it above</a>.</p>")
    return (f"<p>A <strong>one-time order</strong> is selected at the top of the page. Want the same order every 30 days at "
            f"{SUB_PCT}% off? <a href=\"#hsx-buy\">Tick Subscribe & save above</a>; skip or cancel anytime.</p>")


def faq_subscribe(p):
    """The Subscribe & save question, placed before the shipping questions."""
    u = p["units"]
    if p["subscribe_default"]:
        a = (f"It's selected for you at the top of the page: {SUB_PCT}% off ({money(SUB_PRICE)} instead of {money(PRICE)} per {p['unit']}), "
             f"and the same order (1, 2 or 3 {u}) arrives every 30 days. Skip or cancel anytime by emailing {MAIL}. "
             "Want a single order instead? Untick Subscribe & save before you pay.")
    else:
        a = (f"It's optional. A one-time order is selected, because the {p['unit']} is reusable. If you'd like the same order "
             f"every 30 days at {SUB_PCT}% off ({money(SUB_PRICE)} instead of {money(PRICE)} per {p['unit']}), tick Subscribe & save "
             f"before you pay. Skip or cancel anytime by emailing {MAIL}.")
    return ("How does Subscribe & save work?", a)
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
         "text": "Questions about fit, use or your order? Email our support team (the address is at the foot of this page) and a real person answers.", "mystery": False},
        {"key": "plinth", "tier": "Every order", "solves": "For “what if it arrives broken?”", "name": "The Make-It-Right Promise",
         "text": "Arrives damaged, leaking or wrong? Email a photo within 7 days of delivery and we'll replace or refund it.", "mystery": False},
    ]


REVIEWS_BODY = [
    "{title} is new in our range, so there are no customer reviews to show you yet. We'd rather show you nothing than invent them.",
    "Bought one? Email us how it went, good or bad. Real feedback is how we decide what stays in the range.",
]

EXPERTS_NOTE = ("None of these sources tested, reviewed or endorsed our product. We quote them for the facts behind the "
                "problem it's designed for.")
