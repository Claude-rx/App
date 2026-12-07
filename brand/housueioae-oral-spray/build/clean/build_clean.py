#!/usr/bin/env python3
"""Build the 7 store sales pages (v7): one product template each, in the spray page's 23-section order.

For every content module in build/clean/products it writes:

  theme/templates/product.<suffix>.json   the page (store header and footer: no "layout" key)
  build/clean/copy/<slug>.md              the page copy in reading order, for review
  build/clean/uploads.json                every image the pages reference, with its alt text
  build/clean/pages.json                  the page list tools/verify_clean_pages.js checks in a browser

The pages reuse the spray page's sections (hsx-*) without changing them, plus one new section,
hsc-offer, because these products sell one variant in quantities 1, 2 or 3 rather than variants.
The buy box uses the theme's own quantity cards (product_quantity-selector with quantity breaks),
priced at quantity × the live price with no compare-at price. The store's Subscribe & save plan (20% off, every 30 days)
is the only discount, and the theme's subscription widget shows it under the cards.

Differences from the spray page, and why:
- no free gifts block: these products have no gifts;
- reusable tools (lint filter, frog roller) open on a one-time order, consumables on Subscribe & save like the spray;
- no star rating and no review cards: the store has no reviews, so section 16 says so plainly;
- no ingredient list: the listings don't publish one, so section 9 shows what you get instead.

usage: python3 build/clean/build_clean.py IMG_DIR
  IMG_DIR  the folder holding the exported JPGs (export.py and slides_clean.py write there); used to
           check every referenced image exists and to pick 1:1 crops where they were made
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from products import ALL  # noqa: E402
from products import common as K  # noqa: E402

TEMPLATES = os.path.join(ROOT, "theme", "templates")
COPY_DIR = os.path.join(HERE, "copy")
GALLERY = ["hero", "slide-why", "inuse", "slide-ba", "detail", "slide-how", "plinth", "macro", "dream", "slide-specs", "step2", "white"]
SLIDE_ALTS = {
    "slide-why": "{title}: {why}. {points}",
    "slide-ba": "Before and after with the {title}. Before: {ba_before}. After: {ba_after}. Illustrative photos; results vary",
    "slide-how": "How to use the {title}, in three steps: {steps}",
    "slide-specs": "{title} product facts: {facts}",
}


class Images:
    """Resolves page image keys to Shopify Files references and records what must be uploaded."""

    def __init__(self, img_dir, p):
        self.dir, self.p, self.used = img_dir, p, {}

    def file(self, key, square=False):
        if key == "white":
            return self.p["white"]
        base = f"hsc-{self.p['slug']}-{key}"
        if square and os.path.exists(os.path.join(self.dir, base + "-sq.jpg")):
            base += "-sq"
        name = base + ".jpg"
        if not os.path.exists(os.path.join(self.dir, name)):
            sys.exit(f"missing image {name} in {self.dir}")
        self.used[name] = alt(self.p, key)
        return name

    def ref(self, key, square=False):
        return "shopify://shop_images/" + self.file(key, square)


def alt(p, key):
    if key in p["alts"]:
        return p["alts"][key]
    if key.startswith("qty"):
        n = int(key[3:])
        return f"{n} × {p['title']}" if n > 1 else p["alts"]["white"]
    why, points = p["slides"]["why"]
    fields = {
        "title": p["title"], "why": why.rstrip("."), "points": ", ".join(points),
        "ba_before": p["ba"]["before"][1], "ba_after": p["ba"]["after"][1],
        "steps": "; ".join(f"{i}. {t}" for i, (_w, t, _d) in enumerate(p["steps"]["steps"], 1)),
        "facts": "; ".join(f"{k}: {v}" for k, v in p["facts"]["facts"] if k not in ("Shipping", "Who we are")),
    }
    return SLIDE_ALTS[key].format(**fields)


def paras(items):
    return "".join(f"<p>{x}</p>" for x in items)


def story(d, img, layout, scheme, ratio="4 / 5", cta=None, extra=None):
    s = {"layout": layout, "scheme": scheme, "image": img, "image_ratio": ratio,
         "image_tag": d.get("image_tag", ""), "eyebrow": d["eyebrow"], "heading": d["heading"],
         "body": paras(d["body"]), "note": d.get("note", "")}
    if cta:
        s.update({"cta_label": cta, "cta_link": "#hsx-buy"})
    if extra:
        s.update(extra)
    blocks, order = {}, []
    for i, pt in enumerate(d.get("points", []), start=1):
        bs = {"title": pt[0], "text": pt[1]}
        if len(pt) > 2:
            bs.update({"source_label": pt[2], "source_url": pt[3]})
        blocks[f"point_{i}"] = {"type": "point", "settings": bs}
        order.append(f"point_{i}")
    return {"type": "hsx-story", "settings": s, "blocks": blocks, "block_order": order}


def quantity_cards(p, im):
    pk = p["picker"]
    s = {
        "full_width_classic": False, "enable_quantity_discounts": True, "headline": pk["headline"],
        "style": "normal", "preselected": "option_1", "update_pdp_prices": True,
        "prices_layout": "price-first-vertical", "display_selected_indicator": True,
        "border_radius": 16, "border_width": 2,  # theme range: step 2
        "colors": "theme", "color_scheme": "accent-1", "accent_color": "accent-1",
        "enable_variant_selectors": False, "update_prices": True, "skip_unavailable": False,
        "hide_pickers_overlay": True, "indicator_top": True, "scroll_media_gallery": False,
        "image_width": 70,  # theme range: step 5
        "vertical_items_align": "center", "space_images": True, "vertical_images_position": "top",
        "margin_top": 21, "margin_bottom": 12,  # theme range: step 3
    }
    for n in (1, 2, 3):
        s.update({
            f"option_{n}_quantity": n,
            f"option_{n}_percentage_off_text": "0",
            f"option_{n}_fixed_amount_off": "0",
            f"option_{n}_compare_price": "price",  # compare = the live price, so no strike-through or "save" line
            f"option_{n}_image": im.ref(f"qty{n}"),
            f"option_{n}_badge": pk["badges"][n - 1],
            f"option_{n}_badge_style": "1",
            f"option_{n}_badge_color": "accent-2",
            f"option_{n}_label": f"<strong>{n} {p['unit'] if n == 1 else p['units']}</strong>",
            f"option_{n}_benefit": "",
            f"option_{n}_caption": pk["captions"][n - 1],
            f"option_{n}_price_text": "<strong>[price]</strong>",
            f"option_{n}_compare_price_text": "",
        })
    s["option_4_quantity"] = 0
    return s


def faqs(p):
    """The product's questions, with the Subscribe & save question placed before the shipping questions."""
    out = list(p["faqs"])
    at = out.index(K.FAQ_SHIPPING) if K.FAQ_SHIPPING in out else len(out)
    return out[:at] + [K.faq_subscribe(p)] + out[at:]


def main_section(p, im):
    s = {"enable_sticky_info": True, "color_scheme": "background-1", "pattern_bg": "none", "media_size": "medium",
         "media_position": "left", "mobile_padding_top": 0, "mobile_padding_bottom": 36,
         "desktop_padding_top": 28, "desktop_padding_bottom": 64, "hsx_one_time_default": not p["subscribe_default"]}
    for i, key in enumerate(GALLERY, start=1):
        s[f"gallery_{i}"] = im.ref(key, square=True)

    blocks, order = {}, []

    def add(key, btype, settings):
        blocks[key] = {"type": btype, "settings": settings, "blocks": {}}
        order.append(key)

    h = p["hero"]
    intro = {"show_rating": False, "rating_link": "#hsx-buy", "eyebrow": h["eyebrow"], "headline": h["headline"], "as_h1": True,
             "summary": f"<p>{h['summary']}</p>", "promise": K.PROMISE, "honest_note": h.get("honest_note", ""),
             "laurel_badge": p["badge"], "laurel_text": h["laurel_text"],
             "laurel_link_label": "See what the experts say", "laurel_target": "s14_experts"}
    for i, b in enumerate(h["benefits"], start=1):
        intro[f"benefit_{i}"] = b
    add("hsx_intro", "hsx-pdp-intro", intro)
    add("hsc_quantity", "product_quantity-selector", quantity_cards(p, im))
    add("hsx_buy_buttons", "product_buy-buttons", {
        "show_dynamic_checkout": False, "skip_cart": False, "uppercase_text": False, "atc_custom_label": "Add to cart",
        "display_price": True, "price_position": "right", "price_separator": "•", "enable_custom_color": True,
        "custom_color": "#1A1A1A", "custom_text_color": "#FFFFFF", "enable_secondary_btn": False,
        "margin_top": 15, "margin_bottom": 15})
    a = K.assurance(p)
    add("hsx_assurance", "hsx-pdp-assurance", {"line_1": a[0], "line_4": a[1], "line_2": a[2], "line_3": a[3]})
    for i, (head, body) in enumerate(p["accordions"], start=1):
        add(f"hsx_row_{i}", "collapsible-row", {"heading": head, "content": body, "open": False,
                                               "heading_size": "medium", "border_type": "bottom", "collapse_icon": "carret"})
    add("hsx_sticky_atc", "product_sticky-atc", {
        "function": "scroll_#quantity-breaks-id", "button_label": "Buy now", "enable_custom_btn_color": True,
        "custom_btn_color": "#1A1A1A", "desktop_show_image": True, "desktop_show_title": True,
        "desktop_rating_stars": False, "desktop_show_price": True, "mobile_show_image": True, "mobile_show_title": True,
        "mobile_rating_stars": False, "mobile_show_price": True, "mobile_full_button_width": False})
    return {"type": "hsx-main-product", "blocks": blocks, "block_order": order, "settings": s}


def template(p, im):
    secs = {"main": main_section(p, im)}
    secs["ticker"] = {"type": "hsx-ticker", "settings": {"items": p["ticker"], "speed": 50, "size": "large"}}
    secs["s06_problem"] = story(p["problem"], im.ref("problem"), "image_left", "paper")
    secs["s07_root_cause"] = story(p["root"], im.ref("macro"), "image_right", "cream")
    secs["s08_solution"] = story(p["solution"], im.ref("inuse"), "image_left", "paper", cta=p["solution"]["cta"])

    m = p["mech"]
    mb, mo = {}, []
    for i, (t, d) in enumerate(m["steps"], start=1):
        mb[f"step_{i}"] = {"type": "step", "settings": {"title": t, "text": d}}
        mo.append(f"step_{i}")
    for i, (role, name, text, key, hot) in enumerate(m["details"], start=1):
        mb[f"ingredient_{i}"] = {"type": "ingredient", "settings": {"role": role, "name": name, "text": text, "key": hot,
                                                                    "image": im.ref(key, square=True)}}
        mo.append(f"ingredient_{i}")
    secs["s09_why"] = {"type": "hsx-mechanism", "blocks": mb, "block_order": mo, "settings": {
        "scheme": "cream", "eyebrow": m["eyebrow"], "heading": m["heading"], "lead": m["lead"],
        "ingredients_title": m["details_title"], "inci_title": "", "inci": "",
        "callout": m["callout"], "cta_label": m["cta"], "cta_link": "#hsx-buy", "cta_aside": K.price_aside(p)}}

    b = p["benefits"]
    bb = {f"benefit_{i}": {"type": "benefit", "settings": {"icon": ic, "title": t, "text": d}} for i, (ic, t, d) in enumerate(b["items"], start=1)}
    secs["s10_benefits"] = {"type": "hsx-benefits", "blocks": bb, "block_order": list(bb), "settings": {
        "scheme": "yellow", "eyebrow": b["eyebrow"], "heading": b["heading"], "lead": b["lead"], "cta_label": b["cta"], "cta_link": "#hsx-buy"}}

    ba = p["ba"]
    secs["s11_before_after"] = {"type": "hsx-before-after", "settings": {
        "scheme": "paper", "eyebrow": ba["eyebrow"], "heading": ba["heading"],
        "before_image": im.ref("before"), "before_label": ba["before"][0], "before_title": ba["before"][1], "before_text": ba["before"][2],
        "after_image": im.ref("after"), "after_label": ba["after"][0], "after_title": ba["after"][1], "after_text": ba["after"][2],
        "cta_label": ba["cta"], "cta_link": "#hsx-buy"}}

    st = p["steps"]
    sb, so = {}, []
    for i, (when, title, text) in enumerate(st["steps"], start=1):
        sb[f"step_{i}"] = {"type": "step", "settings": {"image": im.ref(f"step{i}"), "time": when, "title": title, "text": text}}
        so.append(f"step_{i}")
    secs["s12_how_to"] = {"type": "hsx-steps", "blocks": sb, "block_order": so, "settings": {
        "scheme": "cream", "eyebrow": st["eyebrow"], "heading": st["heading"], "lead": st["lead"],
        "tips": st["tips"], "cta_label": st["cta"], "cta_link": "#hsx-buy"}}

    c = p["compare"]
    cb, co = {}, []
    for i, row in enumerate(c["rows"], start=1):
        cb[f"row_{i}"] = {"type": "row", "settings": {"label": row[0], "v1": row[1], "v2": row[2], "v3": row[3], "v4": row[4]}}
        co.append(f"row_{i}")
    secs["s13_compare"] = {"type": "hsx-compare", "blocks": cb, "block_order": co, "settings": {
        "scheme": "paper", "eyebrow": c["eyebrow"], "heading": c["heading"], "lead": c["lead"],
        "col_1": c["cols"][0], "col_2": c["cols"][1], "col_3": c["cols"][2], "col_4": p["title"],
        "col_4_image": im.ref("white"), "us_first": True, "swipe_hint": "Swipe to compare →", "footnote": c["footnote"]}}

    secs["s14_experts"] = story(p["experts"], im.ref("step1"), "image_left", "cream", extra={"note": K.EXPERTS_NOTE})

    f = p["facts"]
    fb = {f"fact_{i}": {"type": "fact", "settings": {"label": k, "value": v}} for i, (k, v) in enumerate(f["facts"], start=1)}
    secs["s15_facts"] = {"type": "hsx-proof", "blocks": fb, "block_order": list(fb), "settings": {
        "scheme": "paper", "image": im.ref("plinth"), "eyebrow": f["eyebrow"], "heading": f["heading"], "lead": f["lead"]}}

    reviews = {"eyebrow": "Reviews", "heading": "No reviews yet. <em>We won't invent them.</em>",
               "body": [x.format(title=f"The {p['title']}") for x in K.REVIEWS_BODY], "image_tag": "Honest by default"}
    secs["s16_reviews"] = story(reviews, im.ref("detail", square=True), "image_left", "cream", ratio="1 / 1",
                                extra={"cta_label": "Email us your feedback", "cta_link": f"mailto:{K.SUPPORT_EMAIL}",
                                       "note": "We'll only ever show reviews from real customers, with their permission."})

    secs["s17_dream"] = story(p["dream"], im.ref("dream", square=True), "image_right", "ink", ratio="1 / 1",
                              cta=p["dream"]["cta"], extra={"cta_style": "yellow"})

    kb, ko = {}, []
    for i, it in enumerate(K.kit_items(p), start=1):
        key, sq = (it["key"][:-3], True) if it["key"].endswith("-sq") else (it["key"], False)
        kb[f"bonus_{i}"] = {"type": "bonus", "settings": {"image": im.ref(key, square=sq), "tier": it["tier"], "solves": it["solves"],
                                                        "name": it["name"], "text": it["text"], "mystery": it["mystery"]}}
        ko.append(f"bonus_{i}")
    kh = K.KIT_HEAD
    secs["s18_kit"] = {"type": "hsx-kit", "blocks": kb, "block_order": ko, "settings": {
        "scheme": "yellow", "eyebrow": kh["eyebrow"], "heading": kh["heading"], "lead": kh["lead"], "note": kh["note"],
        "cta_label": kh["cta"], "cta_link": "#hsx-buy"}}

    o = p["offer"]
    ob, oo = {}, []
    for i, card in enumerate(o["cards"], start=1):
        ob[f"offer_{i}"] = {"type": "offer", "settings": {
            "quantity": card["qty"], "image": im.ref(f"qty{card['qty']}"), "badge": card["badge"], "title": card["title"],
            "subtitle": card["subtitle"], "points": card["points"], "button_label": card["button"], "featured": card["featured"]}}
        oo.append(f"offer_{i}")
    secs["s19_offer"] = {"type": "hsc-offer", "blocks": ob, "block_order": oo, "settings": {
        "scheme": "cream", "checkout_mode": "pick", "subscribe_first": p["subscribe_default"], "eyebrow": o["eyebrow"], "heading": o["heading"], "lead": o["lead"],
        "processing_min": 1, "processing_max": 3, "transit_min": 10, "transit_max": 20,
        **K.OFFER_STEPS, "urgency": o["urgency"], "subscription_line": K.subline(p)}}

    g = p["guarantee"]
    gb = {f"point_{i}": {"type": "point", "settings": {"title": t, "text": d}} for i, (t, d) in enumerate(g["points"], start=1)}
    secs["s20_promise"] = {"type": "hsx-guarantee", "blocks": gb, "block_order": list(gb), "settings": {
        "scheme": "yellow", "seal_text": g["seal"], "eyebrow": g["eyebrow"], "heading": g["heading"], "body": paras(g["body"])}}

    secs["s21_scarcity"] = story(p["scarcity"], im.ref("hero"), "image_right", "paper", ratio="16 / 10", cta=p["scarcity"]["cta"])

    fh = K.FAQ_HEAD
    qb = {f"q_{i}": {"type": "question", "settings": {"question": q, "answer": paras([a] if isinstance(a, str) else a)}} for i, (q, a) in enumerate(faqs(p), start=1)}
    secs["s22_faq"] = {"type": "hsx-faq", "blocks": qb, "block_order": list(qb), "settings": {
        "scheme": "cream", "eyebrow": fh["eyebrow"], "heading": fh["heading"], "lead": fh["lead"],
        "image": im.ref("step3"), "image_tag": fh["image_tag"], "open_first": True, "schema_markup": True}}

    sp = K.SUPPORT
    secs["s23_support"] = {"type": "hsx-support", "settings": {
        "scheme": "paper", "image": im.ref("inuse", square=True), "image_tag": sp["image_tag"], "eyebrow": sp["eyebrow"],
        "heading": sp["heading"], "body": "".join(sp["body"]), "email": K.SUPPORT_EMAIL, "phone": K.SUPPORT_PHONE,
        "cta_label": sp["cta"], "cta_link": "#hsx-buy", "legal": sp["legal"]}}
    # No "layout" key: these pages render in the store's own layout, with the v6 store header and footer.
    return {"sections": secs, "order": list(secs.keys())}


def strip(s):
    import re
    return re.sub(r"<[^>]+>", "", s).replace("&amp;", "&")


def copy_md(p, t):
    """The page's words in reading order, so the copy can be reviewed without the theme."""
    out = [f"# {p['title']}: sales page copy", "",
           f"Template `product.{p['suffix']}.json` · product `{p['handle']}` · built by `build/clean/build_clean.py` from "
           f"`build/clean/products/{p['slug'].replace('-', '_')}.py`. Do not edit by hand.", ""]
    for sid in t["order"]:
        sec = t["sections"][sid]
        s = sec["settings"]
        out.append(f"## {sid} ({sec['type']})")
        for k in ("eyebrow", "heading", "headline", "lead", "body", "items", "callout", "tips", "footnote", "note", "urgency", "subscription_line", "cta_label", "cta_aside"):
            if s.get(k):
                out.append(f"- **{k}:** {strip(str(s[k]))}")
        for bid in sec.get("block_order", []):
            bs = sec["blocks"][bid]["settings"]
            text = " · ".join(strip(str(v)) for k, v in bs.items() if isinstance(v, str) and v and not v.startswith(("shopify://", "http", "scroll_", "#", "<strong>[")) and not k.endswith(("_color", "_style", "_position", "_mode", "_compare_price")) and k not in ("colors", "color_scheme", "accent_color", "preselected", "prices_layout", "style", "vertical_items_align", "vertical_images_position", "heading_size", "border_type", "collapse_icon", "function", "price_position", "price_separator", "custom_text_color", "rating_link", "laurel_target", "atc_custom_label") and not k.endswith(("_off_text", "_amount_off")))
            if text:
                out.append(f"  - {bid}: {text}")
        out.append("")
    return "\n".join(out)


def main(img_dir):
    os.makedirs(COPY_DIR, exist_ok=True)
    uploads = {}
    for p in ALL:
        im = Images(img_dir, p)
        t = template(p, im)
        path = os.path.join(TEMPLATES, f"product.{p['suffix']}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(t, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        with open(os.path.join(COPY_DIR, f"{p['slug']}.md"), "w", encoding="utf-8") as fh:
            fh.write(copy_md(p, t) + "\n")
        for name, a in im.used.items():
            if not name.startswith("clean-"):  # the white product photos are already in Shopify Files
                uploads[name] = a
        print(f"{path}: {len(t['order'])} sections, {len(im.used)} images")
    with open(os.path.join(HERE, "uploads.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(sorted(uploads.items())), fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"{len(uploads)} images to upload (build/clean/uploads.json)")
    pages = [{"slug": p["slug"], "handle": p["handle"], "suffix": p["suffix"], "title": p["title"],
              "product_id": p["product_id"], "variant_id": p["variant_id"], "unit": p["unit"], "units": p["units"],
              "subscribe_default": p["subscribe_default"], "price": K.PRICE, "sub_price": K.SUB_PRICE}
             for p in ALL]
    with open(os.path.join(HERE, "pages.json"), "w", encoding="utf-8") as fh:
        json.dump(pages, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"{len(pages)} pages listed for tools/verify_clean_pages.js (build/clean/pages.json)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
