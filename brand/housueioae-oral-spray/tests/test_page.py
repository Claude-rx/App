"""Checks for the Housueioae sales page: structure, offer maths, compliance and deploy drift.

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


class TwentySectionStructure(unittest.TestCase):
    EXPECTED_ORDER = [
        "main", "ticker", "s06_problem", "s07_film_gap", "s08_mechanism", "s09_compare", "s10_vet",
        "s11_before_after", "s12_proof", "s13_dream", "s14_how_to", "s15_guarantee", "s15b_kit", "s16_offer",
        "s17_scarcity", "s18_reviews", "s19_faq", "s20_support", "disclaimer",
    ]

    def test_section_order(self):
        self.assertEqual(TEMPLATE["order"], self.EXPECTED_ORDER)

    def test_every_section_in_order_exists_and_none_orphaned(self):
        self.assertEqual(set(TEMPLATE["order"]), set(SECTIONS))

    def test_block_order_matches_blocks(self):
        for key, sec in SECTIONS.items():
            with self.subTest(section=key):
                self.assertEqual(set(sec.get("block_order", [])), set(sec.get("blocks", {})))

    def test_copy_has_all_twenty_sections_in_order(self):
        nums = [int(n) for n in re.findall(r"^## (\d+)\. ", COPY, flags=re.M)]
        self.assertEqual(nums, list(range(1, 21)))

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

    def test_starts_on_one_time_purchase(self):
        self.assertIs(MAIN["settings"]["hsx_one_time_default"], True)
        snippet = read(os.path.join(ROOT, "theme", "snippets", "hsx-one-time-default.liquid"))
        self.assertIn("section.settings.hsx_one_time_default", snippet)
        self.assertIn("dispatchEvent(new Event('change'", snippet)

    def test_gallery_has_ten_slides(self):
        for i in range(1, 11):
            self.assertTrue(MAIN["settings"]["gallery_%d" % i].startswith("shopify://shop_images/hsx-slide-%02d-" % i))

    def test_sticky_atc_without_fake_stars(self):
        s = MAIN["blocks"]["hsx_sticky_atc"]["settings"]
        self.assertFalse(s["desktop_rating_stars"])
        self.assertFalse(s["mobile_rating_stars"])

    def test_standalone_page_has_sticky_bar_and_viewport(self):
        self.assertIn('name="viewport"', PAGE)
        self.assertRegex(PAGE, r'class="[^"]*sticky')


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
        offer = SECTIONS["s16_offer"]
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
        captions = [c.strip() for c in C.OFFER_PICKER["captions"].split(",")]
        for (n, v), cap in zip(sorted(C.VARIANTS.items()), captions):
            per_day = v["price"] / (30 * n)
            self.assertIn("$%.2f/day" % per_day, cap)

    def test_offer_cards(self):
        cards = [SECTIONS["s16_offer"]["blocks"][k]["settings"] for k in SECTIONS["s16_offer"]["block_order"]]
        self.assertEqual([c["bottles"] for c in cards], [1, 3, 5])
        self.assertEqual([c["variant_position"] for c in cards], [1, 2, 3])
        self.assertEqual(cards[1]["badge"], "3-month routine")
        self.assertTrue(cards[1]["featured"])
        self.assertEqual(cards[2]["badge"], "Best value")
        self.assertIn("Buy 2, get 1 free", cards[1]["subtitle"])
        self.assertIn("Buy 3, get 2 free", cards[2]["subtitle"])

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
    BLOCKS = [SECTIONS["s18_reviews"]["blocks"][k]["settings"] for k in SECTIONS["s18_reviews"]["block_order"]]

    def test_count(self):
        self.assertGreaterEqual(len(C.REVIEWS), 8)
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

    def test_disclosures(self):
        s = SECTIONS["s18_reviews"]["settings"]
        self.assertEqual(s["photo_label"], "Illustrative photo")
        self.assertIn("not reviews of Housueioae", s["note"])
        self.assertIn("do not show the reviewers' pets", s["note"])
        liquid = read(os.path.join(ROOT, "theme", "sections", "hsx-reviews.liquid"))
        self.assertIn("Review of <strong>{{ b.product_name }}</strong> on {{ b.platform }}", liquid)
        for text in (PAGE, COPY):
            self.assertIn("not reviews of Housueioae", text)

    def test_quotes_verbatim_in_outputs(self):
        for r in C.REVIEWS:
            self.assertIn(r["quote"], COPY)
            self.assertIn(build.e(r["quote"]), PAGE)


class ImageLabels(unittest.TestCase):
    def test_ai_scenes_that_could_read_as_evidence_are_labelled(self):
        for key in ("s07_film_gap", "s10_vet", "s13_dream", "s17_scarcity", "s19_faq", "s20_support"):
            with self.subTest(section=key):
                self.assertEqual(SECTIONS[key]["settings"]["image_tag"], "Illustrative photo")
        self.assertIn("Illustrative scenes, not customer results", SECTIONS["s11_before_after"]["settings"]["note"])

    def test_every_page_image_has_alt(self):
        for tag in re.findall(r"<img\b[^>]*>", PAGE):
            self.assertRegex(tag, r'\balt="', tag[:120])


class FAQ(unittest.TestCase):
    def test_count(self):
        self.assertTrue(8 <= len(C.FAQS) <= 12, len(C.FAQS))
        self.assertEqual(len(SECTIONS["s19_faq"]["blocks"]), len(C.FAQS))

    def test_honest_tartar_and_brushing_answers(self):
        answers = dict(C.FAQS)
        self.assertTrue(answers["Will it remove my dog's tartar?"].startswith("<p>No"))
        self.assertTrue(answers["Does it replace brushing or a vet dental cleaning?"].startswith("<p>No"))


class BusinessFacts(unittest.TestCase):
    def test_contact_entity_and_policies(self):
        for text in (PAGE, COPY):
            self.assertIn("support@housueioae.com", text)
            self.assertIn("+1 (507) 650-6299", text)
            self.assertIn("HONGKONG CLOUDSAIL TECHNOLOGY CO., LIMITED", text)
            self.assertIn("1–3 business days", text)
            self.assertIn("10–20 business days", text)
            self.assertIn("Change-of-mind returns are not generally accepted", text)

    def test_vet_section_is_education_not_endorsement(self):
        s = SECTIONS["s10_vet"]
        self.assertIn("not reviews or endorsements of Housueioae", s["settings"]["note"])
        links = [b["settings"].get("source_url", "") for b in s["blocks"].values()]
        self.assertEqual(sorted(links), sorted([C.SRC_AAHA_HOME, C.SRC_AVMA, C.SRC_AAHA_2019]))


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

    def scrub(self, text):
        text = strip_html(text)
        text = re.sub(r"\s+", " ", text)
        for phrase in self.ALLOWED:
            text = re.sub(re.escape(phrase), " ", text.replace("\u2019", "'"), flags=re.I)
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
                   "#1 vet pick", "Free shipping", "As seen on TV", "1 million customers"]
        for sample in samples:
            with self.subTest(sample=sample):
                text = self.scrub("<p>%s</p>" % sample)
                self.assertTrue(any(re.search(p, text, flags=re.I) for p, _ in self.BANNED))
        for sample in self.ALLOWED + ["Follow with a small treat."]:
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
    """The 10 hero slides must sell on their own, honestly, with no repeated image."""

    @classmethod
    def setUpClass(cls):
        cls.texts = slide_texts()  # compose() also asserts every review excerpt is verbatim

    def test_ten_unique_slides_in_template(self):
        """No duplicate image anywhere in the carousel: 10 slots, 10 different new files."""
        gallery = [MAIN["settings"]["gallery_%d" % i] for i in range(1, 11)]
        self.assertEqual(len(set(gallery)), 10)
        self.assertEqual(gallery, ["shopify://shop_images/" + C.IMG[f"slide{i}"] for i in range(1, 11)])
        self.assertEqual([n for n, _ in slides.SLIDES], [C.IMG[f"slide{i}"] for i in range(1, 11)])

    def test_every_slide_has_alt_text(self):
        for i in range(1, 11):
            with self.subTest(slide=i):
                self.assertGreater(len(C.ALT[f"slide{i}"]), 30)

    def test_story_arc(self):
        """Problem, cause, ingredients, how-to, us vs them, reviews, vets, expectations, offer."""
        must = ["10 seconds a day", "lean in for a kiss", "Lactobacillus", "None of them",
                "not reviews of Housueioae", "What vets agree on", "What to expect", "Fresh Breath Kit"]
        joined = " | ".join(self.texts)
        for phrase in must:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, joined)

    def test_slides_pass_compliance_scan(self):
        scan = Compliance()
        for i, text in enumerate(self.texts, 1):
            plain = scan.scrub(text)
            for pattern, why in Compliance.BANNED:
                with self.subTest(slide=i, rule=why):
                    self.assertIsNone(re.search(pattern, plain, flags=re.I))

    def test_slide_reviews_are_labelled_as_other_brands(self):
        t = self.texts[6]
        self.assertIn("Word-for-word Amazon and Chewy reviews", t)
        self.assertEqual(t.count("not Housueioae"), 3)

    def test_offer_slide_is_honest_about_bonuses(self):
        t = self.texts[9]
        self.assertIn("digital (PDF)", t)
        self.assertNotRegex(t, r"\$\s?\d")  # no dollar value on any bonus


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
        self.assertIn("no physical gift", C.KIT["note"].lower())

    def test_offer_cards_name_the_bonuses_by_tier(self):
        b1, b3, b5 = (c["bonus"] for c in C.OFFER["cards"])
        self.assertIn("No-Fight Spray Method", b1)
        self.assertIn("Kiss Test Tracker", b3)
        self.assertIn("Vet-Visit Ready Card", b3)
        self.assertIn("mystery bonus", b5)

    def test_kit_section_in_template(self):
        kit = SECTIONS["s15b_kit"]
        self.assertEqual(kit["type"], "hsx-kit")
        self.assertEqual(len(kit["block_order"]), 4)
        for b in kit["blocks"].values():
            self.assertTrue(b["settings"]["image"].startswith("shopify://shop_images/hsx-bonus-"))

    def test_kiss_test_guarantee_is_off_by_default(self):
        self.assertFalse(C.GUARANTEE_KISS_TEST)
        self.assertNotIn("Kiss Test Guarantee", PAGE)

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
    def test_five_steps_and_three_ingredient_photos(self):
        blocks = SECTIONS["s08_mechanism"]["blocks"].values()
        steps = [b for b in blocks if b["type"] == "step"]
        ingredients = [b for b in blocks if b["type"] == "ingredient"]
        self.assertEqual(len(steps), 5)
        photos = [b for b in ingredients if b["settings"].get("image")]
        self.assertEqual(len(photos), 3)
        for b in photos:
            self.assertTrue(b["settings"]["image"].startswith("shopify://shop_images/hsx-ing-"))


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


if __name__ == "__main__":
    unittest.main()
