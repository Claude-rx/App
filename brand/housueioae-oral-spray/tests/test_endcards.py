"""Checks for the Pangle end cards in ads/pangle-endcards.

    python3 -m unittest tests.test_endcards -v

Covers the Pangle specs (HTML <= 5 MB and mraid.open click-out; image
.jpg/.png <= 10 MB, 9:16, >= 270x480), self-containment, the landing URL,
honest offer prices, banned claims, and that the committed HTML matches a
fresh build. The click behaviour itself is proven in Chromium by
ads/pangle-endcards/render_and_verify.js.
"""
from __future__ import annotations

import html as htmlmod
import importlib.util
import re
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
EC = ROOT / "ads" / "pangle-endcards"

spec = importlib.util.spec_from_file_location("build_endcards", EC / "build_endcards.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

CARD_DIRS = sorted(d for d in EC.iterdir() if d.is_dir() and re.match(r"\d\d-", d.name))

# Every price the store really charges (checked against /products/…js on
# 2026-12-07), plus the per-day figures derived from them (30 days a bottle).
ALLOWED_PRICES = {
    "29.99", "59.98", "89.97",          # 1, 3 (buy 2 get 1), 5 (buy 3 get 2) bottles
    "23.99",                            # subscribe & save 20%, per bottle
    "1.00", "0.67", "0.60", "0.80",     # per day: 1 / 3 / 5 bottles, subscription
    "19.99", "17.99",                   # per bottle inside the 3 and 5 bundles
}

# Claims a card may make only if it declares them (card["claims"]), each sourced in the store's copy.
CLAIM_UNLOCKS = {
    "free_shipping": (r"free shipping",),
    "guarantee_90": (r"guarantee", r"money[\s-]*back"),
    "category_reviews": (r"\breviews?\b", r"★"),
}
# Cards that carry the 90-day guarantee: do not run them until the refund policy (build/policies.py) is live.
# ads/pangle-endcards/check_live_claims.py checks the live store.
HOLD_UNTIL_POLICY_LIVE = {"05"}

BANNED = [
    r"vet[\s-]*recommended", r"free shipping", r"guarantee", r"money[\s-]*back",
    r"\bcures?\b", r"removes? tartar", r"\bsold\b", r"★", r"limited time",
    r"only \d+ left", r"\bhurry\b", r"ends (tonight|today|soon)", r"made in usa",
    r"trustpilot", r"as seen (on|in)", r"#1\b", r"best[\s-]*selling", r"clinically proven",
    r"\breviews?\b", r"\d(\.\d)?\s*/\s*5\b", r"compare at", r"\bwas \$", r"\breg\.",
]


def visible_text(src: str) -> str:
    src = re.sub(r"<(script|style)\b.*?</\1>", " ", src, flags=re.S | re.I)
    src = re.sub(r"<[^>]+>", " ", src)
    return re.sub(r"\s+", " ", htmlmod.unescape(src)).strip()


class EndcardFiles(unittest.TestCase):
    def test_cards_exist(self):
        self.assertTrue(CARD_DIRS, "no built end cards")
        self.assertEqual([d.name[:2] for d in CARD_DIRS], sorted(B.CARDS))

    def _html(self, d: Path) -> Path:
        files = list(d.glob("*.html"))
        self.assertEqual(len(files), 1, f"{d.name}: expected exactly one .html")
        return files[0]

    def _jpg(self, d: Path) -> Path:
        files = list(d.glob("*-640x1138.jpg"))
        self.assertEqual(len(files), 1, f"{d.name}: expected one 640x1138 JPG")
        return files[0]

    def test_html_spec(self):
        for d in CARD_DIRS:
            with self.subTest(card=d.name):
                f = self._html(d)
                self.assertLessEqual(f.stat().st_size, 5 * 1024 * 1024)
                src = f.read_text()
                self.assertTrue(src.startswith("<!DOCTYPE html>"))
                # Pangle injects window.mraid itself and rejects any external script, mraid.js included.
                self.assertNotIn("mraid.js", src)
                self.assertNotRegex(src, r"<script[^>]*\bsrc=")
                self.assertIn("r.open(URL)", src)                     # mraid.open
                self.assertIn("getState()==='loading'", src)          # waits for ready
                self.assertIn("addEventListener('ready'", src)
                self.assertIn("w.open(URL,'_blank')", src)            # preview fallback
                self.assertIn('name="viewport"', src)

    def test_self_contained(self):
        for d in CARD_DIRS:
            with self.subTest(card=d.name):
                src = self._html(d).read_text()
                refs = re.findall(r'(?:src|href)\s*=\s*"([^"]+)"', src)
                refs += re.findall(r"url\(([^)]+)\)", src)
                external = [r for r in refs if not r.startswith(("data:", "#")) ]  # "#id": an in-page SVG reference
                self.assertEqual(external, [], f"{d.name} loads external files")
                urls = set(re.findall(r"https?://[^\s\"'<>)]+", src))
                urls = {u for u in urls if not u.startswith("http://www.w3.org/")}
                self.assertEqual(len(urls), 1, urls)
                self.assertTrue(next(iter(urls)).startswith(B.PRODUCT_URL + "?utm_source=pangle"))

    def test_landing_url_per_card(self):
        for d in CARD_DIRS:
            with self.subTest(card=d.name):
                src = self._html(d).read_text()
                m = re.search(r'var URL="([^"]+)"', src)
                self.assertIsNotNone(m)
                self.assertIn(f"utm_content=ec{d.name}", m.group(1))

    def test_image_spec(self):
        for d in CARD_DIRS:
            with self.subTest(card=d.name):
                f = self._jpg(d)
                self.assertLessEqual(f.stat().st_size, 10 * 1024 * 1024)
                with Image.open(f) as im:
                    self.assertEqual(im.format, "JPEG")
                    w, h = im.size
                self.assertEqual((w, h), (640, 1138))
                self.assertGreaterEqual(w, 270)
                self.assertGreaterEqual(h, 480)
                self.assertAlmostEqual(w / h, 9 / 16, delta=0.002)

    def test_gift_stills_spec(self):
        for d in CARD_DIRS:
            for f in d.glob("*-640x1138-gifts.jpg"):
                with self.subTest(still=f.name), Image.open(f) as im:
                    self.assertEqual(im.size, (640, 1138))
                    self.assertLessEqual(f.stat().st_size, 10 * 1024 * 1024)

    def test_gifts_are_the_real_bundle_gifts(self):
        """A card may only promise the price and gifts the store gives with its bundle."""
        content = (ROOT / "build" / "content.py").read_text()
        bundles = {1: ("29.99", "1 bottle"), 3: ("59.98", "Buy 2, Get 1"), 5: ("89.97", "Buy 3, Get 2")}
        subscription = {1: ("23.99", "Subscribe & save 20%")}  # selling plan 8841035992, 1 bottle
        for d in CARD_DIRS:
            c = B.CARDS[d.name[:2]]()
            src = self._html(d).read_text()
            text = visible_text(src)
            with self.subTest(card=d.name):
                if c.get("no_price"):  # a no-price card names no bundle, deal or gift
                    self.assertNotRegex(text, r"\$\d")
                    self.assertNotRegex(text.lower(), r"buy \d|bottles|mystery")
                    if "guide" in text.lower():  # only the guide every order gets, said as digital
                        self.assertIn("No-Fight Spray Method", text)
                        self.assertIn("Every order:</strong> The No-Fight Spray Method", content)
                        self.assertIn("emailed with your order", text)
                        for other in ("Kiss Test Tracker", "Vet-Visit Ready Card"):
                            self.assertNotIn(other, text)
                    continue
                price, deal = bundles[c["bundle"]] if c.get("plan") != "subscribe" else subscription[c["bundle"]]
                self.assertIn(f"${price}", text)
                self.assertIn(deal, text)
                if 'class="sheet"' in src:  # card 01 lists the 3-bottle guides by name
                    self.assertIn('data-noclick aria-label="Open your free gifts"', src)
                    for name in ("No-Fight Spray Method", "30-Day Kiss Test Tracker", "Vet-Visit Ready Card"):
                        self.assertIn(name, text)
                        self.assertIn(name, content)
                if c["bundle"] in (1, 3):
                    self.assertNotIn("mystery", text.lower())  # the mystery gift is 5 bottles only
                if c["bundle"] == 1:  # 1 bottle comes with exactly one guide: the No-Fight Spray Method
                    for other in ("Kiss Test Tracker", "Vet-Visit Ready Card"):
                        self.assertNotIn(other, text)
                if "guide" in text.lower():
                    self.assertRegex(text, r"(emailed with your order)")  # digital gifts: say so

    def test_subscription_terms_are_disclosed(self):
        """A Subscribe & save card states the recurring terms next to the price, and the one-time price too."""
        content = (ROOT / "build" / "content.py").read_text()
        self.assertIn("Delivered every 30 Days or cancel anytime", content)  # the store's own selling plan
        for d in CARD_DIRS:
            c = B.CARDS[d.name[:2]]()
            if c.get("plan") != "subscribe":
                continue
            with self.subTest(card=d.name):
                text = visible_text(self._html(d).read_text())
                self.assertIn("Delivered every 30 days", text)
                self.assertIn("cancel anytime", text)
                self.assertIn("$29.99 one time", text)   # the non-subscription choice is shown
                self.assertIn("about $0.80 a day", text)  # 23.99 / 30

    def test_versus_card_uses_the_store_comparison(self):
        """The brush-vs-spray scoreboard only says what the product page's comparison table says."""
        content = (ROOT / "build" / "content.py").read_text()
        for d in CARD_DIRS:
            src = self._html(d).read_text()
            if 'class="vs"' not in src:
                continue
            with self.subTest(card=d.name):
                self.assertIn("No wrestling match", content)
                self.assertIn("Done in about 10 seconds", content)
                self.assertIn("lips clamped, head twisting", content)
                for _k, bad, good in B.SCORE:
                    self.assertIn(good, visible_text(src))
                self.assertEqual(B.VS_FLIPS, tuple(sorted(B.VS_FLIPS, reverse=True)))
                self.assertLess(B.VS_FLIPS[0], B.VS_START)        # nothing is flipped before the player drags
                self.assertLess(B.VS_FINISH_BELOW, B.VS_START)       # a real drag left is needed to finish by dragging

    def test_live_claims_gate(self):
        """Publishing build/policies.py's refund policy is exactly what turns check_live_claims.py from HOLD to OK."""
        import sys
        sys.path.insert(0, str(ROOT / "build"))
        import policies
        gspec = importlib.util.spec_from_file_location("check_live_claims", EC / "check_live_claims.py")
        G = importlib.util.module_from_spec(gspec)
        gspec.loader.exec_module(G)
        planned = re.sub(r"<[^>]+>", " ", policies.refund_policy())
        self.assertTrue(G.guarantee_is_live(htmlmod.unescape(planned)))
        today = ("Refund policy Updated November 30, 2026 Change-of-mind purchases Our standard policy does not offer "
                 "change-of-mind returns or exchanges. Damaged, defective or incorrect items Please contact us within seven days.")
        self.assertFalse(G.guarantee_is_live(today))
        self.assertEqual(G.HOLD_CARDS, sorted(f"{d.name}" for d in CARD_DIRS if d.name[:2] in HOLD_UNTIL_POLICY_LIVE))

    def test_video_cards_are_autoplay_safe(self):
        """A video end card plays muted, inline and looping in any WebView, with the clip inside the file."""
        for d in CARD_DIRS:
            src = self._html(d).read_text()
            if "<video" not in src:
                continue
            with self.subTest(card=d.name):
                tag = re.search(r"<video\b[^>]*>", src).group(0)
                for attr in ("muted", "playsinline", "webkit-playsinline", "autoplay", "loop"):
                    self.assertIn(attr, tag)
                self.assertNotIn("poster=", tag)  # the still frame is an <img> underneath, so a blocked video stays see-through
                self.assertIn('<img class="poster" src="data:image/jpeg;base64,', src)
                self.assertNotIn("controls", tag)
                self.assertRegex(tag, r'\ssrc="data:video/mp4;base64,[A-Za-z0-9+/=]{1000,}"')  # the clip is inside the file and plays without scripts
                self.assertIn("URL.createObjectURL(new Blob(", src)  # fallback for WebViews that refuse data: video
                self.assertRegex(src, r'<img class="anim" src="data:image/webp;base64,[A-Za-z0-9+/=]{1000,}"')  # loops where video is blocked
                self.assertIn("html.is-playing .vid video{opacity:1}", src)  # a blocked video never covers the loop
                self.assertLess(self._html(d).stat().st_size, 5 * 1024 * 1024)
                self.assertIn("prefers-reduced-motion", src)
                c = B.CARDS[d.name[:2]]()
                with Image.open(B.ASSETS / B.POSTER_06) as im:
                    self.assertAlmostEqual(im.width / im.height, 9 / 16, delta=0.01)

    def test_before_goal_card_frames_the_photos_honestly(self):
        """The teeth photos are the supplier's, cleaned up: never shown as the spray's results (FTC Act s.5)."""
        d = next(d for d in CARD_DIRS if d.name.startswith("07"))
        text = visible_text(self._html(d).read_text())
        self.assertIn("The goal", text)
        self.assertIn("Get there with your vet", text)                 # the product page's own framing (hsx-goal)
        self.assertIn("Supplier photos, not results of this spray", text)
        self.assertIn("Hardened tartar needs a professional cleaning", text)
        self.assertNotRegex(text, r"(?i)\bafter\b|\bresults? in\b|\bwhiter\b|\bin \d+ (days|weeks)\b")

    def test_interactions_never_click_out_by_themselves(self):
        for d in CARD_DIRS:
            src = self._html(d).read_text()
            if not re.search(r"<[^>]*\sdata-noclick", src):  # only cards with an interactive element
                continue
            with self.subTest(card=d.name):
                self.assertIn("hsxLockUntil", src)        # accidental-tap guard after a reveal
                self.assertIn("window.hsxReveal", src)    # verifier + stills hook
                self.assertNotRegex(src, r"setTimeout\([^)]*(?:open|hsxEndcard\.open)\(")  # no timed click-out

    def test_spray_card_ingredients_are_on_the_label(self):
        content = (ROOT / "build" / "content.py").read_text().lower()
        for d in CARD_DIRS:
            src = self._html(d).read_text()
            if 'class="scene"' not in src:
                continue
            with self.subTest(card=d.name):
                for _icon, name, sub in B.INGREDIENTS:
                    self.assertIn(name, visible_text(src))
                for word in ("green tea", "lactobacillus", "menthol", "xylitol"):
                    self.assertIn(word, content)  # every ingredient claim is on the product page too

    def test_wheel_is_honest(self):
        for d in CARD_DIRS:
            src = self._html(d).read_text()
            if 'class="wheel"' not in src:
                continue
            with self.subTest(card=d.name):
                self.assertIn("Every spin wins", visible_text(src))
                # every segment is a real store offer
                real = {"2 FREE": "Buy 3, get 2 free", "1 FREE": "Buy 2, get 1 free", "20% OFF": "Subscribe",
                        "FREE": "No-Fight Spray Method", "3 FREE": "Kiss Test Tracker", "MYSTERY": "mystery"}
                for big, *_ in B.WHEEL:
                    self.assertIn(big, real, f"wheel segment {big!r} is not mapped to a store offer")
                self.assertEqual(B.WHEEL[0][0], "2 FREE")   # the segment the wheel lands on
                self.assertIn("target=-30", src)            # -30 deg puts segment 0 under the pin

    def test_prices_are_real(self):
        for d in CARD_DIRS:
            with self.subTest(card=d.name):
                text = visible_text(self._html(d).read_text())
                prices = set(re.findall(r"\$(\d+\.\d\d)", text))
                if B.CARDS[d.name[:2]]().get("no_price"):
                    self.assertFalse(prices, "this card is meant to show no price")
                    continue
                self.assertTrue(prices, "an end card should show its price")
                self.assertLessEqual(prices, ALLOWED_PRICES, prices - ALLOWED_PRICES)

    def test_no_banned_claims(self):
        for d in CARD_DIRS:
            with self.subTest(card=d.name):
                text = visible_text(self._html(d).read_text()).lower()
                declared = B.CARDS[d.name[:2]]().get("claims", ())
                for pat in BANNED:
                    if any(pat in CLAIM_UNLOCKS.get(c, ()) for c in declared):
                        continue  # a declared, sourced claim (see test_declared_claims_are_backed)
                    self.assertIsNone(re.search(pat, text), f"{d.name}: banned claim /{pat}/")

    def test_declared_claims_are_backed(self):
        """Free shipping and the 90-day guarantee only appear on cards that declare them, worded as the store words them."""
        content = (ROOT / "build" / "content.py").read_text()
        policies = (ROOT / "build" / "policies.py").read_text()
        for d in CARD_DIRS:
            c = B.CARDS[d.name[:2]]()
            declared = c.get("claims", ())
            self.assertLessEqual(set(declared), set(CLAIM_UNLOCKS), f"{d.name}: unknown claim")
            text = visible_text(self._html(d).read_text())
            with self.subTest(card=d.name):
                if "free_shipping" in declared:
                    self.assertIn("Shipping is free on every order", content)
                    self.assertIn("Free standard shipping", text)  # Express is paid: the fine print says standard
                if "guarantee_90" in declared:
                    self.assertIn("within 90 days of delivery", content)        # content.GUARANTEE_TERMS
                    self.assertIn("90-day money-back guarantee", policies)      # the refund policy to publish
                    self.assertIn("90-day money-back guarantee", text)
                    self.assertIn("within 90 days of delivery", text)           # the terms, not just the badge
                    self.assertIn(d.name[:2], HOLD_UNTIL_POLICY_LIVE)          # documented gate

    def test_category_reviews_are_verbatim_and_disclosed(self):
        """Review cards quote real reviews of OTHER brands, word for word, and say so (FTC 16 CFR 465)."""
        cmod = B._store_content()
        for d in CARD_DIRS:
            c = B.CARDS[d.name[:2]]()
            if "category_reviews" not in c.get("claims", ()):
                continue
            src = self._html(d).read_text()
            text = visible_text(src)
            with self.subTest(card=d.name):
                self.assertIn("Real reviews of daily dental sprays", text)
                self.assertIn("reviews of other brands", text)
                self.assertIn("not of Housueioae", text)
                self.assertNotIn("Amazon", text)                                       # owner: no Amazon on the card
                for r, excerpt, _mark in B.review_picks_09():
                    lead = "Review" if r["platform"] in B.HIDE_PLATFORMS_09 else f"{r['platform']} review"
                    self.assertIn(f"{lead} of {r['product']}", text)                   # names the product it reviews
                    for part in excerpt.strip("…").split("…"):
                        self.assertIn(part.strip(), r["quote"])                       # verbatim
                    self.assertIn(f'aria-label="{r["stars"]} out of 5 stars from this reviewer"', src)  # the reviewer's real stars
                    self.assertIn(r, cmod.REVIEWS)

    def test_owner_vet_image_carries_no_vet_claim(self):
        """Card 10 uses the owner's image of a woman in scrubs. Nothing on the card may call her a vet
        or the product vet-backed, the clinic sign and the misspelled baked header stay covered, and
        the owner's decision is written down (FTC 16 CFR 255; CLAIMS-CHECKLIST "Vet authority")."""
        d = next(d for d in CARD_DIRS if d.name.startswith("10"))
        html = self._html(d).read_text()
        self.assertNotRegex(visible_text(html), r"(?i)\bvet|veterinar|clinic|doctor|dvm|healthy|recommend")
        self.assertIn('class="cover"', html)
        self.assertEqual(B.PHOTO_10, "hsx-10-owner-vet-image.jpg")
        doc = " ".join(B.card_10.__doc__.split())
        for phrase in ("use our image", "Veterinary Care", "HOUSEUEIOAE", "16 CFR 255"):
            self.assertIn(phrase, doc)

    def test_build_is_reproducible(self):
        for d in CARD_DIRS:
            with self.subTest(card=d.name):
                fresh = B.render(B.CARDS[d.name[:2]]())
                self.assertEqual(fresh, self._html(d).read_text(),
                                 "run python3 ads/pangle-endcards/build_endcards.py")

    def test_brand_tokens_match_theme(self):
        css = (ROOT / "theme" / "assets" / "hsx-pdp.css").read_text()
        for k, v in B.TOKENS.items():
            with self.subTest(token=k):
                self.assertRegex(css, rf"--hsx-{k}:\s*{re.escape(v)}")


if __name__ == "__main__":
    unittest.main()
