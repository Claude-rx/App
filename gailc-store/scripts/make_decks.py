#!/usr/bin/env python3
"""Write 20-section copy decks (long-sales-page format) from per-product specs.

  python3 scripts/make_decks.py                 # every spec in scripts/deck_specs_*.py
  python3 scripts/make_decks.py gailc-pet-toothbrush ...

Each spec holds only what is true for that product: facts from the product snapshot (products/_snapshot), the label
and gallery captions on file, and real buyer reviews (products/_reviews).  The parts every GAILC page shares
(guarantee, scarcity, customer service, two FAQs, the disclaimer) are written once here, so a change to the
policy text is one edit.  Anything not on file is a [CONFIRM: ...] / [PROOF NEEDED: ...] / [REAL REVIEW NEEDED: ...]
placeholder: the builder turns those into preview-only markers and never shows them to shoppers.

Then:  validate_copy.py products/<handle>/copy-deck.md  ->  build_sales_page.py products/<handle>/copy-deck.md
"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import offer_deck  # noqa: E402  (offers, plans and objection FAQs from offer_specs.py)

DISCLAIMER = "Not intended to diagnose, treat, cure or prevent any disease. Ask your veterinarian about health concerns."
CARE = "Mist surfaces, not pets. Keep pets away until the area is dry."


def load_specs():
    specs = []
    for f in sorted(Path(__file__).resolve().parent.glob("deck_specs_*.py")):
        specs += importlib.import_module(f.stem).SPECS
    return specs


def bullets(items, numbered=False):
    out = []
    for i, it in enumerate(items, 1):
        if numbered:
            out.append(f"{i}. **{it[0]}** — {it[1]}")
        elif len(it) == 3:
            out.append(f"- {{{it[0]}}} **{it[1]}** — {it[2]}")
        else:
            out.append(f"- **{it[0]}** — {it[1]}")
    return "\n".join(out)


def directives(d, keys=("eyebrow", "surface", "layout", "asset", "alt", "caption", "dramatization", "ratio", "media")):
    out = []
    for k in keys:
        if d.get(k):
            out.append(f"<!-- @{k} {d[k]} -->")
    return "\n".join(out)


def story(n, title, d, layout_default):
    d = dict(d)
    d.setdefault("layout", layout_default)
    parts = [f"## {n:02d} · {title}", "", directives(d), "", f"### {d['heading']}", "", d["lead"], ""]
    for p in d.get("body", []):
        parts += [p, ""]
    if d.get("points"):
        parts += [bullets(d["points"]), ""]
    if d.get("steps"):
        parts += [bullets(d["steps"], numbered=True), ""]
    if d.get("note"):
        parts += [f"Note: {d['note']}", ""]
    for t in d.get("todo", []):
        parts += [t, ""]
    if d.get("cta"):
        parts += [f"[CTA: {d['cta']}]", ""]
    return "\n".join(parts)


def deck(sp):
    name, pet = sp["product"], sp["pet"]          # pet: dog | cat | both
    pet_words = {"dog": "your dog", "cat": "your cat", "both": "your pet"}[pet]
    owner = {"dog": "dog owners", "cat": "cat owners", "both": "pet owners"}[pet]
    L = []
    L.append(f"""---
brand: GAILC
product: {name}
handle: {sp['handle']}
language: en
direction: ltr
cta_url: "#buy"
cta_label: Add to cart
primary_color: "#0E050B"
accent_color: "#FFCC00"
---

# Strategy

- **Big idea:** {sp['big_idea']}
- **Awareness:** {sp['awareness']}
- **Sophistication:** {sp['sophistication']}
- **Problem mechanism:** {sp['problem_mech']}
- **Solution mechanism:** {sp['solution_mech']}
- **Offer:** {sp['offer_strategy']} Prices live from Shopify. No invented discounts.
- **Guarantee:** not confirmed yet (A10 missing). The page shows a plain contact promise until the real terms arrive.
- **Proof:** {sp['proof_strategy']}
- **Objections:** {sp['objections']}
- **Claims discipline:** {sp['claims']}
""")
    # 01
    gal = f"<!-- @gallery {', '.join(sp['gallery'])} -->\n" if sp.get("gallery") else ""
    bad = f"<!-- @badge {sp['badge']} -->\n" if sp.get("badge") else ""
    L.append(f"""## 01 · Hero Image or GIF

{gal}{bad}
[IMAGE: real GAILC product photos from the product library | {sp['hero_brief']}]

The gallery shows the real product: studio cut-outs on the GAILC plate first, then the pack details and buyer photos.
""")
    # 02, 03
    L.append(f"## 02 · Headline\n\n### {sp['headline']}\n\n{sp['subhead']}\n")
    L.append(f"## 03 · Summary\n\n{sp['summary']}\n")
    # 04
    L.append("## 04 · Key Benefits with Guarantee\n\n<!-- @days 0 -->\n\n" + "\n".join(f"- {b}" for b in sp["benefits"])
             + "\n\n[GUARANTEE: [CONFIRM: guarantee name, days and terms (A10)]]\n")
    # 05
    offers = "\n".join(f"[OFFER: {o[0]} | [CONFIRM: price] | | {o[1]} | ]" for o in sp["offers"])
    L.append(f"## 05 · Call to Action with Offer\n\n{offers}\n[CTA: Add to cart]\n\n{sp['buy_note']}\n")
    # 06-08
    L.append(story(6, "State the Problem Clearly", {"eyebrow": "The problem", "surface": "page", "media": "right", "ratio": "4 / 5", **sp["s06"]}, "points"))
    L.append(story(7, "Explain the Problem Mechanism", {"eyebrow": "Why it happens", "surface": "soft", **sp["s07"]}, "flow"))
    s08 = dict(sp["s08"])
    s08.setdefault("note", DISCLAIMER if sp.get("health_line") else "")
    L.append(story(8, "Detail the Solution Mechanism", {"eyebrow": "How it works", "surface": "card", "ratio": "1 / 1", **s08}, "flow"))
    # 09
    c = sp["s09"]
    head = "| What matters | " + " | ".join(c["cols"]) + " |"
    sep = "|---" * (len(c["cols"]) + 1) + "|"
    rows = "\n".join("| " + " | ".join(r) + " |" for r in c["rows"])
    L.append(f"""## 09 · Clarify Why Other Solutions Fall Short

<!-- @eyebrow How it compares -->
<!-- @surface soft -->

### {c['heading']}

{c['lead']}

{head}
{sep}
{rows}

Note: {c['note']}
""")
    # 10
    L.append(story(10, "Explain Why Your Solution is Effective", {"eyebrow": "Why it works", "surface": "page", **sp["s10"]}, "points"))
    # 11
    b = sp["s11"]
    ba = "\n".join(f"[BEFORE: {x}]" for x in b["before"]) + "\n" + "\n".join(f"[AFTER: {x}]" for x in b["after"])
    L.append(f"""## 11 · Include Before and After Scenarios

<!-- @eyebrow A week at home -->
<!-- @surface card -->

### {b['heading']}

A written picture of the routine, not a photo of a result.

{ba}

Note: A typical routine, described in words. Every pet is different.

[REAL B/A NEEDED: real owner photos taken in the same place, if GAILC wants to show a result here]
""")
    # 12
    p = sp["s12"]
    items = "\n".join(f"- {i[0]} | {i[1]} | {i[2]} | {i[3]} | {i[4]}" for i in p["items"])
    todo = "\n".join(p.get("todo", []))
    L.append(f"""## 12 · Proof Elements

<!-- @eyebrow What we can show you -->
<!-- @surface soft -->

### Proof you can check

We only show what is on file. Where proof is still missing, we say nothing rather than guess.

{items}

{todo}
""")
    # 13
    s13 = {"eyebrow": "The outcome", "surface": "dark", "media": "left", "ratio": "4 / 5", **sp["s13"]}
    s13.setdefault("cta", f"Add {name}")
    L.append(story(13, "Big Promise and Dream Outcome", s13, "promise"))
    # 14
    u = sp["s14"]
    after = "\n\n".join(u.get("after", []))
    todo14 = "\n\n".join(u.get("todo", []))
    L.append(f"""## 14 · Usage Instructions

{directives({"eyebrow": "How to use it", "surface": "card", "ratio": "auto", **{k: u[k] for k in ("asset", "alt", "caption") if u.get(k)}})}

### {u['heading']}

{bullets(u['steps'], numbered=True)}

{after}

{DISCLAIMER if sp.get('health_line') else ''}

{todo14}
""")
    # 15 (shared)
    L.append(f"""## 15 · Feature an Ironclad Guarantee

<!-- @eyebrow Our promise -->
<!-- @surface soft -->
<!-- @days 0 -->
<!-- @pending_heading If it is not right for {pet_words}, write to us -->

### Try it at home. If it is not right, you get your money back.

Every home and every pet is different, and some take a few days to settle into something new. If {name} is not right for {pet_words}, email support@gailcpet.com with your order number. A person reads every message and will put it right. We would rather fix a problem than keep a sale.

[GUARANTEE: [CONFIRM: guarantee terms (A10). Proposal: The GAILC Promise, 30 days, refund without a return. The money-back heading above switches on when the days are set]]

[CTA: Add {name}]
""")
    # 16
    o = sp["s16"]
    offers16 = "\n".join(f"[OFFER: {x[0]} | [CONFIRM: price] | | {x[1]} | ]" for x in o.get("offers", sp["offers"]))
    L.append(f"""## 16 · Highlight an Irresistible Offer with Urgency

<!-- @eyebrow The offer -->
<!-- @surface page -->

### {o['heading']}

{o['lead']}

{o['body']} The price you see is the price you pay, with no made-up discount.

{offers16}

Urgency: {o['urgency']}

Reassure: Secure checkout. Questions go to support@gailcpet.com.

[CTA: {o.get('cta', 'Add to cart')}]

[CONFIRM: US delivery time and daily dispatch cut-off]
""")
    # 17 (shared)
    L.append("""## 17 · Emphasize Scarcity

We do not run countdown timers or fake low-stock warnings. If an option is out of stock, this page says so and the button switches off. When stock is tracked and running low, the real number shows here, and nothing else.

[CONFIRM: batch size or restock lead time, if supply is limited in practice]
""")
    # 18
    r = sp["s18"]
    rd = ["<!-- @eyebrow Real buyers -->", "<!-- @surface soft -->"]
    if r.get("photos"):
        rd.append(f"<!-- @photos {', '.join(r['photos'])} -->")
        rd.append(f"<!-- @photo_alts {' | '.join(r['photo_alts'])} -->")
    need = "\n".join(r.get("todo", []))
    L.append(f"""## 18 · Incorporate Customer Reviews with Images

{chr(10).join(rd)}

### {r['heading']}

{r.get('lead', "Real buyers, in their own words. Each review shows where it came from and when it was written. The source has no star ratings, so we show none.")}

<!-- Build note: reviews render live from the product metafield gailc_page.reviews (copied word for word from the review sheet, with source and date). Buyer photos are real uploads from GAILC's Tmall store and are never paired with a quote. -->

{need}
""")
    # 19
    faqs = list(sp["faqs"]) + [
        ("Where do the reviews come from?", "They are real reviews from buyers on GAILC's own store listings in China, translated into English. Each one shows its source and date. The source has no star ratings, so we show none."),
        ("How do I get help with an order?", "Email support@gailcpet.com with your order number. A person reads every message."),
    ]
    L.append("## 19 · Address FAQs\n\n<!-- @eyebrow Good to know -->\n<!-- @surface card -->\n\n### Questions, answered\n\n"
             + "\n\n".join(f"**Q: {q}**\n{a}" for q, a in faqs) + "\n")
    # 20 (shared)
    L.append(f"""## 20 · Highlight Customer Service Options

<!-- @eyebrow Help -->
<!-- @surface soft -->

### A person answers your email

Questions before you order and help after it go to the same inbox: support@gailcpet.com. A person reads every message, and {owner} get a straight answer.

- {{mail}} | Email us | Write to support@gailcpet.com before or after you order. [CONFIRM: reply time and support hours] | Write to support | support@gailcpet.com
- {{package-check}} | Orders and delivery | Shipping cost is shown at checkout before you pay. [CONFIRM: US shipping zone, cost and delivery time] | Care and order help | help
- {{returns}} | If it is not right | Tell us your order number and what went wrong, and we will sort it out. [CONFIRM: refund policy text] | Contact us | contact
""")
    text = "\n".join(L)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    return text


def main(argv):
    specs = load_specs()
    want = set(argv)
    n = 0
    for sp in specs:
        if want and sp["handle"] not in want:
            continue
        dest = ROOT / "products" / sp["handle"] / "copy-deck.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(offer_deck.apply(deck(sp), sp["handle"]), encoding="utf-8")
        n += 1
        print("wrote", dest.relative_to(ROOT))
    print(n, "decks")


if __name__ == "__main__":
    main(sys.argv[1:])
