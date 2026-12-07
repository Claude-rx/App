#!/usr/bin/env python3
"""Build the Housueioae sales page from build/content.py.

Outputs (paths relative to brand/housueioae-oral-spray/):
  theme/templates/product.oral-care-spray.json   Shopify template for the Shrine Pro theme editor
  page/index.html                                Standalone, mobile-first HTML version of the page
  theme/sections/hsx-header-group.json           The sales header (layout/hsx.liquid)
  theme/sections/hsx-footer-group.json           The sales footer (layout/hsx.liquid)
  COPY.md                                        The 23-section copy in order

Usage:  python3 build/build.py
"""
import html
import math
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import art  # noqa: E402
import content as C  # noqa: E402
import laurel  # noqa: E402


def shop_img(key_or_file):
    f = C.IMG.get(key_or_file, key_or_file)
    return "shopify://shop_images/" + f


def cdn(key_or_file, width=None):
    f = C.IMG.get(key_or_file, key_or_file)
    return C.CDN + f + (f"?width={width}" if width else "")


def paras(items):
    return "".join(f"<p>{p}</p>" for p in items)


def money(x):
    return f"${x:,.2f}"


def round_half_up(x, nd=1):
    """4.65 -> 4.7, the way Shopify's Liquid round shows it on the theme."""
    q = 10 ** nd
    return math.floor(x * q + 0.5) / q


def per_day(v):
    return v["price"] / (v["bottles"] * 30)


# --------------------------------------------------------------------------- template
def main_section():
    s = {
        "enable_sticky_info": True,
        "color_scheme": "background-1",
        "pattern_bg": "none",
        "media_size": "medium",
        "media_position": "left",
        "mobile_padding_top": 0,
        "mobile_padding_bottom": 36,
        "desktop_padding_top": 28,
        "desktop_padding_bottom": 64,
    }
    for i, key in enumerate(C.GALLERY, start=1):
        s[f"gallery_{i}"] = shop_img(key)
    s["hsx_one_time_default"] = not C.SUBSCRIBE_BY_DEFAULT  # off: the yx widget opens on Subscribe & save

    blocks, order = {}, []

    def add(key, btype, settings):
        blocks[key] = {"type": btype, "settings": settings, "blocks": {}}
        order.append(key)

    h = C.HERO
    intro = {"show_rating": True, "rating_link": "#hsx-buy",  # renders only once the reviews app has real ratings
             "eyebrow": h["eyebrow"], "headline": h["headline"], "as_h1": True,
             "summary": f"<p>{h['summary']}</p>", "promise": h["promise"]}
    # v8: the proof card over slide 1 (snippets/hsx-gallery.liquid reads these); no laurel strip in the buy box
    gc = C.HERO_CARD
    intro.update({"card_label": gc["label"], "card_text": gc["text"], "card_link_label": gc["link"], "card_target": gc["target"]})
    for i, ic in enumerate(gc["icons"], start=1):
        intro[f"card_icon_{i}"] = ic
    for i, b in enumerate(h["benefits"], start=1):
        intro[f"benefit_{i}"] = b
    add("hsx_intro", "hsx-pdp-intro", intro)

    op = C.OFFER_PICKER
    imgs = ", ".join(cdn(k, 240) for k in ("tier1", "tier3", "tier5"))
    add("hsx_offer_picker", "product_product-variant-picker-block", {
        "picker_types": "quantity breaks",
        "skip_unavailable": False,
        "breaks_style": "normal",
        "breaks_headline": op["headline"],
        "breaks_prices_layout": "price-first-vertical",
        "breaks_display_selected_indicator": True,
        "breaks_border_radius": 16,
        "breaks_border_width": 2,
        "breaks_color_scheme": "accent-1",
        "breaks_vertical_items_align": "center",
        "breaks_badges": op["badges"],
        "breaks_badge_style": "1",
        "breaks_badge_color": "accent-2",
        "breaks_displayed_images": "custom",
        "breaks_custom_images": imgs,
        "breaks_image_width": 70,  # Shrine range: step 5
        "breaks_space_images": True,
        "breaks_vertical_images_position": "top",
        "breaks_labels": op["labels"],
        "breaks_benefits": "[empty], [empty], [empty]",
        "breaks_captions": op["captions"],
        "breaks_price_texts": "[price], [price], [price]",
        "breaks_compare_price_texts": "[compare_price], [compare_price], [compare_price]",
        "margin_top": 21,  # Shrine range: step 3
        "margin_bottom": 12,
    })

    # Free gifts by tier and live per-day captions (blocks/hsx-pdp-gifts.liquid). The subscription terms are
    # spelled out by the store's own Subscribe & save widget next to the buy buttons.
    g = C.GIFTS
    gs = {"heading": g["heading"], "bottles": ",".join(str(C.VARIANTS[n]["bottles"]) for n in (1, 3, 5)),
          "selling_plan_id": C.SELLING_PLAN_ID, "digital": g["digital"]}
    for i, (key, name, unlock) in enumerate(g["items"], start=1):
        gs.update({f"gift_{i}_image": shop_img(key), f"gift_{i}_name": name, f"gift_{i}_min": unlock})
    add("hsx_gifts", "hsx-pdp-gifts", gs)

    # Subscribe & save is rendered by the store's own subscription widget inside the buy-buttons
    # block (snippets/yx-sub-14dkw9.liquid), which its checkout integration depends on. A second,
    # native subscription block would show two conflicting selectors, so none is added here.
    # The widget opens ticked (the store default); hsx_one_time_default stays off so it isn't unticked.

    add("hsx_buy_buttons", "product_buy-buttons", {
        "show_dynamic_checkout": False,
        "skip_cart": False,
        "uppercase_text": False,
        "atc_custom_label": "Add to cart",
        "display_price": True,
        "price_position": "right",
        "price_separator": "•",
        "enable_custom_color": True,
        "custom_color": "#1A1A1A",
        "custom_text_color": "#FFFFFF",
        "enable_secondary_btn": False,
        "margin_top": 15,  # Shrine range: step 3
        "margin_bottom": 15,
    })

    a = C.ASSURANCE
    add("hsx_assurance", "hsx-pdp-assurance", {"line_1": a[0], "line_4": a[1], "line_2": a[2], "line_3": a[3]})

    for i, (head, body) in enumerate(C.ACCORDIONS, start=1):
        add(f"hsx_row_{i}", "collapsible-row", {"heading": head, "content": body, "open": False,
                                               "heading_size": "medium", "border_type": "bottom", "collapse_icon": "carret"})

    add("hsx_sticky_atc", "product_sticky-atc", {
        "function": "scroll_#variant-selects-id",  # buy-now flow: jump to the routine picker (inside variant-selects; the quantity-breaks div has no id) and payment buttons
        "button_label": "Buy now",
        "enable_custom_btn_color": True,
        "custom_btn_color": "#1A1A1A",
        "desktop_show_image": True,
        "desktop_show_title": True,
        "desktop_rating_stars": False,
        "desktop_show_price": True,
        "mobile_show_image": True,
        "mobile_show_title": True,
        "mobile_rating_stars": False,
        "mobile_show_price": True,
        "mobile_full_button_width": False,
    })
    return {"type": "hsx-main-product", "blocks": blocks, "block_order": order, "settings": s}


def story(d, layout, scheme, ratio="4 / 5", cta=None, extra=None):
    s = {"layout": layout, "scheme": scheme, "image": shop_img(d["image"]), "image_ratio": ratio,
         "image_tag": d.get("image_tag", ""), "eyebrow": d["eyebrow"], "heading": d["heading"],
         "body": paras(d["body"]), "note": d.get("note", "")}
    if cta:
        s.update({"cta_label": cta, "cta_link": "#hsx-buy"})
    if extra:
        s.update(extra)
    blocks, order = {}, []
    for i, p in enumerate(d.get("points", []), start=1):
        bs = {"title": p[0], "text": p[1]}
        if len(p) > 2:
            bs.update({"source_label": p[2], "source_url": p[3]})
        blocks[f"point_{i}"] = {"type": "point", "settings": bs}
        order.append(f"point_{i}")
    return {"type": "hsx-story", "settings": s, "blocks": blocks, "block_order": order}


def template():
    secs = {"main": main_section()}
    secs["ticker"] = {"type": "hsx-ticker", "settings": {"items": C.TICKER, "speed": 50, "size": "large"}}
    secs["s06_problem"] = story(C.PROBLEM, "image_left", "paper")
    sg = C.SIGNS
    sgb = {f"sign_{i}": {"type": "sign", "settings": {"image": shop_img(k), "title": t, "text": d, "kind": kind}}
           for i, (k, t, d, kind) in enumerate(sg["items"], start=1)}
    secs["s06_signs"] = {"type": "hsx-signs", "blocks": sgb, "block_order": list(sgb), "settings": {
        "scheme": "paper", "eyebrow": sg["eyebrow"], "heading": sg["heading"], "lead": sg["lead"],
        "daily_label": sg["daily_label"], "vet_label": sg["vet_label"], "callout": sg["callout"],
        "source_label": sg["source"][0], "source_url": sg["source"][1], "cta_label": sg["cta"], "cta_link": "#hsx-buy"}}
    secs["s07_root_cause"] = story(C.ROOT_CAUSE, "image_right", "cream")
    secs["s08_solution"] = story(C.SOLUTION, "image_left", "paper", cta=C.SOLUTION["cta"])

    m = C.MECHANISM
    mb, mo = {}, []
    for i, (step, simg) in enumerate(zip(m["steps"], m["step_images"]), start=1):
        st = {"image": shop_img(simg), "title": step[0], "text": step[1]}
        if len(step) > 2:
            st.update({"source_label": step[2], "source_url": step[3]})
        mb[f"step_{i}"] = {"type": "step", "settings": st}
        mo.append(f"step_{i}")
    for i, (role, name, text, key, img) in enumerate(m["ingredients"], start=1):
        mb[f"ingredient_{i}"] = {"type": "ingredient", "settings": {"role": role, "name": name, "text": text, "key": key, "image": shop_img(img)}}
        mo.append(f"ingredient_{i}")
    secs["s09_why"] = {"type": "hsx-mechanism", "blocks": mb, "block_order": mo, "settings": {
        "scheme": "cream", "eyebrow": m["eyebrow"], "heading": m["heading"], "lead": m["lead"],
        "ingredients_title": "What's in every spray", "inci_title": "Full ingredient list", "inci": m["inci"],
        "callout": m["callout"], "cta_label": m["cta"], "cta_link": "#hsx-buy", "cta_aside": m["cta_aside"]}}

    b = C.BENEFITS
    bb = {f"benefit_{i}": {"type": "benefit", "settings": {"icon": ic, "title": t, "text": d}} for i, (ic, t, d) in enumerate(b["items"], start=1)}
    secs["s10_benefits"] = {"type": "hsx-benefits", "blocks": bb, "block_order": list(bb), "settings": {
        "scheme": "yellow", "eyebrow": b["eyebrow"], "heading": b["heading"], "lead": b["lead"], "cta_label": b["cta"], "cta_link": "#hsx-buy"}}

    ba = C.BEFORE_AFTER
    secs["s11_before_after"] = {"type": "hsx-before-after", "settings": {
        "scheme": "paper", "eyebrow": ba["eyebrow"], "heading": ba["heading"],
        "before_image": shop_img("before"), "before_label": ba["before"][0], "before_title": ba["before"][1], "before_text": ba["before"][2],
        "after_image": shop_img("after"), "after_label": ba["after"][0], "after_title": ba["after"][1], "after_text": ba["after"][2],
        "cta_label": ba["cta"], "cta_link": "#hsx-buy"}}

    gl = C.GOAL
    glb = {f"pair_{i}": {"type": "pair", "settings": {"before_image": shop_img(b), "after_image": shop_img(a), "caption": cap}}
           for i, (b, a, cap) in enumerate(gl["pairs"], start=1)}
    secs["s11_goal"] = {"type": "hsx-goal", "blocks": glb, "block_order": list(glb), "settings": {
        "scheme": "paper", "eyebrow": gl["eyebrow"], "heading": gl["heading"], "lead": gl["lead"],
        "before_label": gl["before_label"], "after_label": gl["after_label"], "chip": gl["chip"],
        "disclosure": gl["disclosure"], "cta_label": gl["cta"], "cta_link": "#hsx-buy"}}

    st = C.STEPS
    sb, so = {}, []
    for i, (img, t, title, text) in enumerate(st["steps"], start=1):
        sb[f"step_{i}"] = {"type": "step", "settings": {"image": shop_img(img), "time": t, "title": title, "text": text}}
        so.append(f"step_{i}")
    secs["s12_how_to"] = {"type": "hsx-steps", "blocks": sb, "block_order": so, "settings": {
        "scheme": "cream", "eyebrow": st["eyebrow"], "heading": st["heading"], "lead": st["lead"],
        "tips": st["tips"], "cta_label": st["cta"], "cta_link": "#hsx-buy"}}

    c = C.COMPARE
    cb, co = {}, []
    for i, row in enumerate(c["rows"], start=1):
        cb[f"row_{i}"] = {"type": "row", "settings": {"label": row[0], "v1": row[1], "v2": row[2], "v3": row[3], "v4": row[4]}}
        co.append(f"row_{i}")
    secs["s13_compare"] = {"type": "hsx-compare", "blocks": cb, "block_order": co, "settings": {
        "scheme": "paper", "eyebrow": c["eyebrow"], "heading": c["heading"], "lead": c["lead"],
        "col_1": c["cols"][0], "col_2": c["cols"][1], "col_3": c["cols"][2], "col_4": c["cols"][3],
        "col_4_image": shop_img(c["us_image"]), "us_first": c["us_first"], "swipe_hint": c["swipe_hint"], "footnote": c["footnote"]}}

    secs["s14_experts"] = story(C.EXPERTS, "image_left", "cream")

    p = C.FACTS
    pb, po = {}, []
    for i, (k, v) in enumerate(p["facts"], start=1):
        pb[f"fact_{i}"] = {"type": "fact", "settings": {"label": k, "value": v}}
        po.append(f"fact_{i}")
    secs["s15_facts"] = {"type": "hsx-proof", "blocks": pb, "block_order": po, "settings": {
        "scheme": "paper", "image": shop_img(p["image"]), "eyebrow": p["eyebrow"], "heading": p["heading"], "lead": p["lead"]}}

    dc = C.DOCS
    dcb = {f"doc_{i}": {"type": "document", "settings": {
        "image": shop_img(d["key"]), "name": d["name"], "issuer": d["issuer"], "scope": d["scope"], "ref": d["ref"],
        "dates": d["dates"], "status": d["status"], "kind": d["kind"]}} for i, d in enumerate(dc["items"], start=1)}
    secs["s15_docs"] = {"type": "hsx-docs", "blocks": dcb, "block_order": list(dcb), "settings": {
        "scheme": "paper", "eyebrow": dc["eyebrow"], "heading": dc["heading"], "lead": dc["lead"],
        "view_label": dc["view"], "callout": dc["callout"]}}

    r = C.REVIEWS_HEAD
    rb, ro = {}, []
    for i, rv in enumerate(C.REVIEWS, start=1):
        rb[f"review_{i}"] = {"type": "review", "settings": {
            "image": shop_img(f"rev{i:02d}"), "photo_note": r["photo_note"],
            "stars": rv["stars"], "chip": rv["chip"], "quote": rv["quote"],
            "product_name": rv["product"], "platform": rv["platform"], "date": rv["date"]}}
        ro.append(f"review_{i}")
    secs["s16_reviews"] = {"type": "hsx-reviews", "blocks": rb, "block_order": ro, "settings": {
        "scheme": "cream", "eyebrow": r["eyebrow"], "heading": r["heading"], "lead": r["lead"],
        "show_average": True, "average_label": r["average_label"], "cta_label": r["cta"], "cta_link": "#hsx-buy"}}

    secs["s17_dream"] = story(C.DREAM, "image_right", "ink", ratio="1 / 1", cta=C.DREAM["cta"], extra={"cta_style": "yellow"})

    k = C.KIT
    kb, ko = {}, []
    for i, bn in enumerate(k["bonuses"], start=1):
        kb[f"bonus_{i}"] = {"type": "bonus", "settings": {"image": shop_img(bn["key"]), "tier": bn["tier"], "solves": bn["solves"],
                                                        "name": bn["name"], "text": bn["text"], "mystery": bn["mystery"]}}
        ko.append(f"bonus_{i}")
    secs["s18_kit"] = {"type": "hsx-kit", "blocks": kb, "block_order": ko, "settings": {
        "scheme": "yellow", "eyebrow": k["eyebrow"], "heading": k["heading"], "lead": k["lead"], "note": k["note"],
        "cta_label": k["cta"], "cta_link": "#hsx-buy"}}

    o = C.OFFER
    ob, oo = {}, []
    for i, card in enumerate(o["cards"], start=1):
        v = C.VARIANTS[card["n"]]
        ob[f"offer_{i}"] = {"type": "offer", "settings": {
            "variant_position": i, "bottles": v["bottles"], "image": shop_img(card["image"]), "badge": card["badge"],
            "title": card["title"], "subtitle": card["subtitle"], "points": card["points"], "bonus": card["bonus"],
            "button_label": card["button"], "featured": card["featured"]}}
        oo.append(f"offer_{i}")
    secs["s19_offer"] = {"type": "hsx-offer", "blocks": ob, "block_order": oo, "settings": {
        "scheme": "cream", "checkout_mode": "pick", "eyebrow": o["eyebrow"], "heading": o["heading"], "lead": o["lead"],
        "subscription_line": o["subscription_line"], "show_timeline": o["show_timeline"], "processing_min": 1, "processing_max": 3,
        "transit_min": 10, "transit_max": 20, "step_1_title": "Order today", "step_1_text": o["step_1_text"],
        "step_2_text": o["step_2_text"], "step_3_text": o["step_3_text"], "urgency": o["urgency"]}}

    g = C.GUARANTEE
    gb, go = {}, []
    for i, (t, d) in enumerate(g["points"], start=1):
        gb[f"point_{i}"] = {"type": "point", "settings": {"title": t, "text": d}}
        go.append(f"point_{i}")
    secs["s20_promise"] = {"type": "hsx-guarantee", "blocks": gb, "block_order": go, "settings": {
        "scheme": "yellow", "seal_number": g.get("seal_number", ""), "seal_text": g["seal"], "eyebrow": g["eyebrow"], "heading": g["heading"], "body": paras(g["body"])}}

    secs["s21_scarcity"] = story(C.SCARCITY, "image_right", "paper", ratio="16 / 10", cta=C.SCARCITY["cta"])

    f = C.FAQ_HEAD
    fb, fo = {}, []
    for i, (q, a) in enumerate(C.FAQS, start=1):
        fb[f"q_{i}"] = {"type": "question", "settings": {"question": q, "answer": a}}
        fo.append(f"q_{i}")
    secs["s22_faq"] = {"type": "hsx-faq", "blocks": fb, "block_order": fo, "settings": {
        "scheme": "cream", "eyebrow": f["eyebrow"], "heading": f["heading"], "lead": f["lead"],
        "image": shop_img(f["image"]), "image_tag": f["image_tag"], "open_first": True, "schema_markup": True}}

    sp = C.SUPPORT
    secs["s23_support"] = {"type": "hsx-support", "settings": {
        "scheme": "paper", "image": shop_img(sp["image"]), "image_tag": sp["image_tag"], "eyebrow": sp["eyebrow"],
        "heading": sp["heading"], "body": "".join(sp["body"]), "email": C.SUPPORT_EMAIL, "phone": C.SUPPORT_PHONE,
        "cta_label": sp["cta"], "cta_link": "#hsx-buy", "legal": sp["legal"]}}
    # The sales page renders in its own layout (layout/hsx.liquid), which swaps the store header and footer for
    # sections/hsx-header-group.json and sections/hsx-footer-group.json. Generate the layout on the theme with
    # tools/make_hsx_layout.sh.
    return {"layout": "hsx", "sections": secs, "order": list(secs.keys())}


def header_group():
    h = C.HEADER
    blocks = {f"link_{i}": {"type": "link", "settings": {"label": lab, "target": key}} for i, (lab, key) in enumerate(h["nav"], start=1)}
    return {"type": "header", "name": "Housueioae sales header", "sections": {"hsx_header": {
        "type": "hsx-header", "blocks": blocks, "block_order": list(blocks.keys()), "settings": {
            "announcement": h["announcement"], "announcement_2": h["announcement_2"], "show_cart": True,
            "button_label": h["button"], "button_link": "#hsx-buy"}}}, "order": ["hsx_header"]}


def footer_group():
    f = C.FOOTER
    blocks = {f"link_{i}": {"type": "link", "settings": {"label": lab, "target": key}} for i, (lab, key) in enumerate(f["page_links"], start=1)}
    return {"type": "footer", "name": "Housueioae footer", "sections": {"hsx_footer": {
        "type": "hsx-footer", "blocks": blocks, "block_order": list(blocks.keys()), "settings": {
            "cta_heading": f["cta_heading"], "cta_label": f["cta"], "cta_link": "#hsx-buy", "tagline": f["tagline"],
            "badges": f["badges"], "page_heading": "On this page", "help_heading": "Help", "menu": f["help_menu"],
            "show_policies": f["show_policies"], "contact_heading": f["contact_heading"], "email": C.SUPPORT_EMAIL, "phone": C.SUPPORT_PHONE,
            "contact_note": f["contact_note"], "company": C.FOOTER_COMPANY, "copyright_note": "",
            "show_payment": True}}}, "order": ["hsx_footer"]}


def laurel_snippet():
    b = laurel.svg()
    return ("{%- comment -%}\n"
            "  Laurel badge: two laurel branches around a short label, e.g. \"Xylitol-free|formula\".\n"
            "  Use it only for a fact about the product itself; never for an award, a ranking or an endorsement.\n"
            "  Params: text (required; a | splits it into two lines), class (optional extra classes).\n"
            "  Generated by build/build.py from build/laurel.py; the right branch is the same SVG mirrored in CSS.\n"
            "{%- endcomment -%}\n"
            "{%- if text != blank -%}\n"
            f'<span class="hsx-laurel {{{{ class }}}}"><span class="hsx-laurel__b">{b}</span>'
            '<span class="hsx-laurel__t">{{ text | escape | replace: "|", "<br>" }}</span>'
            f'<span class="hsx-laurel__b hsx-laurel__b--r">{b}</span></span>\n'
            "{%- endif -%}\n")


def logo_snippet(name="housueioae-logo.svg"):
    """The outlined SVG lockup from logo/, as an inline snippet (decorative inside the labelled home link).
    housueioae-logo.svg (pet tagline) for the sales page; housueioae-store-logo.svg ("EVERYDAY HOME CARE")
    for the store header and footer."""
    with open(os.path.join(ROOT, "logo", name), encoding="utf-8") as fh:
        svg = fh.read()
    svg = re.sub(r'<title>.*?</title>', '', svg, flags=re.S)
    svg = re.sub(r'<svg ([^>]*?) width="\d+" height="\d+" role="img" aria-label="[^"]*">',
                 r'<svg \1 class="hsx-logo" aria-hidden="true" focusable="false">', svg, count=1)
    assert 'class="hsx-logo"' in svg
    return ("{%- comment -%} Housueioae logo, generated by build/build.py from logo/" + name + " "
            "(tools/make_logo.py). Edit the logo there, not here. {%- endcomment -%}\n" + svg.strip() + "\n")


# --------------------------------------------------------------------------- standalone HTML
def e(s):
    return html.escape(s, quote=True)


GIFT = ('<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3.5" y="9" width="17" height="11.5" rx="2" stroke="currentColor" stroke-width="1.8"/>'
        '<path d="M2.5 9h19M12 9v11.5M12 9c-2.6-4.6-7-3.8-6-1.2.6 1.4 3.6 1.2 6 1.2zm0 0c2.6-4.6 7-3.8 6-1.2-.6 1.4-3.6 1.2-6 1.2z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>')


# The round icons on the slide-1 card; the same SVGs sit in snippets/hsx-gallery.liquid (a test keeps them in step).
CARD_ICONS = {
    "tooth": ('<svg viewBox="0 0 24 24" fill="none" focusable="false"><path d="M7.4 3.6c-2.3 0-3.9 1.8-3.9 4.4 0 1.9.7 3.2 1.4 4.9.7 1.6.9 3.5 1.3 5.3.3 1.5.9 2.3 1.8 2.3 1.1 0 1.5-1.2 1.8-2.6.3-1.5.6-3.3 2.2-3.3s1.9 1.8 2.2 3.3c.3 1.4.7 2.6 1.8 2.6.9 0 1.5-.8 1.8-2.3.4-1.8.6-3.7 1.3-5.3.7-1.7 1.4-3 1.4-4.9 0-2.6-1.6-4.4-3.9-4.4-1.9 0-2.8 1.1-4.6 1.1S9.3 3.6 7.4 3.6z" '
              'stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'),
    "stethoscope": ('<svg viewBox="0 0 24 24" fill="none" focusable="false"><path d="M5.5 3.5h-1v5a4.5 4.5 0 0 0 9 0v-5h-1M9 13v2.5a5 5 0 0 0 10 0v-2" stroke="currentColor" '
                    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="19" cy="11.5" r="2" stroke="currentColor" stroke-width="2"/></svg>'),
    "heart": ('<svg viewBox="0 0 24 24" fill="currentColor" focusable="false"><path d="M12 20.5s-7.5-4.4-7.5-10.1A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 7.5 2.8c0 5.7-7.5 10.1-7.5 10.1z"/></svg>'),
    "paw": ('<svg viewBox="0 0 24 24" fill="currentColor" focusable="false"><ellipse cx="12" cy="16.2" rx="5.2" ry="4.4"/><ellipse cx="5.6" cy="10.6" rx="2.2" ry="2.8" transform="rotate(-18 5.6 10.6)"/>'
            '<ellipse cx="9.6" cy="6.4" rx="2.2" ry="2.9" transform="rotate(-6 9.6 6.4)"/><ellipse cx="14.4" cy="6.4" rx="2.2" ry="2.9" transform="rotate(6 14.4 6.4)"/>'
            '<ellipse cx="18.4" cy="10.6" rx="2.2" ry="2.8" transform="rotate(18 18.4 10.6)"/></svg>'),
}
CLOSE_X = ('<svg viewBox="0 0 16 16" fill="none" aria-hidden="true" focusable="false"><path d="M4.5 4.5l7 7m0-7l-7 7" stroke="currentColor" '
           'stroke-width="2" stroke-linecap="round"/></svg>')


def card_html(href):
    """The slide-1 proof card, same markup as snippets/hsx-gallery.liquid."""
    gc = C.HERO_CARD
    avs = "".join(f'<span class="hsx-gcard__av">{CARD_ICONS[ic]}</span>' for ic in gc["icons"])
    return (f'<aside class="hsx-gcard" data-hsx-gcard aria-label="{e(gc["label"].replace("|", " "))}"><div class="hsx-gcard__in">'
            f'{laurel.badge_html(gc["label"], "hsx-laurel--serif")}<div class="hsx-gcard__body"><p class="hsx-gcard__text">{gc["text"]}</p>'
            f'<p class="hsx-gcard__row"><span class="hsx-gcard__avs" aria-hidden="true">{avs}</span>'
            f'<a class="hsx-gcard__link" href="{href}">{e(gc["link"])}</a></p></div>'
            f'<button type="button" class="hsx-gcard__x" data-hsx-gcard-close aria-label="Close">{CLOSE_X}</button></div></aside>')


def arrow():
    return ('<svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M4 10h11m-4.5-5L15 10l-4.5 5" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def btn(label, href="#hsx-buy", yellow=False):
    return f'<a class="hsx-btn{" hsx-btn--y" if yellow else ""}" href="{href}">{label}{arrow()}</a>'


def img_tag(key, width, sizes, alt=None, eager=False, cls=""):
    widths = [w for w in (400, 600, 900, 1200, 1600, 2000) if w <= width] or [width]
    srcset = ", ".join(f"{cdn(key, w)} {w}w" for w in widths)
    a = C.ALT.get(key, alt or "")
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{cdn(key, width)}" srcset="{srcset}" sizes="{sizes}" alt="{e(a)}" {load} decoding="async"{c}>'


def story_html(d, layout, scheme, ratio="4 / 5", cta=None, yellow=False, sid=""):
    pts = ""
    if d.get("points"):
        items = []
        for i, p in enumerate(d["points"], start=1):
            src = f' <a href="{p[3]}" target="_blank" rel="noopener">{p[2]}</a>' if len(p) > 2 else ""
            items.append(f'<li class="hsx-point"><span class="hsx-point__n" aria-hidden="true">{i}</span><div>'
                         f'<p class="hsx-point__t">{p[0]}</p><p class="hsx-point__d">{p[1]}{src}</p></div></li>')
        pts = f'<ol class="hsx-points" role="list">{"".join(items)}</ol>'
    ctah = f'<div class="hsx-cta">{btn(cta, yellow=yellow)}</div>' if cta else ""
    note = f'<p class="hsx-note">{d["note"]}</p>' if d.get("note") else ""
    copy = (f'<p class="hsx-eyebrow">{d["eyebrow"]}</p><h2 class="hsx-h2">{d["heading"]}</h2>'
            f'<div class="hsx-body" style="margin-top:18px">{paras(d["body"])}</div>{pts}{ctah}{note}')
    tag = f'<span class="hsx-tag">{d["image_tag"]}</span>' if d.get("image_tag") else ""
    if layout == "overlay":
        return (f'<section class="hsx hsx--{scheme} hsx-story"><div class="hsx-overlay">'
                f'{img_tag(d["image"], 2000, "100vw", cls="hsx-overlay__img")}<div class="hsx-overlay__shade"></div>{tag}'
                f'<div class="hsx-wrap hsx-overlay__inner"><div class="hsx-overlay__copy">{copy}</div></div></div></section>')
    right = " hsx-split--right" if layout == "image_right" else ""
    sid_attr = f' id="{sid}"' if sid else ""
    return (f'<section class="hsx hsx--{scheme} hsx-story"{sid_attr}><div class="hsx-pad"><div class="hsx-wrap"><div class="hsx-split{right}">'
            f'<div class="hsx-split__media"><div class="hsx-media" style="aspect-ratio:{ratio}">'
            f'{img_tag(d["image"], 1400, "(min-width: 990px) 46vw, 100vw")}{tag}</div></div>'
            f'<div class="hsx-split__text">{copy}</div></div></div></div></section>')


def head(eyebrow, heading, lead=""):
    lead_html = f'<p class="hsx-lead">{lead}</p>' if lead else ""
    return f'<div class="hsx-head hsx-center"><p class="hsx-eyebrow">{eyebrow}</p><h2 class="hsx-h2">{heading}</h2>{lead_html}</div>'


YES = ('<span class="hsx-ico hsx-ico--yes" role="img" aria-label="Yes"><svg viewBox="0 0 16 16" fill="none"><path d="M3.5 8.4l2.8 2.7L12.5 5" '
       'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>')
NO = ('<span class="hsx-ico hsx-ico--no" role="img" aria-label="No"><svg viewBox="0 0 16 16" fill="none"><path d="M4.5 4.5l7 7m0-7l-7 7" '
      'stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></span>')


def cell(v):
    return YES if v.lower() == "yes" else NO if v.lower() == "no" else f'<span class="hsx-cmp__txt">{e(v)}</span>'


def page_html():
    with open(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css"), encoding="utf-8") as fh:
        css = fh.read()
    h = C.HERO
    v1, v3, v5 = C.VARIANTS[1], C.VARIANTS[3], C.VARIANTS[5]

    # Gallery
    slides = "".join(
        f'<figure class="hsx-gal__slide" data-hsx-slide>{img_tag(k, 1600, "(min-width: 990px) 52vw, 100vw", eager=(i == 0))}</figure>'
        for i, k in enumerate(C.GALLERY))
    thumbs = "".join(
        f'<button type="button" class="hsx-gal__thumb" data-hsx-thumb="{i}" aria-label="Show image {i + 1}" '
        f'aria-current="{"true" if i == 0 else "false"}"><img src="{cdn(k, 180)}" alt="" loading="lazy"></button>'
        for i, k in enumerate(C.GALLERY))
    gallery = (f'<div class="hsx-gal" data-hsx-gal data-at="0"><div class="hsx-gal__track" data-hsx-track tabindex="0">{slides}</div>'
               f'{card_html("#hsx-experts")}'
               f'<span class="hsx-gal__count" aria-hidden="true"><span data-hsx-current>1</span> / {len(C.GALLERY)}</span>'
               f'<button type="button" class="hsx-gal__nav hsx-gal__nav--prev" data-hsx-prev aria-label="Previous image"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M12.5 4.5L7 10l5.5 5.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
               f'<button type="button" class="hsx-gal__nav hsx-gal__nav--next" data-hsx-next aria-label="Next image"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M7.5 4.5L13 10l-5.5 5.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
               f'<div class="hsx-gal__thumbs">{thumbs}</div></div>')

    # Offer radio cards in the hero
    def opt(n, label, badge, caption, checked):
        v = C.VARIANTS[n]
        b = f'<span class="hx-opt__badge">{badge}</span>' if badge else ""
        return (f'<label class="hx-opt"><input type="radio" name="hx-bundle" value="{n}" {"checked" if checked else ""} '
                f'data-id="{v["id"]}" data-price="{v["price"]}" data-compare="{v["compare"]}" data-bottles="{v["bottles"]}">'
                f'<img src="{cdn("tier" + str(n), 240)}" alt="" width="72" height="72" loading="lazy">'
                f'<span class="hx-opt__main"><span class="hx-opt__label">{label}</span><span class="hx-opt__cap">{caption}</span></span>'
                f'<span class="hx-opt__price"><strong>{money(v["price"])}</strong><s>{money(v["compare"])}</s></span>{b}</label>')
    caps = C.OFFER_PICKER["captions"].split(", ")
    labels = C.OFFER_PICKER["labels"].split(", ")
    badges = ["" if b.strip() == "[empty]" else b.strip().capitalize() for b in C.OFFER_PICKER["badges"].split(", ")]
    options = (opt(1, labels[0], badges[0], caps[0], False) + opt(3, labels[1], badges[1], caps[1], True)
               + opt(5, labels[2], badges[2], caps[2], False))
    sub_price = v3["price"] * (1 - C.SUB_DISCOUNT)

    # Free-gifts strip (same markup and classes as blocks/hsx-pdp-gifts.liquid)
    g = C.GIFTS
    gift_items = "".join(
        f'<li class="hsx-gift is-on" data-min="{unlock}" data-on="Free" data-off="With {unlock} bottles"><div class="hsx-gift__img">'
        f'<img src="{cdn(key, 240)}" alt="{e(C.ALT[key])}" loading="lazy" width="120" height="160"><span class="hsx-gift__badge" aria-hidden="true">'
        '<svg class="hsx-gift__ok" viewBox="0 0 16 16" fill="none"><path d="M3.5 8.4l2.8 2.7L12.5 5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '<svg class="hsx-gift__lock" viewBox="0 0 16 16" fill="none"><rect x="3.5" y="7" width="9" height="6.5" rx="1.5" fill="currentColor"/><path d="M5.5 7V5.5a2.5 2.5 0 0 1 5 0V7" stroke="currentColor" stroke-width="1.8"/></svg>'
        f'</span></div><p class="hsx-gift__name">{e(name)}</p><p class="hsx-gift__state" data-state>Free</p></li>'
        for key, name, unlock in g["items"])
    gifts = (f'<div class="hsx hsx-gifts" data-hsx-gifts><div class="hsx-gifts__head"><p class="hsx-gifts__title">{e(g["heading"])}</p>'
             f'<p class="hsx-gifts__count"><span data-hsx-gift-count>4</span>/4 unlocked</p></div><ul class="hsx-gifts__row" role="list">{gift_items}</ul>'
             f'<p class="hsx-gifts__digital">{e(g["digital"])}</p></div>')

    benefits = "".join(f"<li>{b}</li>" for b in h["benefits"])
    acc = "".join(f'<details class="hsx-qa"><summary>{e(t)}</summary><div class="hsx-qa__a">{b}</div></details>' for t, b in C.ACCORDIONS)
    assure_icons = [
        '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M2.5 6.5h11v9h-11zM13.5 9.5h4l3 3v3h-7" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
        GIFT,
        '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3l7.5 3v5.5c0 4.4-3.1 8.1-7.5 9.5-4.4-1.4-7.5-5.1-7.5-9.5V6z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 5.5h16v10H9l-5 4z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
    ]
    assure = "".join(f'<p class="hsx-assure__row" style="margin:0">{ic}<span>{t}</span></p>' for ic, t in zip(assure_icons, C.ASSURANCE))

    hero = f'''
<section class="hsx hsx--paper hx-hero" aria-label="Housueioae Pet Tooth Cleaning Spray">
  <div class="hsx-wrap hx-hero__grid">
    <div class="hx-hero__media">{gallery}</div>
    <div class="hx-hero__info" id="hsx-buy">
      <p class="hsx-intro__eyebrow">{h["eyebrow"]}</p>
      <h1 class="hsx-h1">{h["headline"]}</h1>
      <p class="hsx-intro__sum">{h["summary"]}</p>
      <ul class="hsx-ben" role="list">{benefits}</ul>
      <p class="hsx-promise-line"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 20.5s-7.5-4.4-7.5-10.1A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 7.5 2.8c0 5.7-7.5 10.1-7.5 10.1z" fill="currentColor"/></svg><span>{h["promise"]}</span></p>
      <fieldset class="hx-opts"><legend>{C.OFFER_PICKER["headline"].title()}</legend>{options}</fieldset>
      {gifts}
      <fieldset class="hx-buytype">
        <legend class="visually-hidden">Purchase type</legend>
        <label class="hx-bt"><input type="radio" name="hx-type" value="once"{"" if C.SUBSCRIBE_BY_DEFAULT else " checked"}><span><strong>One-time purchase</strong></span><span class="hx-bt__price" data-once>{money(v3["price"])}</span></label>
        <label class="hx-bt"><input type="radio" name="hx-type" value="sub"{" checked" if C.SUBSCRIBE_BY_DEFAULT else ""}><span><strong>Subscribe &amp; save 20%</strong><small>Delivered every 30 days · cancel anytime</small></span><span class="hx-bt__price" data-sub>{money(sub_price)}</span></label>
      </fieldset>
      <a class="hsx-btn hsx-btn--block hx-atc" data-hx-atc href="{C.PRODUCT_URL}?variant={v3["id"]}">Add to cart <span aria-hidden="true">•</span> <span data-hx-atc-price>{money(v3["price"])}</span></a>
      <div class="hsx-assure" style="margin-top:14px">{assure}</div>
      <div class="hx-acc">{acc}</div>
    </div>
  </div>
</section>'''

    paw = ('<svg class="hsx-ticker__paw" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><ellipse cx="12" cy="16.2" rx="5.2" ry="4.4"/>'
           '<ellipse cx="5.6" cy="10.6" rx="2.2" ry="2.8" transform="rotate(-18 5.6 10.6)"/><ellipse cx="9.6" cy="6.4" rx="2.2" ry="2.9" transform="rotate(-6 9.6 6.4)"/>'
           '<ellipse cx="14.4" cy="6.4" rx="2.2" ry="2.9" transform="rotate(6 14.4 6.4)"/><ellipse cx="18.4" cy="10.6" rx="2.2" ry="2.8" transform="rotate(18 18.4 10.6)"/></svg>')
    ticker_items = "".join(f'<li class="hsx-ticker__item">{e(t.strip())}{paw}</li>' for t in C.TICKER.split("|")) * 3
    ticker = (f'<section class="hsx hsx-ticker hsx-ticker--large" aria-label="{e(C.TICKER.replace("|", ","))}"><div class="hsx-ticker__row" aria-hidden="true">'
              f'<ul class="hsx-ticker__list" role="list">{ticker_items}</ul><ul class="hsx-ticker__list" role="list">{ticker_items}</ul></div></section>')

    m = C.MECHANISM
    def src(step):
        return f' <a class="hsx-src" href="{step[3]}" target="_blank" rel="noopener">{e(step[2])}</a>' if len(step) > 2 else ""
    msteps = "".join(f'<li class="hsx-mstep hsx-mstep--img"><div class="hsx-mstep__img">{img_tag(im, 720, "(min-width: 990px) 230px, 120px")}</div>'
                     f'<span class="hsx-mstep__n" aria-hidden="true">{i}</span><div class="hsx-mstep__body"><h3 class="hsx-mstep__t">{st[0]}</h3>'
                     f'<p class="hsx-mstep__d">{st[1]}{src(st)}</p></div></li>' for i, (st, im) in enumerate(zip(m["steps"], m["step_images"]), start=1))
    ingr = "".join(
        f'<div class="hsx-ingr__card{" hsx-ingr__card--key" if k else ""}{" hsx-ingr__card--img" if im else ""}">'
        + (f'<div class="hsx-ingr__img">{img_tag(im, 640, "(min-width: 990px) 280px, 46vw")}</div>' if im else "")
        + f'<div class="hsx-ingr__body"><span class="hsx-ingr__role">{r}</span><h3 class="hsx-ingr__name">{n}</h3><p class="hsx-ingr__text">{t}</p></div></div>'
        for r, n, t, k, im in m["ingredients"])
    mech = (f'<section class="hsx hsx--cream hsx-pad" id="hsx-how"><div class="hsx-wrap">{head(m["eyebrow"], m["heading"], m["lead"])}'
            f'<ol class="hsx-msteps hsx-msteps--img" role="list" style="--hsx-steps:{len(m["steps"])}">{msteps}</ol>'
            f'<h3 class="hsx-h3 hsx-center hsx-mech__sub">What\'s in every spray</h3><div class="hsx-ingr hsx-ingr--photos">{ingr}</div>'
            f'<div class="hsx-mech__foot"><div><details class="hsx-inci"><summary>Full ingredient list</summary><div class="hsx-inci__body">{m["inci"]}</div></details>'
            f'<div class="hsx-callout">{m["callout"]}</div><div class="hsx-cta">{btn(m["cta"])}<span class="hsx-cta__aside">{m["cta_aside"]}</span></div></div></div></div></section>')

    bn = C.BENEFITS
    bitems = "".join(f'<li class="hsx-bens__item">{art.icon(ic)}<div><h3 class="hsx-bens__t">{e(t)}</h3><p class="hsx-bens__d">{e(d)}</p></div></li>'
                     for ic, t, d in bn["items"])
    benefits_sec = (f'<section class="hsx hsx--yellow hsx-pad"><div class="hsx-wrap">{head(bn["eyebrow"], bn["heading"], bn["lead"])}'
                    f'<ul class="hsx-bens" role="list">{bitems}</ul><div class="hsx-cta" style="justify-content:center">{btn(bn["cta"])}</div></div></section>')

    c = C.COMPARE
    cols = [3, 0, 1, 2] if c["us_first"] else [0, 1, 2, 3]  # index 3 is the Housueioae column
    us_head = (f'<span class="hsx-cmp__us-img"><img src="{cdn(c["us_image"], 160)}" alt="" width="54" height="54" loading="lazy"></span>'
               f'<span class="hsx-cmp__us-name">{e(c["cols"][3])}</span>')
    thead = "".join(f'<th scope="col" class="is-us">{us_head}</th>' if i == 3 else f'<th scope="col">{e(c["cols"][i])}</th>' for i in cols)
    rows = "".join(f'<tr><th scope="row">{e(r[0])}</th>' + "".join(
        f'<td{" class=\"is-us\"" if i == 3 else ""}>{cell(r[1 + i])}</td>' for i in cols) + "</tr>" for r in c["rows"])
    compare = (f'<section class="hsx hsx--paper hsx-pad" id="hsx-compare"><div class="hsx-wrap">{head(c["eyebrow"], c["heading"], c["lead"])}'
               f'<div class="hsx-cmp{" hsx-cmp--us-first" if c["us_first"] else ""}" role="region" aria-label="Comparison" tabindex="0"><table><thead><tr><th scope="col"><span class="visually-hidden">Feature</span></th>{thead}</tr></thead>'
               f'<tbody>{rows}</tbody></table></div><p class="hsx-cmp__hint" aria-hidden="true">{e(c["swipe_hint"])}</p>'
               f'<div class="hsx-callout" style="max-width:860px;margin-left:auto;margin-right:auto">{c["footnote"]}</div></div></section>')

    ba = C.BEFORE_AFTER

    def bafig(key, side, after=False):
        return (f'<figure class="hsx-ba__fig{" hsx-ba__fig--after" if after else ""}"><div class="hsx-media">'
                f'{img_tag(key, 1200, "(min-width: 990px) 560px, 50vw")}<span class="hsx-ba__label">{side[0]}</span></div>'
                f'<figcaption class="hsx-ba__cap"><span class="hsx-ba__chip" aria-hidden="true">{side[0]}</span><strong>{side[1]}</strong>{side[2]}</figcaption></figure>')
    before_after = (f'<section class="hsx hsx--paper hsx-pad"><div class="hsx-wrap">{head(ba["eyebrow"], ba["heading"])}'
                    f'<div class="hsx-ba">{bafig("before", ba["before"])}{bafig("after", ba["after"], True)}</div>'
                    f'<div class="hsx-cta" style="justify-content:center">{btn(ba["cta"])}</div></div></section>')

    gl = C.GOAL

    def goal_img(key, label, after=False):
        return (f'<div class="hsx-goal__img{" hsx-goal__img--after" if after else ""}">{img_tag(key, 900, "(min-width: 990px) 280px, 46vw")}'
                f'<span class="hsx-goal__label">{e(label)}</span></div>')
    pairs = "".join(
        f'<figure class="hsx-goal__pair"><div class="hsx-goal__imgs">{goal_img(b, gl["before_label"])}{goal_img(a, gl["after_label"], True)}'
        f'<span class="hsx-goal__arrow" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none"><path d="M4 10h11m-4.5-5L15 10l-4.5 5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span></div>'
        f'<figcaption class="hsx-goal__cap"><span>{e(cap)}</span>{f'<span class="hsx-goal__chip">{e(gl["chip"])}</span>' if gl["chip"] else ""}</figcaption></figure>'
        for b, a, cap in gl["pairs"])
    goal = (f'<section class="hsx hsx--paper hsx-pad" id="hsx-goal"><div class="hsx-wrap">{head(gl["eyebrow"], gl["heading"], gl["lead"])}'
            f'<div class="hsx-goal">{pairs}</div>{f'<div class="hsx-callout hsx-goal__note">{gl["disclosure"]}</div>' if gl["disclosure"] else ""}'
            f'<div class="hsx-cta" style="justify-content:center">{btn(gl["cta"])}</div></div></section>')

    sg = C.SIGNS
    sign_items = "".join(
        f'<li class="hsx-sign hsx-sign--{kind}"><div class="hsx-sign__img">{img_tag(k, 600, "(min-width: 990px) 280px, 46vw")}'
        f'<span class="hsx-sign__chip">{e(sg["daily_label"] if kind == "daily" else sg["vet_label"])}</span></div>'
        f'<div class="hsx-sign__body"><h3 class="hsx-sign__t">{e(t)}</h3><p class="hsx-sign__d">{e(d)}</p></div></li>'
        for k, t, d, kind in sg["items"])
    signs = (f'<section class="hsx hsx--paper hsx-pad" id="hsx-signs"><div class="hsx-wrap">{head(sg["eyebrow"], sg["heading"], sg["lead"])}'
             f'<ul class="hsx-signs" role="list">{sign_items}</ul><div class="hsx-callout hsx-signs__note">{sg["callout"]}</div>'
             f'<p class="hsx-note hsx-center">Source: <a class="hsx-src" href="{sg["source"][1]}" target="_blank" rel="noopener">{e(sg["source"][0])}</a></p>'
             f'<div class="hsx-cta" style="justify-content:center">{btn(sg["cta"])}</div></div></section>')

    dc = C.DOCS

    def doc_dates(d):
        return f'<div><dt>Dates</dt><dd>{e(d["dates"])}</dd></div>' if d["dates"] else ""
    doc_items = "".join(
        f'<li class="hsx-doc"><div class="hsx-doc__scan"><a href="{cdn(d["key"])}" target="_blank" rel="noopener" aria-label="{e(dc["view"])}: {e(d["name"])}">'
        f'{img_tag(d["key"], 600, "(min-width: 990px) 300px, 80vw")}</a>{f'<span class="hsx-doc__status hsx-doc__status--{d["kind"]}">{e(d["status"])}</span>' if d["status"] else ""}</div>'
        f'<div class="hsx-doc__body"><h3 class="hsx-doc__name">{e(d["name"])}</h3><p class="hsx-doc__issuer">{e(d["issuer"])}</p>'
        f'<p class="hsx-doc__scope">{e(d["scope"])}</p><dl class="hsx-doc__meta"><div><dt>Reference</dt><dd>{e(d["ref"])}</dd></div>'
        f'{doc_dates(d)}</dl><a class="hsx-doc__view" href="{cdn(d["key"])}" target="_blank" rel="noopener">{e(dc["view"])}</a></div></li>'
        for d in dc["items"])
    docs = (f'<section class="hsx hsx--paper hsx-pad" id="hsx-docs"><div class="hsx-wrap">{head(dc["eyebrow"], dc["heading"], dc["lead"])}'
            f'<ul class="hsx-docs" role="list">{doc_items}</ul><div class="hsx-callout hsx-docs__note">{dc["callout"]}</div></div></section>')

    p = C.FACTS
    facts = "".join(f'<div class="hsx-fact"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in p["facts"])
    proof = (f'<section class="hsx hsx--paper hsx-pad"><div class="hsx-wrap"><div class="hsx-split hsx-split--right">'
             f'<div class="hsx-split__media"><div class="hsx-media" style="aspect-ratio:1/1;background:#fff">{img_tag(p["image"], 1200, "(min-width: 990px) 46vw, 100vw")}</div></div>'
             f'<div class="hsx-split__text"><p class="hsx-eyebrow">{p["eyebrow"]}</p><h2 class="hsx-h2">{p["heading"]}</h2>'
             f'<p class="hsx-lead" style="margin-bottom:24px">{p["lead"]}</p><dl class="hsx-facts">{facts}</dl></div></div></div></section>')

    st = C.STEPS
    steps = "".join(f'<li class="hsx-step"><div class="hsx-media">{img_tag(img, 900, "(min-width: 750px) 33vw, 100vw")}</div>'
                    f'<div class="hsx-step__body"><p class="hsx-step__n">Step {i} · {t}</p><h3 class="hsx-step__t">{title}</h3>'
                    f'<p class="hsx-step__d">{text}</p></div></li>' for i, (img, t, title, text) in enumerate(st["steps"], start=1))
    tips = "".join(f'<li class="hsx-chip">{e(t.strip())}</li>' for t in st["tips"].split("|"))
    how = (f'<section class="hsx hsx--cream hsx-pad" id="hsx-steps"><div class="hsx-wrap">{head(st["eyebrow"], st["heading"], st["lead"])}'
           f'<ol class="hsx-steps" role="list" style="list-style:none;margin:0;padding:0">{steps}</ol>'
           f'<ul class="hsx-tips" role="list" style="list-style:none;padding:0">{tips}</ul>'
           f'<div class="hsx-cta" style="justify-content:center">{btn(st["cta"])}</div></div></section>')

    hd = C.HEADER
    nav_ids = {"s09_why": "hsx-how", "s12_how_to": "hsx-steps", "s18_kit": "hsx-kit", "s16_reviews": "hsx-reviews", "s22_faq": "hsx-faq"}
    nav = "".join(f'<a href="#{nav_ids[key]}">{e(lab)}</a>' for lab, key in hd["nav"])
    logo = logo_snippet().split("\n", 1)[1]
    header = (f'<div class="hsx-hdr"><div class="hsx-hdr__bar"><p><span>{hd["announcement"]}</span><span class="hsx-hdr__dot" aria-hidden="true">●</span>'
              f'<span>{hd["announcement_2"]}</span></p></div><header class="hsx-hdr__main"><a class="hsx-hdr__logo" href="{C.STORE}" aria-label="Housueioae, home">{logo}</a>'
              f'<nav class="hsx-hdr__nav" aria-label="On this page">{nav}</nav><div class="hsx-hdr__actions">'
              f'<a class="hsx-hdr__buy" href="#hsx-buy">{e(hd["button"])}</a></div></header></div>')

    g = C.GUARANTEE
    gp = "".join(f'<li class="hsx-point"><span class="hsx-point__n" aria-hidden="true">✓</span><div><p class="hsx-point__t">{t}</p>'
                 f'<p class="hsx-point__d">{d}</p></div></li>' for t, d in g["points"])
    guarantee = (f'<section class="hsx hsx--yellow hsx-pad"><div class="hsx-wrap"><div class="hsx-promise">'
                 f'<div class="hsx-seal{" hsx-seal--num" if g.get("seal_number") else ""}" aria-hidden="true"><div>{f'<span class="hsx-seal__num">{g["seal_number"]}</span>' if g.get("seal_number") else '<svg viewBox="0 0 24 24" fill="none"><path d="M12 20.5s-7.5-4.4-7.5-10.1A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 7.5 2.8c0 5.7-7.5 10.1-7.5 10.1z" fill="currentColor"/></svg>'}{g["seal"]}</div></div>'
                 f'<div><p class="hsx-eyebrow">{g["eyebrow"]}</p><h2 class="hsx-h2">{g["heading"]}</h2><div class="hsx-body">{paras(g["body"])}</div>'
                 f'<ul class="hsx-points" role="list">{gp}</ul></div></div></div></section>')

    k = C.KIT
    kit_items = "".join(
        f'<li class="hsx-kit__item{" hsx-kit__item--mystery" if bn["mystery"] else ""}"><div class="hsx-kit__cover">'
        f'{img_tag(bn["key"], 600, "(min-width: 990px) 240px, 40vw")}<span class="hsx-kit__tier">{e(bn["tier"])}</span></div>'
        f'<div class="hsx-kit__body"><p class="hsx-kit__solves">{e(bn["solves"])}</p><h3 class="hsx-kit__name">{e(bn["name"])}</h3>'
        f'<p class="hsx-kit__text">{e(bn["text"])}</p></div></li>' for bn in k["bonuses"])
    kit = (f'<section class="hsx hsx--yellow hsx-pad" id="hsx-kit"><div class="hsx-wrap">{head(k["eyebrow"], k["heading"], k["lead"])}'
           f'<ul class="hsx-kit" role="list">{kit_items}</ul><p class="hsx-kit__note">{e(k["note"])}</p>'
           f'<div class="hsx-cta" style="justify-content:center">{btn(k["cta"])}</div></div></section>')

    o = C.OFFER
    cards = []
    for card in o["cards"]:
        v = C.VARIANTS[card["n"]]
        badge = f'<span class="hsx-offer__badge">{card["badge"]}</span>' if card["badge"] else ""
        perb = f'{money(math.floor(v["price"] * 100 / v["bottles"]) / 100)} per bottle · ' if v["bottles"] > 1 else ""
        pts = "".join(f"<li>{e(x.strip())}</li>" for x in card["points"].split("|"))
        cards.append(
            f'<article class="hsx-offer{" hsx-offer--feat" if card["featured"] else ""}">{badge}'
            f'<div class="hsx-media">{img_tag(card["image"], 900, "(min-width: 990px) 360px, 92vw")}</div>'
            f'<h3 class="hsx-offer__title">{card["title"]}</h3><p class="hsx-offer__sub">{card["subtitle"]}</p>'
            f'<div class="hsx-offer__price"><span class="hsx-offer__now">{money(v["price"])}</span><s class="hsx-offer__was">{money(v["compare"])}</s>'
            f'<span class="hsx-offer__save">Save {money(v["compare"] - v["price"])}</span></div>'
            f'<p class="hsx-offer__day">{perb}about {money(round(per_day(v), 2))} a day</p><ul class="hsx-offer__list" role="list">{pts}</ul>'
            f'<p class="hsx-offer__bonus">{GIFT}<span>{e(card["bonus"])}</span></p>'
            f'<a class="hsx-btn hsx-btn--block{"" if card["featured"] else " hsx-btn--y"}" href="{C.PRODUCT_URL}?variant={v["id"]}">{card["button"]}</a></article>')
    offer = (f'<section class="hsx hsx--cream hsx-pad" id="hsx-offer"><div class="hsx-wrap">{head(o["eyebrow"], o["heading"], o["lead"])}'
             f'<div class="hsx-offers">{"".join(cards)}</div>'
             + (f'<div class="hsx-subline">{o["subscription_line"]}</div>' if o["subscription_line"] else "")
             + ((f'<div class="hsx-ship" data-hsx-ship data-min="11" data-max="23">'
             f'<div class="hsx-ship__step"><span class="hsx-ship__ico" aria-hidden="true">✓</span><div><p class="hsx-ship__t">Order today</p><p class="hsx-ship__d">{o["step_1_text"]}</p></div></div>'
             f'<div class="hsx-ship__step"><span class="hsx-ship__ico" aria-hidden="true">📦</span><div><p class="hsx-ship__t">Ships in 1–3 business days</p><p class="hsx-ship__d">{o["step_2_text"]}</p></div></div>'
             f'<div class="hsx-ship__step"><span class="hsx-ship__ico" aria-hidden="true">🏠</span><div><p class="hsx-ship__t">Arrives in about 10–20 business days</p><p class="hsx-ship__d" data-hsx-eta>{o["step_3_text"]}</p></div></div>' + '</div>') if o["show_timeline"] else "")
             + (f'<div class="hsx-subline">{o["urgency"]}</div>' if o["urgency"] else "") + '</div></section>')

    r = C.REVIEWS_HEAD
    revs = []
    for n, rv in enumerate(C.REVIEWS, start=1):
        stars = "".join(f'<span{" class=\"off\"" if i > rv["stars"] else ""} aria-hidden="true">★</span>' for i in range(1, 6))
        revs.append(
            f'<article class="hsx-rev" role="listitem"><div class="hsx-media">{img_tag(f"rev{n:02d}", 800, "(min-width: 990px) 380px, 84vw")}'
            f'<span class="hsx-rev__pnote">{e(r["photo_note"])}</span></div><div class="hsx-rev__body"><div class="hsx-rev__top">'
            f'<span class="hsx-stars" role="img" aria-label="{rv["stars"]} out of 5 stars on {rv["platform"]}">{stars}</span>'
            f'<span class="hsx-rev__chip">{e(rv["chip"])}</span></div><blockquote class="hsx-rev__q" style="margin:0 0 14px">“{e(rv["quote"])}”</blockquote>'
            f'<p class="hsx-rev__src">{rv["platform"]} review of <strong>{e(rv["product"])}</strong> · {rv["date"]}</p></div></article>')
    avg = sum(rv["stars"] for rv in C.REVIEWS) / len(C.REVIEWS)
    avg_html = (f'<p class="hsx-revs-avg"><span class="hsx-starbar" style="--hsx-pct: {round(avg / 5 * 100, 1)}%" aria-hidden="true">★★★★★</span>'
                f'<strong>{round_half_up(avg, 1)}</strong><span>{e(r["average_label"].replace("[count]", str(len(C.REVIEWS))))}</span></p>')
    reviews = (f'<section class="hsx hsx--cream hsx-pad" id="hsx-reviews"><div class="hsx-wrap">'
               f'{head(r["eyebrow"], r["heading"], r["lead"]).replace("</div>", avg_html + "</div>", 1)}'
               f'<div class="hsx-revs" role="list">{"".join(revs)}</div>'
               f'<div class="hsx-cta" style="justify-content:center">{btn(r["cta"])}</div></div></section>')

    f = C.FAQ_HEAD
    qas = "".join(f'<details class="hsx-qa"{" open" if i == 0 else ""}><summary>{q}</summary><div class="hsx-qa__a">{a}</div></details>'
                  for i, (q, a) in enumerate(C.FAQS))
    faq = (f'<section class="hsx hsx--cream hsx-pad" id="hsx-faq"><div class="hsx-wrap"><div class="hsx-faq"><div class="hsx-faq__side">'
           f'<p class="hsx-eyebrow">{f["eyebrow"]}</p><h2 class="hsx-h2">{f["heading"]}</h2><p class="hsx-lead">{f["lead"]}</p>'
           f'<div class="hsx-media">{img_tag(f["image"], 900, "(min-width: 990px) 34vw, 100vw")}<span class="hsx-tag">{f["image_tag"]}</span></div></div>'
           f'<div>{qas}</div></div></div></section>')
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in C.FAQS]}

    sp = C.SUPPORT
    tel = re.sub(r"[^\d+]", "", C.SUPPORT_PHONE)
    support = (f'<section class="hsx hsx--paper hsx-pad"><div class="hsx-wrap"><div class="hsx-split"><div class="hsx-split__media">'
               f'<div class="hsx-media" style="aspect-ratio:16/11">{img_tag(sp["image"], 1600, "(min-width: 990px) 46vw, 100vw")}<span class="hsx-tag">{sp["image_tag"]}</span></div></div>'
               f'<div class="hsx-split__text"><p class="hsx-eyebrow">{sp["eyebrow"]}</p><h2 class="hsx-h2">{sp["heading"]}</h2><div class="hsx-body">{"".join(sp["body"])}</div>'
               f'<div class="hsx-help"><a class="hsx-help__card" href="mailto:{C.SUPPORT_EMAIL}"><span class="hsx-help__ico" aria-hidden="true">✉</span><span><span class="hsx-help__k">Email</span><span class="hsx-help__v">{C.SUPPORT_EMAIL}</span></span></a>'
               f'<a class="hsx-help__card" href="tel:{tel}"><span class="hsx-help__ico" aria-hidden="true">☎</span><span><span class="hsx-help__k">Phone</span><span class="hsx-help__v">{C.SUPPORT_PHONE}</span></span></a></div>'
               f'<div class="hsx-cta">{btn(sp["cta"])}</div>' + (f'<div class="hsx-legal">{sp["legal"]}</div>' if sp["legal"] else "") + '</div></div></div></section>')

    ft = C.FOOTER
    ft_ids = {"s09_why": "hsx-how", "s12_how_to": "hsx-steps", "s13_compare": "hsx-compare", "s16_reviews": "hsx-reviews",
              "s18_kit": "hsx-kit", "s22_faq": "hsx-faq"}
    ft_links = "".join(f'<li><a href="#{ft_ids[key]}">{e(lab)}</a></li>' for lab, key in ft["page_links"])
    ft_badges = "".join(f"<li>{e(b.strip())}</li>" for b in ft["badges"].split("|"))
    ft_help = "".join(f'<li><a href="{C.STORE}{path}">{e(lab)}</a></li>'
                      for lab, path in ft["help_links"] + (ft["policy_links"] if ft["show_policies"] else []))
    footer = (f'<footer class="hsx hsx-ftr"><div class="hsx-ftr__cta"><div class="hsx-wrap hsx-ftr__cta-in"><p class="hsx-ftr__cta-h">{ft["cta_heading"]}</p>'
              f'{btn(ft["cta"])}</div></div><div class="hsx-ftr__main"><div class="hsx-wrap"><div class="hsx-ftr__grid">'
              f'<div class="hsx-ftr__brand"><a class="hsx-ftr__logo" href="{C.STORE}" aria-label="Housueioae, home">{logo}</a>'
              f'<p class="hsx-ftr__tagline">{e(ft["tagline"])}</p><ul class="hsx-ftr__badges" role="list">{ft_badges}</ul></div>'
              f'<nav class="hsx-ftr__col" aria-label="On this page"><p class="hsx-ftr__h">On this page</p><ul role="list">{ft_links}</ul></nav>'
              f'<nav class="hsx-ftr__col" aria-label="Help"><p class="hsx-ftr__h">Help</p><ul role="list">{ft_help}</ul></nav>'
              f'<div class="hsx-ftr__col hsx-ftr__contact"><p class="hsx-ftr__h">{e(ft["contact_heading"])}</p><ul role="list">'
              f'<li><a href="mailto:{C.SUPPORT_EMAIL}">{C.SUPPORT_EMAIL}</a></li><li><a href="tel:{tel}">{C.SUPPORT_PHONE}</a></li></ul>'
              f'<p class="hsx-ftr__note">{e(ft["contact_note"])}</p><div class="hsx-ftr__legal">{C.FOOTER_COMPANY}</div></div></div>'
              f'<div class="hsx-ftr__bottom"><p class="hsx-ftr__copy">© 2026 Housueioae</p></div></div></div></footer>')

    sticky = (f'<div class="hx-sticky" data-hx-sticky aria-hidden="true"><div class="hx-sticky__in"><img src="{cdn("plinth", 120)}" alt="" width="48" height="48">'
              f'<div class="hx-sticky__txt"><strong>Pet Tooth Cleaning Spray</strong><span data-hx-sticky-label>3 Bottles · {money(v3["price"])}</span></div>'
              f'<a class="hsx-btn" data-hx-atc href="{C.PRODUCT_URL}?variant={v3["id"]}" tabindex="-1">Add to cart</a></div></div>')

    extra_css = """
:root{--font-heading-family:'Poppins',system-ui,-apple-system,'Segoe UI',sans-serif;--font-body-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif}
*{box-sizing:border-box}body{margin:0;background:#FFFCFA;color:#1A1A1A;font-family:var(--font-body-family)}
.visually-hidden{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.hx-hero{padding:0 0 40px}.hx-hero__grid{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
@media(min-width:990px){.hx-hero{padding:32px 0 64px}.hx-hero__grid{grid-template-columns:minmax(0,1.08fr) minmax(0,1fr);gap:56px;align-items:start}.hx-hero__media{position:sticky;top:24px}}
@media(max-width:749px){.hx-hero .hsx-gal{margin:0 -20px}.hx-hero .hsx-gal__thumbs{padding:0 20px}}
.hx-opts,.hx-buytype{border:0;margin:20px 0 0;padding:0;display:grid;gap:10px}
.hx-opts legend{font:800 12px/1 var(--font-body-family);letter-spacing:.16em;text-transform:uppercase;margin-bottom:12px;text-align:center;width:100%}
.hx-opt{position:relative;display:grid;grid-template-columns:auto 72px 1fr auto;gap:12px;align-items:center;padding:12px 14px;border:2px solid #E8DCC8;border-radius:16px;background:#fff;cursor:pointer}
.hx-opt input{accent-color:#1A1A1A;width:18px;height:18px;margin:0}
.hx-opt img{width:72px;height:72px;border-radius:12px;object-fit:cover;background:#FFF8E8}
.hx-opt:has(input:checked){border-color:#1A1A1A;background:#FFF1C9}
.hx-opt__label{display:block;font:700 16px/1.25 var(--font-heading-family)}.hx-opt__cap{display:block;font-size:13px;color:#5E574E;margin-top:3px}
.hx-opt__price{text-align:right}.hx-opt__price strong{display:block;font:700 18px/1.1 var(--font-heading-family)}.hx-opt__price s{font-size:13px;color:#5E574E}
.hx-opt__badge{position:absolute;top:-10px;right:14px;background:#E31C23;color:#fff;font:700 10px/1 var(--font-body-family);letter-spacing:.1em;text-transform:uppercase;padding:5px 8px;border-radius:999px}
.hx-bt{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;padding:14px;border:2px solid #E8DCC8;border-radius:16px;background:#fff;cursor:pointer}
.hx-bt input{accent-color:#1A1A1A;width:18px;height:18px;margin:0}.hx-bt small{display:block;color:#5E574E;font-size:13px;margin-top:2px}
.hx-bt:has(input:checked){border-color:#1A1A1A;background:#FFF1C9}.hx-bt__price{font:700 16px/1 var(--font-heading-family)}
.hx-atc{margin-top:16px;min-height:60px;font-size:17px}
.hx-acc{margin-top:10px}.hx-acc .hsx-qa summary{font-size:15px;padding:16px 2px}.hx-acc .hsx-qa__a{font-size:14.5px}
.hx-sticky{position:fixed;left:0;right:0;bottom:0;z-index:50;transform:translateY(110%);transition:transform .3s ease;background:rgba(255,252,250,.97);border-top:1px solid rgba(26,26,26,.1);box-shadow:0 -10px 30px -18px rgba(0,0,0,.35);padding:10px 14px calc(10px + env(safe-area-inset-bottom))}
.hx-sticky.is-on{transform:none}.hx-sticky__in{max-width:1220px;margin:0 auto;display:flex;align-items:center;gap:12px}
.hx-sticky img{border-radius:10px;object-fit:cover}.hx-sticky__txt{flex:1;min-width:0;font-size:13px;line-height:1.35}.hx-sticky__txt strong{display:block;font:700 14px/1.2 var(--font-heading-family);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hx-sticky .hsx-btn{min-height:48px;padding:0 22px;font-size:15px}
"""
    js = """
(function(){
  document.querySelectorAll('[data-hsx-gal]').forEach(function(gal){
    var track=gal.querySelector('[data-hsx-track]'),slides=gal.querySelectorAll('[data-hsx-slide]'),thumbs=gal.querySelectorAll('[data-hsx-thumb]'),cur=gal.querySelector('[data-hsx-current]'),idx=0;
    function go(i){idx=Math.max(0,Math.min(slides.length-1,i));track.scrollTo({left:slides[idx].offsetLeft-track.offsetLeft,behavior:'smooth'});}
    var card=gal.querySelector('[data-hsx-gcard]');
    if(card){try{if(sessionStorage.getItem('hsx-gcard-closed'))card.hidden=true;}catch(e){}
      card.querySelector('[data-hsx-gcard-close]').addEventListener('click',function(){card.hidden=true;try{sessionStorage.setItem('hsx-gcard-closed','1');}catch(e){}});}
    track.addEventListener('scroll',function(){var i=Math.round(track.scrollLeft/track.clientWidth);gal.setAttribute('data-at',i);if(i===idx&&cur.textContent==i+1)return;idx=i;cur.textContent=i+1;thumbs.forEach(function(t,n){t.setAttribute('aria-current',n===i?'true':'false');});},{passive:true});
    thumbs.forEach(function(t){t.addEventListener('click',function(){go(+t.getAttribute('data-hsx-thumb'));});});
    gal.querySelector('[data-hsx-prev]').addEventListener('click',function(){go(idx-1);});
    gal.querySelector('[data-hsx-next]').addEventListener('click',function(){go(idx+1);});
  });
  var URL_BASE='%s',SELLING_PLAN='%s',DISC=%s;
  function fmt(n){return '$'+n.toFixed(2);}
  function update(){
    var b=document.querySelector('input[name=hx-bundle]:checked'),t=document.querySelector('input[name=hx-type]:checked');
    var price=parseFloat(b.dataset.price),sub=t.value==='sub',pay=sub?price*(1-DISC):price;
    var href=URL_BASE+'?variant='+b.dataset.id+(sub&&SELLING_PLAN?'&selling_plan='+SELLING_PLAN:'');
    document.querySelectorAll('[data-hx-atc]').forEach(function(a){a.href=href;});
    document.querySelector('[data-hx-atc-price]').textContent=fmt(pay);
    document.querySelector('[data-once]').textContent=fmt(price);
    document.querySelector('[data-sub]').textContent=fmt(price*(1-DISC));
    var nb=+b.dataset.bottles,box=document.querySelector('[data-hsx-gifts]');
    function m2(x){return '$'+x.toFixed(2);}
    document.querySelectorAll('input[name=hx-bundle]').forEach(function(r){var c=r.closest('label').querySelector('.hx-opt__cap');var p=parseFloat(r.dataset.price)*(sub?(1-DISC):1)/(30*+r.dataset.bottles);c.textContent=c.textContent.replace(/\\$\\d+(\\.\\d+)?\\/day/,function(){return m2(p)+'/day';});});
    if(box){var n=0;box.querySelectorAll('[data-min]').forEach(function(li){var ok=nb>=+li.dataset.min;li.classList.toggle('is-on',ok);li.querySelector('[data-state]').textContent=ok?li.dataset.on:li.dataset.off;if(ok)n++;});
      box.querySelector('[data-hsx-gift-count]').textContent=n;}
    var lab=b.closest('label').querySelector('.hx-opt__label').textContent.split(' · ')[0];
    document.querySelector('[data-hx-sticky-label]').textContent=lab+' · '+fmt(pay)+(sub?' / delivery':'');
  }
  document.querySelectorAll('input[name=hx-bundle],input[name=hx-type]').forEach(function(i){i.addEventListener('change',update);});
  update();
  var sticky=document.querySelector('[data-hx-sticky]'),atc=document.querySelector('.hx-atc');
  if('IntersectionObserver' in window){new IntersectionObserver(function(en){var on=!en[0].isIntersecting&&en[0].boundingClientRect.top<0;sticky.classList.toggle('is-on',on);sticky.setAttribute('aria-hidden',on?'false':'true');sticky.querySelector('a').tabIndex=on?0:-1;}).observe(atc);}
  var ship=document.querySelector('[data-hsx-ship]');
  if(ship){var out=ship.querySelector('[data-hsx-eta]');function add(d,n){var x=new Date(d);while(n>0){x.setDate(x.getDate()+1);var w=x.getDay();if(w!==0&&w!==6)n--;}return x;}
    var f={month:'short',day:'numeric'};out.textContent='Order today for an estimated arrival between '+add(new Date(),+ship.dataset.min).toLocaleDateString(undefined,f)+' and '+add(new Date(),+ship.dataset.max).toLocaleDateString(undefined,f)+'.';}
})();
""" % (C.PRODUCT_URL, getattr(C, "SELLING_PLAN_ID", ""), C.SUB_DISCOUNT)

    title = "Housueioae Pet Tooth Cleaning Spray | Kissable Breath in 10 Seconds a Day"
    desc = ("A mint-fresh daily pet tooth cleaning spray with tea polyphenols and a Lactobacillus ferment. "
            "Lift, spray, praise: about 10 seconds a day, no brushing fight.")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{C.PRODUCT_URL}">
<meta property="og:type" content="product">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{cdn('home_pack', 1200)}">
<meta name="theme-color" content="#F5B400">
<link rel="preconnect" href="https://cdn.shopify.com" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Poppins:wght@700;800&display=swap" rel="stylesheet">
<style>{css}{extra_css}</style>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
</head>
<body>
{header}
<main>
{hero}
{ticker}
{story_html(C.PROBLEM, "image_left", "paper")}
{signs}
{story_html(C.ROOT_CAUSE, "image_right", "cream")}
{story_html(C.SOLUTION, "image_left", "paper", cta=C.SOLUTION["cta"])}
{mech}
{benefits_sec}
{before_after}
{goal}
{how}
{compare}
{story_html(C.EXPERTS, "image_left", "cream", sid="hsx-experts")}
{proof}
{docs}
{reviews}
{story_html(C.DREAM, "image_right", "ink", ratio="1 / 1", cta=C.DREAM["cta"], yellow=True)}
{kit}
{offer}
{guarantee}
{story_html(C.SCARCITY, "image_right", "paper", ratio="16 / 10", cta=C.SCARCITY["cta"])}
{faq}
{support}
</main>
{footer}
{sticky}
<script>{js}</script>
</body>
</html>
"""


# --------------------------------------------------------------------------- COPY.md
def strip(s):
    s = re.sub(r"<em>(.*?)</em>", r"\1", s)
    s = re.sub(r"<strong>(.*?)</strong>", r"**\1**", s)
    s = re.sub(r'<a href="([^"]+)">(.*?)</a>', r"\2", s)
    s = s.replace("<span>·</span>", "·").replace("</p><p>", "\n\n")
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def copy_md():
    L = ["# Housueioae Pet Tooth Cleaning Spray: sales page copy (v8, 23 sections + footer)",
         "", f"Live product (CTA URL): {C.PRODUCT_URL}", "",
         "Story order: problem → root problem → solution → why it works → benefits → proof you can see → how to use → "
         "us vs them → what experts say → formula facts → reviews → dream → gifts → offer → promise → FAQ → support.", ""]
    h = C.HERO
    L += ["## 1. Hero image", f"Gallery, in order: {', '.join(C.IMG[k] for k in C.GALLERY)}.", ""]
    L += ["## 2. Headline", "Star rating above the headline: shown automatically once the product has real reviews "
          "(reviews app metafields); hidden until then.", "", f"**{strip(h['headline'])}**", "", f"Eyebrow: {strip(h['eyebrow'])}", ""]
    L += ["## 3. Summary", h["summary"], ""]
    L += ["## 4. Key benefits"] + [f"- {strip(b)}" for b in h["benefits"]] + ["", strip(h["promise"]), ""]
    gc = C.HERO_CARD
    L += [f"Card on the first gallery slide (top-left, slide 1 only, closable): laurel [{gc['label'].replace('|', ' ')}] · "
          f"{strip(gc['text'])} · round icons: {', '.join(gc['icons'])} · link: {gc['link']} (section 14). "
          "No laurel strip in the buy box.", ""]
    L += ["## 5. Offer picker, free gifts and Subscribe & save (default)", f"Picker title: {C.OFFER_PICKER['headline']}", ""]
    for n, lab, cap in zip((1, 3, 5), C.OFFER_PICKER["labels"].split(", "), C.OFFER_PICKER["captions"].split(", ")):
        v = C.VARIANTS[n]
        sub = v["price"] * (1 - C.SUB_DISCOUNT)
        L.append(f"- **{lab}** (thumbnail {C.IMG['tier' + str(n)]}): {money(v['price'])} one-time (was {money(v['compare'])}) · "
                 f"{money(round(sub, 2))} with Subscribe & save · {cap}")
    g = C.GIFTS
    L += ["", f"Subscribe & save is {'ticked' if C.SUBSCRIBE_BY_DEFAULT else 'unticked'} when the page opens.", "",
          f"Gifts strip, \"{g['heading']}\" ({g['digital']}):"]
    L += [f"- **{name}**: free from {unlock} bottle{'s' if unlock > 1 else ''} (cover {C.IMG[key]})" for key, name, unlock in g["items"]]
    L += ["", "The subscription terms (what renews, how often, cancel anytime) are shown by the store's Subscribe & save widget "
          "next to the payment buttons.", "", "CTA: **Add to cart**", ""]
    L += ["Under the button:"] + [f"- {strip(a)}" for a in C.ASSURANCE] + [""]
    L += ["Accordions:"] + [f"- **{t}**: {strip(b)}" for t, b in C.ACCORDIONS] + ["", f"Ticker: {C.TICKER}", ""]

    def story_md(n, title, d, cta=None):
        out = [f"## {n}. {title}", f"_{strip(d['eyebrow'])}_", "", f"### {strip(d['heading'])}", ""]
        if d.get("lead"):
            out += [strip(d["lead"]), ""]
        out += [strip(p) + "\n" for p in d.get("body", [])]
        for p in d.get("points", []):
            src = f" ({p[2]}: {p[3]})" if len(p) > 2 else ""
            out.append(f"- **{strip(p[0])}**: {strip(p[1])}{src}")
        if d.get("points"):
            out.append("")
        if d.get("image"):
            out.append(f"Image: {C.IMG[d['image']]}" + (f" (sticker \"{d['image_tag']}\")" if d.get("image_tag") else ""))
        if cta:
            out.append(f"CTA: **{cta}**")
        return out + [""]

    L += story_md(6, "The problem", C.PROBLEM)
    sg = C.SIGNS
    L += [f"### Part of 6: {strip(sg['heading'])}", f"_{sg['eyebrow']}_", "", sg["lead"], ""]
    L += [f"- **{t}** [{sg['daily_label'] if kind == 'daily' else sg['vet_label']}]: {d} (photo: {C.IMG[k]})" for k, t, d, kind in sg["items"]]
    L += ["", strip(sg["callout"]), "", f"Source: {sg['source'][0]} ({sg['source'][1]})", f"CTA: **{sg['cta']}**", ""]
    L += story_md(7, "The root problem", C.ROOT_CAUSE)
    L += story_md(8, "The solution", C.SOLUTION, cta=C.SOLUTION["cta"])
    m = C.MECHANISM
    L += ["## 9. Why the solution works", f"_{m['eyebrow']}_", "", f"### {strip(m['heading'])}", "", m["lead"], ""]
    for i, (st, im) in enumerate(zip(m["steps"], m["step_images"]), start=1):
        src = f" ({st[2]}: {st[3]})" if len(st) > 2 else ""
        L.append(f"{i}. **{st[0]}**: {st[1]}{src} (photo: {C.IMG[im]})")
    L += ["", "What's in every spray:", ""]
    L += [f"- **{n}** ({r}): {t}" + (f" (photo: {C.IMG[im]})" if im else "") for r, n, t, k, im in m["ingredients"]]
    L += ["", f"Full ingredient list: {C.INGREDIENTS}", "", strip(m["callout"]), "", f"CTA: **{m['cta']}** · {m['cta_aside']}", ""]
    bn = C.BENEFITS
    L += ["## 10. Benefits", f"_{bn['eyebrow']}_", "", f"### {strip(bn['heading'])}", "", bn["lead"], ""]
    L += [f"- [{ic}] **{t}**: {d}" for ic, t, d in bn["items"]] + ["", f"CTA: **{bn['cta']}**", ""]
    ba = C.BEFORE_AFTER
    L += ["## 11. Before and after", f"_{ba['eyebrow']}_", "", f"### {strip(ba['heading'])}", "",
          f"- **{ba['before'][0]} · {ba['before'][1]}**: {ba['before'][2]} (image: {C.IMG['before']})",
          f"- **{ba['after'][0]} · {ba['after'][1]}**: {ba['after'][2]} (image: {C.IMG['after']})", "", f"CTA: **{ba['cta']}**", ""]
    gl = C.GOAL
    L += [f"### Part of 11: {strip(gl['heading'])}", f"_{gl['eyebrow']}_", "", gl["lead"], ""]
    L += [f"- {cap}: **{gl['before_label']}** {C.IMG[b]} → **{gl['after_label']}** {C.IMG[a]}" + (f" [{gl['chip']}]" if gl["chip"] else "") for b, a, cap in gl["pairs"]]
    L += ([""] + [strip(gl["disclosure"])] if gl["disclosure"] else []) + ["", f"CTA: **{gl['cta']}**", ""]
    st = C.STEPS
    L += ["## 12. How to use", f"_{st['eyebrow']}_", "", f"### {strip(st['heading'])}", "", st["lead"], ""]
    L += [f"{i}. **{t}** ({tm}): {d} (close-up: {C.IMG[img]})" for i, (img, tm, t, d) in enumerate(st["steps"], start=1)]
    L += ["", f"Tips: {st['tips'].replace(' | ', ' · ')}", f"CTA: **{st['cta']}**", ""]
    c = C.COMPARE
    L += ["## 13. Us vs them", f"_{c['eyebrow']}_", "", f"### {strip(c['heading'])}", "", c["lead"], "",
          "Our column comes first and stays in view on phones while the others scroll.", ""]
    order = [3, 0, 1, 2] if c["us_first"] else [0, 1, 2, 3]
    L += ["| | " + " | ".join(c["cols"][i] for i in order) + " |", "|" + "---|" * (len(c["cols"]) + 1)]
    L += ["| " + r[0] + " | " + " | ".join(r[1 + i] for i in order) + " |" for r in c["rows"]] + ["", strip(c["footnote"]), ""]
    L += story_md(14, "The authority: what experts say", C.EXPERTS)
    p = C.FACTS
    L += ["## 15. Formula facts", f"_{p['eyebrow']}_", "", f"### {strip(p['heading'])}", "", p["lead"], ""]
    L += [f"- **{k}**: {v}" for k, v in p["facts"]] + ["", f"Image: {C.IMG[p['image']]}", ""]
    dc = C.DOCS
    L += [f"### Part of 15: {strip(dc['heading'])}", f"_{dc['eyebrow']}_", "", strip(dc["lead"]), ""]
    L += [f"- **{d['name']}** " + (f"[{d['status']}] " if d["status"] else "") + f"{d['issuer']}. {d['scope']} {d['ref']}" + (f" · {d['dates']}" if d["dates"] else "") + f" (scan: {C.IMG[d['key']]})" for d in dc["items"]]
    L += ["", strip(dc["callout"]), ""]
    r = C.REVIEWS_HEAD
    L += ["## 16. Reviews (verbatim, each card names its platform and product)", f"_{r['eyebrow']}_", "", f"### {strip(r['heading'])}", "", r["lead"], ""]
    avg = sum(rv["stars"] for rv in C.REVIEWS) / len(C.REVIEWS)
    L += [f"Average badge: ★ {round_half_up(avg, 1)} {r['average_label'].replace('[count]', str(len(C.REVIEWS)))}", "",
          f"Every card has a photo labelled \"{r['photo_note']}\" on the image.", ""]
    for n, rv in enumerate(C.REVIEWS, start=1):
        L.append(f"- {'★' * rv['stars']}{'☆' * (5 - rv['stars'])} [{rv['chip']}] \"{rv['quote']}\": {rv['platform']} review of **{rv['product']}**, "
                 f"{rv['date']}. Source: {rv['source']} (photo: {C.IMG[f'rev{n:02d}']})")
    L += ["", f"CTA: **{r['cta']}**", ""]
    L += story_md(17, "The dream outcome", C.DREAM, cta=C.DREAM["cta"])
    k = C.KIT
    L += ["## 18. Free gifts (see OFFER.md)", f"_{k['eyebrow']}_", "", f"### {strip(k['heading'])}", "", k["lead"], ""]
    L += [f"- **{bn['name']}** [{bn['tier']}] {bn['solves']}: {bn['text']} (cover: {C.IMG[bn['key']]})" for bn in k["bonuses"]]
    L += ["", k["note"], f"CTA: **{k['cta']}**", ""]
    o = C.OFFER
    L += ["## 19. The offer", f"_{o['eyebrow']}_", "", f"### {strip(o['heading'])}", "", o["lead"], ""]
    for card in o["cards"]:
        v = C.VARIANTS[card["n"]]
        L.append(f"- **{card['title']}** {('[' + card['badge'] + '] ') if card['badge'] else ''}· {card['subtitle']} · {money(v['price'])} "
                 f"(was {money(v['compare'])}) · about {money(round(per_day(v), 2))}/day · {card['points'].replace(' | ', '; ')} · {card['bonus']} · button: {card['button']}")
    L += [""] + ([strip(o["subscription_line"]), ""] if o["subscription_line"] else [])
    L += (["Timeline: Order today → Ships in 1–3 business days → Arrives in about 10–20 business days (the page shows the estimated dates).", ""]
          if o["show_timeline"] else [])
    L += ([strip(o["urgency"]), ""] if o["urgency"] else [])
    gu = C.GUARANTEE
    L += ["## 20. Our promise (real policy)", f"Seal: {(gu.get('seal_number', '') + ' ' + gu['seal']).strip()}", f"_{gu['eyebrow']}_", "", f"### {strip(gu['heading'])}", ""]
    L += [strip(x) + "\n" for x in gu["body"]] + [f"- **{t}** {d}" for t, d in gu["points"]] + [""]
    L += story_md(21, "Why today", C.SCARCITY, cta=C.SCARCITY["cta"])
    f = C.FAQ_HEAD
    L += ["## 22. FAQs", f"_{f['eyebrow']}_", "", f"### {strip(f['heading'])}", "", f["lead"], ""]
    for q, a in C.FAQS:
        L += [f"**{q}**", strip(a), ""]
    sp = C.SUPPORT
    L += ["## 23. Customer service", f"_{sp['eyebrow']}_", "", f"### {strip(sp['heading'])}", "", strip("".join(sp["body"])), "",
          f"- Email: {C.SUPPORT_EMAIL}", f"- Phone: {C.SUPPORT_PHONE}"] + ([f"- {strip(sp['legal'])}"] if sp["legal"] else []) + ["", f"CTA: **{sp['cta']}**", ""]
    ft = C.FOOTER
    L += ["## Footer (sales page only)", f"Yellow band: **{strip(ft['cta_heading'])}** · button: **{ft['cta']}**", "",
          f"Tagline: {ft['tagline']}", f"Fact badges: {ft['badges'].replace(' | ', ' · ')}",
          "Columns: On this page (" + ", ".join(l for l, _ in ft["page_links"]) + "), Help (the store's footer menu and policy pages), "
          f"{ft['contact_heading']} ({C.SUPPORT_EMAIL}, {C.SUPPORT_PHONE}; {ft['contact_note']}). Company block: " + strip(C.FOOTER_COMPANY.replace(':<br/>', ': ').replace('<br/>', ' · ')) + ".",
          "Bottom row: © year and store name, payment icons.", ""]
    return "\n".join(L)


def main():
    tpl = template()
    with open(os.path.join(ROOT, "theme", "templates", "product.oral-care-spray.json"), "w", encoding="utf-8") as fh:
        json.dump(tpl, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "theme", "sections", "hsx-header-group.json"), "w", encoding="utf-8") as fh:
        json.dump(header_group(), fh, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "theme", "sections", "hsx-footer-group.json"), "w", encoding="utf-8") as fh:
        json.dump(footer_group(), fh, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "theme", "snippets", "hsx-logo.liquid"), "w", encoding="utf-8") as fh:
        fh.write(logo_snippet())
    with open(os.path.join(ROOT, "theme", "snippets", "hsx-logo-store.liquid"), "w", encoding="utf-8") as fh:
        fh.write(logo_snippet("housueioae-store-logo.svg"))
    with open(os.path.join(ROOT, "theme", "snippets", "hsx-icon.liquid"), "w", encoding="utf-8") as fh:
        fh.write(art.icon_snippet())
    with open(os.path.join(ROOT, "theme", "snippets", "hsx-laurel.liquid"), "w", encoding="utf-8") as fh:
        fh.write(laurel_snippet())
    with open(os.path.join(ROOT, "page", "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page_html())
    with open(os.path.join(ROOT, "COPY.md"), "w", encoding="utf-8") as fh:
        fh.write(copy_md())
    print("built: theme/templates/product.oral-care-spray.json, theme/sections/hsx-header-group.json, theme/sections/hsx-footer-group.json, theme/snippets/hsx-logo.liquid, theme/snippets/hsx-logo-store.liquid, theme/snippets/hsx-icon.liquid, theme/snippets/hsx-laurel.liquid, page/index.html, COPY.md")


if __name__ == "__main__":
    main()
