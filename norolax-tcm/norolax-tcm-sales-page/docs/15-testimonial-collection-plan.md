# 15 · Real social proof: how we collect it

Zed, 10 Dec 2026: "We need more people testimonials showing how this patch changed their lives. We need more social proof."

The page now has the **places** for that proof, built and tested. Since v10 (11 Dec 2026, Zed: "the reviews in different parts of the page… at least 3 times… testimonial, video reviews, and the real Amazon or Trustpilot style") they come three times, each in a different format: **three testimonials right after the plaster** (step 8a+, `#voices`), **three video reviews right after the doctor and the doctors wall** (step 8e++, `#videos`), and **the review wall with customer photos** (step 18). The real before/after stories slot is in step 11. On the store's live theme they stay empty or hidden until the proof is real. They show as SAMPLE only in the review build and on the unpublished preview theme. This document covers **how to fill them with real buyers**, legally, within 60 days of the first orders.

What we never do, whatever the deadline:

- **Never write, generate or "improve" a review or testimonial.** That includes AI customer photos and AI review text. Reviews of another product or listing never appear as Norolax reviews. The FTC's rule on consumer reviews and testimonials (16 CFR Part 465, in force since October 2024) fines each fake review.
- **Never hide the bad ones.** Every star level shows, and we never pick out only the 5-star reviews. A missing 2-star review looks fake to this buyer (docs/07: "pig in a poke").
- **Never pay for a review that depends on what it says.** An incentive is the same for 1 star and 5 stars, and it is disclosed on the review.
- **Never let a testimonial say what the page cannot say** (docs/08): no cure, heal, fix or permanent, no disease named, no "FDA approved", no "threw away my pills". A clip that says one of these is not used. We never re-cut it to say something else.

## 1. Reviews with photos (step 18, the review wall)

1. **Install a review app.** Default: Judge.me, which has a free plan, photo and video reviews and a verified-buyer badge. Okendo or Shopify Product Reviews also work. On the theme, open step 18 and choose Add block > Apps > the review app's widget. Then tick "Show step 18: real, verified reviews only". Until it is ticked, step 18 shows nothing on the live store.
2. **App settings:**
   - only verified buyers can review;
   - photo and video uploads on;
   - every star level shown;
   - sorted by "most recent", not "highest rated";
   - auto-publish every rating;
   - profanity filter only;
   - the incentive tag on (section 4).
3. **When we ask** (one plaster a day; the 2-box deal is 20 nights):

| Day after delivery | Email | Ask |
| --- | --- | --- |
| 3 | "How to wear it" (no ask) | Peel, press, wear; the red-flag line |
| 10 | Review request 1 | "How was your first week with it? A line or a photo helps the next person decide." |
| 21 | Review request 2 (only if no review yet) | "Where do you wear it? A photo of the plaster on (no face needed) helps the most." |
| 35 | Video invitation (section 2) | Sent to every reviewer, whatever their rating |

   The wording never hints at a rating ("love it? leave 5 stars" is out).

4. **Target:** 30 reviews with a photo before the wall goes live; it opens at 10. Each photo is the buyer's own. The plaster on their back with no face is fine and is what most will send.

### 1b. Testimonials after the plaster (step 8a+, three cards, v10)

The three cards are the strongest reviews **with a photo**, chosen from the wall by a fixed rule so nobody is picked
for being glowing: the most helpful-voted review with a photo for each of the three most common situations (gardening
or housework, a physical job, long shifts on your feet). Each card: the buyer's photo, their star rating as given, one
line of their own words, three short points taken from their review (their words, trimmed, never added to), first
name and last initial, age and city, "Verified buyer". A written release covers the photo and the quote; a 3-star
review with a good photo is as eligible as a 5-star one. The same incentive disclosure applies (section 4).

### 1c. Customer photos (step 18, the strip above the filters, v10)

Four photos from verified reviews, the newest first, straight from the review app (its photo gallery block). Never a
stock or AI photo; a photo without consent for the page stays inside the app's widget only.

## 2. Video testimonials (step 8e++, three slots, after the doctor; v10)

Since v10 the slots sit right after the doctor and the doctors wall, not in step 18. On the page each clip is vertical
(9:16), muted and looped, plays while on screen and pauses when it leaves or on a tap; never by itself with reduced
motion. Keep each clip short (5 to 15 seconds on the page, the full video one tap away), H.264, under 600 KB for the
page loop. The slots show the layout: a 9:16 frame, the buyer's first name and last initial, their age and city, "Verified buyer · filmed with written consent", and which patch. Every slot is [bracketed] until a real video exists.

1. **Who:** any verified buyer who has worn it for at least 14 nights. Invite every reviewer, at every rating; nobody is picked for being glowing.
2. **What we offer:** default, one free Buy-3 box set ($117 value) for a usable video. It is the same whatever they say. It is disclosed on screen and under the video: "Received free product for this video."
3. **What we ask them to film** (phone, vertical, natural light, 30 to 90 seconds, no script):
   1. where it aches and when it is worst (sitting, nights, driving, work);
   2. what they had tried before;
   3. a normal day with the plaster on, and how they wear it.
4. **Written release before we use a second of it** (the template is in section 6). It covers their name, face, voice and words; web, email and paid ads; two years; and the right to withdraw for future use.
5. **Edit rules:** we may trim length. We never re-order sentences to change their meaning. We never add music that implies a claim, and we never add on-screen text they did not say. We keep the raw file.
6. **On the page:** the three slots are a layout. When the first three real videos are in hand with signed releases, we add real-only video settings to step 8 (video picker, name, age, city, patch). That is about an hour of work. It uses the same guard as the paperwork: the slot shows on the live store only when every field is filled in without brackets. Until then, the review app's own video reviews show inside its widget.

## 3. Real before/after stories (step 11)

Step 11 now shows six illustrative days with models: the original Tuesday and five more (desk, work, a grandchild, the commute, the night). Every photo is tagged Model, and the caption says "Illustrative scenes with models, not customer results". A **real** story goes behind `toggles.real_before_after` (the `real-stories` slot) only with:

- the buyer's own two photos (a day before, a day after), taken by them and unedited;
- their own words for each, and the dates;
- a signed release (section 6) and the incentive disclosure, if there was one;
- no claim the page cannot make. "I could sit through dinner again" is fine. "My sciatica is gone" is not used.

The FTC no longer accepts "results not typical" as a defence: if a story is better than what most buyers report, we say what most buyers report beside it. Until we have that data, the caption stays: "Relief is temporary and results vary."

## 4. Incentives and disclosure (FTC Endorsement Guides, 16 CFR 255)

| Incentive | Allowed? | Disclosure |
| --- | --- | --- |
| A discount on the next order for any review, any rating | Yes | The review app's tag: "Received a discount for writing this review" |
| Free product for a video, any content | Yes | On screen and under the video: "Received free product for this video" |
| Anything only for 4 or 5 stars | **No** | |
| Asking staff, family or the factory to review | **No** (or tagged "Norolax employee") | |
| Paying an influencer | Yes | "#ad" or "Paid partnership", first line, and the video release |

## 5. What the page shows meanwhile

- **Live store:** step 18 hidden; step 11 shows the model scenes with their caption; step 12 shows only real proof.
- **Unpublished preview theme** (`theme.role` unpublished, "Preview theme only: show the SAMPLE parts" ticked): the three SAMPLE testimonials (8a+), the doctors wall and the three SAMPLE video reviews (8e+, 8e++), the SAMPLE review cards and customer photos (18), the stamped paperwork, the SAMPLE doctor in step 6 (eleven photos across the acts, v9) and in frame 2 of the gallery. Publishing the theme switches all of them off by itself.

## 6. Release template (short form, to adapt with a lawyer)

> I, [full name], allow Norolax (COLTRADE HONGKONG LIMITED) to use my [video / photos / written review], my first name and last initial, my age and city, on norolax.com, in emails and in paid ads, for two years from [date]. The words are my own and describe my own experience. I was / was not given [free product / a discount], and I understand this will be shown. I can withdraw this permission for future use at any time by writing to [support email]. I am 18 or older.
> Signed, dated.

## 7. Tracker

Starting point, checked on the store on 10 Dec 2026: 4 orders in all, none of them for the plaster, and no review app or review data on the product. Nothing real can show yet.


| Proof | Target | Goes to | Status |
| --- | --- | --- | --- |
| Reviews with a buyer's photo | 30 (wall opens at 10) | 18, review app block | Waiting on the first orders and the app |
| Video testimonials with a release | 6 (3 on the page) | 18 video slots | Layout built (SAMPLE) |
| Real before/after stories with a release | 3 | 11, `real_before_after` | Slot built |
| A real, licensed doctor | 1 | 6 (the nine acts) | Brief ready (docs/14); SAMPLE on the preview theme |
| Paperwork numbers (listing, facility, GMP, lab) | 4 | 12 | Layout built (SAMPLE); numbers from the documents |
