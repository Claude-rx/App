"""The store's Refund Policy, Return Policy page and Shipping Policy page, as the sales page states them.

v9 (owner's decisions, 2026-12-07):
- a 90-day money-back guarantee on the Pet Oral Care Spray, refund with no return needed;
- free standard shipping on every order.

The page's lines come from build/content.py (FREE_SHIPPING, GUARANTEE_*); this module writes the same terms into
the policies so the two never disagree. tests/test_page.py checks both directions. The other seven products keep
the store's standard terms (no change-of-mind returns), so the guarantee is scoped to the spray by name.

Usage:  python3 build/policies.py <out dir>   writes refund.html, return-page.html and shipping-page.html
        (the bodies sent with shopPolicyUpdate and pageUpdate; see README "Policies").
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C  # noqa: E402

UPDATED = "December 7, 2026"
PRODUCT = "Pet Oral Care Spray"
CONTACT = f"Customer support: {C.SUPPORT_EMAIL} | {C.SUPPORT_PHONE}."


def refund_policy():
    """Shop policy REFUND_POLICY; the Return Policy page carries the same text."""
    return "".join([
        f"<p>Updated {UPDATED}</p>",
        f"<p>{C.GUARANTEE_DAYS}-day money-back guarantee: {PRODUCT}<br>"
        f"If you're not happy with the {PRODUCT} for any reason, email {C.SUPPORT_EMAIL} within {C.GUARANTEE_DAYS} days of delivery "
        "with your order number. We'll refund the full price you paid for that order to your original payment method. You don't need to "
        "send the product back. For Subscribe &amp; save orders, each delivery has its own "
        f"{C.GUARANTEE_DAYS} days from the date it was delivered. Digital gifts included with the order are yours to keep.</p>",
        "<p>Other products: change-of-mind purchases<br>For our other products, our standard policy does not offer change-of-mind "
        "returns or exchanges. This does not restrict statutory cancellation, return, refund or other rights that apply to your purchase.</p>",
        "<p>Damaged, defective or incorrect items<br>Please contact " + C.SUPPORT_EMAIL + " promptly, preferably within seven calendar "
        "days after delivery. Include your order number, purchase email, a description and clear photos or video of the item and packaging. "
        "This reporting request does not shorten any mandatory legal entitlement or the guarantee above.</p>",
        "<p>We review the circumstances and may provide a replacement, partial refund or full refund, as appropriate and required by applicable law.</p>",
        "<p>Return instructions<br>Contact us before sending anything back. We will provide written instructions if a return is required. "
        "Do not send packages to our registered office without instructions.</p>",
        "<p>Refund timing<br>Approved refunds normally go to the original payment method. Allow approximately 7–12 business days after "
        "initiation for your payment provider to post the credit. Contact your provider, then our support team if the credit remains missing.</p>",
        f"<p>{CONTACT}</p>",
    ])


def shipping_page():
    """The Shipping Policy page: free standard shipping on every order (was $5.99, free over $45.98)."""
    return "\n".join([
        f"<p>Updated {UPDATED}</p>",
        "<p>Processing and delivery<br>Orders normally require 1–3 business days of preparation. International transit generally takes "
        "10–20 business days after dispatch. These are estimates; customs, carrier operations and holidays can cause delays.</p>",
        "<p>Shipping charges<br>Standard shipping is free on every order. Delivery is available only to eligible destinations shown at "
        "checkout. Review the final total before paying. Import duties and destination taxes may apply unless checkout states they are included.</p>",
        "<p>Tracking and changes<br>Available tracking details are emailed after dispatch. Allow 24–72 hours for the first update. Items may "
        f"arrive in separate parcels. For corrections, contact {C.SUPPORT_EMAIL} within 12 hours of ordering; changes are not guaranteed once processing begins.</p>",
        "<p>Delivery problems<br>Contact us if tracking has not changed for over seven days, a parcel is missing or an item arrives damaged. "
        "Carrier-confirmed lost parcels qualify for a replacement, subject to availability and applicable rights. Please follow carrier "
        "collection instructions and provide an accurate address.</p>",
        "<p>Nothing in this policy limits mandatory consumer rights.</p>",
        f"<p>Questions: {C.SUPPORT_EMAIL} | {C.SUPPORT_PHONE}.</p>",
    ])


def write(out):
    os.makedirs(out, exist_ok=True)
    for name, body in (("refund.html", refund_policy()), ("return-page.html", refund_policy()), ("shipping-page.html", shipping_page())):
        with open(os.path.join(out, name), "w", encoding="utf-8") as fh:
            fh.write(body)
    return out


if __name__ == "__main__":
    print(write(sys.argv[1] if len(sys.argv) > 1 else "."))
