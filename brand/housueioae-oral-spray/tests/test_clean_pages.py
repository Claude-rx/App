"""Checks for the 7 store sales pages (v7): build, structure, claims, prices, subscription, images, schemas, drift.

Run from the project folder:  python3 -m unittest discover -s tests -v
(stdlib only; pytest also collects these.) The browser check is separate: node tools/verify_clean_pages.js
"""
import glob
import hashlib
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN = os.path.join(ROOT, "build", "clean")
sys.path.insert(0, CLEAN)

import build_clean as B  # noqa: E402
from products import ALL  # noqa: E402
from products import common as K  # noqa: E402

TEMPLATES = os.path.join(ROOT, "theme", "templates")
SPRAY = os.path.join(TEMPLATES, "product.oral-care-spray.json")
MANIFEST = os.path.join(ROOT, "theme", "DEPLOYED.json")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def tpl(p):
    return json.loads(read(os.path.join(TEMPLATES, f"product.{p['suffix']}.json")))


def strings(o):
    """Every string inside a nested structure."""
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from strings(v)


def shopper_text(p):
    """All words a shopper can read on the page: the built template's text settings, tags stripped."""
    out = []
    for s in strings(tpl(p)["sections"]):
        if s.startswith(("shopify://", "scroll_", "#", "http")) or re.fullmatch(r"[\w-]+|\d+ / \d+", s):
            continue  # image refs, links, ids and image ratios are not read as text
        out.append(re.sub(r"<[^>]+>", " ", s))
    return " \n".join(out)


UPLOADS = json.loads(read(os.path.join(CLEAN, "uploads.json")))


class StubImages(B.Images):
    """Images resolved from uploads.json instead of the export folder, so the build is checked without the JPGs."""

    def file(self, key, square=False):
        if key == "white":
            return self.p["white"]
        base = f"hsc-{self.p['slug']}-{key}"
        if square and base + "-sq.jpg" in UPLOADS:
            base += "-sq"
        name = base + ".jpg"
        if name not in UPLOADS:
            raise AssertionError(f"{name} is not in uploads.json")
        self.used[name] = B.alt(self.p, key)
        return name


class BuildIsReproducible(unittest.TestCase):
    def test_templates_and_copy_match_the_content_modules(self):
        for p in ALL:
            t = B.template(p, StubImages("", p))
            with self.subTest(page=p["slug"]):
                self.assertEqual(t, tpl(p), "rerun build/clean/build_clean.py")
                self.assertEqual(read(os.path.join(CLEAN, "copy", f"{p['slug']}.md")), B.copy_md(p, t) + "\n")

    def test_uploads_list_is_exactly_what_the_pages_use(self):
        used = {}
        for p in ALL:
            im = StubImages("", p)
            B.template(p, im)
            used.update({k: v for k, v in im.used.items() if not k.startswith("clean-")})
        self.assertEqual(used, UPLOADS)
        self.assertEqual(len(UPLOADS), 154)

    def test_pages_manifest(self):
        pages = json.loads(read(os.path.join(CLEAN, "pages.json")))
        self.assertEqual([x["slug"] for x in pages], [p["slug"] for p in ALL])
        for x, p in zip(pages, ALL):
            for k in ("handle", "suffix", "variant_id", "subscribe_default"):
                self.assertEqual(x[k], p[k])
            self.assertEqual((x["price"], x["sub_price"]), (29.99, 23.99))


class Structure(unittest.TestCase):
    """Same 20 sections, in the spray page's order, as the spray page (two swapped for these products)."""

    SWAPS = {"s16_reviews": ("hsx-reviews", "hsx-story"), "s19_offer": ("hsx-offer", "hsc-offer")}
    # v8 parts the owner asked for on the spray page only (tooth signs, supplier teeth photos, factory paperwork)
    SPRAY_ONLY = {"s06_signs": "hsx-signs", "s11_goal": "hsx-goal", "s15_docs": "hsx-docs"}

    def test_same_order_and_types_as_the_spray_page(self):
        spray = json.loads(read(SPRAY))
        for k, typ in self.SPRAY_ONLY.items():
            self.assertEqual(spray["sections"][k]["type"], typ)
        expect = [(k, self.SWAPS.get(k, (None, spray["sections"][k]["type"]))[1]) for k in spray["order"] if k not in self.SPRAY_ONLY]
        for p in ALL:
            t = tpl(p)
            with self.subTest(page=p["slug"]):
                self.assertEqual([(k, t["sections"][k]["type"]) for k in t["order"]], expect)
                self.assertEqual(len(t["order"]), 20)
                self.assertNotIn("layout", t, "pages use the store header and footer")

    def test_seven_pages_one_per_product(self):
        self.assertEqual(len(ALL), 7)
        self.assertEqual(len({p["product_id"] for p in ALL}), 7)
        files = sorted(os.path.basename(f) for f in glob.glob(os.path.join(TEMPLATES, "product.clean-*.json")))
        self.assertEqual(files, sorted(f"product.{p['suffix']}.json" for p in ALL))

    def test_buy_box(self):
        for p in ALL:
            m = tpl(p)["sections"]["main"]
            q = m["blocks"]["hsc_quantity"]["settings"]
            with self.subTest(page=p["slug"]):
                self.assertEqual(m["block_order"][:4], ["hsx_intro", "hsc_quantity", "hsx_buy_buttons", "hsx_assurance"])
                self.assertTrue(q["enable_quantity_discounts"])
                self.assertEqual([q[f"option_{i}_quantity"] for i in (1, 2, 3, 4)], [1, 2, 3, 0])
                self.assertEqual(q["preselected"], "option_1")
                for i in (1, 2, 3):
                    self.assertEqual(q[f"option_{i}_compare_price"], "price", "no strike-through price")
                    self.assertEqual(q[f"option_{i}_compare_price_text"], "")
                self.assertFalse(m["blocks"]["hsx_intro"]["settings"]["show_rating"])
                self.assertEqual(m["blocks"]["hsx_sticky_atc"]["settings"]["function"], "scroll_#quantity-breaks-id")


class Subscription(unittest.TestCase):
    """Every product carries the store's Subscribe & save plan (20%, every 30 days); the pages say so."""

    def test_mode_per_product(self):
        mode = {p["slug"]: p["subscribe_default"] for p in ALL}
        self.assertEqual(mode, {"lint-filter": False, "frog-roller": False, "drain-cleaner": True, "pink-paste": True,
                                "dino-freshener": True, "wall-mold": True, "fabric-mildew": True})

    def test_buy_box_offer_and_faq_follow_the_mode(self):
        for p in ALL:
            t = tpl(p)
            s = t["sections"]
            with self.subTest(page=p["slug"]):
                self.assertIs(s["main"]["settings"]["hsx_one_time_default"], not p["subscribe_default"])
                self.assertIs(s["s19_offer"]["settings"]["subscribe_first"], p["subscribe_default"])
                self.assertIn("Subscribe & save", s["s19_offer"]["settings"]["subscription_line"])
                line = s["main"]["blocks"]["hsx_assurance"]["settings"]["line_4"]
                self.assertIn("is selected" if p["subscribe_default"] else "is optional", line)
                qs = [s["s22_faq"]["blocks"][b]["settings"]["question"] for b in s["s22_faq"]["block_order"]]
                self.assertIn("How does Subscribe & save work?", qs)
                self.assertLess(qs.index("How does Subscribe & save work?"), qs.index(K.FAQ_SHIPPING[0]))
                aside = s["s09_why"]["settings"]["cta_aside"]
                self.assertTrue(aside.startswith("$23.99" if p["subscribe_default"] else "$29.99"), aside)

    def test_prices(self):
        self.assertEqual(K.PRICE, 29.99)
        self.assertEqual(K.SUB_PRICE, 23.99)
        self.assertEqual(round(2999 * 0.8), 2399)  # Shopify's plan price per unit, in cents

    def test_no_page_denies_the_subscription(self):
        for p in ALL:
            with self.subTest(page=p["slug"]):
                self.assertNotRegex(shopper_text(p), re.compile(r"no subscription|subscription[- ]free|never (a )?subscri", re.I))


class Claims(unittest.TestCase):
    """CLAIMS-CHECKLIST.md, "v7 store pages": what the listings support, nothing invented.

    Rules marked negatable still let the page deny a claim honestly ("We make no claim that it kills mold",
    "Is it septic-safe? We don't make that claim"); the rest fail wherever they appear.
    """

    # (pattern, why, negatable)
    BANNED = [
        (r"\bkill(s|ed|ing)?\b", "kill claim", True),
        (r"\bprevent(s|ed|ing|ion)?\b(\W+\w+){0,3}?\W+(mold|mould|mildew|clogs?|blockages?|stains?|odou?rs?|smells?|lint|hair)\b", "prevention claim", True),
        (r"\bcontrols? (mold|mould|mildew)", "mold control claim", True),
        (r"\bunclog", "unclog claim", True),
        (r"septic[- ]safe", "septic claim", True),
        (r"antibacterial|antifungal|anti-fungal|disinfect|sanitis|sanitiz|\bgerms?\b", "biocide claim", True),
        (r"allerg|asthma|respiratory|health(y|ier)? (home|air)", "health claim", True),
        (r"non-toxic|chemical[- ]free|eco-friendly|biodegradable|natural formula", "unsupported safety claim", True),
        (r"vet(erinarian)?[- ]recommended|dermatologist|clinically|lab[- ]tested|scientifically proven", "endorsement claim", True),
        (r"as seen (on|in)\b|best[- ]?sell|#1\b|number one|award", "invented standing", False),
        (r"\b\d(\.\d)?\s*(/|out of)\s*5\b|\bstars?\b|\brated\b", "rating", False),
        (r"\b\d[\d,.]*\s*k?\+?\s+(sold|happy|customers|reviews|orders|homes)\b", "invented count", False),
        (r"money[- ]back|risk[- ]free|no questions asked", "refund promise beyond 7-day damaged/wrong", False),
        (r"free shipping|ships free", "free-shipping claim", False),
        (r"\bcountdown|ends tonight|only \d+ left|selling fast|limited time", "false urgency", False),
        (r"\bsave \$|\bsave \d|\b\d+% off\b|\bsave \d+%", "discount other than the real Subscribe & save plan", False),
        (r"\bTODO\b|lorem|placeholder|\bTBD\b|\bXXX\b", "unfinished text", False),
        (r"replaces? (your |the )?dryer('s)? (lint )?(screen|filter)|microfib", "lint filter overclaim", True),
        (r"(lasts|for|up to) \d+ (weeks|months|flushes)", "lifespan promise", True),
        (r"\b(removes?|eliminates?|gets? rid of) (all |the )?(mold|mould|mildew)\b|mold[- ]free|like new|100%", "full-restore claim", True),
    ]
    NEG = re.compile(r"\b(no|not|never|without|nor)\b|n't\b|we make no|we describe it only", re.I)
    PLAN = re.compile(r"Subscribe & save|every 30 days", re.I)
    # A cited source's own statement (section 14, research/v7-sources.md), not a claim about the product.
    ATTR = re.compile(r"\b(notes|says|advises|recommends|explains|warns) that\b|according to", re.I)

    @staticmethod
    def sentence(text, a, b):
        start = max(text.rfind(c, 0, a) for c in ".!?\n") + 1
        ends = [i for i in (text.find(c, b) for c in ".!?\n") if i != -1]
        end = min(ends) if ends else len(text)
        return text[start:end + 1], text[end + 1:end + 160]

    def allowed(self, text, m, why, negatable):
        sent, after = self.sentence(text, m.start(), m.end())
        if why.startswith("discount"):
            return bool(self.PLAN.search(text[max(0, m.start() - 160): m.end() + 160]))
        if not negatable:
            return False
        if self.NEG.search(sent) or self.ATTR.search(sent):
            return True
        # A question answered with a denial: "Does it kill mold? We describe it only as a stain remover…"
        return sent.rstrip().endswith("?") and bool(self.NEG.search(after.split(".")[0]))

    def test_banned_phrases(self):
        for p in ALL:
            text = shopper_text(p)
            for pattern, why, negatable in self.BANNED:
                for m in re.finditer(pattern, text, re.I):
                    if self.allowed(text, m, why, negatable):
                        continue
                    ctx = text[max(0, m.start() - 60): m.end() + 60].replace("\n", " ")
                    with self.subTest(page=p["slug"], rule=why):
                        self.fail(f"{why}: …{ctx}…")

    def test_scanner_still_catches_claims(self):
        """The negation allowance must not let a plain claim through."""
        for bad, why, neg in [("It kills mold on contact.", "kill claim", True),
                              ("Helps prevent mildew stains coming back.", "prevention claim", True),
                              ("Our spray prevents mold. Experts agree.", "prevention claim", True),
                              ("Rated 4.8 out of 5 by owners.", "rating", False),
                              ("Over 2,700 sold this month.", "invented count", False),
                              ("Save 40% today.", "discount other than the real Subscribe & save plan", False)]:
            pattern = next(p for p, w, n in self.BANNED if w == why)
            m = re.search(pattern, bad, re.I)
            with self.subTest(text=bad):
                self.assertIsNotNone(m)
                self.assertFalse(self.allowed(bad, m, why, neg))

    def test_dino_says_it_is_not_a_toy(self):
        dino = next(p for p in ALL if p["slug"] == "dino-freshener")
        self.assertRegex(shopper_text(dino), re.compile(r"not a toy|Is it a toy\?", re.I))

    def test_before_after_is_captioned_illustrative(self):
        for p in ALL:
            ba = tpl(p)["sections"]["s11_before_after"]
            with self.subTest(page=p["slug"]):
                self.assertRegex(json.dumps(ba, ensure_ascii=False), re.compile(r"illustrative", re.I))

    def test_no_reviews_invented(self):
        for p in ALL:
            s16 = tpl(p)["sections"]["s16_reviews"]
            with self.subTest(page=p["slug"]):
                self.assertEqual(s16["type"], "hsx-story")
                self.assertIn("No reviews yet", json.dumps(s16, ensure_ascii=False))

    def test_refund_promise_is_the_real_one(self):
        for p in ALL:
            with self.subTest(page=p["slug"]):
                self.assertIn("within 7 days of delivery", shopper_text(p))


class Images(unittest.TestCase):
    def test_every_image_reference_is_uploaded_or_a_product_photo(self):
        for p in ALL:
            refs = re.findall(r"shopify://shop_images/([^\"]+)", read(os.path.join(TEMPLATES, f"product.{p['suffix']}.json")))
            with self.subTest(page=p["slug"]):
                self.assertGreaterEqual(len(set(refs)), 20)
                for r in refs:
                    self.assertTrue(r in UPLOADS or r == p["white"], r)

    def test_alt_text(self):
        for name, a in UPLOADS.items():
            with self.subTest(image=name):
                self.assertGreater(len(a), 15)
                self.assertNotIn("..", a)
                self.assertNotRegex(a, r"(?i)\b(image|photo) of\b|\bTODO\b")


def section_schemas():
    """{section type: {"_": {setting id: type}, block type: {...}}} from the theme's local section files."""
    out = {}
    for f in glob.glob(os.path.join(ROOT, "theme", "sections", "*.liquid")):
        m = re.search(r"{%-?\s*schema\s*-?%}(.*?){%-?\s*endschema\s*-?%}", read(f), re.S)
        if not m:
            continue
        sc = json.loads(m.group(1))
        name = os.path.basename(f)[:-7]
        out[name] = {"_": {x["id"]: x["type"] for x in sc.get("settings", []) if "id" in x}}
        for b in sc.get("blocks", []):
            out[name][b["type"]] = {x["id"]: x["type"] for x in b.get("settings", []) if "id" in x}
    return out


class Schemas(unittest.TestCase):
    """Settings Shopify would reject are caught here instead of at upload (themeFilesCopy validation)."""

    RICH = re.compile(r"\s*(<(p|ul|ol|h[1-6])\b[^>]*>.*?</\2>\s*)+", re.S)

    def test_settings_exist_and_richtext_is_wrapped(self):
        schemas = section_schemas()
        for p in ALL:
            for sid, sec in tpl(p)["sections"].items():
                if sec["type"] not in schemas:  # hsx-main-product lives on the theme only
                    continue
                sc = schemas[sec["type"]]
                for scope, settings, types in [(sid, sec["settings"], sc["_"])] + [
                        (f"{sid}/{bid}", b["settings"], sc.get(b["type"])) for bid, b in sec.get("blocks", {}).items()]:
                    with self.subTest(page=p["slug"], where=scope):
                        self.assertIsNotNone(types, f"block type not in {sec['type']} schema")
                        for k, v in settings.items():
                            self.assertIn(k, types, f"unknown setting {k}")
                            if types[k] == "richtext" and v:
                                self.assertRegex(v, self.RICH, f"{k} needs <p>/<ul>/<ol>/<h*> top-level tags")

    def test_hsc_offer_schema(self):
        sc = section_schemas()["hsc-offer"]
        for k in ("checkout_mode", "subscribe_first", "subscription_line", "urgency"):
            self.assertIn(k, sc["_"])
        self.assertEqual(sc["offer"]["quantity"], "range")

    def test_hsc_offer_prices_are_real(self):
        src = read(os.path.join(ROOT, "theme", "sections", "hsc-offer.liquid"))
        self.assertNotIn("compare_at_price", src)
        self.assertIn("v.price | times: qty", src)
        self.assertIn("alloc.price | times: qty", src)  # the selling plan's own price, not a computed percentage
        self.assertIn('name="selling_plan"', src)


class SprayUntouched(unittest.TestCase):
    """The v7 work adds files; it must not change the spray page or the sections it uses."""

    def test_spray_template_has_no_v7_parts(self):
        spray = read(SPRAY)
        self.assertNotIn("hsc-", spray)
        self.assertNotIn("clean-", json.dumps([s["type"] for s in json.loads(spray)["sections"].values()]))

    def test_v7_deploy_manifest(self):
        v7 = json.loads(read(MANIFEST))["v7_store_pages"]
        self.assertEqual(v7["theme"], "gid://shopify/OnlineStoreTheme/169200320728")
        self.assertEqual(sorted(v7["files"]), sorted(["sections/hsc-offer.liquid"] + [f"templates/product.{p['suffix']}.json" for p in ALL]))
        for path, md5 in v7["files"].items():
            data = open(os.path.join(ROOT, "theme", path), "rb").read()
            if path.endswith(".json"):
                data = json.dumps(json.loads(data), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            with self.subTest(path=path):
                self.assertEqual(hashlib.md5(data).hexdigest(), md5, "redeploy, then update theme/DEPLOYED.json")
        for path in v7["files"]:
            self.assertFalse(path.startswith(("sections/hsx-", "blocks/", "layout/", "snippets/")), path)


class StorePageReadability(unittest.TestCase):
    """Fixes found in the browser at 390 and 1440 px (tools/verify_clean_pages.js)."""

    def test_store_css_gives_sales_sections_cream_button_labels(self):
        # hsx-pdp.css paints buttons ink; the store palette's solid-button labels are ink too, so without
        # this the "SAVE 20%" pill and the sticky bar's button are ink on ink on the 7 store pages.
        css = read(os.path.join(ROOT, "theme", "assets", "hsx-store.css"))
        # The sticky bar has its own colour-scheme class, which re-derives the label colour, so it is named too.
        self.assertIn(".hsx.hsx-pdp,.hsx.hsx-pdp .sticky-atc{--color-button-text:253,251,247}", css)
        self.assertIn(".hsx .hsx-help__v{font-size:15px", css)
        # The fix lives in the store stylesheet only; the sales page's own stylesheet is unchanged.
        self.assertNotIn("--color-button-text:253,251,247", read(os.path.join(ROOT, "theme", "assets", "hsx-pdp.css")))

    def test_kit_cards_have_no_unbreakable_email(self):
        # The kit cards are narrow on phones; a raw address overflowed the card at 390 px.
        for p in ALL:
            for item in K.kit_items(p):
                with self.subTest(slug=p["slug"], card=item["name"]):
                    self.assertNotIn("@", item["text"])
                    self.assertLess(max(len(w) for w in re.split(r"\s+", item["text"])), 24)

    def test_offer_pick_scrolls_to_a_visible_checkout(self):
        # Found in the browser: with Subscribe & save the theme hides the stock Add to cart button, which then
        # measures 0, so "pick" scrolled to the wrong place. It must aim at the visible checkout panel
        # (#yx_checkout, as the sales page does) and skip hidden and fixed (sticky bar) buttons.
        js = read(os.path.join(ROOT, "theme", "sections", "hsc-offer.liquid"))
        self.assertNotIn("document.querySelector('.hsx-pdp .product-form__submit') || box", js)
        self.assertIn("#yx_checkout", js)
        self.assertIn("getClientRects().length > 0", js)
        self.assertIn("position === 'fixed'", js)
        self.assertIn('[id^="sticky-atc"]', js)

    def test_benefit_titles_read_as_english(self):
        self.assertNotIn("darks day", json.dumps([tpl(p) for p in ALL], ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
