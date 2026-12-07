"""Checks for the Housueioae sales page (v4): structure, offer maths, gifts, compliance, carousel and deploy drift.

Run from the project folder:  python3 -m unittest discover -s tests -v
(stdlib only; pytest also collects these.)
"""
import hashlib
import html.parser
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))

import build  # noqa: E402
import content as C  # noqa: E402
import policies  # noqa: E402

TEMPLATE_PATH = os.path.join(ROOT, "theme", "templates", "product.oral-care-spray.json")
PAGE_PATH = os.path.join(ROOT, "page", "index.html")
COPY_PATH = os.path.join(ROOT, "COPY.md")
MANIFEST_PATH = os.path.join(ROOT, "theme", "DEPLOYED.json")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


TEMPLATE = json.loads(read(TEMPLATE_PATH))
PAGE = read(PAGE_PATH)
COPY = read(COPY_PATH)
SECTIONS = TEMPLATE["sections"]
MAIN = SECTIONS["main"]


def theme_text():
    """Every shopper-facing theme file we ship, as one string."""
    parts = [read(TEMPLATE_PATH)]
    for folder in ("sections", "blocks", "snippets"):
        d = os.path.join(ROOT, "theme", folder)
        for name in sorted(os.listdir(d)):
            parts.append(read(os.path.join(d, name)))
    return "\n".join(parts)


def all_outputs():
    return {"template+liquid": theme_text(), "page/index.html": PAGE, "COPY.md": COPY}


def strip_html(s):
    return re.sub(r"<[^>]+>", " ", s)


class BuildIsReproducible(unittest.TestCase):
    """The committed outputs must be exactly what build.py produces from content.py."""

    def test_template_matches_build(self):
        self.assertEqual(TEMPLATE, build.template())

    def test_page_matches_build(self):
        self.assertEqual(PAGE, build.page_html())

    def test_copy_matches_build(self):
        self.assertEqual(COPY, build.copy_md())


class SectionStructure(unittest.TestCase):
    """v4 story order: problem, root problem, solution, why it works, benefits, proof, how-to, us vs them,
    authority, facts, reviews, dream, gifts, offer, promise, FAQ, support. No disclaimer section."""

    # v8 adds three parts to existing sections: the signs (part of the problem), the goal photos (part of the
    # before/after) and the factory paperwork (part of the formula facts). COPY.md keeps 23 numbered sections.
    EXPECTED_ORDER = [
        "main", "ticker", "s06_problem", "s06_signs", "s07_root_cause", "s08_solution", "s09_why", "s10_benefits",
        "s11_before_after", "s11_goal", "s12_how_to", "s13_compare", "s14_experts", "s15_facts", "s15_docs",
        "s16_reviews", "s17_dream", "s18_kit", "s19_offer", "s20_promise", "s21_scarcity", "s22_faq", "s23_support",
    ]

    def test_section_order(self):
        self.assertEqual(TEMPLATE["order"], self.EXPECTED_ORDER)

    def test_every_section_in_order_exists_and_none_orphaned(self):
        self.assertEqual(set(TEMPLATE["order"]), set(SECTIONS))

    def test_block_order_matches_blocks(self):
        for key, sec in SECTIONS.items():
            with self.subTest(section=key):
                self.assertEqual(set(sec.get("block_order", [])), set(sec.get("blocks", {})))

    def test_copy_has_all_sections_in_order(self):
        nums = [int(n) for n in re.findall(r"^## (\d+)\. ", COPY, flags=re.M)]
        self.assertEqual(nums, list(range(1, 24)))

    def test_copy_follows_the_story_arc(self):
        titles = re.findall(r"^## \d+\. (.+)$", COPY, flags=re.M)
        arc = ["The problem", "The root problem", "The solution", "Why the solution works", "Benefits", "Before and after",
               "How to use", "Us vs them", "The authority: what experts say", "Formula facts", "Reviews"]
        pos = [next(i for i, t in enumerate(titles) if t.startswith(a)) for a in arc]
        self.assertEqual(pos, sorted(pos))

    def test_standalone_page_follows_the_same_order(self):
        markers = [C.PROBLEM["eyebrow"], 'id="hsx-signs"', C.ROOT_CAUSE["eyebrow"], "goes where the film builds", 'id="hsx-how"',
                   'class="hsx-bens"', 'class="hsx-ba"', 'id="hsx-goal"', 'id="hsx-steps"', "hsx-cmp", C.EXPERTS["eyebrow"],
                   C.FACTS["eyebrow"], 'id="hsx-docs"', 'id="hsx-reviews"', 'id="hsx-kit"', 'id="hsx-faq"']
        start = PAGE.index('class="hx-acc"')  # end of the hero (its gallery alt text names later sections)
        pos = [PAGE.index(m, start) for m in markers]
        self.assertEqual(pos, sorted(pos), list(zip(markers, pos)))

    def test_section_types_have_liquid_files(self):
        sec_dir = os.path.join(ROOT, "theme", "sections")
        for key, sec in SECTIONS.items():
            if sec["type"] == "hsx-main-product":
                continue  # generated on the theme by tools/make_main_product.sh
            with self.subTest(section=key):
                self.assertTrue(os.path.exists(os.path.join(sec_dir, sec["type"] + ".liquid")))


class HeroAndBuyBox(unittest.TestCase):
    def test_hero_blocks(self):
        self.assertEqual(MAIN["type"], "hsx-main-product")
        order = MAIN["block_order"]
        for needed in ("hsx_intro", "hsx_offer_picker", "hsx_buy_buttons", "hsx_assurance", "hsx_sticky_atc"):
            self.assertIn(needed, order)
        self.assertLess(order.index("hsx_offer_picker"), order.index("hsx_buy_buttons"))

    def test_no_duplicate_subscription_block(self):
        # The store's yx subscription widget renders inside buy buttons; a second native block duplicated it.
        self.assertNotIn("hsx_subscription", MAIN["blocks"])
        for b in MAIN["blocks"].values():
            self.assertNotIn("subscription", b["type"])

    def test_opens_on_subscribe_and_save(self):
        """The store's yx widget pre-ticks Subscribe & save (selling plan defaultOpen); we no longer untick it."""
        self.assertIs(C.SUBSCRIBE_BY_DEFAULT, True)
        self.assertIs(MAIN["settings"]["hsx_one_time_default"], False)
        snippet = read(os.path.join(ROOT, "theme", "snippets", "hsx-one-time-default.liquid"))
        self.assertIn("section.settings.hsx_one_time_default", snippet)  # still there as an opt-out switch
        recipe = read(os.path.join(ROOT, "tools", "make_main_product.sh"))
        line = next(l for l in recipe.splitlines() if "hsx_one_time_default" in l and "checkbox" in l)
        self.assertIn('\\"default\\": false', line)
        self.assertRegex(PAGE, r'<input type="radio" name="hx-type" value="sub" checked>')
        self.assertNotRegex(PAGE, r'<input type="radio" name="hx-type" value="once" checked>')

    def test_gallery_has_twelve_new_slides(self):
        # v8 re-rendered slide 1 (its top-left corner is left to the coded card); slides 2-12 are the v5 renders
        self.assertTrue(MAIN["settings"]["gallery_1"].startswith("shopify://shop_images/hsx-v8-slide-01-"))
        for i in range(2, 13):
            self.assertTrue(MAIN["settings"]["gallery_%d" % i].startswith("shopify://shop_images/hsx-v5-slide-%02d-" % i))
        self.assertRegex(read(os.path.join(ROOT, "theme", "snippets", "hsx-gallery.liquid")), r"\(1\.\.12\)")

    def test_picker_uses_tier_images(self):
        s = MAIN["blocks"]["hsx_offer_picker"]["settings"]
        self.assertEqual(s["breaks_displayed_images"], "custom")
        imgs = [u.strip().split("?")[0].rsplit("/", 1)[1] for u in s["breaks_custom_images"].split(",")]
        self.assertEqual(imgs, [C.IMG[k] for k in ("tier1", "tier3", "tier5")])
        for k in ("tier1", "tier3", "tier5"):
            self.assertIn(C.IMG[k], PAGE)

    def test_sticky_atc_without_fake_stars(self):
        s = MAIN["blocks"]["hsx_sticky_atc"]["settings"]
        self.assertFalse(s["desktop_rating_stars"])
        self.assertFalse(s["mobile_rating_stars"])

    def test_standalone_page_has_sticky_bar_and_viewport(self):
        self.assertIn('name="viewport"', PAGE)
        self.assertRegex(PAGE, r'class="[^"]*sticky')


GIFTS_LIQUID = read(os.path.join(ROOT, "theme", "blocks", "hsx-pdp-gifts.liquid"))


class GiftsStrip(unittest.TestCase):
    """The hero shows the free gifts under the picker; they unlock with the tier and match the captions."""

    def setUp(self):
        self.s = MAIN["blocks"]["hsx_gifts"]["settings"]

    def test_block_sits_between_picker_and_buy_buttons(self):
        order = MAIN["block_order"]
        self.assertEqual(MAIN["blocks"]["hsx_gifts"]["type"], "hsx-pdp-gifts")
        self.assertLess(order.index("hsx_offer_picker"), order.index("hsx_gifts"))
        self.assertLess(order.index("hsx_gifts"), order.index("hsx_buy_buttons"))
        self.assertIn('{ \\"type\\": \\"hsx-pdp-gifts\\" }', read(os.path.join(ROOT, "tools", "make_main_product.sh")))

    def test_gifts_match_content_and_unlock_by_tier(self):
        mins = [self.s["gift_%d_min" % i] for i in range(1, 5)]
        self.assertEqual(mins, [m for _k, _n, m in C.GIFTS["items"]])
        self.assertEqual([self.s["gift_%d_name" % i] for i in range(1, 5)], [n for _k, n, _m in C.GIFTS["items"]])
        captions = [c.strip() for c in C.OFFER_PICKER["captions"].split(",")]
        for n, cap in zip((1, 3, 5), captions):
            unlocked = sum(1 for m in mins if m <= n)
            with self.subTest(bottles=n):
                self.assertIn("%d free gift" % unlocked, cap)

    def test_gifts_are_the_real_bonus_covers(self):
        kit = [b["settings"]["image"] for b in SECTIONS["s18_kit"]["blocks"].values()]
        self.assertEqual([self.s["gift_%d_image" % i] for i in range(1, 5)], kit)

    def test_plan_and_no_duplicate_subscription_line(self):
        """v5: the dashed "Subscribe & save 20%: ..." line under the gifts is gone (owner's brief). The store's own
        Subscribe & save widget next to the buy buttons states the terms, so the block no longer repeats them."""
        self.assertEqual(self.s["selling_plan_id"], str(C.SELLING_PLAN_ID))
        self.assertEqual(self.s["bottles"], ",".join(str(v["bottles"]) for _n, v in sorted(C.VARIANTS.items())))
        self.assertNotIn("sub_on", self.s)
        self.assertNotIn("sub_off", self.s)
        gifts = read(os.path.join(ROOT, "theme", "blocks", "hsx-pdp-gifts.liquid"))
        for gone in ("data-hsx-subline", "hsx-gifts__sub", '"sub_on"', '"sub_off"'):
            self.assertNotIn(gone, gifts)
        self.assertNotIn("data-hsx-subline", PAGE)
        self.assertNotIn("hsx-gifts__sub", read(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css")))

    def test_prices_come_from_shopify(self):
        # The liquid reads variant.price and the selling-plan allocation; no price is typed into the block.
        self.assertIn("v.selling_plan_allocations", GIFTS_LIQUID)
        self.assertIn("a.selling_plan.id == plan_id", GIFTS_LIQUID)
        self.assertNotRegex(json.dumps(self.s), r"\$\d")

    def test_js_handles_both_states(self):
        self.assertIn('input[name="subscription_enabled"]', GIFTS_LIQUID)
        self.assertIn("quantity-break__caption", GIFTS_LIQUID)
        self.assertIn("(on ? d.s : d.p)", GIFTS_LIQUID)

    def test_standalone_page_has_the_strip(self):
        self.assertIn("data-hsx-gifts", PAGE)
        self.assertEqual(PAGE.count('class="hsx-gift is-on"'), 4)
        self.assertIn('data-bottles="5"', PAGE)


CSS = read(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css"))
OFFER_LIQUID = read(os.path.join(ROOT, "theme", "sections", "hsx-offer.liquid"))


class BuyNowFlow(unittest.TestCase):
    """The store's payment buttons (card, Apple Pay, PayPal from the yx app) are the buy buttons; no add-to-cart step."""

    def test_add_to_cart_hidden_only_when_payment_buttons_exist(self):
        # If the app's panel fails to load, Add to cart must still be there, or nobody can buy.
        self.assertIn(".hsx-pdp:has(#yx_checkout) .product-form__quantity-and-btn{display:none", CSS)
        for rule in re.findall(r"([^{}]*)\{[^}]*display:none", CSS):
            if "product-form__quantity-and-btn" in rule or "product-form__submit" in rule:
                self.assertIn(":has(#yx_checkout)", rule, rule)

    def test_card_button_is_the_branded_primary(self):
        card = re.search(r"\.hsx-pdp #yx_checkout\{([^}]*)\}", CSS).group(1)
        self.assertIn("background:var(--hsx-y)", card)
        self.assertIn("color:var(--hsx-ink)", card)
        self.assertIn("border:2px solid var(--hsx-ink)", card)

    def test_wallet_buttons_keep_their_brand_rules(self):
        # Apple Pay stays black (Apple's rules): only its corner radius changes.
        apple = re.findall(r"#btn-apple-pay\{([^}]*)\}", CSS)
        self.assertTrue(apple)
        for a in apple:
            self.assertNotIn("background", a)
        # PayPal uses its white style (allowed by PayPal), not gold next to our sunflower yellow; display stays the app's.
        paypal = re.search(r"\.hsx-pdp #yx_paypal_checkout\{([^}]*)\}", CSS).group(1)
        self.assertIn("background:#fff", paypal)
        self.assertNotIn("display", paypal)

    def test_sticky_bar_is_buy_now(self):
        s = MAIN["blocks"]["hsx_sticky_atc"]["settings"]
        self.assertEqual(s["button_label"], "Buy now")
        # The routine picker renders inside #variant-selects-<section>; Shrine's quantity-breaks div has no id,
        # so "scroll_#quantity-breaks-id" silently scrolls nowhere (found in the browser test, 2026-12-06).
        self.assertEqual(s["function"], "scroll_#variant-selects-id")

    def test_offer_cards_pick_the_routine_in_the_buy_box(self):
        offer = SECTIONS["s19_offer"]
        self.assertEqual(offer["settings"]["checkout_mode"], "pick")
        for b in offer["blocks"].values():
            self.assertFalse(b["settings"]["button_label"].lower().startswith("add"), b["settings"]["button_label"])
        self.assertIn("data-hsx-pick: v.option1", OFFER_LIQUID)
        # Progressive enhancement: no buy box, no payment buttons or no match means a normal add to cart.
        self.assertIn("if (!box || !pay || !pick) return;", OFFER_LIQUID)
        self.assertIn("if (!radio) return;", OFFER_LIQUID)
        self.assertLess(OFFER_LIQUID.index("if (!radio) return;"), OFFER_LIQUID.index("e.preventDefault();"))


class OfferMaths(unittest.TestCase):
    def test_variant_prices(self):
        self.assertEqual({n: (v["price"], v["compare"]) for n, v in C.VARIANTS.items()},
                         {1: (29.99, 37.49), 3: (59.98, 112.47), 5: (89.97, 187.45)})

    def test_bundle_prices_are_buy_x_get_y(self):
        unit = C.VARIANTS[1]["price"]
        self.assertAlmostEqual(C.VARIANTS[3]["price"], round(unit * 2, 2))  # buy 2 get 1
        self.assertAlmostEqual(C.VARIANTS[5]["price"], round(unit * 3, 2))  # buy 3 get 2
        compare = C.VARIANTS[1]["compare"]
        self.assertAlmostEqual(C.VARIANTS[3]["compare"], round(compare * 3, 2))
        self.assertAlmostEqual(C.VARIANTS[5]["compare"], round(compare * 5, 2))

    def test_per_day_captions(self):
        """Captions open on the Subscribe & save price per day (the page's default state)."""
        captions = [c.strip() for c in C.OFFER_PICKER["captions"].split(",")]
        for (n, v), cap in zip(sorted(C.VARIANTS.items()), captions):
            per_day = v["price"] * (1 - C.SUB_DISCOUNT) / (30 * n)
            self.assertIn("$%.2f/day" % per_day, cap)
        self.assertEqual([c.split(" · ")[1] for c in captions], ["$0.80/day", "$0.53/day", "$0.48/day"])
        self.assertEqual([c.split(" · ")[0] for c in captions], ["1 bottle", "3 bottles", "5 bottles"])

    def test_tier_labels_are_buy_x_get_y(self):
        """v5 brief: the hero picker reads Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free (gifts kept)."""
        self.assertEqual(C.OFFER_PICKER["labels"].split(", "), ["Buy 1", "Buy 2 + Get 1 Free", "Buy 3 + Get 2 Free"])
        self.assertNotIn(",", "".join(C.OFFER_PICKER["labels"].split(", ")))  # Shrine splits on commas
        self.assertEqual([c.split(" · ")[2] for c in C.OFFER_PICKER["captions"].split(", ")],
                         ["1 free gift", "3 free gifts", "4 free gifts"])
        self.assertIn("Buy 2 + Get 1 Free", PAGE)
        self.assertIn("Buy 3 + Get 2 Free", PAGE)

    def test_offer_cards(self):
        cards = [SECTIONS["s19_offer"]["blocks"][k]["settings"] for k in SECTIONS["s19_offer"]["block_order"]]
        self.assertEqual([c["bottles"] for c in cards], [1, 3, 5])
        self.assertEqual([c["variant_position"] for c in cards], [1, 2, 3])
        self.assertEqual(cards[1]["badge"], "3-month routine")
        self.assertTrue(cards[1]["featured"])
        self.assertEqual(cards[2]["badge"], "Best value")
        self.assertEqual([c["title"] for c in cards], ["Buy 1", "Buy 2, get 1 free", "Buy 3, get 2 free"])
        self.assertEqual([c["subtitle"].split(" · ")[0] for c in cards], ["1 bottle", "3 bottles", "5 bottles"])

    def test_prices_on_page_and_copy(self):
        for text in (PAGE, COPY):
            for amount in ("$29.99", "$59.98", "$89.97", "$37.49", "$112.47", "$187.45"):
                self.assertIn(amount, text)

    def test_subscription_terms(self):
        self.assertEqual(C.SUB_DISCOUNT, 0.20)
        for text in (PAGE, COPY):
            self.assertIn("20%", text)
            self.assertIn("every 30 days", text)
            self.assertIn("cancel anytime", text.lower())


class CallsToAction(unittest.TestCase):
    def test_at_least_four_ctas_in_theme(self):
        labels = []
        for sec in SECTIONS.values():
            if sec["settings"].get("cta_label"):
                labels.append(sec["settings"]["cta_label"])
            for b in sec.get("blocks", {}).values():
                if b["settings"].get("button_label"):
                    labels.append(b["settings"]["button_label"])
        self.assertGreaterEqual(len(labels), 4, labels)

    def test_standalone_ctas_point_to_the_product(self):
        self.assertGreaterEqual(PAGE.count(C.PRODUCT_URL), 1)
        self.assertEqual(C.PRODUCT_URL, "https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray")
        ctas = re.findall(r'<a [^>]*class="[^"]*hsx-btn[^"]*"', PAGE)
        self.assertGreaterEqual(len(ctas), 4)


class Reviews(unittest.TestCase):
    BLOCKS = [SECTIONS["s16_reviews"]["blocks"][k]["settings"] for k in SECTIONS["s16_reviews"]["block_order"]]

    def test_count(self):
        self.assertGreaterEqual(len(C.REVIEWS), 20)
        self.assertEqual(len(self.BLOCKS), len(C.REVIEWS))

    def test_every_review_is_labelled_with_its_real_source(self):
        for r, b in zip(C.REVIEWS, self.BLOCKS):
            with self.subTest(review=r["source"]):
                self.assertIn(r["platform"], ("Amazon", "Chewy"))
                host = "amazon.com" if r["platform"] == "Amazon" else "chewy.com"
                self.assertIn("://www." + host + "/", r["source"])
                self.assertNotIn("housueioae", r["product"].lower())
                self.assertIn(r["stars"], (1, 2, 3, 4, 5))
                self.assertEqual((b["product_name"], b["platform"], b["stars"], b["quote"]),
                                 (r["product"], r["platform"], r["stars"], r["quote"]))

    def test_quotes_are_word_for_word(self):
        """Each quote must be the original text, with omissions marked by an ellipsis and nothing else changed.

        Originals: research/review-sources.csv (exported from the persona VOC bank, accessed 2026-12-05).
        """
        import csv

        def norm(t):
            return re.sub(r"\s+", " ", t.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')).strip()

        with open(os.path.join(ROOT, "research", "review-sources.csv"), encoding="utf-8") as fh:
            sources = {int(r["page_review"]): r for r in csv.DictReader(fh)}
        self.assertEqual(len(sources), len(C.REVIEWS))
        for i, r in enumerate(C.REVIEWS, 1):
            src = sources[i]
            with self.subTest(review=i):
                self.assertEqual(src["source_link"], r["source"])
                self.assertEqual(int(src["stars"]), r["stars"])
                self.assertEqual(src["platform"], r["platform"])
                self.assertTrue(src["product"].startswith(r["product"]))
                original, pos = norm(src["original_text"]), 0
                for frag in (norm(f).strip(" .") for f in r["quote"].split("\u2026")):
                    if not frag:
                        continue
                    found = original.find(frag, pos)
                    self.assertGreaterEqual(found, 0, "not verbatim: %r" % frag)
                    pos = found + len(frag)

    def test_not_all_five_stars(self):
        # Real category reviews include the honest 3- and 4-star ones.
        self.assertLess(min(r["stars"] for r in C.REVIEWS), 5)

    def test_every_card_names_platform_and_product(self):
        """Each card says where the review is from and which product it is about, in the card itself."""
        liquid = read(os.path.join(ROOT, "theme", "sections", "hsx-reviews.liquid"))
        self.assertIn("{{ b.platform }} review of <strong>{{ b.product_name }}</strong>", liquid)
        for r in C.REVIEWS:
            with self.subTest(review=r["source"]):
                self.assertIn("%s review of <strong>%s</strong>" % (r["platform"], build.e(r["product"])), PAGE)
                self.assertIn("%s review of **%s**" % (r["platform"], r["product"]), COPY)

    def test_review_photos_are_back_and_marked_illustrative(self):
        """v5 brief: the photos are back on the review cards. They are not the reviewers' own pets, so every
        card carries an "Illustrative photo" chip and an alt text that starts the same way."""
        imgs = [b["image"] for b in self.BLOCKS]
        self.assertEqual(len(imgs), len(C.REVIEWS))
        self.assertEqual(len(set(imgs)), len(imgs))  # 20 different photos
        for i, (b, img) in enumerate(zip(self.BLOCKS, imgs), 1):
            with self.subTest(review=i):
                self.assertEqual(img, "shopify://shop_images/" + C.IMG["rev%02d" % i])
                self.assertEqual(b["photo_note"], "Illustrative photo")
                self.assertTrue(C.ALT["rev%02d" % i].startswith("Illustrative photo: "))
        cards = re.findall(r'<article class="hsx-rev".*?</article>', PAGE, flags=re.S)
        self.assertEqual(len(cards), len(C.REVIEWS))
        for c in cards:
            self.assertEqual(c.count("<img"), 1)
            self.assertIn('<span class="hsx-rev__pnote">Illustrative photo</span>', c)
        liquid = read(os.path.join(ROOT, "theme", "sections", "hsx-reviews.liquid"))
        self.assertIn("hsx-rev__pnote", liquid)
        self.assertIn('"id": "photo_note"', liquid)

    def test_average_is_the_real_mean_of_these_reviews(self):
        """The head shows the mean of the 20 category reviews, labelled as theirs, never as a product rating."""
        mean = sum(r["stars"] for r in C.REVIEWS) / len(C.REVIEWS)
        shown = build.round_half_up(mean, 1)
        self.assertEqual(shown, 4.7)
        s = SECTIONS["s16_reviews"]["settings"]
        self.assertTrue(s["show_average"])
        self.assertIn("[count]", s["average_label"])
        self.assertIn("Amazon & Chewy", s["average_label"])
        self.assertRegex(PAGE, r'class="hsx-revs-avg".*?<strong>4\.7</strong>.*?average across these 20 Amazon &amp; Chewy reviews')
        liquid = read(os.path.join(ROOT, "theme", "sections", "hsx-reviews.liquid"))
        self.assertIn("hsx_avg | round: 1", liquid)

    def test_quotes_verbatim_in_outputs(self):
        for r in C.REVIEWS:
            self.assertIn(r["quote"], COPY)
            self.assertIn(build.e(r["quote"]), PAGE)


class NoDisclaimers(unittest.TestCase):
    """v4 brief: remove every disclaimer. Honest facts stay as content (FAQ, policies, sources).

    v8: the signs, goal photos and paperwork carry their facts in full-size callouts (setting "callout" or
    "disclosure", styled like the mechanism callout), never as small-print notes."""

    # "Illustrative photo" left this list in v5: it is now the chip on each review photo (see Reviews).
    GONE = ["Illustrative scenes", "not reviews of Housueioae", "not Housueioae",
            "not an endorsement", "not reviews or endorsements", "Small print:", "not customer results"]

    def test_disclaimer_phrases_are_gone(self):
        for name, text in all_outputs().items():
            for phrase in self.GONE:
                with self.subTest(output=name, phrase=phrase):
                    self.assertNotIn(phrase.lower(), text.lower())

    def test_no_disclaimer_section_or_notes(self):
        self.assertNotIn("disclaimer", SECTIONS)
        self.assertNotIn('class="hsx hsx--paper hsx-disc"', PAGE)
        for key, sec in SECTIONS.items():
            if key == "s18_kit":
                continue  # "All gifts are digital PDFs and arrive by email" is delivery info, not a disclaimer
            with self.subTest(section=key):
                self.assertFalse(sec["settings"].get("note"), sec["settings"].get("note"))
        self.assertNotIn("honest_note", C.HERO)

    def test_image_stickers_are_brand_lines(self):
        tags = {k: s["settings"]["image_tag"] for k, s in SECTIONS.items() if s["settings"].get("image_tag")}
        self.assertTrue(tags)
        for k, t in tags.items():
            with self.subTest(section=k):
                self.assertNotIn("illustrative", t.lower())

    def test_honest_facts_kept_as_content(self):
        answers = dict(C.FAQS)
        self.assertIn("can't remove hard tartar", answers["Will it remove my dog's tartar?"])
        self.assertIn("No need to send the bottle back", PAGE)

    def test_every_page_image_has_alt(self):
        for tag in re.findall(r"<img\b[^>]*>", PAGE):
            self.assertRegex(tag, r'\balt="', tag[:120])


class FAQ(unittest.TestCase):
    def test_count(self):
        self.assertTrue(8 <= len(C.FAQS) <= 14, len(C.FAQS))
        self.assertEqual(len(SECTIONS["s22_faq"]["blocks"]), len(C.FAQS))
        self.assertIn("Is it xylitol-free?", dict(C.FAQS))

    def test_honest_tartar_and_brushing_answers(self):
        answers = dict(C.FAQS)
        self.assertTrue(answers["Will it remove my dog's tartar?"].startswith("<p>No"))
        self.assertTrue(answers["Does it replace brushing or a vet dental cleaning?"].startswith("<p>No"))


class BusinessFacts(unittest.TestCase):
    def test_contact_entity_and_policies(self):
        for text in (PAGE, COPY):
            self.assertIn("support@housueioae.com", text)
            self.assertIn("+1 (507) 650-6299", text)
            self.assertIn(C.COMPANY, text)  # in the footer: the owner's company block (JANNISTER, 2026-12-07)
            self.assertNotIn("CLOUDSAIL", text)  # the earlier entity, gone from the spray page and its footer
            self.assertIn("1–3 business days", text)
            self.assertIn("10–20 business days", text)
            self.assertIn(C.FREE_SHIPPING, text)
            self.assertIn(C.GUARANTEE_NAME, text.lower())
            self.assertNotIn("Change-of-mind returns", text)

    def test_company_details_only_in_the_footer(self):
        """v9 (owner): the company name and address leave the sales page's sections; the footer keeps them."""
        body = json.dumps(TEMPLATE["sections"], ensure_ascii=False)
        self.assertNotIn("CLOUDSAIL", body)
        self.assertNotIn("CHINA UNITED PLAZA", body)
        footer = json.loads(read(os.path.join(ROOT, "theme", "sections", "hsx-footer-group.json")))
        self.assertEqual(footer["sections"]["hsx_footer"]["settings"]["company"], C.FOOTER_COMPANY)
        self.assertIn(C.COMPANY, C.FOOTER_COMPANY)
        main = PAGE[:PAGE.index('class="hsx-ftr')]
        self.assertNotIn("CLOUDSAIL", main)
        self.assertNotIn("CHINA UNITED PLAZA", main)

    def test_store_footer_carries_the_owners_company_block(self):
        """The owner set the same company block on the store footer (sections/footer-group.json) on 2026-12-07."""
        store = json.loads(read(os.path.join(ROOT, "theme", "sections", "footer-group.json")))
        self.assertEqual(store["sections"]["hss_footer"]["settings"]["company"], C.FOOTER_COMPANY)
        manifest = json.loads(read(MANIFEST_PATH))
        self.assertIn("sections/footer-group.json", manifest["owner_edits_on_live"]["files"])
        self.assertIn("sections/hsx-footer-group.json", manifest["owner_edits_on_live"]["files"])

    def test_page_and_store_policies_agree(self):
        """v9 (owner): free shipping on every order and a 90-day money-back guarantee with no return. The store's
        Refund Policy, Return Policy page and Shipping Policy page (build/policies.py) say the same."""
        refund, ship = policies.refund_policy(), policies.shipping_page()
        self.assertIn("%d-day money-back guarantee: %s" % (C.GUARANTEE_DAYS, policies.PRODUCT), refund)
        self.assertIn("within %d days of delivery" % C.GUARANTEE_DAYS, refund)
        self.assertIn("You don't need to send the product back", refund)
        self.assertIn("refund the full price you paid", refund)
        self.assertIn("each delivery has its own", refund)
        self.assertIn("Other products: change-of-mind purchases", refund)  # the other 7 keep the standard terms
        self.assertIn("Standard shipping is free on every order", ship)
        self.assertNotRegex(ship, r"\$5\.99|45\.98")
        for text in (C.GUARANTEE_TERMS, dict(C.FAQS)["What's the 90-day money-back guarantee?"], dict(C.ACCORDIONS)["90-day money-back guarantee"]):
            plain = strip_html(text)
            self.assertIn("within 90 days of delivery", plain)
            self.assertIn("refund the full price you paid", plain)
            self.assertRegex(plain, r"No need to send the bottle back|don't need to send the bottle back")
        # every N-day promise on the page is the policy's N
        for name, text in all_outputs().items():
            for n in re.findall(r"(\d+)[- ]?day (?:money|guarantee)", strip_html(text), flags=re.I):
                with self.subTest(output=name):
                    self.assertEqual(int(n), C.GUARANTEE_DAYS)

    def test_experts_section_is_sourced_education(self):
        """Authority comes from named, linked public sources, never from an endorsement."""
        s = SECTIONS["s14_experts"]
        links = [b["settings"].get("source_url", "") for b in s["blocks"].values()]
        self.assertEqual(sorted(links), sorted([C.SRC_AAHA_HOME, C.SRC_AVMA, C.SRC_VCA, C.SRC_AAHA_2019]))
        # v5 brief: the vet photo is back. It shows a checkup (the "keep your vet checkups" message), no named
        # person and no quote, so it reads as context, not an endorsement.
        self.assertEqual(s["settings"]["image"], "shopify://shop_images/" + C.IMG["vet"])
        self.assertEqual(C.IMG["vet"], "hsx-vet-exam.jpg")
        self.assertNotRegex(C.ALT["vet"].lower(), r"recommend|approv|endors|dr\.|dvm")
        for url in links:
            self.assertIn(url, PAGE)

    def test_root_cause_and_mechanism_cite_sources(self):
        root = [b["settings"].get("source_url", "") for b in SECTIONS["s07_root_cause"]["blocks"].values()]
        self.assertIn(C.SRC_AAHA_HOME, root)
        self.assertIn(C.SRC_VCA, root)
        steps = [b["settings"].get("source_url", "") for b in SECTIONS["s09_why"]["blocks"].values() if b["type"] == "step"]
        self.assertIn(C.SRC_LODHIA, steps)
        self.assertIn('class="hsx-src" href="%s"' % C.SRC_LODHIA, PAGE)

    def test_formula_facts_are_true_to_the_label(self):
        facts = dict(C.FACTS["facts"])
        inci = C.INGREDIENTS.lower()
        self.assertNotIn("xylitol", inci)
        self.assertNotIn("paraben", inci)
        self.assertNotIn("alcohol", inci)
        self.assertNotIn("ethanol", inci)
        self.assertIn("sodium benzoate", inci)
        self.assertIn("sodium benzoate", facts["Ethanol and parabens"].lower())
        self.assertIn(C.SRC_FDA_XYLITOL, PAGE)
        # glycerin and sorbitol carry calories, so no calorie claim anywhere
        for name, text in all_outputs().items():
            with self.subTest(output=name):
                self.assertNotRegex(text.lower(), r"zero[- ]calorie|no calories|calorie[- ]free")


class Compliance(unittest.TestCase):
    """Phrases that must never appear in anything a shopper can see."""

    BANNED = [
        (r"4\.\d\s*/\s*5|4\.\d (out of 5|stars)", "invented star rating"),
        (r"\b\d{1,3}(,\d{3})+\+?\s*(sold|customers|happy|reviews|orders)", "invented sales or review count"),
        (r"\b2,700\b", "brief's fake sold count"),
        (r"(vet|veterinarian)s?[- ]recommended|recommended by (vets|veterinarians)", "vet endorsement"),
        (r"\bDVM\b|\bDr\.\s", "named vet"),
        (r"\b(TODO|FIXME|TBD|lorem ipsum)\b", "builder note"),
        (r"\bZed\b", "builder name"),
        (r"\b0 orders\b", "store meta"),
        (r"trustpilot", "fake trust badge"),
        (r"made in (the )?(usa|us|uk|united)", "false origin"),
        (r"money[- ]?back|risk[- ]?free|\d+[- ]day guarantee", "money-back guarantee"),
        (r"million (customers|dogs|pets)|as seen (on|in)", "fake scale or press"),
        (r"\bonly \d+ left\b|\blow stock\b|selling out|people (are )?(viewing|watching)|\bhurry\b", "fake scarcity"),
        (r"countdown|offer ends|ends (tonight|today|in)", "fake countdown"),
        (r"verified (buyer|purchase|customer)", "implies Housueioae customers"),
        (r"clinically (proven|tested)|clinical (study|results|trial)", "unsupported clinical claim"),
        (r"\bdissolv", "dissolves tartar"),
        (r"\bdiagnos", "diagnose"),
        (r"\bcur(e|es|ed|ing)\b", "cure"),
        (r"\btreats? (bad breath|halitosis|gum|gingivitis|periodontal|disease|plaque|tartar)", "treat claim"),
        (r"\bprevents? ", "prevent claim"),
        (r"\b(eliminat|kills?\b|kills? \d+%|99\.9)", "absolute germ-kill claim"),
        (r"\b(best[- ]selling|bestseller)|(^|\s)#1\b", "unsupported superlative"),
        (r"free shipping", "unverified shipping promise"),
    ]

    # Exact sentences where a restricted word is used correctly (attributed or negated).
    ALLOWED = [
        "not intended to diagnose, treat, cure, or prevent any disease",
        "daily toothbrushing is the best way to help prevent plaque and tartar buildup",
        "not diagnosing anything",
    ]

    # v9: policy-backed phrases (build/policies.py writes the same terms into the store's policies)
    ALLOWED_RE = [r"\b90[- ]?day (money[- ]back )?guarantee", r"free shipping on every order",
                  r'"seal_number": "90", "seal_text": "Day money-back guarantee"']  # the seal: a big 90 over its text

    def scrub(self, text):
        text = strip_html(text)
        text = re.sub(r"\s+", " ", text)
        for phrase in self.ALLOWED:
            text = re.sub(re.escape(phrase), " ", text.replace("\u2019", "'"), flags=re.I)
        for pattern in self.ALLOWED_RE:
            text = re.sub(pattern, " ", text, flags=re.I)
        return text

    def test_no_banned_phrases(self):
        for name, raw in all_outputs().items():
            text = self.scrub(raw)
            for pattern, why in self.BANNED:
                with self.subTest(output=name, rule=why):
                    m = re.search(pattern, text, flags=re.I)
                    self.assertIsNone(m, "%s: ...%s..." % (why, text[max(0, m.start() - 60):m.end() + 60] if m else ""))

    def test_scanner_catches_known_violations(self):
        """Guards the guard: each sample must trip a rule, each allowed sentence must not."""
        samples = ["Rated 4.8/5 by owners", "2,700+ sold", "Recommended by veterinarians", "Dr. Smith, DVM",
                   "TODO fix", "Trustpilot", "Made in USA", "30-day money-back guarantee", "Only 3 left",
                   "Offer ends tonight", "Verified Buyer", "Clinically proven", "dissolves tartar",
                   "This spray cures bad breath", "treats gum disease", "prevents plaque", "kills 99.9% of germs",
                   "#1 vet pick", "Free shipping", "As seen on TV", "1 million customers", "Free shipping over $50",
                   "60-day money-back guarantee", "Risk-free trial"]
        for sample in samples:
            with self.subTest(sample=sample):
                text = self.scrub("<p>%s</p>" % sample)
                self.assertTrue(any(re.search(p, text, flags=re.I) for p, _ in self.BANNED))
        for sample in self.ALLOWED + ["Follow with a small treat.", "90-day money-back guarantee", "Free shipping on every order"]:
            with self.subTest(allowed=sample):
                text = self.scrub(sample)
                self.assertFalse(any(re.search(p, text, flags=re.I) for p, _ in self.BANNED))

    def test_honest_limits_are_stated(self):
        for text in (PAGE, COPY):
            plain = re.sub(r"\s+", " ", strip_html(text))
            self.assertIn("can't remove hard tartar", plain)
            self.assertIn("gold standard", plain)
            self.assertIn("not a replacement for brushing", plain)

    def test_mechanism_names(self):
        for text in (PAGE, COPY):
            plain = re.sub(r"\s+", " ", strip_html(text))
            self.assertIn("Tea + Ferment Daily Coat", plain.replace("\xa0", " ").replace("&nbsp;", " "))
            self.assertNotIn("oral-probiotic", plain.lower())  # it's a ferment lysate, not live probiotics
            self.assertIn("Daily Film Gap", plain)

    def test_brand_colours(self):
        css = read(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css"))
        for colour in ("#F5B400", "#F0A000", "#F8A800", "#E31C23", "#1A1A1A", "#FFF8E8", "#FFFCFA"):
            self.assertIn(colour, css)


class _Balance(html.parser.HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "path", "circle", "rect", "polyline", "line"}

    def __init__(self):
        super().__init__()
        self.stack, self.errors = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append("unexpected </%s> (open: %s)" % (tag, self.stack[-3:]))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


class StandaloneHtml(unittest.TestCase):
    def test_tags_balance(self):
        p = _Balance()
        p.feed(PAGE)
        p.close()
        self.assertEqual(p.errors, [])
        self.assertEqual(p.stack, [])

    def test_lang_and_title(self):
        self.assertRegex(PAGE, r"<html lang=\"en\"")
        self.assertRegex(PAGE, r"<title>[^<]+</title>")


SHRINE_SCHEMAS = json.loads(read(os.path.join(ROOT, "theme", "schemas", "shrine.json")))


def _liquid_schema(path):
    liquid = read(path)
    return json.loads(liquid.split("{% schema %}")[1].split("{% endschema %}")[0])


def _settings_by_id(schema):
    return {s["id"]: s for s in schema.get("settings", []) if "id" in s}


def section_schema(section_type):
    """Schema of a section: our own hsx-* from theme/sections, the generated hero from the Shrine snapshot."""
    if section_type in SHRINE_SCHEMAS["sections"]:
        return SHRINE_SCHEMAS["sections"][section_type]
    return _liquid_schema(os.path.join(ROOT, "theme", "sections", section_type + ".liquid"))


def block_settings(section_type, block_type):
    """Settings of a block: a theme block (blocks/<type>.liquid, ours or Shrine's) or a block defined in the section."""
    own = os.path.join(ROOT, "theme", "blocks", block_type + ".liquid")
    if os.path.exists(own):
        return _settings_by_id(_liquid_schema(own))
    if block_type in SHRINE_SCHEMAS["blocks"]:
        return _settings_by_id(SHRINE_SCHEMAS["blocks"][block_type])
    for b in section_schema(section_type).get("blocks", []):
        if b["type"] == block_type and "settings" in b:
            return _settings_by_id(b)
    raise KeyError(f"no schema for block {block_type!r} in section {section_type!r}")


def value_problems(settings, values):
    """What Shopify's template validation would refuse. An empty list means the values are accepted.

    Shopify rejects the whole template file (silently, through the Admin API's URL upsert) when any
    range value is off its step, so this mirrors that check: id exists, range min/max/step, select
    and radio options, checkbox type, colour format.
    """
    problems = []
    for key, value in values.items():
        spec = settings.get(key)
        if spec is None:
            problems.append(f"{key}: not in schema")
            continue
        kind = spec["type"]
        if kind == "range":
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                problems.append(f"{key}={value!r}: range needs a number")
                continue
            lo, hi, step = spec["min"], spec["max"], spec.get("step", 1)
            if not lo <= value <= hi:
                problems.append(f"{key}={value}: outside {lo}..{hi}")
            off = ((value - lo) / step) % 1
            if min(off, 1 - off) > 1e-9:
                valid = [round(lo + step * k, 6) for k in range(int((hi - lo) / step) + 1)]
                nearest = min(valid, key=lambda v: abs(v - value))
                problems.append(f"{key}={value}: not a step of {step} from {lo} (nearest valid: {nearest})")
        elif kind in ("select", "radio"):
            options = [str(o["value"] if isinstance(o, dict) else o) for o in spec.get("options", [])]
            if options and str(value) not in options:
                problems.append(f"{key}={value!r}: not one of {options}")
        elif kind == "checkbox":
            if not isinstance(value, bool):
                problems.append(f"{key}={value!r}: checkbox needs true/false")
        elif kind == "color":
            if value and not re.fullmatch(r"#[0-9A-Fa-f]{3}([0-9A-Fa-f]{3})?([0-9A-Fa-f]{2})?", str(value)):
                problems.append(f"{key}={value!r}: not a hex colour")
    return problems


class ThemeTemplate(unittest.TestCase):
    """Every value in the template must pass Shopify's own validation, or the whole file is refused."""

    def test_every_section_setting_is_valid(self):
        for key, sec in SECTIONS.items():
            with self.subTest(section=key):
                settings = _settings_by_id(section_schema(sec["type"]))
                self.assertEqual(value_problems(settings, sec.get("settings", {})), [])

    def test_every_block_setting_is_valid(self):
        for key, sec in SECTIONS.items():
            for bk, b in sec.get("blocks", {}).items():
                with self.subTest(section=key, block=bk):
                    settings = block_settings(sec["type"], b["type"])
                    self.assertEqual(value_problems(settings, b.get("settings", {})), [])

    def test_block_types_are_allowed_by_their_section(self):
        for key, sec in SECTIONS.items():
            allowed = {b["type"] for b in section_schema(sec["type"]).get("blocks", [])}
            for bk, b in sec.get("blocks", {}).items():
                with self.subTest(section=key, block=bk):
                    self.assertTrue(b["type"] in allowed or "@theme" in allowed, (b["type"], sorted(allowed)))

    def test_block_order_matches_blocks(self):
        for key, sec in SECTIONS.items():
            with self.subTest(section=key):
                self.assertEqual(sorted(sec.get("block_order", [])), sorted(sec.get("blocks", {})))
        self.assertEqual(sorted(TEMPLATE["order"]), sorted(SECTIONS))

    def test_schema_defaults_are_valid(self):
        """Defaults in our own sections and blocks must obey their own ranges too."""
        files = [os.path.join(ROOT, "theme", d, f) for d in ("sections", "blocks")
                 for f in sorted(os.listdir(os.path.join(ROOT, "theme", d))) if f.endswith(".liquid")]
        for path in files:
            schema = _liquid_schema(path)
            groups = [schema] + [b for b in schema.get("blocks", []) if "settings" in b]
            for g in groups:
                settings = _settings_by_id(g)
                defaults = {k: s["default"] for k, s in settings.items() if "default" in s}
                with self.subTest(file=os.path.basename(path), group=g.get("type", "section")):
                    self.assertEqual(value_problems(settings, defaults), [])

    def test_schema_option_labels_fit_shopify_limit(self):
        """Shopify refuses a section whose select/radio option label is over 50 characters."""
        for folder in ("sections", "blocks"):
            for name in sorted(n for n in os.listdir(os.path.join(ROOT, "theme", folder)) if n.endswith(".liquid")):
                schema = _liquid_schema(os.path.join(ROOT, "theme", folder, name))
                groups = [schema] + [b for b in schema.get("blocks", []) if "settings" in b]
                for g in groups:
                    for st in g.get("settings", []):
                        for opt in st.get("options", []):
                            with self.subTest(file=name, setting=st.get("id"), option=opt.get("value")):
                                self.assertLessEqual(len(opt.get("label", "")), 50, opt.get("label"))

    def test_validator_catches_what_shopify_refused(self):
        """The exact values Shopify refused on 2026-12-06 must fail here."""
        picker = SHRINE_SCHEMAS["blocks"]["product_product-variant-picker-block"]
        bad = value_problems(_settings_by_id(picker), {"breaks_image_width": 72, "margin_top": 22, "margin_bottom": 12})
        self.assertEqual(len(bad), 2, bad)  # 12 is a valid step of 3; 72 and 22 are not
        self.assertIn("nearest valid: 70", bad[0])
        buttons = SHRINE_SCHEMAS["blocks"]["product_buy-buttons"]
        self.assertEqual(len(value_problems(_settings_by_id(buttons), {"margin_top": 16, "margin_bottom": 14})), 2)
        self.assertEqual(value_problems(_settings_by_id(picker), {"breaks_style": "fancy"})[0][:18], "breaks_style='fanc")


# ---------------------------------------------------------------- carousel, kit, header, bonus delivery

import slides  # noqa: E402  (build/ is on sys.path)

BONUS_DIR = os.path.join(ROOT, "bonuses")
SNIPPET_PATH = os.path.join(BONUS_DIR, "order-confirmation-snippet.liquid")
HEADER_GROUP = json.loads(read(os.path.join(ROOT, "theme", "sections", "hsx-header-group.json")))
PDFS = ["housueioae-no-fight-spray-method.pdf", "housueioae-30-day-kiss-test-tracker.pdf",
        "housueioae-vet-visit-ready-card.pdf", "housueioae-reward-kitchen.pdf"]
SPRAY = 10453459697880
VARIANT_BOTTLES = {53304116379864: 1, 53319372898520: 3, 53319380173016: 5}


def slide_texts():
    """Visible text of each composed slide (no rendering, no photos needed)."""
    pages = slides.compose("/nonexistent", {"bottle": "/nonexistent/b.png", "carton": "/nonexistent/c.png"})
    out = []
    for doc in pages:
        body = doc.split("<body>", 1)[1]
        body = re.sub(r"<svg.*?</svg>", " ", body, flags=re.S)
        out.append(re.sub(r"\s+", " ", html.unescape(strip_html(body))).strip())
    return out


class Carousel(unittest.TestCase):
    """The 12 hero slides must sell on their own, in the page's story order, with no repeated image."""

    @classmethod
    def setUpClass(cls):
        cls.texts = slide_texts()  # compose() also asserts every review excerpt is verbatim

    def test_twelve_unique_slides_in_template(self):
        gallery = [MAIN["settings"]["gallery_%d" % i] for i in range(1, 13)]
        self.assertEqual(len(set(gallery)), 12)
        self.assertEqual(gallery, ["shopify://shop_images/" + C.IMG[f"slide{i}"] for i in range(1, 13)])
        self.assertEqual([n for n, _ in slides.SLIDES], [C.IMG[f"slide{i}"] for i in range(1, 13)])
        self.assertEqual(C.GALLERY, ["slide%d" % i for i in range(1, 13)])

    def test_every_slide_has_alt_text(self):
        for i in range(1, 13):
            with self.subTest(slide=i):
                self.assertGreater(len(C.ALT[f"slide{i}"]), 30)

    def test_story_arc(self):
        """Hook, problem, root problem, solution, why it works, benefits, how-to, before/after,
        us vs them, experts, reviews, offer: one slide each, in that order."""
        beats = ["10 seconds a day", "lean in for a kiss", "The root problem", "Meet the 10-second", "What's in every spray",
                 "What you'll actually notice", "Lift. Spray. Praise.", "From flinch to lean-in", "actually allow",
                 "What the experts say", "Why dog parents switch", "Pick your routine"]
        self.assertEqual(len(beats), len(self.texts))
        for i, (beat, text) in enumerate(zip(beats, self.texts), 1):
            with self.subTest(slide=i):
                self.assertIn(beat, text)

    def test_slides_pass_compliance_scan(self):
        scan = Compliance()
        for i, text in enumerate(self.texts, 1):
            plain = scan.scrub(text)
            for pattern, why in Compliance.BANNED:
                with self.subTest(slide=i, rule=why):
                    self.assertIsNone(re.search(pattern, plain, flags=re.I))
            for phrase in NoDisclaimers.GONE:
                with self.subTest(slide=i, phrase=phrase):
                    self.assertNotIn(phrase.lower(), text.lower())

    def test_review_slide_names_platform_and_product_on_every_card(self):
        t = self.texts[10]
        self.assertEqual(len(re.findall(r"(Amazon|Chewy) review of ", t)), 3)
        self.assertNotIn("review of Housueioae", t)

    def test_every_photo_used_once(self):
        """No repeated photo: the how-to close-ups and the before/after are all different scenes."""
        pages = slides.compose("/photos", {"bottle": "/nonexistent/b.png", "carton": "/nonexistent/c.png"})
        used = re.findall(r'src="file:///photos/([^"]+)"', "".join(pages))
        self.assertEqual(sorted(set(used)), sorted(slides.REQUIRED_PHOTOS))
        # v8: slide 1 lays its hero photo over a copy of itself (shifted down 30px to make room for the coded card),
        # so that one photo appears twice on the same slide; no photo is reused across slides.
        self.assertEqual({u for u in used if used.count(u) > 1}, {"n1b_hero_sun_fix.jpg"})
        self.assertEqual(re.findall(r'src="file:///photos/([^"]+)"', pages[0]), ["n1b_hero_sun_fix.jpg"] * 2)
        for p in ("v4_lift2.jpg", "v4_spray2_fix.jpg", "v4_reward.jpg", "v5_before_pinch.jpg", "v4_after.jpg"):
            self.assertIn(p, used)

    def test_offer_slide(self):
        t = self.texts[11]
        self.assertIn("Subscribe & save 20%", t)
        self.assertIn("cancel anytime", t.lower())
        self.assertIn("digital", t)
        for n in (1, 3, 5):
            sub = round(C.VARIANTS[n]["price"] * (1 - C.SUB_DISCOUNT), 2)
            self.assertIn("$%.2f" % sub, t)
        self.assertNotRegex(t, r"gifts?\W{0,3}\$|\bworth\b|\bvalued? at\b")  # no dollar value on any gift


class BonusKit(unittest.TestCase):
    """The Hormozi-style kit: real, deliverable, digital, no dollar values."""

    def test_four_bonuses_one_mystery(self):
        self.assertEqual(len(C.KIT["bonuses"]), 4)
        self.assertEqual([b["mystery"] for b in C.KIT["bonuses"]], [False, False, False, True])

    def test_no_dollar_values_on_bonuses(self):
        text = json.dumps(C.KIT, ensure_ascii=False) + " ".join(c["bonus"] for c in C.OFFER["cards"])
        self.assertNotRegex(text, r"\$\s?\d|\bworth\b|\bvalued? at\b")

    def test_mystery_bonus_is_labelled_digital(self):
        mystery = C.KIT["bonuses"][3]
        self.assertIn("digital", mystery["text"].lower())
        self.assertIn("digital", C.OFFER["cards"][2]["bonus"].lower())
        self.assertIn("digital", C.KIT["note"].lower())
        self.assertIn("by email", C.KIT["note"].lower())
        self.assertIn("Digital, sent by email", PAGE)

    def test_offer_cards_name_the_bonuses_by_tier(self):
        b1, b3, b5 = (c["bonus"] for c in C.OFFER["cards"])
        self.assertIn("No-Fight Spray Method", b1)
        self.assertIn("Kiss Test Tracker", b3)
        self.assertIn("Vet-Visit Ready Card", b3)
        self.assertIn("mystery gift", b5)

    def test_kit_section_in_template(self):
        kit = SECTIONS["s18_kit"]
        self.assertEqual(kit["type"], "hsx-kit")
        self.assertEqual(len(kit["block_order"]), 4)
        for b in kit["blocks"].values():
            self.assertTrue(b["settings"]["image"].startswith("shopify://shop_images/hsx-bonus-"))

    def test_guarantee_section_leads_with_the_90_days(self):
        """v9 (owner): the 14-Day Kiss Test idea is retired; the promise section leads with the 90-day guarantee."""
        self.assertNotIn("GUARANTEE_KISS_TEST", dir(C))
        self.assertNotIn("Kiss Test Guarantee", PAGE)
        sec = SECTIONS["s20_promise"]["settings"]
        self.assertEqual(sec["seal_number"], "90")
        first = SECTIONS["s20_promise"]["blocks"]["point_1"]["settings"]
        self.assertEqual(first["title"], "The 90-Day Money-Back Guarantee")
        self.assertIn("Keep the bottle", first["text"])
        self.assertIn('class="hsx-seal__num">90<', PAGE)
        self.assertIn("seal_number", read(os.path.join(ROOT, "theme", "sections", "hsx-guarantee.liquid")))

    def test_pdfs_and_covers_exist(self):
        for name in PDFS:
            with self.subTest(pdf=name):
                path = os.path.join(BONUS_DIR, name)
                self.assertTrue(os.path.exists(path))
                with open(path, "rb") as fh:
                    self.assertEqual(fh.read(5), b"%PDF-")
                self.assertTrue(os.path.exists(os.path.join(BONUS_DIR, "covers", name[:-4] + ".png")))
        self.assertTrue(os.path.exists(os.path.join(BONUS_DIR, "covers", "housueioae-mystery-bonus-sealed.png")))

    def test_pdfs_pass_compliance_scan(self):
        try:
            import pypdf
        except ImportError:
            self.skipTest("pypdf not installed")
        scan = Compliance()
        for name in PDFS:
            text = " ".join(p.extract_text() or "" for p in pypdf.PdfReader(os.path.join(BONUS_DIR, name)).pages)
            plain = scan.scrub(text)
            for pattern, why in Compliance.BANNED:
                with self.subTest(pdf=name, rule=why):
                    m = re.search(pattern, plain, flags=re.I)
                    self.assertIsNone(m, m and plain[max(0, m.start() - 60):m.end() + 60])
            if name in PDFS[:1] + PDFS[2:3]:  # the two guides that describe what the spray does
                with self.subTest(pdf=name, rule="tartar limit"):
                    self.assertRegex(re.sub(r"\s+", " ", text), r"(cannot|can[’']t) remove hard tartar")


class OrderEmailSnippet(unittest.TestCase):
    """bonuses/order-confirmation-snippet.liquid sends the right PDFs for what was bought."""

    @classmethod
    def setUpClass(cls):
        try:
            import liquid
        except ImportError:
            raise unittest.SkipTest("python-liquid not installed (pip install python-liquid)")
        cls.template = liquid.parse(read(SNIPPET_PATH))

    def render(self, lines):
        return self.template.render({"line_items": [{"product_id": p, "variant_id": v, "quantity": q} for p, v, q in lines]})

    def links(self, out):
        return [u.rsplit("/", 1)[1].split("?")[0] for u in re.findall(r'href="(https://cdn\.shopify\.com/[^"]+)"', out)]

    def test_tiers(self):
        one, three, five = 53304116379864, 53319372898520, 53319380173016
        cases = [
            ([(SPRAY, one, 1)], PDFS[:1]),
            ([(SPRAY, one, 2)], PDFS[:1]),
            ([(SPRAY, one, 3)], PDFS[:3]),           # 3 single bottles count as 3
            ([(SPRAY, three, 1)], PDFS[:3]),
            ([(SPRAY, three, 1), (SPRAY, one, 2)], PDFS),
            ([(SPRAY, five, 1)], PDFS),
            ([(SPRAY, 999, 1)], PDFS[:1]),           # an unknown variant counts as 1 bottle
        ]
        for lines, expected in cases:
            with self.subTest(lines=lines):
                self.assertEqual(self.links(self.render(lines)), expected)

    def test_silent_without_the_spray(self):
        self.assertEqual(self.render([(1, 2, 3)]).strip(), "")
        self.assertEqual(self.render([]).strip(), "")

    def test_variant_ids_match_the_store(self):
        src = read(SNIPPET_PATH)
        self.assertIn(str(SPRAY), src)
        for vid, bottles in VARIANT_BOTTLES.items():
            if bottles > 1:
                self.assertRegex(src, r"variant_id == %d -?%%\}\{%%-? assign hsx_per = %d " % (vid, bottles))
        self.assertEqual({v["id"]: v["bottles"] for v in C.VARIANTS.values()}, VARIANT_BOTTLES)

    def test_links_point_at_files_we_ship(self):
        names = self.links(self.render([(SPRAY, 53319380173016, 1)]))
        self.assertEqual(sorted(names), sorted(PDFS))
        for n in names:
            self.assertTrue(os.path.exists(os.path.join(BONUS_DIR, n)))

    def test_email_copy_is_honest(self):
        out = self.render([(SPRAY, 53319380173016, 1)])
        plain = Compliance().scrub(out)
        for pattern, why in Compliance.BANNED:
            with self.subTest(rule=why):
                self.assertIsNone(re.search(pattern, plain, flags=re.I))
        self.assertIn(C.SUPPORT_EMAIL, out)


class SalesHeader(unittest.TestCase):
    """The page runs on layout/hsx.liquid with its own header group, matching the sales-page brand."""

    def test_template_uses_hsx_layout(self):
        self.assertEqual(TEMPLATE.get("layout"), "hsx")
        recipe = os.path.join(ROOT, "tools", "make_hsx_layout.sh")
        self.assertTrue(os.access(recipe, os.X_OK))
        self.assertIn("hsx-header-group", read(recipe))

    def test_header_group_shape(self):
        self.assertEqual(HEADER_GROUP["type"], "header")
        self.assertEqual(HEADER_GROUP["order"], list(HEADER_GROUP["sections"]))
        sec = HEADER_GROUP["sections"]["hsx_header"]
        self.assertEqual(sec["type"], "hsx-header")
        schema = _liquid_schema(os.path.join(ROOT, "theme", "sections", "hsx-header.liquid"))
        self.assertEqual(value_problems(_settings_by_id(schema), sec["settings"]), [])

    def test_nav_links_point_at_template_sections(self):
        sec = HEADER_GROUP["sections"]["hsx_header"]
        targets = [sec["blocks"][k]["settings"]["target"] for k in sec["block_order"]]
        self.assertEqual(targets, [t for _, t in C.HEADER["nav"]])
        for t in targets:
            self.assertIn(t, SECTIONS)

    def test_header_keeps_cart_drawer_hooks(self):
        """The theme's CartDrawer looks for these; without them it throws on every page load."""
        liquid = read(os.path.join(ROOT, "theme", "sections", "hsx-header.liquid"))
        self.assertIn('id="cart-icon-bubble"', liquid)
        self.assertIn("header__icons", liquid)
        self.assertIn("data-modal=", liquid)

    def test_logo_snippet_is_decorative_svg(self):
        logo = read(os.path.join(ROOT, "theme", "snippets", "hsx-logo.liquid"))
        self.assertIn('class="hsx-logo"', logo)
        self.assertIn('aria-hidden="true"', logo)
        self.assertNotIn("<title>", logo)


class MechanismSection(unittest.TestCase):
    def test_five_steps_and_four_illustrated_ingredients(self):
        blocks = SECTIONS["s09_why"]["blocks"].values()
        steps = [b for b in blocks if b["type"] == "step"]
        ingredients = [b for b in blocks if b["type"] == "ingredient"]
        self.assertEqual(len(steps), 5)
        self.assertEqual(len(ingredients), 4)
        for b in ingredients:  # v5 brief: real photos, not illustrations
            self.assertTrue(b["settings"]["image"].startswith("shopify://shop_images/hsx-v5-ing-"))
        for i, b in enumerate(steps, 1):  # v5 brief: a photo on each of the 5 science steps
            self.assertEqual(b["settings"]["image"], "shopify://shop_images/" + C.IMG["mstep%d" % i])
        self.assertEqual(len({b["settings"]["image"] for b in steps}), 5)
        liquid = read(os.path.join(ROOT, "theme", "sections", "hsx-mechanism.liquid"))
        self.assertIn("hsx-mstep__img", liquid)
        self.assertIn('"type": "image_picker", "id": "image"', liquid)
        self.assertEqual(PAGE.count('class="hsx-mstep__img"'), 5)

    def test_named_mechanism(self):
        for text in (PAGE, COPY):
            plain = re.sub(r"\s+", " ", strip_html(text))
            self.assertIn("Daily Film Gap", plain)
            self.assertIn("Tea + Ferment Daily Coat", plain)


import art  # noqa: E402


class BenefitsAndIcons(unittest.TestCase):
    def test_benefits_section(self):
        sec = SECTIONS["s10_benefits"]
        self.assertEqual(sec["type"], "hsx-benefits")
        icons = [sec["blocks"][k]["settings"]["icon"] for k in sec["block_order"]]
        self.assertEqual(icons, [ic for ic, _t, _d in C.BENEFITS["items"]])
        self.assertEqual(len(set(icons)), 6)

    def test_icon_snippet_is_generated_and_complete(self):
        snippet = read(os.path.join(ROOT, "theme", "snippets", "hsx-icon.liquid"))
        self.assertEqual(snippet, art.icon_snippet())
        schema = _liquid_schema(os.path.join(ROOT, "theme", "sections", "hsx-benefits.liquid"))
        options = {o["value"] for o in schema["blocks"][0]["settings"][0]["options"]}
        self.assertEqual(options, set(art.ICONS))
        for name in art.ICONS:
            self.assertIn("when '%s'" % name, snippet)

    def test_illustrations_are_svg_brand_art(self):
        for name in ("tea", "ferment", "mint", "glycerin"):
            svg = art.INGREDIENT_ART[name]()
            self.assertTrue(svg.startswith("<svg"))
            self.assertIn(art.INK, svg)


class V5Brief(unittest.TestCase):
    """The owner's v5 brief, implemented honestly (see CLAIMS-CHECKLIST "v5 brief: what was asked, what shipped")."""

    FOOTER_GROUP = json.loads(read(os.path.join(ROOT, "theme", "sections", "hsx-footer-group.json")))
    FOOTER_LIQUID = read(os.path.join(ROOT, "theme", "sections", "hsx-footer.liquid"))
    INTRO_LIQUID = read(os.path.join(ROOT, "theme", "blocks", "hsx-pdp-intro.liquid"))
    RATING = read(os.path.join(ROOT, "theme", "snippets", "hsx-rating.liquid"))
    LAUREL = read(os.path.join(ROOT, "theme", "snippets", "hsx-laurel.liquid"))
    COMPARE = read(os.path.join(ROOT, "theme", "sections", "hsx-compare.liquid"))
    TICKER_LIQUID = read(os.path.join(ROOT, "theme", "sections", "hsx-ticker.liquid"))
    CSS = read(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css"))
    # words a laurel or badge must never carry: the brand holds no endorsement, award or certification
    ENDORSEMENT = r"recommend|approv|endors|certif|clinic|award|#\s*1|number one|doctor|\bdvm\b|trusted|as seen|choice"

    def intro(self):
        return next(b for b in MAIN["blocks"].values() if b["type"] == "hsx-pdp-intro")["settings"]

    # ---- footer that matches the brand
    def test_footer_group_is_the_brand_footer(self):
        g = self.FOOTER_GROUP
        self.assertEqual(g["type"], "footer")
        self.assertEqual(g["order"], ["hsx_footer"])
        sec = g["sections"]["hsx_footer"]
        self.assertEqual(sec["type"], "hsx-footer")
        schema = _liquid_schema(os.path.join(ROOT, "theme", "sections", "hsx-footer.liquid"))
        self.assertEqual(value_problems(_settings_by_id(schema), sec["settings"]), [])
        self.assertEqual(schema["enabled_on"], {"groups": ["footer"]})
        self.assertEqual((sec["settings"]["email"], sec["settings"]["phone"]), (C.SUPPORT_EMAIL, C.SUPPORT_PHONE))
        self.assertIn(C.COMPANY, sec["settings"]["company"])
        self.assertEqual(sec["settings"]["cta_link"], "#hsx-buy")

    def test_footer_links_jump_to_real_sections(self):
        sec = self.FOOTER_GROUP["sections"]["hsx_footer"]
        targets = [sec["blocks"][k]["settings"]["target"] for k in sec["block_order"]]
        self.assertEqual(targets, [t for _, t in C.FOOTER["page_links"]])
        for t in targets:
            self.assertIn(t, SECTIONS)
        self.assertIn("data-hsx-jump", self.FOOTER_LIQUID)
        # a link whose section was removed in the editor is hidden instead of scrolling nowhere
        self.assertIn("a.parentNode.hidden = true", self.FOOTER_LIQUID)

    def test_footer_uses_the_stores_real_menu_policies_and_payments(self):
        for hook in ("linklists[s.menu].links", "shop.policies", "shop.enabled_payment_types", "payment_type_svg_tag",
                     "render 'hsx-logo'"):
            self.assertIn(hook, self.FOOTER_LIQUID)
        self.assertNotRegex(self.FOOTER_LIQUID.lower(), r"trustpilot|made in usa|money-back|guarantee")
        # v6 turned shop.policies off (the Customer Care menu already links the policy pages); the owner turned it
        # back on in the live editor on 2026-12-07, so the repo keeps the owner's choice.
        self.assertTrue(self.FOOTER_GROUP["sections"]["hsx_footer"]["settings"]["show_policies"])
        self.assertEqual(C.FOOTER["help_menu"], "footer")
        nav = re.search(r'<nav class="hsx-ftr__col" aria-label="Help">(.*?)</nav>', PAGE, flags=re.S).group(1)
        titles = [strip_html(x) for x in re.findall(r"<a [^>]*>(.*?)</a>", nav)]
        self.assertEqual(titles, [t for t, _ in C.FOOTER["help_links"] + C.FOOTER["policy_links"]])
        self.assertEqual(len(set(titles)), len(titles))

    def test_layout_recipe_swaps_both_groups(self):
        recipe = read(os.path.join(ROOT, "tools", "make_hsx_layout.sh"))
        self.assertIn("{% sections 'hsx-footer-group' %}", recipe)
        self.assertIn("{% sections 'hsx-header-group' %}", recipe)

    def test_footer_on_the_mobile_sticky_bar_page_is_padded(self):
        self.assertRegex(self.CSS, r"\.hsx-ftr[^{]*\{[^}]*padding-bottom:\s*96px")

    def test_standalone_footer(self):
        self.assertIn('<footer class="hsx hsx-ftr">', PAGE)
        self.assertNotIn('class="hx-foot"', PAGE)
        nav = re.search(r'<nav class="hsx-ftr__col" aria-label="On this page">(.*?)</nav>', PAGE, flags=re.S).group(1)
        hrefs = re.findall(r'href="#([^"]+)"', nav)
        self.assertEqual(len(hrefs), len(C.FOOTER["page_links"]))
        for h in hrefs:
            self.assertIn('id="%s"' % h, PAGE)

    # ---- stars before the title, only from real ratings
    def test_rating_shows_only_real_store_ratings(self):
        self.assertIn("product.metafields.reviews.rating.value", self.RATING)
        self.assertIn("product.metafields.reviews.rating_count.value", self.RATING)
        self.assertRegex(self.RATING, r"if hsx_r != blank and hsx_c > 0")
        self.assertEqual(set(re.findall(r"\d\.\d", self.RATING)), {"1.0"})  # only the float cast, no hardcoded score
        self.assertTrue(self.intro()["show_rating"])
        i_rating, i_eyebrow = self.INTRO_LIQUID.index("render 'hsx-rating'"), self.INTRO_LIQUID.index("s.eyebrow")
        self.assertLess(i_rating, i_eyebrow)  # stars sit before the title
        visible = strip_html(re.sub(r"<svg.*?</svg>", " ", PAGE, flags=re.S))
        self.assertNotRegex(visible, r"\b4\.8\b|2,700|\d,\d{3}\+ (sold|happy|customers)")
        # v9: the owner's reference layout ("4.9 (8.3k reviews)" + round photos), fed only by the reviews app
        self.assertIn("hsx_short", self.RATING)
        self.assertIn("avatar_", self.RATING)
        self.assertLess(self.RATING.index("if hsx_r != blank and hsx_c > 0"), self.RATING.index("avatars[hsx_key]"))
        self.assertIn("avatars: s", self.INTRO_LIQUID)
        self.assertNotIn("8.3k", self.RATING + self.INTRO_LIQUID)
        self.assertNotRegex(PAGE, r'class="[^"]*hsx-rating')  # 0 reviews today, so no row at all

    # ---- laurel instead of a clinical badge (v8: on the slides only; the buy box has the coded card instead)
    def test_laurel_states_a_label_fact_not_an_endorsement(self):
        it = self.intro()
        for text in (it["card_label"], strip_html(it["card_text"]), it["card_link_label"], slides.BADGE, C.TICKER):
            with self.subTest(text=text):
                self.assertNotRegex(text.lower(), self.ENDORSEMENT)
        self.assertEqual(slides.BADGE, "Xylitol-free|formula")
        self.assertIn("xylitol", COPY.lower())
        for k in ("laurel_badge", "laurel_text", "laurel_link_label", "laurel_target"):
            self.assertNotIn(k, it)  # owner, v8: no "Xylitol-free formula" strip in the right-hand column
        self.assertNotIn('class="hsx-proofstrip"', PAGE)  # the CSS stays for the v7 pages' laurel strips
        self.assertEqual(it["card_target"], "s14_experts")
        self.assertIn(it["card_target"], SECTIONS)
        self.assertIn("never for an award, a ranking or an endorsement", self.LAUREL)
        self.assertIn('href="#hsx-experts"', PAGE)
        self.assertIn('id="hsx-experts"', PAGE)

    def test_slides_carry_the_laurel_not_the_logo(self):
        pages = slides.compose("/x", {"bottle": "/b.png", "carton": "/c.png"})
        with_badge = [i for i, d in enumerate(pages, 1) if 'class="laurel"' in d]
        # slide 2 never had a logo; v8: slide 1's corner belongs to the coded card on the page
        self.assertEqual(with_badge, list(range(3, 13)))
        for d in pages:
            self.assertNotIn('class="logo"', d)
            self.assertNotIn('class="mark"', d)
            self.assertNotIn("housueioae-logo", d)

    def test_offer_slide_uses_the_picker_labels(self):
        t = slide_texts()[11]
        for label in ("Buy 1", "Buy 2", "+ Get 1 Free", "Buy 3", "+ Get 2 Free", "3-MONTH ROUTINE", "BEST VALUE"):
            self.assertIn(label, t)
        self.assertNotIn("FREE BOTTLE", t)

    # ---- us vs them: ours first, also on mobile
    def test_compare_puts_ours_first(self):
        s = SECTIONS["s13_compare"]["settings"]
        self.assertTrue(s["us_first"])
        self.assertEqual(s["col_4_image"], "shopify://shop_images/" + C.IMG["pack"])
        self.assertIn("'4,1,2,3'", self.COMPARE)
        # mobile: our column sticks next to the row labels while the others scroll
        self.assertRegex(self.CSS, r"\.hsx-cmp--us-first \.is-us\{[^}]*position:sticky[^}]*left:116px")
        head = re.search(r'<section[^>]*id="hsx-compare".*?<thead>(.*?)</thead>', PAGE, flags=re.S).group(1)
        ths = re.findall(r"<th[^>]*>(.*?)</th>", head, flags=re.S)
        self.assertIn("Housueioae", strip_html(ths[1]))

    # ---- ticker: bigger, no association or magazine logos
    def test_ticker_is_large_and_logo_free(self):
        """v9: the band can show "featured on" logos (owner's brief, logos to come). Until real features are added
        as logo blocks, it stays the text ticker, and no logo or press line ships with the page."""
        self.assertEqual(SECTIONS["ticker"]["settings"]["size"], "large")
        self.assertIn("Vet associations: daily care counts", C.TICKER)
        self.assertFalse(SECTIONS["ticker"].get("blocks"))
        self.assertNotRegex(C.TICKER.lower(), r"as seen|featured in|magazine|award")
        self.assertIn('"type": "logo"', self.TICKER_LIQUID)
        self.assertIn('"id": "link"', self.TICKER_LIQUID)
        self.assertIn("Only outlets that have actually featured Housueioae", self.TICKER_LIQUID)
        self.assertIn("section.blocks.size > 0", self.TICKER_LIQUID)
        self.assertNotRegex(PAGE, r'class="[^"]*hsx-feat')

    # ---- photos
    def test_before_photo_pinches_her_nose(self):
        self.assertEqual(C.IMG["before"], "hsx-v5-before-pinch.jpg")
        self.assertIn("pinching her nose", C.ALT["before"])

    def test_faq_photo_is_a_dog(self):
        self.assertEqual(SECTIONS["s22_faq"]["settings"]["image"], "shopify://shop_images/" + C.IMG["faq_dog"])
        self.assertNotRegex(C.ALT["faq_dog"].lower(), r"\bcats?\b|kitten")
        self.assertRegex(C.ALT["faq_dog"].lower(), r"cavapoo|dog|puppy")

    def test_every_new_photo_has_alt_text(self):
        for k in ("before", "faq_dog", "vet", "pack", "ing_tea", "ing_ferment", "ing_mint", "ing_glycerin",
                  "mstep1", "mstep2", "mstep3", "mstep4", "mstep5"):
            with self.subTest(key=k):
                self.assertGreater(len(C.ALT[k]), 20)


class StandaloneBehaviour(unittest.TestCase):
    """Drive page/index.html in Chromium: subscription default, gifts unlock per tier, live per-day captions."""

    SCRIPT = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errors = [];
  p.on('pageerror', e => errors.push(String(e)));
  await p.route(/^https?:/, r => r.abort());
  await p.goto('file://' + process.argv[2]);
  const snap = () => p.evaluate(() => ({
    sub: document.querySelector('input[name=hx-type][value=sub]').checked,
    gifts: document.querySelector('[data-hsx-gift-count]').textContent,
    subline: !!document.querySelector('[data-hsx-subline]'),
    caps: [...document.querySelectorAll('.hx-opt__cap')].map(c => c.textContent),
    href: document.querySelector('[data-hx-atc]').getAttribute('href'),
  }));
  const out = { start: await snap() };
  out.layout = await p.evaluate(() => ({
    hscroll: document.documentElement.scrollWidth > window.innerWidth,
    ingr: [...document.querySelectorAll('.hsx-ingr__card--img')].map(c => {
      const r = c.getBoundingClientRect(), i = c.querySelector('.hsx-ingr__img').getBoundingClientRect(), b = c.querySelector('.hsx-ingr__body').getBoundingClientRect();
      return { imgW: Math.round(i.width), cardW: Math.round(r.width), overlap: Math.round(i.right - b.left), bodyOut: Math.round(b.right - r.right) };
    }),
  }));
  await p.check('input[name=hx-bundle][value="1"]'); out.one = await snap();
  await p.check('input[name=hx-bundle][value="5"]'); out.five = await snap();
  await p.check('input[name=hx-type][value=once]'); out.once = await snap();
  out.errors = errors;
  console.log(JSON.stringify(out));
  await b.close();
})();
"""

    @classmethod
    def setUpClass(cls):
        import shutil
        import subprocess
        import tempfile
        if not shutil.which("node"):
            raise unittest.SkipTest("node not installed")
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(cls.SCRIPT)
        try:
            res = subprocess.run(["node", fh.name, PAGE_PATH], capture_output=True, text=True, timeout=90)
        finally:
            os.unlink(fh.name)
        if res.returncode != 0:
            if "Cannot find module 'playwright'" in res.stderr:
                raise unittest.SkipTest("playwright not installed")
            raise AssertionError(res.stderr[-2000:])
        cls.r = json.loads(res.stdout.strip().splitlines()[-1])

    def test_no_script_errors(self):
        self.assertEqual(self.r["errors"], [])

    def test_opens_on_subscribe_and_save(self):
        st = self.r["start"]
        self.assertTrue(st["sub"])
        self.assertIn("selling_plan=%s" % C.SELLING_PLAN_ID, st["href"])
        self.assertFalse(st["subline"])  # v5: no duplicate subscription line under the gifts
        self.assertEqual([c.split(" · ")[1] for c in st["caps"]], ["$0.80/day", "$0.53/day", "$0.48/day"])

    def test_gifts_unlock_by_tier(self):
        self.assertEqual(self.r["one"]["gifts"], "1")
        self.assertIn("selling_plan=%s" % C.SELLING_PLAN_ID, self.r["one"]["href"])
        self.assertEqual(self.r["five"]["gifts"], "4")
        self.assertEqual(self.r["five"]["caps"][2].split(" · ")[1], "$0.48/day")

    def test_mobile_ingredient_cards_keep_text_visible(self):
        # Regression: at 390px the square illustration used to grow over the card and clip the text.
        lay = self.r["layout"]
        self.assertFalse(lay["hscroll"])
        self.assertEqual(len(lay["ingr"]), 4)
        for card in lay["ingr"]:
            self.assertLessEqual(card["imgW"], card["cardW"] * 0.4, card)
            self.assertLessEqual(card["overlap"], 1, card)
            self.assertLessEqual(card["bodyOut"], 1, card)

    def test_one_time_switches_prices_and_link(self):
        o = self.r["once"]
        self.assertFalse(o["sub"])
        self.assertNotIn("selling_plan", o["href"])
        self.assertEqual([c.split(" · ")[1] for c in o["caps"]], ["$1.00/day", "$0.67/day", "$0.60/day"])


# ---------------------------------------------------------------- v6: the brand on every store page

STORE_CSS = read(os.path.join(ROOT, "theme", "assets", "hsx-store.css"))
STORE_HEADER = read(os.path.join(ROOT, "theme", "sections", "hsx-store-header.liquid"))
STORE_FOOTER = read(os.path.join(ROOT, "theme", "sections", "hsx-store-footer.liquid"))
LINK_URL = read(os.path.join(ROOT, "theme", "snippets", "hsx-link-url.liquid"))
INDEX = json.loads(read(os.path.join(ROOT, "theme", "templates", "index.json")))
STORE_HEADER_GROUP = json.loads(read(os.path.join(ROOT, "theme", "sections", "header-group.json")))
STORE_FOOTER_GROUP = json.loads(read(os.path.join(ROOT, "theme", "sections", "footer-group.json")))
V6_EDITS = json.loads(read(os.path.join(ROOT, "build", "v6", "theme-edits.json")))
RANGES = ["odor-removal", "stain-removal", "hair-lint-removal", "mold-mildew-removal"]
V6_STORE_FILES = ["assets/hsx-store.css", "sections/hsx-store-header.liquid", "sections/hsx-store-footer.liquid",
                  "sections/hsx-collection-hero.liquid", "snippets/hsx-link-url.liquid", "snippets/hsx-logo-store.liquid"] + [
                  "sections/hsx-home-%s.liquid" % s for s in ("hero", "facts", "tasks", "products", "spotlight", "steps", "faq")]
OLD_PALETTE = ["#183f36", "#163f38", "#527365", "#50765e", "#6d388b", "#dd1d1d", "#FAF9F5", "#E9EEE3", "#243e37"]
# Global settings that layout/hsx.liquid turns into :root variables or reads in Liquid. v6 must not change them,
# or the sales page stops matching v5 (it did once: lost the 'SAVE 36%' badge and its heading spacing).
SALES_PAGE_SETTINGS = re.compile(r"^(colors_|type_body_font|heading_|body_scale|buttons_|inputs_|pickers_|quantity_|"
                                 r"media_|card_|collection_card_|blog_card_|badge_|popup_|sale_badge_|sold_out_badge_|"
                                 r"variant_pills_|text_boxes_|drawer_|gradient_)")


class StoreBrandV6(unittest.TestCase):
    """v6 brings the Housueioae brand to the home page, ranges, every default product, cart and pages,
    without touching the sales page (its own layout, header, footer and template stay v5's)."""

    def test_store_groups_use_the_brand_sections(self):
        self.assertEqual([s["type"] for s in STORE_HEADER_GROUP["sections"].values()], ["hsx-store-header"])
        self.assertEqual([s["type"] for s in STORE_FOOTER_GROUP["sections"].values()], ["hsx-store-footer"])
        # The sales page renders its own groups, never the store header (which carries the store-only tokens).
        self.assertNotIn("hsx-store-header", json.dumps(HEADER_GROUP))
        self.assertEqual(TEMPLATE.get("layout"), "hsx")

    def test_brand_tokens_are_store_only_root_overrides(self):
        """The brand lives in a :root block inside the store header, which only layout/theme.liquid renders."""
        root = STORE_HEADER.split(":root {")[1].split("{% endstyle %}")[0]
        expected = {
            "--color-base-text": "26, 26, 26", "--color-base-background-1": "255, 252, 250",
            "--color-base-background-2": "255, 248, 232", "--color-base-accent-1": "245, 180, 0",
            "--color-base-accent-2": "255, 241, 201", "--color-base-solid-button-labels": "26, 26, 26",
            "--font-heading-letter-spacing": "0rem", "--font-heading-scale": "1.2", "--buttons-radius": "40px",
            "--product-card-shadow-opacity": "0", "--gradient-base-accent-1": "#F5B400", "--pickers-border-color":
            "var(--color-base-text)", "--quantity-border-color": "var(--color-base-text)",
        }
        for var, value in expected.items():
            with self.subTest(var=var):
                self.assertRegex(root, re.escape(var) + r":\s*" + re.escape(value) + ";")
        self.assertIn("--font-body-family: {{ hf.family }}", root)
        self.assertIn("{% style %}", STORE_HEADER)
        self.assertIn("'hsx-store.css' | asset_url | stylesheet_tag", STORE_HEADER)

    def test_poppins_comes_from_the_heading_font(self):
        # type_body_font stays Harmonia for the sales page; the store loads Poppins from type_header_font.
        self.assertIn("assign hf = settings.type_header_font", STORE_HEADER)
        self.assertNotIn("settings.type_body_font", STORE_HEADER)
        for weight in ("'400'", "'600'", "'800'"):
            self.assertIn("font_modify: 'weight', %s" % weight, STORE_HEADER)

    def test_global_settings_keep_the_sales_page_values(self):
        changed = V6_EDITS["config/settings_data.json"]["changed_from_v5"]
        for key in changed:
            with self.subTest(setting=key):
                self.assertIsNone(SALES_PAGE_SETTINGS.match(key), key)
        self.assertEqual(changed["product_cards_custom_badges_list"].count("BEST SELLER"), 0)
        self.assertEqual(changed["sections.cart-drawer.settings.heading_text"], "Your cart ([count])")

    def test_palette(self):
        for colour in ("#F5B400", "#F0A000", "#FFF1C9", "#1A1A1A", "#FFF8E8", "#FFFCFA", "#5E574E", "#E31C23"):
            self.assertIn(colour, STORE_CSS)
        for path in V6_STORE_FILES:
            text = read(os.path.join(ROOT, "theme", path)).lower()
            for old in OLD_PALETTE:
                with self.subTest(file=path, colour=old):
                    self.assertNotIn(old.lower(), text)

    def test_store_css_overrides_old_inline_colours(self):
        # product.json's benefit list carries an inline #163f38; the store sheet wins with !important.
        self.assertIn(".hc-product-hook,.hc-product-benefits{color:var(--hs-ink)!important}", STORE_CSS)

    def test_checkout_buttons_are_branded_everywhere(self):
        """The Ouyify (yx) buttons replace the native checkout: product page, cart drawer and cart page."""
        for sel in ("#yx_checkout", "#yx_cart_drawer_checkout", "#yx_cart_checkout",
                    "#yx_paypal_checkout", "#yx_paypal_checkout_drawer", "#yx_paypal_checkout_cart"):
            with self.subTest(selector=sel):
                self.assertIn(sel, STORE_CSS)
        self.assertIn("--apple-pay-button-border-radius:24px!important", STORE_CSS)

    def test_no_reference_prices_or_sale_badges_on_store_cards(self):
        # The only compare-at prices are the spray's, still unsubstantiated (CLAIMS-CHECKLIST).
        self.assertIn(".card-wrapper .price__compare-price", STORE_CSS)
        self.assertIn(".card__badge .badge:not(.card__sale-badge)", STORE_CSS)  # sold-out badges stay

    def test_menu_links_fall_back_to_tag_views(self):
        """Range collections that aren't on the Online Store would 404; the link becomes /collections/all/<tag>."""
        self.assertIn("link.type == 'collection_link' and link.object == blank", LINK_URL)
        self.assertIn("routes.all_products_collection_url", LINK_URL)
        self.assertIn("{% render 'hsx-link-url', link: link %}", STORE_HEADER)
        self.assertIn("{% render 'hsx-link-url', link: link %}", STORE_FOOTER)

    def test_home_template(self):
        self.assertEqual(INDEX["order"], ["hero", "facts", "tasks", "products", "spotlight", "steps", "faq"])
        for key, sec in INDEX["sections"].items():
            with self.subTest(section=key):
                settings = _settings_by_id(section_schema(sec["type"]))
                self.assertEqual(value_problems(settings, sec.get("settings", {})), [])
                for bk, b in sec.get("blocks", {}).items():
                    self.assertEqual(value_problems(block_settings(sec["type"], b["type"]), b.get("settings", {})), [], bk)
                self.assertEqual(sorted(sec.get("block_order", [])), sorted(sec.get("blocks", {})))
        tasks = INDEX["sections"]["tasks"]
        self.assertEqual([tasks["blocks"][k]["settings"]["tag"] for k in tasks["block_order"]], RANGES)

    def test_theme_edits_are_valid_for_their_sections(self):
        added = {}
        for tpl in ("templates/product.json", "templates/collection.json", "templates/list-collections.json"):
            for key, sec in V6_EDITS[tpl]["added"].items():
                if key.startswith("sections.") and key.count(".") == 1:
                    added[tpl + ":" + key] = sec
        self.assertEqual(len(added), 4)  # hss_more, hss_hero, hss_tasks, hss_products (+ the hss_assure block)
        for name, sec in added.items():
            with self.subTest(section=name):
                self.assertEqual(value_problems(_settings_by_id(section_schema(sec["type"])), sec.get("settings", {})), [])
                for bk, b in sec.get("blocks", {}).items():
                    self.assertEqual(value_problems(block_settings(sec["type"], b["type"]), b["settings"]), [], bk)
        hero = V6_EDITS["templates/collection.json"]["added"]["sections.hss_hero"]
        self.assertEqual([hero["blocks"][k]["settings"]["handle"] for k in hero["block_order"]], RANGES)
        self.assertEqual(V6_EDITS["templates/collection.json"]["order"][0], "hss_hero")

    def test_default_product_template(self):
        prod = V6_EDITS["templates/product.json"]
        self.assertEqual(prod["order"], ["main", "custom_liquid_UWHffT", "hss_more"])
        order = prod["main_block_order"]
        self.assertEqual(order.index("hss_assure"), order.index("buy_buttons") + 1)
        self.assertIn("custom_liquid_tf4gKT", " ".join(prod["removed"]))  # the invented star rating
        assure = strip_html(prod["added"]["sections.main.blocks.hss_assure"]["settings"]["custom_liquid"])
        self.assertIn("Email a photo within 7 days of delivery", assure)  # the real refund policy, nothing more
        self.assertIn("Usually ships in 1–3 business days", assure)
        self.assertEqual(prod["changed"]["sections.main.blocks.buy_buttons.settings"]["custom_color"], "#F5B400")

    def test_store_copy_passes_compliance(self):
        scan = Compliance()
        text = scan.scrub(json.dumps(V6_EDITS, ensure_ascii=False) + json.dumps(INDEX, ensure_ascii=False)
                          + json.dumps(STORE_HEADER_GROUP) + json.dumps(STORE_FOOTER_GROUP, ensure_ascii=False))
        for pattern, why in Compliance.BANNED:
            with self.subTest(rule=why):
                self.assertIsNone(re.search(pattern, text, flags=re.I))
        self.assertNotIn("exclusive", V6_EDITS["newsletter_paragraph"]["text"].lower())
        self.assertEqual(len(V6_EDITS["newsletter_paragraph"]["templates"]), 7)

    def test_screenshots_exist(self):
        shots = [n for n in os.listdir(os.path.join(ROOT, "screens")) if n.startswith("v6-")]
        for dev in ("mobile", "desktop"):
            with self.subTest(device=dev):
                self.assertEqual(len([n for n in shots if n.startswith("v6-%s-" % dev)]), 17)


class V8Brief(unittest.TestCase):
    """The owner's v8 brief (2026-12-07), implemented honestly. See CLAIMS-CHECKLIST "v8 brief: what was asked, what shipped".

    1. The "Xylitol-free formula" strip leaves the buy column; a coded card (not an image) sits on slide 1 instead.
    2. The problem section gains the eight tooth-trouble signs, in the brand's design.
    3. The supplier's before/after teeth photos join the smell before/after, labelled as what they are.
    4. The factory paperwork is shown, with what each document does and doesn't cover.
    5. The copy leans on the dog's discomfort and the owner's dream outcome (persona report), with no new claims.
    6. The product's first image (home page and cards) is a realistic photo.
    """

    GALLERY = read(os.path.join(ROOT, "theme", "snippets", "hsx-gallery.liquid"))
    INTRO_LIQUID = read(os.path.join(ROOT, "theme", "blocks", "hsx-pdp-intro.liquid"))
    SIGNS_LIQUID = read(os.path.join(ROOT, "theme", "sections", "hsx-signs.liquid"))
    GOAL_LIQUID = read(os.path.join(ROOT, "theme", "sections", "hsx-goal.liquid"))
    DOCS_LIQUID = read(os.path.join(ROOT, "theme", "sections", "hsx-docs.liquid"))

    def intro(self):
        return next(b for b in MAIN["blocks"].values() if b["type"] == "hsx-pdp-intro")["settings"]

    def page_part(self, el_id):
        m = re.search(r'<section[^>]* id="%s"[^>]*>(.*?)</section>' % el_id, PAGE, flags=re.S)
        self.assertIsNotNone(m, el_id)
        return m.group(1)

    # ---- 1. the card on slide 1: real markup, the same on Shopify and in the standalone page
    def test_card_is_code_not_an_image(self):
        for hook in ('class="hsx-gcard" data-hsx-gcard', 'class="hsx-gcard__in"', "class: 'hsx-laurel--serif'",
                     'class="hsx-gcard__text"', 'class="hsx-gcard__avs" aria-hidden="true"', 'class="hsx-gcard__link"',
                     'class="hsx-gcard__x" data-hsx-gcard-close aria-label="Close"'):
            self.assertIn(hook, self.INTRO_LIQUID)
        card_liquid = self.INTRO_LIQUID[self.INTRO_LIQUID.index("<template data-hsx-gcard-src>"):]
        self.assertNotIn("<img", card_liquid.split("</template>")[0])
        card = re.search(r'<aside class="hsx-gcard".*?</aside>', PAGE, flags=re.S).group(0)
        self.assertNotIn("<img", card)
        self.assertIn("hsx-laurel--serif", card)
        self.assertIn(C.HERO_CARD["text"], card)
        self.assertEqual(card.count('class="hsx-gcard__av"'), 3)
        self.assertIn('data-hsx-gcard-close aria-label="Close"', card)
        # it sits inside the gallery, over the first slide, not in the buy column
        gal = PAGE.index('data-hsx-gal data-at="0"')
        self.assertLess(gal, PAGE.index('<aside class="hsx-gcard"'))
        self.assertLess(PAGE.index('<aside class="hsx-gcard"'), PAGE.index('class="hsx-intro'))

    def test_card_icons_match_the_block(self):
        for name, svg in build.CARD_ICONS.items():
            with self.subTest(icon=name):
                self.assertIn(svg, self.INTRO_LIQUID)
        self.assertIn(build.CLOSE_X, self.INTRO_LIQUID)
        for i in (1, 2, 3):
            self.assertIn(self.intro()["card_icon_%d" % i], build.CARD_ICONS)

    def test_card_is_rendered_by_the_block_and_moved_onto_slide_1(self):
        # Found on Shopify 2026-12-07: a section sees its theme blocks as type "@theme" with no settings, so the
        # gallery snippet could never read the card. The intro block renders it and its own script moves it.
        self.assertNotIn("section.blocks", self.GALLERY)
        self.assertNotIn("hsx-gcard", self.GALLERY)
        self.assertIn("{%- if s.card_text != blank -%}", self.INTRO_LIQUID)
        self.assertIn("<template data-hsx-gcard-src>", self.INTRO_LIQUID)
        self.assertIn("me.closest('.shopify-section')", self.INTRO_LIQUID)
        self.assertIn("gal.insertBefore(card, gal.querySelector('.hsx-gal__count'))", self.INTRO_LIQUID)
        self.assertIn("if (old) old.remove();", self.INTRO_LIQUID)  # the theme editor re-renders blocks

    def test_card_shows_on_slide_1_only_and_closes(self):
        self.assertIn(".hsx-gal[data-at]:not([data-at=\"0\"]) .hsx-gcard", CSS)
        self.assertIn("gal.setAttribute('data-at', i)", self.GALLERY)
        for src in (self.INTRO_LIQUID, PAGE):  # the standalone page's script is minified
            self.assertRegex(src, r"card\.hidden\s*=\s*true")
            self.assertRegex(src, r"sessionStorage\.setItem\('hsx-gcard-closed',\s*'1'\)")
        self.assertRegex(PAGE, r"gal\.setAttribute\('data-at',\s*i\)")
        self.assertIn("hsx-gcard-closed", PAGE)
        # on a phone the slide counter steps aside while the card is up, so the two never overlap
        self.assertIn('.hsx-gal[data-at="0"]:has(.hsx-gcard:not([hidden])) .hsx-gal__count{display:none}', CSS)

    def test_card_settings_and_link(self):
        it = self.intro()
        self.assertEqual(it["card_label"], C.HERO_CARD["label"])
        self.assertEqual(it["card_text"], C.HERO_CARD["text"])
        self.assertEqual(it["card_link_label"], C.HERO_CARD["link"])
        self.assertIn('"id": "card_text"', self.INTRO_LIQUID)
        self.assertIn("Leave empty to hide the card.", self.INTRO_LIQUID)
        # the card points at the section that quotes AAHA and AVMA, which must still say so
        experts = json.dumps(SECTIONS[it["card_target"]], ensure_ascii=False)
        for org in ("AAHA", "AVMA"):
            self.assertIn(org, experts)

    def test_slide_1_has_no_laurel_and_clears_the_card(self):
        first = slides.compose("/x", {"bottle": "/b.png", "carton": "/c.png"})[0]
        self.assertNotIn('class="laurel"', first)
        top = int(re.search(r'<h1 style="[^"]*top:(\d+)px', first).group(1))
        self.assertGreaterEqual(top, 200)  # the card covers the top-left corner of slide 1
        self.assertTrue(C.IMG["slide1"].startswith("hsx-v8-slide-01-"))

    # ---- 2. the signs: only bad breath is a daily-care job, the rest go to a vet
    def test_signs_are_eight_and_only_bad_breath_is_daily(self):
        items = C.SIGNS["items"]
        self.assertEqual(len(items), 8)
        self.assertEqual([t for _, t, _, k in items if k == "daily"], ["Bad breath"])
        for key, title, text, kind in items:
            with self.subTest(sign=title):
                self.assertIn(key, C.IMG)
                self.assertIn(key, C.ALT)
                self.assertTrue(C.IMG[key].startswith("hsx-v8-sign-"))
                self.assertIn(kind, ("daily", "vet"))
        sec = SECTIONS["s06_signs"]
        self.assertEqual(sec["type"], "hsx-signs")
        self.assertEqual(len(sec["block_order"]), 8)
        self.assertEqual([sec["blocks"][k]["settings"]["kind"] for k in sec["block_order"]], [k for *_, k in items])
        self.assertIn("call your vet first, not another product", C.SIGNS["callout"].lower())
        self.assertEqual(C.SIGNS["source"][1], C.SRC_VCA_DENTAL)
        self.assertTrue(C.SRC_VCA_DENTAL.startswith("https://vcahospitals.com/"))
        tartar = next(t for k, _, t, _ in items if k == "sign_tartar")
        self.assertIn("can't remove it", tartar)
        part = self.page_part("hsx-signs")
        self.assertEqual(part.count('class="hsx-sign '), 8)
        self.assertEqual(part.count(C.SIGNS["vet_label"]), 7)

    def test_signs_sit_inside_the_problem(self):
        order = TEMPLATE["order"]
        self.assertEqual(order.index("s06_signs"), order.index("s06_problem") + 1)
        self.assertLess(PAGE.index(C.PROBLEM["heading"]), PAGE.index('id="hsx-signs"'))
        self.assertLess(PAGE.index('id="hsx-signs"'), PAGE.index('id="hsx-how"'))  # before the solution

    # ---- 3. the supplier teeth photos: "The goal", never "After"
    def test_goal_photos_are_labelled_as_supplier_photos(self):
        """v9 (owner): the "Supplier photo" chips and the note under the pairs are gone. The pairs are still never
        an "After": the labels say "The goal", and the heading and lead credit a vet cleaning, not the spray."""
        g = C.GOAL
        self.assertNotEqual(g["after_label"].lower(), "after")
        self.assertEqual((g["chip"], g["disclosure"]), ("", ""))
        self.assertIn("Get there with your vet", g["heading"])
        self.assertIn("needs a professional cleaning", g["lead"])
        self.assertEqual(len(g["pairs"]), 2)
        for before, after, _ in g["pairs"]:
            for key in (before, after):
                self.assertTrue(C.IMG[key].startswith("hsx-v8-supplier-"))
                self.assertIn(key, C.ALT)
        sec = SECTIONS["s11_goal"]
        self.assertEqual((sec["settings"]["before_label"], sec["settings"]["after_label"]), ("Before", "The goal"))
        self.assertIn("Say \\\"After\\\" only for real results", self.GOAL_LIQUID)
        part = self.page_part("hsx-goal")
        self.assertNotIn("hsx-goal__chip", part)
        self.assertNotIn("hsx-goal__note", part)
        self.assertEqual(len(re.findall(r'alt="Supplier photo', part)), 4)  # screen readers still hear where they come from
        self.assertIn("needs a professional cleaning", part)
        self.assertNotRegex(strip_html(part), r"\bAfter\b")
        self.assertNotIn('"default": "Supplier photo"', self.GOAL_LIQUID)  # a blank chip stays blank on Shopify

    def test_smell_before_after_stays(self):
        order = TEMPLATE["order"]
        self.assertEqual(order.index("s11_goal"), order.index("s11_before_after") + 1)
        self.assertIn(C.BEFORE_AFTER["heading"], PAGE)
        self.assertLess(PAGE.index(C.BEFORE_AFTER["heading"]), PAGE.index('id="hsx-goal"'))
        self.assertIn("before_after", "".join(SECTIONS))

    # ---- 4. the documents: shown as they are, with what they don't cover
    def test_documents_say_what_they_are(self):
        items = C.DOCS["items"]
        self.assertEqual([d["key"] for d in items], ["doc_pony", "doc_vcrp", "doc_ecm"])
        by = {d["key"]: d for d in items}
        self.assertIn("K136165851", by["doc_pony"]["ref"])
        self.assertIn("1010147", by["doc_vcrp"]["ref"])
        self.assertIn("hand sanitizer", by["doc_ecm"]["scope"])
        self.assertIn("does not cover this spray", by["doc_ecm"]["scope"])
        self.assertIn("not an FDA approval", by["doc_vcrp"]["scope"])
        # v9 (owner): no status chips and no date rows. The scope lines and the callout still say what each
        # document is and isn't, so none reads as a certificate for this spray.
        for d in items:
            with self.subTest(doc=d["key"]):
                self.assertIn(d["key"], C.IMG)
                self.assertIn(d["key"], C.ALT)
                self.assertEqual((d["status"], d["dates"]), ("", ""))
        self.assertIn("none of these is a certificate for this spray, and two have expired", C.DOCS["callout"])
        part_html = self.page_part("hsx-docs")
        self.assertNotIn("hsx-doc__status", part_html)
        self.assertNotIn("<dt>Dates</dt>", part_html)
        self.assertIn("It does not cover this spray", part_html)
        self.assertIn("It is not an FDA approval", part_html)
        self.assertIn("none of these is a certificate for this spray", part_html)
        part = strip_html(part_html)
        self.assertNotRegex(re.sub(r"not an (FDA )?approval", "", part, flags=re.I), r"(?i)FDA[- ]approved|approved by")
        self.assertIn(C.MAKER, part)

    def test_documents_follow_the_facts_and_link_full_size(self):
        order = TEMPLATE["order"]
        self.assertEqual(order.index("s15_docs"), order.index("s15_facts") + 1)
        self.assertIn('href="{{ b.image | image_url }}" target="_blank" rel="noopener"', self.DOCS_LIQUID)
        self.assertEqual(len(SECTIONS["s15_docs"]["block_order"]), 3)
        faq = json.dumps(SECTIONS["s22_faq"], ensure_ascii=False)
        self.assertIn("Is the spray FDA approved?", faq)

    def test_new_sections_use_callouts_not_small_print(self):
        for liquid, key in ((self.SIGNS_LIQUID, "callout"), (self.GOAL_LIQUID, "disclosure"), (self.DOCS_LIQUID, "callout")):
            self.assertIn('class="hsx-callout', liquid)
            self.assertIn('"id": "%s"' % key, liquid)
            self.assertNotIn('"id": "note"', liquid)

    # ---- 5. emotional copy, persona words, no new claims
    def test_copy_leans_on_the_dog_and_the_dream(self):
        self.assertIn("turn your face away", C.PROBLEM["heading"])
        self.assertIn("can't tell you their mouth hurts", C.SIGNS["heading"])
        self.assertIn("They don't know why you turn your face away", strip_html(C.HERO["summary"]))
        for phrase in ("kissable", "kiss distance", "between dentals", "stinky breath"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, PAGE.lower())
                self.assertIn(phrase, COPY.lower())
        dream = json.dumps(C.DREAM, ensure_ascii=False)
        self.assertIn("No more flinching", dream)

    # ---- 6. the product's first image
    def test_home_image_is_the_realistic_photo(self):
        self.assertEqual(C.IMG["home_pack"], "hsx-v8-home-pack-kitchen.jpg")
        self.assertIn("kitchen counter", C.ALT["home_pack"])
        self.assertIn('<meta property="og:image" content="' + build.cdn("home_pack", 1200), PAGE)


class V91PhoneBeforeAfter(unittest.TestCase):
    """Owner's phone screenshot (2026-12-07): the before/after pills wrapped and covered the photos, and the theme's
    floating back-to-top button sat on the copy. Under 750px the label moves under the photo and the button hides."""

    def test_section_renders_the_label_twice_photo_and_chip(self):
        liquid = read(os.path.join(ROOT, "theme", "sections", "hsx-before-after.liquid"))
        self.assertIn('<span class="hsx-ba__label">{{ label }}</span>', liquid)
        self.assertIn('<span class="hsx-ba__chip" aria-hidden="true">{{ label }}</span>', liquid)

    def test_css_swaps_them_under_750px_only(self):
        css = read(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css"))
        self.assertIn(".hsx-ba__chip{display:none}", css)
        block = css[css.index("/* v9.1: before/after on phones"):]
        mobile = block[block.index("@media (max-width:749px){"):]
        for rule in (".hsx-ba__label{position:absolute!important;width:1px", ".hsx-ba__chip{display:inline-block",
                     ".scroll-to-top-btn{display:none!important}"):
            with self.subTest(rule=rule):
                self.assertIn(rule, mobile)

    def test_standalone_page_has_the_chips(self):
        page = read(os.path.join(ROOT, "page", "index.html"))
        self.assertEqual(page.count('class="hsx-ba__chip"'), 2)


class V92PhoneNoTextOnPhotos(unittest.TestCase):
    """Owner (2026-12-07): "make sure about the mobile version the text is hiding the images". Under 750px every label,
    tag, chip, badge and card that sat on a photo moves beside or under it, and nothing makes the page wider than the
    phone. tools/verify_clean_pages.js checks the rendered page (text-on-photo grid and page width); this pins the CSS."""

    def setUp(self):
        css = read(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css"))
        self.v92 = css[css.index("/* v9.2: on phones no text sits on a photo"):]

    def test_every_former_overlay_moves_off_its_photo_on_phones(self):
        for rule in (".hsx-gcard{position:relative;left:auto;top:auto",                 # Vet Guidance card, under slide 1
                     ".hsx-gal .hsx-gal__count{display:none}",                          # slide counter
                     ".hsx-kit__tier{position:static",                                  # bonus tier tags
                     ".hsx-rev__pnote{position:static",                                 # "Illustrative photo" (FTC), right under the photo
                     ".hsx-goal__label{position:static",                                # Before / The goal
                     ".hsx-media > .hsx-tag{top:calc(100% + 13px)",                     # story / experts / FAQ / support tags
                     ".hsx-sign__chip{top:calc(100% + 12px)",                           # Call your vet / Daily care
                     ".hsx-msteps--img .hsx-mstep .hsx-mstep__n{position:static;grid-column:2"):  # step numbers
            with self.subTest(rule=rule):
                self.assertIn(rule, self.v92)

    def test_rules_apply_to_phones_only(self):
        """Every v9.2 rule sits inside a max-width media query, so desktop keeps its design."""
        for block in self.v92.split("@media")[1:]:
            with self.subTest(block=block[:40]):
                self.assertTrue(block.lstrip().startswith("(max-width:"))
        outside = re.sub(r"/\*.*?\*/", "", self.v92, flags=re.S)
        outside = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", outside)
        self.assertEqual(outside.strip(), "")

    def test_page_is_never_wider_than_the_phone(self):
        self.assertIn("@media (max-width:749px){.hsx-src{white-space:normal;overflow-wrap:anywhere}}", self.v92)
        self.assertIn(".hsx-promise>*{min-width:0}", self.v92)
        self.assertIn(".hsx-hdr__buy{min-height:40px;padding:0 12px;font-size:13px}", self.v92)

    def test_verifier_checks_text_on_photos_and_page_width(self):
        js = read(os.path.join(ROOT, "tools", "verify_clean_pages.js"))
        self.assertIn("textOnImages", js)
        self.assertIn("(sideways scroll / zoom-out)", js)
        self.assertIn("on a phone the card covers the first photo", js)


class DeployDrift(unittest.TestCase):
    """Local theme files must equal what is on the Shopify theme (see theme/DEPLOYED.json).

    After redeploying, update DEPLOYED.json from `md5sum` on the theme.
    """

    def test_local_files_match_deployed(self):
        manifest = json.loads(read(MANIFEST_PATH))
        for path, md5 in manifest["files"].items():
            local = os.path.join(ROOT, "theme", path)
            with open(local, "rb") as fh:
                data = fh.read()
            if path.endswith(".json"):
                # The theme copy is minified (Shopify stores it that way); the repo copy is pretty.
                data = json.dumps(json.loads(data), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            with self.subTest(path=path):
                self.assertEqual(hashlib.md5(data).hexdigest(), md5)

    def test_every_template_section_is_tracked(self):
        """A section the spray template uses must be in the manifest, so a new one (v8: signs, goal, docs)
        can't ship without its deployed md5 on record."""
        manifest = json.loads(read(MANIFEST_PATH))
        tracked = set(manifest["files"]) | set(manifest["generated_on_theme"])
        tpl = json.loads(read(os.path.join(ROOT, "theme", "templates", "product.oral-care-spray.json")))
        for section_type in sorted({s["type"] for s in tpl["sections"].values()}):
            with self.subTest(section=section_type):
                self.assertIn("sections/%s.liquid" % section_type, tracked)

    def test_v9_record_names_an_unpublished_copy_of_the_live_theme(self):
        manifest = json.loads(read(MANIFEST_PATH))
        v8, v9, live = manifest["v8_spray"], manifest["v9_spray"], manifest["live_theme_now"]
        self.assertEqual(v8["theme"], live["theme"])  # v8 went live on 2026-12-07
        self.assertIn("MAIN", v8["role"])
        self.assertNotEqual(v9["theme"], live["theme"])
        self.assertIn("UNPUBLISHED", v9["role"])
        self.assertIn(live["theme"].rsplit("/", 1)[1], v9["made_with"])
        self.assertIn("preview_theme_id=" + v9["theme"].rsplit("/", 1)[1], v9["preview"])
        self.assertIn(v9["theme"].rsplit("/", 1)[1], manifest["note"])
        for path in ("sections/hsx-signs.liquid", "sections/hsx-goal.liquid", "sections/hsx-docs.liquid",
                     "sections/hsx-ticker.liquid", "snippets/hsx-rating.liquid", "sections/hsx-footer-group.json"):
            self.assertIn(path, manifest["files"])
        # every file v9 changed is tracked with the md5 it was uploaded with
        for path in v9["files_changed"]:
            self.assertIn(path.split(" ")[0], manifest["files"])
        # the policy texts wait for the publish (and for $0 shipping at checkout), and the old ones are kept
        self.assertIn("not yet", v9["policies"]["status"])
        for name in ("refund-policy.html", "return-policy-page.html", "shipping-policy-page.html"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, "build", "policies_before_v9", name)))

    def test_v6_files_match_the_v6_theme(self):
        v6 = json.loads(read(MANIFEST_PATH))["v6_store_brand"]
        for path, md5 in v6["files"].items():
            with open(os.path.join(ROOT, "theme", path), "rb") as fh:
                with self.subTest(path=path):
                    self.assertEqual(hashlib.md5(fh.read()).hexdigest(), md5)
        superseded = json.loads(read(MANIFEST_PATH))["owner_edits_on_live"]["files"]
        for path, md5 in v6["files_minified"].items():
            if path == "note" or path in superseded:  # the owner edited it on the live theme after v6
                continue
            data = json.dumps(json.loads(read(os.path.join(ROOT, "theme", path))), ensure_ascii=False,
                              separators=(",", ":")) + "\n\n"
            with self.subTest(path=path):
                self.assertEqual(hashlib.md5(data.encode("utf-8")).hexdigest(), md5)
        self.assertEqual(sorted(v6["files"]), sorted(V6_STORE_FILES + ["templates/index.json"]))


if __name__ == "__main__":
    unittest.main()
