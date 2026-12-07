"""Is the store ready for the end cards that promise a 90-day guarantee?

    python3 ads/pangle-endcards/check_live_claims.py

Card 05 says "90-day money-back guarantee". An ad may only promise what the
store honours, so it runs only once the live refund policy says the same.
This reads the public refund policy page and exits 0 when it promises a
90-day money-back guarantee, 1 when it doesn't (do not run card 05 yet).

Free standard shipping is a store setting (Shopify admin, Shipping and
delivery: Standard $0.00), not a public page; it was checked in the admin on
2026-12-07 and is noted in README.md.
"""
from __future__ import annotations

import html
import re
import sys
import urllib.request

POLICY_URL = "https://housueioae.com/policies/refund-policy"
HOLD_CARDS = ["05-simple-promise"]


def policy_text(url: str = POLICY_URL) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "endcard-claims-check/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "replace")
    raw = re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def guarantee_is_live(text: str) -> bool:
    """The spray's own guarantee clause (build/policies.py), not just any "90" on the page."""
    t = re.sub(r"\s+", " ", text.lower())
    return ("90-day money-back guarantee" in t and "pet oral care spray" in t
            and bool(re.search(r"within 90 days of delivery", t)))


def main() -> int:
    text = policy_text()
    if guarantee_is_live(text):
        print(f"OK   the live refund policy promises the 90-day guarantee: {', '.join(HOLD_CARDS)} can run")
        return 0
    print(f"HOLD the live refund policy does not promise a 90-day money-back guarantee ({POLICY_URL}).")
    print(f"     Do not run {', '.join(HOLD_CARDS)} until the refund policy from build/policies.py is published.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
