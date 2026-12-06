# Housueioae checkout restyle: Ouyify editor (task for Claude Cowork)

**For:** Claude Cowork, or any Claude that can control the owner's Chrome (Claude in Chrome).
**Store:** `1trtar-qv` (Housueioae). The owner is already logged in to Shopify admin in Chrome.
**Goal:** make the Ouyify checkout match the sales page's look, remove every claim the store can't back, then save it.
**Time:** about 15–25 minutes.

---

## How to use this file

**Option A (easiest):** put this file in the folder Cowork can see, then send Cowork:

```
Read OUYIFY-CHECKOUT-COWORK.md and do the whole task in it, in my Chrome, where I'm logged in to Shopify.
Follow the hard rules exactly. Never click "Reset to Default".
When you finish, give me the report from section 9, with the four screenshots.
```

**Option B:** paste the whole file into Cowork, starting at the "Task" line below.

---

## Task

You are restyling the Ouyify checkout for the Housueioae brand. Ouyify is a private Shopify app with its own checkout; the card, Apple Pay and PayPal buttons on the sales page send shoppers there. You do this in the owner's Chrome, where they are logged in to Shopify. Work only in the app's layout editor:

**Editor:** https://admin.shopify.com/store/1trtar-qv/apps/ouyify-12/app/funnel-checkout-layout-view/20693

**Sales page (the look to match):** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray
(sunflower yellow `#F5B400`, ink `#1A1A1A`, cream `#FFF8E8`, Poppins, pill-shaped buttons)

### Editor layout

- **Top right:** `Reset to Default`, `Refresh Preview`, `Save`.
- **Left:** the Components list, with a show checkbox per component and a `Page Basic Config` entry. Components seen on 2026-12-06: Mobile Order Summary, Checkout Header, Countdown, Express Checkout, Contact, Delivery, Shipping Method, Tip, Payment > Credit Card Form, and more further down.
- **Middle:** Live Preview, with `Desktop` / `Mobile` toggles.
- **Right:** `Base` and `Theme` tabs.
- The app runs inside Shopify admin, in an embedded frame. If clicks or typing don't register, click inside the app area first.

---

## 1. Hard rules (read first, follow throughout)

1. **NEVER click `Reset to Default`.** It wipes the whole layout. If a confirm dialog for it appears by accident, click Cancel.
2. **Don't change** prices, products, variants, quantities, shipping rates, payment providers, payment settings or subscription settings, in this app or anywhere else in Shopify.
3. **Don't change** the PayPal, Apple Pay or Google Pay button colours or styles. The providers set those.
4. **Don't turn off** anything a shopper needs to pay: Contact, Delivery (address), Shipping Method, Payment, Credit Card Form, Express Checkout, Checkout Header (it holds the logo), Order Summary or Mobile Order Summary. Restyle them; never hide them.
5. **Don't add** text, badges or claims that aren't in this file. Only the three lines in section 5 may be added.
6. **Don't write** custom CSS or code. If the editor has a Custom CSS / Custom code box, write down what's in it (section 9) and leave it alone.
7. **Don't leave** the editor page with unsaved changes. Navigating away may lose them.
8. If something fails 2–3 times, or a setting doesn't exist, **stop trying that item**. Write it under "Couldn't change" in the report and go on to the next one.
9. If anything is unclear, or looks like it would change money, products or payments, **stop and ask the owner** before you go ahead.

---

## 2. Before you change anything

1. Open the editor URL. Wait until the Live Preview has loaded.
2. Take two **"before" screenshots** of the Live Preview:
   - `01-before-desktop.png` (Desktop toggle)
   - `02-before-mobile.png` (Mobile toggle)
3. **Write down the current value** of every field you are about to change: Base tab, Theme tab and each component's on/off state. Save these notes as `ouyify-before-settings.md` next to the screenshots. This is the only way back if something goes wrong, because the app has no undo apart from not saving.
4. Write down the current logo's image URL (or file name). That's the logo with "Housueioae / Served 10,000+ customers" and customer faces.

Save all screenshots and notes in one folder, e.g. `~/Desktop/ouyify-checkout-restyle/`.

---

## 3. Page Basic Config > Base tab

Click **Page Basic Config** on the left, then the **Base** tab on the right.

| Field | Set it to |
|---|---|
| **Page Title** | Leave it as **`Secure Checkout`**. |
| **Favicon URL** | `https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-mark-512.png?v=1796559731` |
| **Logo** | **Remove** the current logo (the "Served 10,000+ customers" one with faces). Replace it with `https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout.png?v=1796559731` |
| **Logo width** | About **180 px**. Untick **Auto** first if it's ticked. If there's a separate mobile width, set it to **140 px**. |
| **Dark-header / reverse logo** | **Only if** the editor asks for one: `https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout-reverse.png?v=1796559731`. Otherwise skip it. |

**If the logo field takes only an upload, not a URL:**
1. Open the logo URL above in a new tab and save the image to Downloads (it's a 1200 × 237 transparent PNG, about 41 KB).
2. Go back to the editor, delete or remove the old logo, and upload the downloaded file.
3. Close the extra tab.

**Check:** the new logo reads "housueioae · FRESH BREATH · PET ORAL CARE". It must **not** say "Served 10,000+ customers" or show faces. In the preview it should look crisp, not blurry or stretched.

---

## 4. Theme tab

Click the **Theme** tab. The app's field names may differ from these, so match each field by **meaning**.

**How to set a colour:** click the hex text box next to the swatch, select all (Ctrl/Cmd + A), type the value with the `#`, then press **Enter** or **Tab**. Check that the swatch and the preview both changed. If the value didn't stick, try once more, then note it.

### Colours

| Meaning (possible field names) | Value |
|---|---|
| Page background (Background, Body background, Main background) | `#FFFCFA` |
| Order summary / sidebar background (Summary background, Sidebar, Right column, Cart background) | `#FFF8E8` |
| Main text (Text colour, Primary text, Heading colour) | `#1A1A1A` |
| Secondary text (Secondary text, Muted text, Label colour, Placeholder) | `#5E574E` |
| Borders and field outlines (Border colour, Input border, Divider) | `#E6DCCB` |
| Field background (Input background, Form field background) | `#FFFFFF` |
| Accent / focus (Accent, Focus colour, Active, Highlight, Checkbox/radio selected) | `#F0A000` |
| Links (Link colour) | `#1A1A1A` (underlined, if there's an option) |
| Errors (Error colour, Danger) | `#E31C23` |

### Primary button (Pay now / Complete order)

| Setting | Value |
|---|---|
| Background | `#F5B400` |
| Text | `#1A1A1A` |
| Border | 2 px, `#1A1A1A` (if the editor offers it) |
| Hover background | `#F0A000` |
| Corner radius | Fully rounded (pill): `999` px, or the editor's maximum / "Pill" / "Round" option |
| Height | 56–60 px (use 58 if there's a number field) |

### Secondary buttons (Back, Apply discount, Continue shopping, …)

| Setting | Value |
|---|---|
| Background | `#FFFFFF` |
| Text | `#1A1A1A` |
| Border | 1 px, `#1A1A1A` |

### Font and corners

| Setting | Value |
|---|---|
| Font | **Poppins**. If it's not in the list, use **Montserrat**; if neither is there, the default sans-serif. |
| Field (input) corner radius | `12` px |
| Card / section / box corner radius | `12` px |

**Leave** the PayPal, Apple Pay and Google Pay button colours as they are.
Any Theme field not listed here: **leave it as it is** and list it in the report.

---

## 5. Components (left list)

Scroll the Components list **all the way to the bottom**. Expand every group, especially **Payment**, so you can see its sub-items. Then go through each component and sub-item and decide with the table below. For each one that has its own settings, open it and check its text.

### Keep these OFF

- **Countdown** (already off; make sure it stays off)
- **Tip** (already off; make sure it stays off)

### Turn OFF anything that makes a claim the store can't back

| If a component or sub-item shows… | Why it goes | Action |
|---|---|---|
| A countdown, "reserved for 10:00" or any timer | Fake urgency | **OFF** |
| A stock counter ("only N left") or "X people are viewing" | Invented numbers | **OFF** |
| Reviews, star ratings or testimonials | The product has **0 reviews** | **OFF** |
| A "Money-back guarantee", "30-day guarantee" or "Risk-free" badge | The policy covers only damaged or wrong items reported within 7 days | **OFF** |
| A "Free shipping" badge or claim | Free shipping isn't confirmed | **OFF** (see the note below) |
| "Made in USA" | Not true | **OFF** |
| "As seen on" / press logos | Not true | **OFF** |
| Trustpilot, award or "secured by Norton/McAfee"-style badges | The store doesn't hold them | **OFF** |
| "Served 10,000+ customers" or any customer count, anywhere | The store has **0 orders** | **Remove** the text, or turn the block **OFF** |

**Fine to keep:** card-brand logos (Visa, Mastercard, Amex, …), PayPal, Apple Pay and Google Pay logos.

**Note on shipping:** if "Free shipping" is the **name of an actual shipping rate** in the Shipping Method list, that comes from the shipping settings. **Don't change it.** Just write it down in the report. Only marketing badges or banners that claim free shipping get turned off.

### Add-ons must start UNTICKED

For **shipping protection, insurance, an order bump, extra bottles or any other add-on**:
- If it has a "checked by default" / "pre-selected" / "default on" setting, set it **OFF / unticked**.
- Don't change its price or product.
- If it shows ticked in the preview and there's no setting to untick it by default, **turn the component OFF** and note it in the report.

### Text / trust / notice blocks

If there's a free-text, trust or notice block (for example under the pay button, or in the footer), its text may be **only** these lines. Use them where they fit, remove everything else, and don't invent anything new:

```
Secure checkout. Card, Apple Pay or PayPal.
```
```
Ships in 1–3 business days, then an estimated 10–20 business days in transit.
```
```
Questions? support@housueioae.com · +1 (507) 650-6299
```

If there's only one block, use the first line. If there are three, use one line each.

**Pay button label:** leave the app's default **unless** it contains a claim (e.g. "Risk-free"). In that case change it to `Complete my order`.

### Keep ON (restyle, don't hide)

Mobile Order Summary, Checkout Header, Express Checkout, Contact, Delivery, Shipping Method, Payment, Credit Card Form, the order summary, and any policy or footer links (refund, privacy, terms). These are needed to check out, or they're harmless.

---

## 6. Don't touch

- Prices, compare-at prices, discounts, products, variants, bundles, quantities
- Shipping rates and shipping zones
- Payment providers and payment settings
- Subscription settings (Subscribe & save)
- Express checkout provider button styles
- Custom CSS / custom code boxes (record them only)
- `Reset to Default`

---

## 7. Preview and check

1. Click **Refresh Preview**.
2. **Desktop** preview, check that:
   - [ ] the new logo shows, crisp, about 180 px wide; no "Served 10,000+ customers", no faces
   - [ ] the page background is warm white and the order summary is cream (`#FFF8E8`)
   - [ ] the pay button is sunflower yellow with dark text, pill-shaped, with a dark border if that was available
   - [ ] fields have 12 px corners and light beige borders
   - [ ] text is ink-dark; the font is Poppins (or the fallback)
   - [ ] nothing anywhere claims customers, reviews, stars, guarantees, free shipping, stock, timers or badges
   - [ ] no add-on is ticked
   - [ ] PayPal, Apple Pay and Google Pay buttons look like their normal provider buttons
3. Switch to **Mobile** and check the same list. Also check that:
   - [ ] the logo isn't cut off or too big
   - [ ] the pay button is full-width and easy to tap
   - [ ] the mobile order summary is cream
4. Fix anything that's off, then **Refresh Preview** again.

---

## 8. Save and confirm

1. Click **Save**. Wait for a success message.
2. **Reload the editor page.** Check that the logo, favicon, colours and component on/off states are still the saved values. That proves the save worked.
3. Click **Refresh Preview**, then take the **"after" screenshots**:
   - `03-after-desktop.png`
   - `04-after-mobile.png`
4. If Save shows an error, try once more. If it still fails, **stop** and report the exact error message. Don't keep clicking.

Don't try to open the live checkout URL itself to check. Automated browsers get "Unauthorized" there; the owner will test it on a phone.

---

## 9. Report back (fill this in)

```
## Ouyify checkout restyle — report

Saved: yes / no   (time: …)   Persisted after reload: yes / no

### Base
| Field | Before | After |
|---|---|---|
| Page Title | … | Secure Checkout |
| Favicon URL | … | …hsx-mark-512.png… |
| Logo | … (old "Served 10,000+" image) | …hsx-logo-checkout.png… |
| Logo width | … | 180 px (mobile: …) |
| Dark-header logo | … | … / not offered |

### Theme
| Field (app's name) | Before | After |
|---|---|---|
| … | … | … |

### Components
| Component / sub-item | Before | After | Why |
|---|---|---|---|
| Countdown | off | off | fake urgency |
| Tip | off | off | — |
| … | … | … | … |

### Add-ons
| Add-on | Was pre-ticked? | Now |
|---|---|---|

### Text blocks
| Block | Old text | New text |
|---|---|---|

### Couldn't change (and why)
- …

### Left as is / found but not touched
- Custom CSS box contents: …
- Shipping rate names: …
- Theme fields not in the brief: …

### Screenshots
01-before-desktop.png, 02-before-mobile.png, 03-after-desktop.png, 04-after-mobile.png
(folder: …)
```

---

## 10. Troubleshooting

| Problem | What to do |
|---|---|
| Clicks or typing don't register | The app is in an embedded frame. Click inside the app area, then try again. Scroll the right panel, not the whole page. |
| A colour won't stick | Type into the hex text box (not the swatch), press Enter, then click somewhere else. If it still won't stick, note it. |
| The logo field takes only an upload | Download the PNG (section 3), then upload it. |
| The preview didn't change | Click **Refresh Preview**. Some changes show only after a refresh. |
| Logged out / session expired | Stop and ask the owner to log in again. Don't type passwords. |
| A confirm dialog appears | Read it. If it's for Reset, deleting or discarding, click **Cancel**. |
| An unexpected setting looks like price, payment or subscription | Don't touch it. Note it in the report. |
| Save fails twice | Stop. Report the error text. Don't leave the page, or the changes will be lost. |

---

## 11. After Cowork finishes (owner, on your phone)

The checkout blocks automated browsers, so this last check is yours:

1. On your phone, open https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray
2. Choose **Buy 2 + Get 1 Free**, then tap **Pay with debit/credit card**.
3. Check that the checkout shows:
   - the new logo, cream summary and yellow pay button with dark text
   - the right item and price: **$47.98 with Subscribe & save, $59.98 without**
   - no add-on ticked, and no claims about customers, reviews or guarantees
4. Place one real order to confirm the payment goes through and the confirmation email arrives.

---

## Reference: brand values

| Token | Value |
|---|---|
| Sunflower (primary button) | `#F5B400` |
| Sunflower hover / accent | `#F0A000` |
| Ink (text, links, button text and border) | `#1A1A1A` |
| Secondary text | `#5E574E` |
| Cream (order summary) | `#FFF8E8` |
| Warm white (page) | `#FFFCFA` |
| Border | `#E6DCCB` |
| Field background | `#FFFFFF` |
| Error | `#E31C23` |
| Font | Poppins → Montserrat → default sans |
| Corners | buttons: pill (999 px) · fields and cards: 12 px |
| Pay button height | 56–60 px, full width on mobile |

| Asset | URL | Size |
|---|---|---|
| Checkout logo (light background) | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout.png?v=1796559731 | 1200 × 237 transparent PNG |
| Logo for a dark header | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout-reverse.png?v=1796559731 | 1200 × 237 transparent PNG |
| Favicon | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-mark-512.png?v=1796559731 | 512 × 512 transparent PNG |

All three links were checked on 2026-12-06: each returns 200 `image/png`.

Source brand sheet: `brand/housueioae-oral-spray/CHECKOUT-BRAND.md` (branch `claude/epic-feynman-k4uvin`).
