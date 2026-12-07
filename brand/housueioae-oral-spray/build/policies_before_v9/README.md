# Store policies before v9

The bodies as they stood on 2026-12-07 before the v9 update (read with the Admin API that day):

- `refund-policy.html`: shop policy REFUND_POLICY (gid://shopify/ShopPolicy/48495788248, last updated 2026-12-01)
- `return-policy-page.html`: page Return Policy (gid://shopify/Page/162366718168)
- `shipping-policy-page.html`: page Shipping Policy (gid://shopify/Page/162366652632)

To roll back, send each body with shopPolicyUpdate / pageUpdate. The v9 bodies come from build/policies.py.
