# Housueioae thank-you page restyle (task for Claude Cowork)

**For:** Claude Cowork, or any Claude that can control the owner's Chrome (Claude in Chrome).
**Store:** `1trtar-qv` (Housueioae). The owner is already logged in to Shopify admin in Chrome.
**Goal:** every page a buyer sees after paying looks like the Housueioae brand, says only true things, and gives the next steps.
**Time:** about 20–30 minutes.
**Do this after** `OUYIFY-CHECKOUT-COWORK.md` (the checkout restyle), or in the same session. The thank-you page may share that editor's logo and theme settings.

---

## How to use this file

**Option A (easiest):** put this file in the folder Cowork can see, then send Cowork:

```
Read THANK-YOU-PAGE-COWORK.md and do Parts A and B in my Chrome, where I'm logged in to Shopify.
Follow the hard rules exactly. Never click "Reset to Default". Don't touch tracking pixels, prices or products.
Skip Part C unless I say so.
When you finish, give me the report from section 7, with the screenshots.
```

To have Cowork also add the free-guide links to the order emails, add this line: `Also do Part C.`

**Option B:** paste the whole file into Cowork, starting at the "Task" line below.

---

## Task

You are branding the pages a Housueioae buyer sees after paying. You do this in the owner's Chrome, where they are logged in to Shopify. There are two places to change:

| Part | Page | Who sees it | Where it's edited |
|---|---|---|---|
| **A** | **Ouyify thank-you page** | Everyone who pays with the sales page's card, Apple Pay or PayPal buttons. This is the main one. | The Ouyify app, in Shopify admin |
| **B** | **Shopify Thank you + Order status pages** | Buyers who open "View your order" in an email, and anyone who checks out through Shopify's own checkout (for example via Add to cart) | Shopify admin > Settings > Checkout > Customize |

**Why this has to be done by hand:** Ouyify has no API for its editor. Shopify allows checkout branding through its API only on Plus or development stores, and this store is on the Shopify plan (confirmed on 2026-12-07).

**Sales page (the look to match):** https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray
(sunflower yellow `#F5B400`, ink `#1A1A1A`, cream `#FFF8E8`, Poppins, pill-shaped buttons)

**Checkout editor (to find Part A from):** https://admin.shopify.com/store/1trtar-qv/apps/ouyify-12/app/funnel-checkout-layout-view/20693

---

## 1. Hard rules (read first, follow throughout)

1. **NEVER click `Reset to Default`**, or any "reset", "restore defaults" or "delete page/funnel" button. If a confirm dialog for one appears by accident, click Cancel.
2. **Don't touch tracking.** That means pixels, conversion or purchase events, TikTok, Meta/Facebook, Google or analytics IDs, "Customer events", "Additional scripts" and any script or code box. The thank-you page is where purchases are counted for ads; breaking it breaks ad reporting.
3. **Don't change** prices, products, variants, discounts, upsell or downsell offers, shipping rates, payment settings or subscription settings.
4. **Don't change** Shopify's checkout settings page itself (Settings > Checkout: contact method, required fields, tipping, order processing, marketing options). Part B only uses the **Customize** editor.
5. **Don't create, duplicate, publish or delete** checkout configurations in Shopify. Edit only the one that's live.
6. **Don't add** text, badges or claims that aren't in section 8. Don't add new app blocks.
7. **Don't write** custom CSS or code. If there's a Custom CSS / code box, note what's in it and leave it alone.
8. **Don't edit** notification (email) templates unless the owner asked for Part C.
9. **Don't leave** an editor with unsaved changes. Navigating away may lose them.
10. If something fails 2–3 times or a setting doesn't exist, **stop trying that item** and note it in the report. If anything looks like it would change money, products, payments or tracking, **stop and ask the owner**.

---

## 2. Before you change anything

1. Create a folder for the results, e.g. `~/Desktop/housueioae-thank-you/`.
2. For each page you're about to edit, **take "before" screenshots** of the preview (desktop and mobile).
3. **Write down the current value** of every field you change, and every component's on/off state. Save the notes as `thank-you-before-settings.md`. This is the only way back if something goes wrong.

---

## 3. Part A: Ouyify thank-you page

### A1. Find it

Ouyify builds checkouts as **funnels**. The thank-you page belongs to the same funnel as checkout layout `20693`. Look in this order, and **don't guess URLs**: navigate by clicking.

1. Open the checkout editor link above. Check whether its Components list, tabs or a page selector includes a **Thank you / Success / Order complete / Post-purchase** page.
2. If not, open the **Ouyify app home** (Shopify admin > Apps > Ouyify). Look in its menu for **Funnels**, **Pages**, **Thank you page**, **Post-purchase** or **Success page**.
3. Open the funnel used by the Housueioae spray: the one whose checkout is layout `20693`. Open its **thank-you** page in the editor.

If Ouyify has **no thank-you page of its own** (for example, it sends buyers to Shopify's order status page), write that in the report and go straight to Part B.

If the funnel has **upsell / downsell / one-click offer** pages between checkout and thank-you, **don't edit them**. Just note in the report anything on them that's a claim (timers, "only N left", reviews, customer counts).

### A2. Base settings (logo, favicon, title)

| Field | Set it to |
|---|---|
| **Logo** | `https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout.png?v=1796559731`. Remove any old logo, especially one that says "Served 10,000+ customers" or shows faces. |
| **Logo width** | About **180 px** (untick **Auto** first). If there's a mobile width, **140 px**. |
| **Dark-header logo** | Only if asked for: `https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout-reverse.png?v=1796559731` |
| **Favicon URL** | `https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-mark-512.png?v=1796559731` |
| **Page title** (browser tab), if there's a field | `Order confirmed` |

If the logo field takes **only an upload**: open the logo URL in a new tab, save the image (1200 × 237 transparent PNG), upload it, then close the extra tab.

If the thank-you page **inherits** these from the checkout's "Page Basic Config", check that they already show the new logo and favicon, and move on.

### A3. Theme (colours, buttons, font)

If there's a **"same as checkout" / "inherit theme"** option, use it (as long as the checkout was already restyled), then check the values below. Otherwise set them by hand, matching each field by **meaning**:

| Meaning | Value |
|---|---|
| Page background | `#FFFCFA` |
| Order summary / sidebar / card background | `#FFF8E8` |
| Main text | `#1A1A1A` |
| Secondary text | `#5E574E` |
| Borders and dividers | `#E6DCCB` |
| Accent / icons / check-mark / highlight | `#F0A000` |
| Links | `#1A1A1A` (underlined, if there's an option) |
| Errors | `#E31C23` |
| Primary button (e.g. "Track my order", "Back to the store") | background `#F5B400`, text `#1A1A1A`, 2 px border `#1A1A1A`, hover `#F0A000`, pill corners (999 px / maximum), 56–60 px tall |
| Secondary buttons | background `#FFFFFF`, text and 1 px border `#1A1A1A` |
| Font | **Poppins**, else **Montserrat**, else the default sans-serif |
| Card / field corners | `12` px |

**How to set a colour:** type the hex value with the `#` into the hex text box (not the swatch), press **Enter**, then check that the preview changed.

Leave the PayPal, Apple Pay and Google Pay styles as they are.

### A4. Components on the thank-you page

Scroll the component list **to the bottom** and expand every group.

**Keep ON:** the order confirmation heading and order number, order summary (items, totals), shipping address, the "continue / back to store" button, and order tracking or order-status links.

**Turn OFF** anything that makes a claim the store can't back:

| If it shows… | Why | Action |
|---|---|---|
| A customer count ("Join 10,000+ happy customers", "Served 10,000+") | The store has 0 orders | **OFF**, or remove the text |
| Reviews, star ratings, testimonials, "Rated 4.9" | 0 reviews exist | **OFF** |
| Countdown timers, "offer expires in 05:00", "only N left", "X people bought this today" | Fake urgency or invented numbers | **OFF**. If the timer is part of an upsell offer and can't be turned off on its own, **don't remove the offer**: ask the owner. |
| A delivery date or estimate other than *1–3 business days to ship, then about 10–20 business days in transit* (e.g. "arrives in 3–5 days", "arrives by Dec 12") | It would be false | Change the text to the shipping line in section 8, or turn it **OFF** |
| "Money-back guarantee", "30-day guarantee", "Risk-free" | The policy covers only damaged, leaking or wrong items reported within 7 days | **OFF** |
| "Free shipping" badges, "Made in USA", "As seen on", Trustpilot, awards, security seals the store doesn't hold | Not true / not held | **OFF** |
| "Share and get X% off", referral or reward offers | The reward may not exist | **OFF**, and note it (the owner can switch it back on once it's real) |
| Pre-ticked add-ons or subscriptions offered on this page | Must never be pre-selected | Set to **unticked by default**, or ask the owner |

**Fine to keep:** card-brand, PayPal and Apple Pay logos; order tracking; the Shop app prompt; "Create an account" prompts.

### A5. Text on the thank-you page

Use **only** the lines in section 8 (copy them exactly). Map them like this:

| Spot in the editor | Text |
|---|---|
| Main heading | Thank-you heading (section 8, line 1) |
| Sub-heading / message under the heading | "What happens next" (8.2) |
| Extra text / notice / custom content blocks | In priority order: Help line (8.7) → Make-It-Right (8.5) → Start the routine (8.3) → Free guides (8.4, only if its condition is met) → No-Fight Help (8.6) |
| Subscription text | 8.8, **only** if the editor can show it **only on subscription orders**. Otherwise leave it out. |
| Primary button label | App default, or `Back to the store` |

If there's only **one** text block, use the one-line "What happens next" (8.2) and put the Help line (8.7) under it if there's room. Delete any old text that isn't in section 8.

**Name and order number variables:** if the editor offers a variable for the buyer's first name or order number (e.g. from an "insert variable" menu), use the app's own variable exactly as the menu inserts it. **Never type** a placeholder like `{first_name}` by hand: it may show up literally to buyers.

### A6. Preview, save, check

1. Click **Refresh Preview** (or the editor's preview).
2. Check **Desktop**, then **Mobile**:
   - [ ] the new logo shows, crisp; no "Served 10,000+ customers", no faces
   - [ ] warm white page, cream summary card, ink text, Poppins (or the fallback)
   - [ ] yellow pill button with dark text
   - [ ] the heading and text match section 8 word for word
   - [ ] no reviews, stars, timers, counts, guarantees, free-shipping or badge claims
   - [ ] no delivery promise faster than 1–3 + 10–20 business days
3. Click **Save** and wait for the success message.
4. **Reload the page** and check the changes stuck.
5. Take the **"after" screenshots**: `A-03-after-desktop.png`, `A-04-after-mobile.png`.

---

## 4. Part B: Shopify Thank you + Order status pages

These are Shopify's own pages. Branding here applies to Shopify's **checkout, Thank you and Order status pages together**. That's intended: every Shopify page then matches the brand.

### B1. Open the editor

1. Go to **Shopify admin > Settings > Checkout**.
2. Find the configuration marked **Live / Published** (the store's current checkout). Click **Customize**. Don't create or duplicate one.
3. In the editor's page selector (top of the screen), you can switch between **Checkout**, **Thank you** and **Order status**. Take "before" screenshots of **Thank you** and **Order status** (`B-01-before-thankyou.png`, `B-02-before-orderstatus.png`).

### B2. Branding settings

Open the editor's settings / styling panel (a brush, gear or "Settings" icon in the editor's left sidebar). Field names vary, so match by meaning.

| Setting | Value |
|---|---|
| **Logo** | Click **Select / Change image** and pick the existing file **`hsx-logo-checkout.png`** from Shopify Files (search "hsx-logo"). Don't upload a new copy. |
| Logo size | About **180 px** wide (the nearest available size). Position: left, or the default. |
| **Favicon** | Existing file **`hsx-mark-512.png`** (search "hsx-mark") |
| Main / page background | `#FFFCFA` |
| Order summary background | `#FFF8E8` |
| Text | `#1A1A1A` |
| Accent / links / focus | `#F0A000` for accent/focus. If links have their own colour, `#1A1A1A`. |
| Buttons (primary) | background `#F5B400`, text `#1A1A1A` |
| Errors / critical | `#E31C23` |
| Header background (if separate) | `#FFFCFA` (no banner image) |
| Font (headings and body) | **Poppins** from the font list, else **Montserrat** |
| Corner radius | Buttons: the most rounded option. Fields: the option closest to 12 px (e.g. "Large" or "Base"). |

If a setting isn't offered (for example a button border), skip it and note it.

### B3. Blocks on Thank you and Order status

1. Switch the page selector to **Thank you**. Look at every block in the left sidebar.
   - **Remove from the page** (don't uninstall the app) any app block that shows reviews, star ratings, customer counts, timers, guarantees or badges the store doesn't hold (same table as A4).
   - **Leave** Shopify's built-in sections (order confirmation, order details, map, Shop app) and any tracking or analytics block.
   - Don't add new blocks.
2. Do the same on **Order status**.
3. If a block lets you edit text, use only the section 8 lines.

### B4. Save and check

1. Click **Save** (top right). If Shopify asks to publish, it's the live configuration, so confirm **only if** the dialog is about this configuration's own changes.
2. Reload the editor. Check the logo, colours and font on **Checkout**, **Thank you** and **Order status**.
3. Take the "after" screenshots, desktop and mobile (the editor has a mobile preview toggle):
   - `B-03-after-thankyou-desktop.png`, `B-04-after-thankyou-mobile.png`
   - `B-05-after-orderstatus-desktop.png`, `B-06-after-orderstatus-mobile.png`
   - `B-07-after-checkout-desktop.png` (to show it still looks right)

---

## 5. Part C (OPTIONAL: only if the owner says "also do Part C")

**What it does:** adds the free-guide download links to the order emails, so the thank-you line "Your free digital guides arrive by email" becomes true.

1. Shopify admin > **Settings > Notifications > Customer notifications > Order confirmation**. Click **Edit code**.
2. Search the code (Ctrl/Cmd + F) for `hsx_bottles`. **If it's already there, stop**: it's done. Note it and go to step 6.
3. Search for `Order summary`. Click just **before** the line that contains that heading.
4. Paste the **whole** snippet from the appendix at the end of this file.
5. Click **Save**. If Shopify shows a Liquid error, **don't save it**: undo, then report the error.
6. Repeat steps 1–5 in **Shipping confirmation**.
7. Use **Preview** in the email editor to check the "Your free guides" box shows, then take a screenshot: `C-01-order-confirmation-preview.png`.

---

## 6. Checking whether the free-guides line is true (do this before using line 8.4)

This is read-only: open each template, look, close it without saving.

- Open **Settings > Notifications > Order confirmation > Edit code** and search for `hsx_bottles`. Then do the same in **Shipping confirmation**.
- Found in **Order confirmation**: use 8.4a.
- Found **only** in Shipping confirmation: use 8.4b.
- Found in **neither** (and Part C wasn't requested): **leave the free-guides line out** and say so in the report.

---

## 7. Report back (fill this in)

```
## Thank-you pages restyle — report

### Part A: Ouyify thank-you page
Found at: … (how you got there)        Saved: yes/no      Persisted after reload: yes/no
| Field / component | Before | After | Why |
|---|---|---|---|
| Logo | … | hsx-logo-checkout.png, 180 px | brand; old one claimed 10,000+ customers |
| … | … | … | … |
Text used (exact): …
Upsell/downsell pages seen (not edited) and any claims on them: …

### Part B: Shopify Thank you + Order status
Configuration edited: … (name, marked Live)   Saved: yes/no
| Setting | Before | After |
|---|---|---|
| … | … | … |
Blocks removed: …    Blocks left: …

### Part C: order emails
Done / not requested / already present. Templates changed: …

### Free-guides line
Used 8.4a / 8.4b / left out, because: …

### Couldn't change (and why)
- …

### Not touched on purpose
- Tracking / pixels / scripts seen: …
- Custom CSS contents: …

### Screenshots (folder: …)
A-01…A-04, B-01…B-07, C-01 (if done)
```

---

## 8. The only text allowed (copy exactly)

**8.1 Heading**
- With a first-name variable from the app: `Thank you, ` + the app's first-name variable + `! Your order is confirmed.`
- Without one: `Thank you! Your order is confirmed.`

**8.2 What happens next**
- Three steps (if the page has a steps/list block):
  1. `We pack your order in 1–3 business days.`
  2. `We'll email you when your order ships.`
  3. `Then it takes an estimated 10–20 business days to arrive.`
- One line (if there's a single text block): `Ships in 1–3 business days, then an estimated 10–20 business days in transit. We'll email you when it ships.`

**8.3 Start the routine**
`Start tonight: once a day, gently lift your pet's lip and give 1–2 sprays along the teeth and gumline. Praise or reward. About 10 seconds.`

**8.4 Free guides** (only per section 6)
- a) `Your free digital guides arrive by email with your order confirmation.`
- b) `Your free digital guides arrive by email when your order ships.`

**8.5 Make-It-Right Promise**
`Arrives damaged, leaking or wrong? Email a photo within 7 days of delivery and we'll make it right with a replacement or a refund.`

**8.6 No-Fight Help Promise**
`Dog won't take the spray? Email support@housueioae.com and tell us what happens at spray time. We'll coach you through the No-Fight Method, one-on-one.`

**8.7 Help**
`Questions? support@housueioae.com · +1 (507) 650-6299`

**8.8 Subscription** (only on subscription orders, and only if the page can show it conditionally)
`Subscribe & save: 20% off, the same order every 30 days. Skip or cancel anytime by emailing support@housueioae.com.`

**Never write:** customer or order counts, ratings, "best-selling", "#1", "vet-approved/recommended", "cures/treats/prevents/removes tartar", "money-back", "risk-free", "free shipping", any delivery time shorter than the lines above, or dollar values for the free guides.

---

## 9. Troubleshooting

| Problem | What to do |
|---|---|
| Clicks or typing don't register in Ouyify | The app is in an embedded frame. Click inside the app area first, and scroll the panel, not the page. |
| A colour won't stick | Type into the hex box, press Enter, then click elsewhere. If it still won't stick after 2 tries, note it. |
| The logo field takes only an upload | Download the PNG (A2), then upload it. In Shopify's editor, pick the existing file instead. |
| The preview didn't change | Refresh the preview. In Shopify's editor, switch pages and switch back. |
| Shopify offers "Publish" for a different configuration | Don't. Only save the live one. |
| A setting looks like tracking, pricing or payments | Leave it. Note it. |
| Logged out | Stop and ask the owner to log in again. Never type passwords. |
| Save fails twice | Stop. Report the exact error. Don't leave the page. |

---

## 10. After Cowork finishes (owner, on your phone)

The checkout blocks automated browsers, so the final check is yours:

1. On your phone, open https://1trtar-qv.myshopify.com/products/clean-pet-oral-care-spray, choose a routine and pay with the card button (a real order; refund or cancel it afterwards if it's only a test).
2. **Ouyify thank-you page:** check for the new logo, the cream summary, the yellow button and the section 8 text, with no claims. Check the order number shows.
3. **Email:** open the order confirmation email and tap **View your order**. Check the **Shopify Order status page** shows the same brand.
4. If you did Part C, check the "Your free guides" box in the email has the right guides for the routine (1 bottle: 1 guide; 3 bottles: 3 guides; 5 bottles: 3 guides plus the mystery bonus).

---

## Reference: brand values and assets

| Token | Value |
|---|---|
| Sunflower (primary button) | `#F5B400` |
| Sunflower hover / accent | `#F0A000` |
| Ink (text, links, button text and border) | `#1A1A1A` |
| Secondary text | `#5E574E` |
| Cream (summary / cards) | `#FFF8E8` |
| Warm white (page) | `#FFFCFA` |
| Border | `#E6DCCB` |
| Error | `#E31C23` |
| Font | Poppins → Montserrat → default sans |
| Corners | buttons: pill (999 px) · fields and cards: 12 px |

| Asset | URL | Shopify Files name |
|---|---|---|
| Logo (light background) | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout.png?v=1796559731 | `hsx-logo-checkout.png` (1200 × 237 transparent PNG) |
| Logo for a dark header | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-logo-checkout-reverse.png?v=1796559731 | `hsx-logo-checkout-reverse.png` |
| Favicon | https://cdn.shopify.com/s/files/1/0849/3832/6232/files/hsx-mark-512.png?v=1796559731 | `hsx-mark-512.png` (512 × 512) |

All three links returned 200 `image/png` on 2026-12-06.

Sources: `CHECKOUT-BRAND.md`, `COPY.md`, `OFFER.md`, `build/content.py` and `bonuses/order-confirmation-snippet.liquid`, all in `brand/housueioae-oral-spray/` on branch `claude/epic-feynman-k4uvin`.

---

## Appendix: free-guides email snippet (Part C only)

Paste this **whole** block, exactly as it is, just before the "Order summary" heading in the Order confirmation and Shipping confirmation templates. It prints nothing on orders without the spray. It counts bottles across the order: 1–2 bottles get the No-Fight Spray Method; 3–4 add the 30-Day Kiss Test Tracker and the Vet-Visit Ready Card; 5 or more add the Reward Kitchen mystery bonus.

```liquid
{%- comment -%}
  Housueioae bonus delivery: the free digital guides, by routine.
  Paste this whole file into Shopify admin > Settings > Notifications > Customer notifications > Edit code:
    1. Order confirmation: just before the "Order summary" heading (search the code for: Order summary).
    2. Shipping confirmation: same place, so a shopper who missed the first email gets the links again.
  It prints nothing on orders without the Pet Tooth Cleaning Spray. This comment never reaches the email.

  Bottles are counted across the order (3 x "1 Bottle" counts as 3 bottles), so nobody gets less than the page promised:
    1-2 bottles: The No-Fight Spray Method
    3-4 bottles: + The 30-Day Kiss Test Tracker + The Vet-Visit Ready Card
    5+ bottles:  + the mystery bonus (The Reward Kitchen)
  Source: brand/housueioae-oral-spray/bonuses/ (tested by tests/test_page.py, OrderEmailSnippet).
  The links are the public Shopify Files URLs of the four PDFs; they never expire.
{%- endcomment -%}
{%- assign hsx_bottles = 0 -%}
{%- for line in line_items -%}
  {%- if line.product_id == 10453459697880 -%}
    {%- assign hsx_per = 1 -%}
    {%- if line.variant_id == 53319372898520 -%}{%- assign hsx_per = 3 -%}{%- endif -%}
    {%- if line.variant_id == 53319380173016 -%}{%- assign hsx_per = 5 -%}{%- endif -%}
    {%- assign hsx_add = hsx_per | times: line.quantity -%}
    {%- assign hsx_bottles = hsx_bottles | plus: hsx_add -%}
  {%- endif -%}
{%- endfor -%}
{%- if hsx_bottles > 0 -%}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:24px 0;border-collapse:separate;background:#FFF8E8;border:2px solid #1A1A1A;border-radius:14px">
  <tr><td style="padding:20px 22px;font-family:Arial,Helvetica,sans-serif;color:#1A1A1A">
    <p style="margin:0 0 4px;font-size:12px;font-weight:bold;letter-spacing:2px;text-transform:uppercase;color:#E31C23">Your free guides</p>
    <p style="margin:0 0 14px;font-size:20px;font-weight:bold;line-height:1.3">The No-Fight Fresh Breath Kit</p>
    <p style="margin:0 0 16px;font-size:14px;line-height:1.5">Download them now; the links don't expire. They're PDFs, so they open on your phone and print on any home printer.</p>
    <p style="margin:0 0 10px;font-size:15px;line-height:1.4"><a href="https://cdn.shopify.com/s/files/1/0849/3832/6232/files/housueioae-no-fight-spray-method.pdf?v=1796545414" style="color:#1A1A1A;font-weight:bold">The No-Fight Spray Method (PDF)</a><br><span style="font-size:13px;color:#5E574E">Start here: a 14-day plan from first sniff to the calm 10-second ritual.</span></p>
    {%- if hsx_bottles >= 3 %}
    <p style="margin:0 0 10px;font-size:15px;line-height:1.4"><a href="https://cdn.shopify.com/s/files/1/0849/3832/6232/files/housueioae-30-day-kiss-test-tracker.pdf?v=1796545415" style="color:#1A1A1A;font-weight:bold">The 30-Day Kiss Test Tracker (PDF)</a><br><span style="font-size:13px;color:#5E574E">Print it for the fridge and tick the spray at dinner.</span></p>
    <p style="margin:0 0 10px;font-size:15px;line-height:1.4"><a href="https://cdn.shopify.com/s/files/1/0849/3832/6232/files/housueioae-vet-visit-ready-card.pdf?v=1796545414" style="color:#1A1A1A;font-weight:bold">The Vet-Visit Ready Card (PDF)</a><br><span style="font-size:13px;color:#5E574E">The 30-second lip-lift check and what to ask at your next dental exam.</span></p>
    {%- endif %}
    {%- if hsx_bottles >= 5 %}
    <p style="margin:14px 0 10px;padding:12px 14px;background:#1A1A1A;border-radius:10px;font-size:15px;line-height:1.4;color:#FFF8E8"><span style="font-size:11px;font-weight:bold;letter-spacing:2px;text-transform:uppercase;color:#F5B400">Your mystery bonus</span><br><a href="https://cdn.shopify.com/s/files/1/0849/3832/6232/files/housueioae-reward-kitchen.pdf?v=1796545415" style="color:#F5B400;font-weight:bold">The Reward Kitchen (PDF)</a><br><span style="font-size:13px;color:#FFF8E8">10 simple dog-safe rewards that make spray time the best part of dinner.</span></p>
    {%- endif %}
    <p style="margin:14px 0 0;font-size:13px;line-height:1.5;color:#5E574E">Stuck after the 14 days? Email <a href="mailto:support@housueioae.com" style="color:#1A1A1A">support@housueioae.com</a> with your dog's name, age and what happens at spray time, and we'll help you work out a plan.</p>
  </td></tr>
</table>
{%- endif -%}
```
