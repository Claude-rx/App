# 14 · The doctor as the hero (brief for the real doctor)

**Status: SAMPLE.** Written 10 Dec 2026. Nothing in this chapter is live. The store shows the founder's story in
step 8f until a real, licensed doctor has sent every fact and photo below and signed the paperwork in part B.

Zed, 10 Dec 2026: "For the doctor, it's mandatory to create a whole persona around the doctor, to make it as a public,
as an authority figure, to be the hero of the story… make it as a sample. At the end, I can give you the real doctor
with the real name… so I can show to the real doctor, and he can take the same content."

**How to use this file.** Part A is for the doctor: send it to him with the preview. A1 to A6 are his chapter on
the page; A7 is the rest of his public persona (bios, his story in full, voice, look, where he appears, extra shots, a
60-second video script). Part B is for Zed: what has to be on file before the chapter goes live, and how it goes
live. Part C is the sample persona, which is never published.

**See it.** `npm run build:preview-doctor` writes `site/preview-doctor.html` (the whole page, with the doctor's
chapter in step 8f). Screenshots, local only (`shots/` is not committed): `shots/handback/8f-doctor-sample-1440.jpg`
and `-390.jpg`. The same preview, with this brief as a page, is in the private review artifact listed in the hand-back.
**On the store (v7, 10 Dec 2026):** the unpublished preview theme shows the SAMPLE doctor too, in 8f and as frame 2 of
the gallery, while "Preview theme only: show the SAMPLE parts" is ticked. The live theme never shows him until he is
real: the preview mode reads `theme.role` and switches off by itself when the theme is published.

---

## Part A · For the doctor

### A1 · What we are asking

Norolax sells a Miao herbal back plaster in the US. The page tells the story of the old Miao way of treating an ache
from the outside (外治), how it was handed down by memory from master to apprentice (祖传), and how it was turned into
a modern plaster you peel, press and wear for up to 24 hours.

Step 8f is the hero of that story: **a doctor who treats aching backs in the US, went to the Miao mountains of
Guizhou to learn the old way from the masters, met the maker in Qiandongnan, and brought it back.** We would like that
doctor to be you, told with your real name, your real credentials, your real photos and your own words.

Everything in the sample is a draft written for you to correct. **If a line is not true for you, we change the line;
we never keep a line that is not true.** The sample doctor in the photos is a stand-in made with AI and stamped SAMPLE;
he is nobody, and you do not have to look like him.

### A2 · Where the chapter sits on the page

| Step | What the reader has just seen |
| --- | --- |
| 6 | The problem: a classical painting of a scholar rising stiffly from his desk, 久坐伤肉 "Long sitting harms the flesh." |
| 7 | The root cause, the old Chinese view: qi and blood in the channels, 通则不痛，痛则不通 |
| 8a to 8e | The root solution: the Miao mountains, 3,000 years of history, the rare herbs, master to apprentice, why the outside way works |
| **8f** | **You: the doctor who went looking for the secret and brought it back** |
| 9 | Why pills, heating pads and drugstore patches fall short |
| 10 | The product: how the whole formula went into the new plaster |

### A3 · The story, word for word

The words in `{braces}` are yours to fill in (A4). Everything else is the draft; tell us what to change.

| # | Part | Exact words on the page |
| --- | --- | --- |
| 1 | Eyebrow | THE HERO · 寻根 BACK TO THE ROOTS |
| 2 | Headline | A doctor went looking *for the secret.* |
| 3 | Opening line | {doctor_name}, {doctor_credential}, has treated aching backs in {doctor_city} for {doctor_years} years. When the pills kept wearing off for patients, {doctor_short} went to the Miao mountains of Guizhou to learn the old way from the masters, and to bring it back. |
| 4 | Large photo (photo 1) | Caption: {doctor_short} with a Miao master healer in Guizhou, {doctor_trip_date}. |
| 5 | 01 · THE CLINIC (photo 2) | {doctor_years} years of patients whose backs ached by the end of every day. |
| 6 | 02 · THE QUESTION (photo 3) | Why did the oldest healers treat an ache from the outside, right where it sits? |
| 7 | 03 · GUIZHOU (photo 4) | {doctor_trip_length} in the Miao mountains, learning from the masters. |
| 8 | 04 · QIANDONGNAN (photo 5) | With the maker who still keeps the eleven botanicals whole. |
| 9 | 05 · THE NEW WAY (photo 6) | The old plaster, made into one you peel, press and wear for a day. |
| 10 | The old way, *made new.* (photo 7 beside it) | KEPT FROM THE MASTERS: All eleven botanicals, together. Herbs on cloth, held to the skin. Worn right where it aches. MADE NEW: No wok and no fire. Nothing to warm. Peel, press, and get on with your day. One plaster, up to 24 hours. |
| 11 | Your portrait (photo 8) and your words | "{doctor_quote}" |
| 12 | Signature | **{doctor_name}, {doctor_credential}** · Licence: {doctor_licence} · {doctor_city} |
| 13 | Note under the chapter | {doctor_disclosure} The words above are the doctor's own, agreed in writing. {doctor_photo_note} The paintings in this step are illustrations. |

**What each line says about you, so you can check it is true:**

- 3: you treat aching backs in that city, for that many years; you saw pills wear off for patients; you went to the
  Miao mountains of Guizhou to learn from the masters.
- 4: you were in Guizhou with a Miao master healer, in that month and year.
- 7: the trip lasted that long.
- 8: you met the maker in Qiandongnan (Qiandongnan Miao and Dong Autonomous Prefecture, Guizhou) who makes the plaster.
- 9: does not say you invented the plaster; it says what the plaster became. If you took part in making it, tell us
  how, and we say so plainly.
- 11: the quote is yours. The sample wording is only there to show the length and the tone:
  *"In Guizhou I watched the old healers treat an ache right where it sits. I wanted that for my patients, without
  the wok and the fire."* Rewrite it in your own words, about 20 to 35 words, and follow the rules in A6.

**If part of the story is not true for you**, say which part. For example: you learned from a Miao master in the US,
not in Guizhou; you have not met the maker; you went for one week, not three. We rewrite that stop to what really
happened, or remove it. We never soften a line into something vaguer that is still untrue.

### A4 · The facts we need from you, in writing

| Field | Example | Where it shows | Rule |
| --- | --- | --- | --- |
| `doctor_name` | Dr. Jane Lee | Opening line, signature, portrait alt text | Your name as it appears on your licence. Use "Dr." only if you hold a doctoral degree and your state lets you use the title in advertising (see A6) |
| `doctor_short` | Dr. Lee | Opening line, captions, photo alt text | The short form readers will see again and again |
| `doctor_credential` | DACM, L.Ac. | Opening line, signature | Exactly as licensed or awarded; no credential you do not hold |
| `doctor_licence` | L.Ac., Texas, AC-1234 | Signature | Licence type, state and number. Zed checks it on the state board's public lookup (B2) |
| `doctor_city` | Austin, Texas | Opening line, signature | City and state of your practice |
| `doctor_years` | 22 | Opening line, stop 01 | A number only. Years you have treated patients, counted from your first licence |
| `doctor_trip_date` | May 2026 | Caption of photo 1 | Month and year of the trip to Guizhou |
| `doctor_trip_length` | Three weeks | Stop 03 | Starts with a capital letter, as it begins the sentence |
| `doctor_quote` | (your words) | Under your portrait | Your own words, 20 to 35 words, rules in A6 |
| `doctor_disclosure` | Dr. Lee is a paid adviser to Norolax. | Note under the chapter | How you are connected to Norolax: paid, adviser, shares, free product, commission. Required by law (A6) |
| `doctor_photo_note` | The photos are from Dr. Lee's own trip to Guizhou and her clinic in Austin. | Note under the chapter | Say where the photos come from; if any were re-created, say which (A5) |

No square brackets may be left in any field: the store refuses to show the chapter until they are all gone.

### A5 · The eight photos

**Real photos only. Your face is never generated, edited onto another body or "improved" with AI.** Ordinary colour
and exposure correction is fine. The sample photos show the moment and the framing we want; yours do not have to match
them, only tell the same moment.

All photos: at least 2000 px on the long side (photo 1: at least 2400 × 1350), sharp, natural light, JPEG at full
quality straight from the camera or phone, no filters, no text, no watermark, no date stamp. Send the originals, not
screenshots or messenger copies (they lose the size).

The page crops the step photos, so **keep the subject in the centre half of the frame** and leave some space around
it. Stops 01 to 04 always show as a 4:5 portrait; stop 05 shows as 3:2 on phones and 4:5 on desktop.

| # | Shopify picker | Moment | Setting | You wear | Framing | Shoot as | Shown as | Sample to look at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Doctor photo, hero 16:9 | You learning from a Miao master healer: he shows you a root, you take notes | A wooden house in a Miao village, dried herbs, a table of roots and bark | Your own travel clothes | Both of you at the table, faces visible, eyes on the root; both faces inside the middle three quarters of the frame | 16:9 landscape | 16:9 desktop, 4:3 phone | `assets/photo/src/sample-dr-master.jpg` |
| 2 | Doctor photo, 01 clinic 3:4 | You explaining the lower back to a patient, a spine model in your hands | Your own clinic or treatment room | What you really wear at work | Waist up, you facing the camera side, the patient from behind or side on | 3:4 portrait | 4:5 | `sample-dr-clinic.jpg` |
| 3 | Doctor photo, 02 question 3:4 | You reading an old book of Chinese medicine, evening light | Your study or office | Everyday clothes | You and the open book, the pages readable as old | 3:4 portrait | 4:5 | `sample-dr-study.jpg` |
| 4 | Doctor photo, 03 Guizhou 3:2 | You walking up into a Miao village (stone steps, stilt houses, mountains) | Guizhou, on the trip | Travel clothes, a bag | Full figure or three quarters, the village behind you, your face turned so it can be seen | 3:2 landscape | 4:5 crop of the centre | `sample-dr-journey.jpg` |
| 5 | Doctor photo, 04 maker 3:2 | You with the maker, weighing roots and bark on a hand scale | The maker's workshop in Qiandongnan | Travel clothes | You and the maker side by side over the herbs, hands and scale in frame | 3:2 landscape | 4:5 crop of the centre | `sample-dr-maker.jpg` |
| 6 | Doctor photo, 05 new way 3:2 | You pressing a **real Norolax plaster** onto a lower back | Your clinic | What you really wear at work | Your hands and the plaster on the lower back in the centre, your face visible | 3:2 landscape | 3:2 phone, 4:5 desktop | `sample-dr-apply.jpg` |
| 7 | Doctor photo, holding 1:1 | You holding up one **real Norolax plaster**, still on its backing, toward the camera | Your consulting room | What you really wear at work (the sample: a white coat) | Waist up, the plaster at chest height in the centre, your face visible, a calm look | 1:1 square, or 4:5 with room to crop | 1:1, beside "The old way, made new." | `sample-dr-hold.jpg` |
| 8 | Doctor photo, portrait 3:4 | Your portrait | Your consulting room, a soft window light | What you really wear at work | Head and shoulders, looking at the camera, a calm half smile | 3:4 portrait | 3:4 | `sample-dr-portrait.jpg` |

Web copies of every sample, for phones: `assets/web/photo/sample-dr-*-800.webp`.

**Who else is in the photos.**

- **Patients (photos 2 and 6):** use a member of staff or a model, never a real patient, unless that patient signs a
  written HIPAA authorization for marketing use. A bare back counts as a person: the model signs a release.
- **People in Guizhou (photos 1, 4, 5):** the master, the maker and anyone else whose face can be seen sign a photo
  release in Chinese. Without one, their face stays out of the frame. They are not named on the page unless they ask
  to be.
- **Photos 1, 4 and 5 must be from your trip.** If you have none, tell Zed: the photo can be taken on a later visit
  (the note under the chapter then says so), or that stop gets a classical painting tagged Illustration instead.
  It is never faked.

### A6 · What a doctor on this page may say, and what not

A doctor's name on a product page is an **expert endorsement**. US law treats it strictly: the FTC Endorsement Guides
(16 CFR Part 255, revised 2023) and the FTC Health Products Compliance Guidance (2022). In short:

- **Your honest opinion and your real experience** (255.1): say only what you believe and have seen. If the page says
  you use the plaster with patients, you must really do so.
- **Your real expertise** (255.3): your credential must fit what you speak about, and you must have looked at the
  product as an expert would: the eleven ingredients, the label, how it is worn.
- **Nothing the brand could not say itself** (255.1): an endorsement cannot carry a claim the company is not allowed
  to make. The product's claim is the label claim, nothing more.
- **Your connection, disclosed** (255.5): payment, an adviser role, shares, free product or commission go in the note
  under the chapter, in plain words.

**You may say:**

- your own story: what you saw in Guizhou, what you asked, what you learned, why the outside way interested you;
- what the tradition holds, said as tradition ("the Miao healers treat an ache from the outside");
- what the plaster is and how it is worn: eleven botanicals, peel, press, up to 24 hours;
- that it is for the temporary relief of minor aches and pains of muscles and joints.

**You may not say** (the same rules as the whole page, docs/08):

- cure, heal, fix, repair, reverse, permanent, never again, detox;
- any disease as a target: sciatica, arthritis, osteoarthritis, herniated or slipped disc, stenosis, fibromyalgia,
  neuropathy;
- "clinically proven", "doctor approved", "recommended by doctors", "FDA approved", "FDA cleared";
- any number you cannot source ("9 out of 10 of my patients");
- that a herb does something in this plaster ("the notoginseng reduces inflammation");
- that people can stop or skip their medicine, or skip seeing their own doctor;
- advice to a reader about their own condition.

**The title "Dr."** Many states limit who may use "Dr." or "doctor" in health advertising, and some require the
degree to be named next to it (for example "DACM") so no one mistakes it for a medical doctor. Check your own state
law and your licensing board's rules on advertising and on endorsing products before you sign; some boards limit
endorsements. If in doubt, we use your name with your credential and no title.

**Safety stays on the page.** Step 10, 14 and 19 carry the line: leg weakness, numbness around the groin, or changes
in bladder or bowel control mean see a doctor today. Nothing in your chapter may contradict it.

### A7 · You in public: the persona beyond the page

Step 8f makes you the hero of the page. This part makes you the same person everywhere else Norolax speaks: the
bios, your story told in full, how you sound, how you look, where you appear and what to film. **It is all sample
wording, written to show you the shape.** The `{braces}` are your facts (A4, plus three more for the bios below);
the rest you rewrite until every sentence is true for you and sounds like you. Nothing here goes out until you have
signed it word for word (B1).

**Three more facts, for the bios only** (they do not appear in step 8f):

| Field | Example | Rule |
| --- | --- | --- |
| `doctor_education` | a doctorate in acupuncture and Chinese medicine (DACM) | Degree and school as awarded |
| `doctor_practice` | The Lee Clinic | The name of your clinic as patients know it |
| `doctor_role` | advises Norolax on the formula and how it is worn | What you really do for Norolax, in plain words |

#### A7.1 · Who you are, in one line

> {doctor_name}, {doctor_credential}, has treated aching backs in {doctor_city} for {doctor_years} years, and went to
> the Miao mountains of Guizhou to learn the old outside way from the masters.

This is the idea every other line serves: **a working clinician who went to the source.** Not a celebrity, not a
scientist, not a mystic: someone who sees aching backs every day and took the trouble to go and learn.

#### A7.2 · Your bio, in three lengths

**One line** (ad byline, social profile, podcast listing; under 140 characters; the disclosure travels with it):

> {doctor_credential} · {doctor_years} years treating aching backs in {doctor_city} · Learned the Miao outside way in
> Guizhou · Adviser to Norolax

**Short, about 60 words** (emails, the step 12 card if used, a press note):

> {doctor_name}, {doctor_credential}, has treated aching backs in {doctor_city} for {doctor_years} years. In
> {doctor_trip_date} {doctor_short} went to the Miao mountains of Guizhou to learn the old outside way (外治) from the
> masters, and met the maker who still keeps the eleven botanicals whole. Today {doctor_short} {doctor_role}.
> {doctor_disclosure}

**Long, about 150 words** (an About page, a press kit, a podcast introduction):

> {doctor_name}, {doctor_credential}, earned {doctor_education} and has treated aching backs at {doctor_practice} in
> {doctor_city} for {doctor_years} years. Many of the people {doctor_short} sees sit all day, stand all day or lift
> for a living, and many had tried pills that wore off long before the day was done.
>
> That sent {doctor_short} back to an old question in Chinese medicine: why did the oldest masters treat an ache from
> the outside, right where it sits? In {doctor_trip_date} {doctor_short} went to the Miao mountains of Guizhou, where
> the outside way (外治) has passed from master to apprentice by memory, never in a book. {doctor_trip_length} in the
> villages ended in Qiandongnan, with the maker who still keeps the eleven botanicals whole.
>
> Today {doctor_short} {doctor_role}: the plaster that carries the old formula in a form you peel, press and wear for
> up to 24 hours. {doctor_disclosure}

Check before you sign: "many of the people you see" and "pills that wore off" must match your own practice.

#### A7.3 · Your story, told in full

For the welcome email, a video, an interview or a podcast: the same story as step 8f, at the length of a
conversation. **First person, sample wording, about 330 words.** Seven beats; keep the beats, rewrite the words.

| Beat | What it does | Sample wording |
| --- | --- | --- |
| 1 · The clinic | Where you stand: every day, real backs | "For {doctor_years} years I have treated aching backs in {doctor_city}. Teachers, nurses, drivers, people who sit all day and people who lift all day. So many of them told me the same thing: the pill in the morning was worn off by the afternoon, and the ache was back." |
| 2 · The question | What sent you | "I kept coming back to one question from the old books. Why did the oldest Chinese masters treat an ache from the outside, right where it sits? The Miao of Guizhou still do. I wanted to see it with my own eyes." |
| 3 · The road | The effort it took | "In {doctor_trip_date} I went to the Miao mountains of Guizhou. The last part of the way was on foot, up stone steps between wooden houses, with a young guide pointing the way." |
| 4 · The master | What was handed to you | "The master had no book. He had his hands, his memory and a table of roots and bark. He showed me how the herbs are chosen, how they are kept together, and why they are held on the skin, right where the ache is. He learned it the same way, from the master before him." |
| 5 · The maker | Where the formula lives today | "In Qiandongnan I met the maker. Eleven botanicals, weighed by hand and kept whole, the way the masters keep them." |
| 6 · The new way | What changed and what did not | "The old plasters were cooked over a fire and warmed before you wore them. Norolax keeps the formula and leaves out the wok and the fire. You peel it, press it on and get on with your day, for up to 24 hours." |
| 7 · Why my name is on it | The honest stake | "I won't tell you it does more than it does. It is for the temporary relief of minor aches and pains of muscles and joints. If you ever have leg weakness, numbness around the groin, or changes in bladder or bowel control, see a doctor today. For the everyday ache of a back that works hard, this is the old way, made new. [Your connection to Norolax, in your own words, for example: Norolax pays me as an adviser.]" |

Beats 3 to 5 describe real people and real moments: change every detail that did not happen (A3). Beat 7 keeps the
label claim, the safety line and the disclosure, always.

#### A7.4 · How you sound

- **A teacher, not a salesman.** Calm, plain, curious. You explain; you never push.
- **Short sentences, real things:** roots, bark, cloth, steps, hands, a back at the end of the day.
- **"I saw, I asked, I learned"**, never "studies show". Your experience is the authority; you do not borrow one.
- **Respect for the masters and the maker.** They are your teachers, never props, never "exotic", never "ancient
  secrets the experts don't want you to know".
- **Words you use:** the old way, the outside way, the masters, the maker, an ache, a back that works hard, peel,
  press, wear.
- **Words you never use:** everything in A6, plus miracle, breakthrough, guaranteed, game changer, "doctors hate",
  "big pharma". No fear, no hype, no countdowns.

#### A7.5 · How you look

- **You, as you are.** The clothes you really wear at work, the clothes you really travelled in. No costume.
- **Colours that sit with the brand:** indigo, navy, white, undyed linen, warm wood. No loud patterns or other brands'
  logos.
- **Light:** natural window light, soft and warm, the calm of the porcelain photos on the page (docs/06).
- **Places:** your clinic, your study, the village, the maker's workshop. Real places only.
- **Props, real only:** your own books, your spine model, a real Norolax box or plaster. A white coat or a
  stethoscope only if you really use them. No diplomas you do not hold. No lab, no test tubes (they suggest testing
  that was not done).
- **Never:** an AI-made or AI-edited face, stock photos, a re-staged trip shown as the real trip.

#### A7.6 · Where you appear

| Place | What you do there | Rule |
| --- | --- | --- |
| Sales page, step 8f | The hero chapter (A3) | Built; goes live with the switch (B2) |
| Sales page, step 12 (optional) | A practitioner card with a different line from 8f | `toggles.practitioner`; never the same words twice |
| Welcome email | Your story in full (A7.3), signed by you | The disclosure in the email itself |
| A letter in the box (optional) | The short bio and how to wear it, about 120 words | Reviewed and signed like the page |
| Ads (Meta, TikTok, Google) | The 4:5 still and the 60-second video (A7.7, A7.8) | Only after B1; disclosure in the ad text; never the sample photos; each platform's health ad rules |
| Your own social accounts, interviews | The bios and the story | You disclose too: the platform's paid partnership label or "#ad" |

#### A7.7 · Extra photos and video for the persona (optional, same shoot day)

Shot on the same day as photos 2, 6, 7 and 8, in your clinic. Same rules as A5.

| # | What | Moment | Framing | Size |
| --- | --- | --- | --- | --- |
| 9 | Headshot | Same as photo 8, framed square | Head and shoulders, centred, looking at the camera | 1:1, at least 2000 × 2000 |
| 10 | Ad still | You in your consulting room holding a real Norolax box, looking at the camera | Waist up, the box at chest height, its front readable | 4:5, at least 1600 × 2000 |
| 11 | Video to camera | You telling the story (A7.8), seated, in soft window light | Chest up, eyes to the lens, a clip-on microphone | 9:16 vertical, 4K or 1080p, 60 seconds plus a 30-second cut |
| 12 | B-roll from the trip | The village, the master's hands with a root, the maker's scale | Whatever you filmed on the trip | Any; only real trip footage |

#### A7.8 · Sample video script, "Meet {doctor_short}" (60 seconds)

| Time | Picture | You say |
| --- | --- | --- |
| 0:00 | You, to camera | "For {doctor_years} years I've treated aching backs in {doctor_city}." |
| 0:05 | Your clinic (photo 2 or footage) | "So many patients told me the same thing: the pill wears off by the afternoon." |
| 0:12 | The old book; the stone steps of the village | "So I went to find out why the oldest Chinese masters treated an ache from the outside. The Miao of Guizhou still do." |
| 0:24 | The master's hands and a root; the maker's scale | "A master showed me how. No book, just his hands and his memory. And a maker who still keeps all eleven botanicals together." |
| 0:38 | You pressing the plaster onto a lower back | "Norolax is that old plaster, made new. No wok, no fire. Peel, press, and wear it for up to 24 hours." |
| 0:50 | You, to camera | "For the temporary relief of minor aches and pains of muscles and joints. The old way, made new." |
| On screen | Throughout the last 10 seconds | {doctor_name}, {doctor_credential} · {doctor_disclosure} · "Model" on the back in the press shot · "Dramatization" on any re-created moment |

The 30-second cut keeps 0:00, 0:24, 0:38 and 0:50. Any footage that is not from the trip is labelled as a later
visit or left out.

---

## Part B · For Zed: before the doctor goes live

### B1 · Paperwork (all signed, all kept outside this repo)

The repo `claude-rx/app` is **public**: signed documents, IDs, contracts and licence screenshots never go into it.
Keep them in your own files. Only the facts that appear on the page go into the config.

- [ ] **Endorsement or adviser agreement:** what he is paid or given, the term, where his name and image may be used
      (this page, ads, social, email), how long, and that he approves any new wording first.
- [ ] **Likeness and quote release:** name, image, voice, quote; the same uses and term as the agreement.
- [ ] **Licence verified** on the state board's public lookup: active, the right type, no discipline. Save a dated
      screenshot.
- [ ] **He has used the plaster** and looked at the label and the eleven ingredients (A6).
- [ ] **Written sign-off on the final chapter, word for word,** with his facts filled in (export the 8f block from
      `docs/03-copy.md` after `npm run copy`), dated.
- [ ] **Disclosure line agreed** (`doctor_disclosure`).
- [ ] **Releases** from every person whose face is in a photo (A5); in Chinese for the people in Guizhou; a HIPAA
      marketing authorization for any real patient.
- [ ] **Proof of the trip** kept on file: the original photos with their dates, tickets or the visa page. If an ad
      platform, a payment provider or a regulator asks, the story can be shown to be true.
- [ ] **Ads:** Meta, TikTok and Google review health products and expert claims strictly; run ads with his name or
      face only once the above is done, and never use the sample photos in any ad. The ad still and the video are in A7.7.

### B2 · How it goes live

**Shopify (theme 169965224155, the duplicate; you publish):**

1. Online Store → Themes → "NX TCM sales page (Zed publishes)" → Customize → the product page with the `tcm`
   template → section **TCM 08 solution mechanism**.
2. Under **8f · The doctor (real doctor only)**: fill in every field (A4). Upload the eight photos into the eight
   pickers named "Doctor photo, … (never generated)" (A5). The alt text is built in from his short name (the picker's
   own alt field is not used).
3. Tick **Show 8f as the doctor's story (real doctor only)**.
4. The theme editor shows the doctor's chapter as soon as it is ticked (empty slots show as cards named "Real photo:
   …"). The **storefront** shows it only when every field has no [brackets] and all eight photos are chosen; until
   then it keeps the founder's story. The doctor replaces the founder: the page never shows both.
5. Preview with `?preview_theme_id=169965224155`, then publish the theme yourself.

**Prototype (and docs/03):** send the facts and the photos to Claude, which will:

1. fill `doctor.*` in `config/page.config.json` and put the photos in `assets/photo/src/` (then
   `python3 tools/make_photos.py`), pointing `doctor.doctor_photo_*` at the web copies;
2. set `toggles.doctor` to `true`;
3. run `npm run copy` and `npm run check` (QA, the doctor tests, the Shopify tests, screenshots);
4. port and upload the changed files to theme 169965224155 and send the screenshots for his sign-off.

### B3 · A second place for him (optional)

Step 12 (the proof) has a real-only practitioner card behind `toggles.practitioner`: name, credentials, city, his
own words and the disclosure. Use it only if he says something different from 8f; the same words twice read as
padding.

### B4 · What is built and tested

| What | Where |
| --- | --- |
| The chapter (either/or with the founder) | `site/sections/08-solution-mechanism.html`: `<template data-toggle-off="doctor">` founder, `<template data-toggle="doctor">` doctor |
| Facts and photo slots | `config/page.config.json` → `doctor`, `toggles.doctor` (false) |
| Sample photos | `assets/photo/src/sample-dr-*.jpg` (8), `assets/web/photo/sample-dr-*.webp`, `assets/photo/photos.json` (kind `sample`) |
| Review build | `npm run build:preview-doctor` → `site/preview-doctor.html` (not committed) |
| Prototype tests | `tools/test_page.mjs`: the live page keeps the founder and has no doctor; the sample build shows the doctor's chapter in order, every sample photo tagged "Sample photo · replace"; with real facts and photos no sample, no bracket and no tag is left |
| Shopify port | `tools/port_shopify.py`: the facts become settings, the photos eight image pickers; a Liquid guard (`tcm_doctor_ok`) checks the switch, every field for brackets and all eight photos. Since v7 the stamped sample photos are theme assets that render **only on an unpublished or development theme** with "Preview theme only: show the SAMPLE parts" ticked (`tcm_preview`); an empty slot otherwise stays a card |
| Shopify tests | `tools/test_shopify.mjs`: the guard (off by default, off with any bracket or any photo missing, on in the theme editor); on the live theme (role main) no SAMPLE part in six render modes; on a preview theme the doctor and his eight stand-ins in 8f and frame 2 of the gallery; eight editor slots on the live theme; the real render (alt text, order, no horizontal scroll) |

---

## Part C · The sample persona (never published)

Made with AI on 10 Dec 2026 so Zed and the doctor can see the chapter finished. **It is not a person, it is never
published, and it never goes in an ad.** Every sample image carries a diagonal SAMPLE watermark and a band reading
"SAMPLE · AI stand-in, not a real doctor · replace with a real photo" in the pixels, plus a "Sample photo · replace"
tag on the page. The Shopify port leaves the files out entirely, and a test checks it.

| | |
| --- | --- |
| The doctor | An American man in his mid-50s, salt-and-pepper hair, short grey beard, tortoiseshell glasses. In the clinic: a white coat over an indigo shirt. In China: a navy linen shirt, a backpack |
| The master (photo 1) | An elderly Miao man in an indigo turban and jacket, showing a root across a table of dried herbs |
| The maker (photo 5) | A Miao woman in an indigo headscarf weighing roots and bark on a hand scale |
| The guide (photo 4) | A young Miao guide in an indigo jacket, pointing the way up the stone steps |
| Files | `sample-dr-master` (2048 × 1152), `sample-dr-clinic`, `sample-dr-study`, `sample-dr-portrait` (1536 × 2048), `sample-dr-journey`, `sample-dr-maker`, `sample-dr-apply` (2048 × 1360), `sample-dr-hold` (2048 × 2048, v6: white coat, holding up one plaster; also the last frame of the gallery in the samples build) |

The real doctor does not need to look like him, be a man, be American-born or wear a white coat. If the real doctor's
story differs (a different city, a different credential, a woman, a Chinese-American who went back), the chapter is
rewritten to fit the real story, not the other way round.

Once the real photos are in, the sample files can stay in the repo as the mock, or be deleted; the page no longer
uses them either way.
