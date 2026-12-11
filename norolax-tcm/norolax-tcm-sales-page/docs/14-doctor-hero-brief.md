# 14 · The doctor as the hero (brief for the real doctor)

**Status: SAMPLE.** Written 10 Dec 2026, rewritten for v8 and for v9 the same day. Nothing in this chapter is live.
Since v9 the whole story is told in step 6, in nine acts (Act 0 to the final act); the store shows the founder as its
hero until a real, licensed doctor has sent every fact and all eleven photos below and signed the paperwork in part B.

**Since v10 (11 Dec 2026).** The whole story, act by act, moved to the story page (`site/story.html`, docs/16), which
leads to the sales page. On the sales page the doctor now sits in **step 8e, "who brought it home"**, right after why
the outside way works (one photo, `sample-dr-hold`), and as frame 2 of the gallery; his eleven photos tell the story on
the story page (its doctor version is a prototype only: `site/story-preview-doctor.html`, not committed). Parts A2,
A3 and B4 still describe the v9 layout in step 6; the words, facts and photos he is asked for are unchanged. After
him come the **doctors wall** and the video reviews (B5).

**Since v11 (11 Dec 2026).** The funnel is story page → sales page → checkout, so the sales page recaps the story
instead of retelling it (docs/13 v11). In step 8e the doctor now has **two lines**: "Has treated aching backs in
{doctor_city} for {doctor_years} years." and "Learned the old outside way from the Miao masters of Guizhou.", then his
quote, byline and licence, under **"The doctor who *brought it home.*"** His age, his own back at forty and the trip to
Guizhou are told on the story page only (`doctor_age` is no longer used on the sales page; the Shopify setting is gone
from step 8). Still on the sales page: frame 2 of the gallery, the doctors wall and the video reviews right after him.

Zed, 10 Dec 2026: "For the doctor, it's mandatory to create a whole persona around the doctor, to make it as a public,
as an authority figure, to be the hero of the story… make it as a sample. At the end, I can give you the real doctor
with the real name… so I can show to the real doctor, and he can take the same content."

Zed, v9: "the whole story from Act 0 to the final act must be explained not as a small part, but shown in the 6th
page with images, and the whole travel and whole story." And: "how the secret is finally discovered by the doctors,
making it as a modern plaster. They need to feel the whole heritage and the whole story."

Zed, v8: "The doctor must be Chinese… originally from China, but born and grew in California, and at the age of 40
[he started] having low back pain and joint issues, and he was noticing how old people in China, they can stay in a
good shape, and he decided to discover the secret… they flew to China to discover the whole secret." And: "the root
solution… explain with the doctor, with these ingredients."

**How to use this file.** Part A is for the doctor: send it to him with the preview. A1 to A6 are his chapter on
the page; A7 is the rest of his public persona (bios, his story in full, voice, look, where he appears, extra shots, a
60-second video script). Part B is for Zed: what has to be on file before the chapter goes live, and how it goes
live. Part C is the sample persona, which is never published.

**See it.** `npm run build:preview-doctor` writes `site/preview-doctor.html` (the whole page, with the doctor's
story told across the nine acts of step 6). Screenshots, local only (`shots/` is not committed). The same preview,
with this brief as a page, is in the private review artifact listed in the hand-back.
**On the store (v7, 10 Dec 2026):** the unpublished preview theme shows the SAMPLE doctor too, in the acts of step 6 and
as frame 2 of the gallery, while "Preview theme only: show the SAMPLE parts" is ticked. The live theme never shows him
until he is real: the preview mode reads `theme.role` and switches off by itself when the theme is published.

**The one rule that runs through all of it: relief, never cure.** The plaster is for the temporary relief of minor
aches and pains of muscles and joints. The doctor explains the eleven botanicals **as tradition** ("in Chinese
medicine, used to…"), never as what a herb does in this plaster (A6).

---

## Part A · For the doctor

### A1 · What we are asking

Norolax sells a Miao herbal plaster, a gāoyào (膏药), in the US. The page tells the story of the old Miao way of
treating an ache from the outside (外治), how it was handed down by memory from master to apprentice (祖传), and how it
was made into a modern plaster you peel, press and wear for up to 24 hours. We never call it a patch.

Since v9 the whole story is told in step 6, right after the reader meets the ache, in nine acts, each with its own
picture: the ache, the root problem, the question, the root solution (the outside way), the journey, the mountain
(how hard the herbs are to reach), three thousand years of master and apprentice, the shift to a modern plaster, and
home. The hero walks through it: **a Chinese-American doctor, born and raised in California in a family from China,
who has treated aching backs in the US for years. At forty his own lower back began to ache, and his knees after it.
On visits to family in China he had seen grandparents of eighty still climbing the hill steps every day. So he flew
to the Miao mountains of Guizhou to learn the old outside way from the masters, sat at the table of the eleven
botanicals, found the maker in Qiandongnan, and brought it home.** He finds the secret and carries it home; he never
invents it. We would like that doctor to be you, told with your real name, your real credentials, your real family
roots, your real photos and your own words.

Everything in the sample is a draft written for you to correct. **If a line is not true for you, we change the line;
we never keep a line that is not true.** If your back never ached, or you did not see the elders yourself, that stop
is rewritten or removed. The sample doctor in the photos is a stand-in made with AI and stamped SAMPLE; he is nobody,
and you do not have to look like him.

### A2 · Where you sit on the page

Step 6 tells the whole story in nine acts. You appear in six of them (in **bold**); the other three are the same in
both versions of the page.

| Where | What the reader sees |
| --- | --- |
| 6 · Act 0, the ache | The root problem, shown directly: an anatomical drawing of the lower back, "The ache sits here"; the morning, the drive, the grandkids, the night; what it takes from you |
| **6 · Act 1, the root problem** | The ache feeds itself in a circle: tight, stiff, guarded, stuck. **Then you: even a doctor's back began to ache (photo 1)** |
| **6 · Act 2, the question** | **You: a California doctor with roots in China, the family kitchen and the elders of eighty still climbing (photos 2, 3).** "What did they know that we had forgotten?" |
| 6 · Act 3, the root solution | The Miao outside way (外治), in a painting; how it meets the root: many herbs together, right on the spot, left on for hours; Wu Shiji, 1864 |
| **6 · Act 4, the journey** | **You fly to Guizhou:** the karst mountains from the plane, the map from California to Guizhou, **you walking up into a Miao village, you with a master healer (photos 4, 5)** |
| **6 · Act 5, the mountain** | How hard the herbs are to reach: the old way of gathering, notoginseng, eucommia bark, dragon's blood. **Then what the masters showed you: the eleven botanicals, kept together (photo 6)** |
| 6 · Act 6, three thousand years | Master to apprentice, in paintings; what the master teaches; the history, oldest first |
| **6 · Act 7, the shift** | The old paste and the modern plaster side by side. **You found the maker (photo 7); you hold the plaster up (photo 8)**: the old way, made new |
| **6 · Final act, home** | **Home again with the old way in your hands (photo 9), the plaster pressed on a lower back (photo 10), your portrait, your words and your signature (photo 11)** |
| 7 | Why a pill, a heating pad and a thin drugstore patch cannot stay on the spot all day |
| 8 | The plaster itself, the eleven botanicals in the brand's own voice, why the outside way works |
| 9 | Not a patch, a gāoyào: a thin drugstore patch beside the 24-Hour Herb Layer |
| 10 | The product: then and now, the layer, the label line, the honest limit |

### A3 · The story, word for word

The words in `{braces}` are yours to fill in (A4). Everything else is the draft; tell us what to change. The page
says "he" and "his": if that is not you, tell us and every line changes with it.

Lines marked *(shared)* are the same in the founder's version and yours; the rest are yours.

**Act 1 · 根 THE ROOT PROBLEM (photo 1):**

| # | Part | Exact words on the page |
| --- | --- | --- |
| 1 | Headline *(shared)* | Why it keeps *coming back.* |
| 2 | The circle *(shared)* | TIGHT: Hours of sitting, lifting and standing leave the deep muscles of your lower back tight and tired. · STIFF: Tight muscles hold you stiff. In the old Chinese view, the flow through that spot slows down. · GUARDED: You move less, to spare it. · STUCK: Moving less leaves it tighter still. And the circle closes. |
| 3 | Under it *(shared)* | **That is the root problem:** one spot, tight and tired, all day long. Whatever helps has to stay on that spot all day too. |
| 4 | Beside photo 1 | EVEN A DOCTOR'S BACK · {doctor_name}, {doctor_credential}, has treated aching backs in {doctor_city} for {doctor_years} years. Then, at {doctor_age}, his own lower back began to ache, and his knees after it. He knew every usual answer by heart. Now he needed one for himself. |

**Act 2 · 问 THE QUESTION (photos 2 and 3):**

| # | Part | Exact words on the page |
| --- | --- | --- |
| 5 | Headline | A California doctor *with roots in China.* |
| 6 | Line under it | {doctor_short} was born and raised in California, in a family from {doctor_roots}. On visits to family in China he saw grandparents of eighty still climbing the hill steps every day, baskets on their backs. |
| 7 | Captions | Photo 2: Two worlds, one kitchen. · Photo 3: Eighty, and still climbing. |
| 8 | The question *(shared)* | What did they know *that we had forgotten?* |

**Act 3 · 通 THE ROOT SOLUTION · 苗医外治** *(shared)*: "The other way. The one they never wrote down." High in the
mountains of Guizhou, Miao healers treated aches from the outside, right on the spot. They never wrote it down. They
handed it on, by memory, for generations. How the outside way meets the root: Many herbs, together (a gāoyào, 膏药) ·
Right on the spot · Left on for hours. 外治之理即内治之理, "The outside way rests on the same principles as the medicine
you swallow." Wu Shiji, 1864. **One spot, all day.** The root solution for the root problem. But the know-how stayed
in the mountains.

**Act 4 · 路 THE JOURNEY · 寻根 BACK TO THE ROOTS (photos 4 and 5):**

| # | Part | Exact words on the page |
| --- | --- | --- |
| 9 | Headline | A California doctor went back *for the secret.* |
| 10 | Line under it | So {doctor_short} flew to the Miao mountains of Guizhou. {doctor_trip_length} in the mountains, learning the old outside way from the masters. |
| 11 | The flight and the map *(shared)* | Over the karst mountains of Guizhou. (a dramatization, no person) · the map, California to 贵州 Guizhou (an illustration) |
| 12 | Captions | Photo 4: Up the stone steps, into the Miao mountains. · Photo 5: {doctor_short} with a Miao master healer in Guizhou, {doctor_trip_date}. |

**Act 5 · 山 THE MOUNTAIN · 山中采药 (photo 6):**

| # | Part | Exact words on the page |
| --- | --- | --- |
| 13 | Headline and the three rare herbs *(shared)* | Some of the eleven *take years to reach.* The old healers climbed for their herbs: roots on shaded slopes, bark from old trees, resin from the cliffs. Three of the eleven still cannot be hurried. Notoginseng · Eucommia bark · Dragon's blood, each with its sourced fact |
| 14 | Beside photo 6 | WHAT THE MASTERS SHOWED HIM · Eleven botanicals, kept together. The secret was never one hidden ingredient. It was the know-how: which herbs, together, and how to wear them. |

**Act 6 · 传 THREE THOUSAND YEARS · 师徒相传** *(shared)*: "Never written down. Handed down." Miao medicine is believed to
reach back three thousand years, passed from master to apprentice; 千年苗医，万年苗药; what the master teaches (grind by
hand, cook it down, press it on the ache); then the history: 3,000+, 2,000+, 1864, 2008, today.

**Act 7 · 新 THE SHIFT · 古方新制 (photos 7 and 8):**

| # | Part | Exact words on the page |
| --- | --- | --- |
| 15 | Headline and line *(shared)* | The same eleven botanicals. *A new way to wear them.* The old gāoyào had to be cooked in an iron wok, warmed over a fire and spread on cloth by hand, every time. The maker in Qiandongnan keeps the eleven botanicals whole and sets them in one thick herbal layer on soft indigo cloth, ready to peel and press. |
| 16 | Beside photo 7 | THE MAKER · QIANDONGNAN · {doctor_short} found the maker who still keeps the eleven botanicals whole. |
| 17 | The old way, *made new.* (photo 8 beside it) *(shared words)* | KEPT FROM THE MASTERS: All eleven botanicals, together. Herbs on cloth, held to the skin. Worn right where it aches. MADE NEW: No wok and no fire. Nothing to warm. Peel, press, and get on with your day. One plaster, up to 24 hours. |

**Final act · 家 HOME (photos 9, 10 and 11):**

| # | Part | Exact words on the page |
| --- | --- | --- |
| 18 | Headline *(shared)* | Home again, *with the old way in his hands.* |
| 19 | Line under it | Home in {doctor_city}, with the old outside way in a plaster you peel, press and wear for a day. |
| 20 | Captions | Photo 9: Home, with the secret in his hands. · Photo 10: The old plaster, made into one you peel, press and wear for a day. |
| 21 | Your portrait (photo 11) and your words | "{doctor_quote}" |
| 22 | Signature | **{doctor_name}, {doctor_credential}** · Licence: {doctor_licence} · {doctor_city} |
| 23 | Note under the story | {doctor_disclosure} The words above are the doctor's own, agreed in writing. {doctor_photo_note} The paintings in this step are illustrations. |
| 24 | The last line *(shared)* | 古方新制 · The old formula, newly made. Ancestral ingredients. Modern medicine. |

**Step 8, the eleven botanicals** is in the brand's own voice in both versions ("Eleven botanicals. Nothing hidden."
since v11; until v10 "The secret was never a hidden ingredient."), with the eight herb lines below. They are the lines we ask you to check, because in act 5 you are the
one the masters showed them to:

| Herb | Line on the page |
| --- | --- |
| Eight herbs, one line each | Eucommia bark 杜仲: In Chinese medicine, a classic herb for the lower back and the knees. · Stretch-sinew grass 伸筋草: In Chinese medicine, used to ease stiff sinews and free the channels. · Teasel root 续断: In Chinese medicine, used for the sinews and the bones. · Nine-dragon vine 九龙藤: In the folk medicine of southern China, used against wind and damp. · Notoginseng 三七: In Chinese medicine, prized for moving blood that has stopped. · Dragon's blood 血竭: In Chinese medicine, used to keep the blood moving after a strain. · Xu Changqing herb 徐长卿: In Chinese medicine, used to drive out wind and damp. · Five-fragrance blood vine 五香血藤: In the folk medicine of southern China, used to move qi and blood. |
| The cooling three | Borneol, camphor and menthol, with the line: In the US, camphor and menthol are the active ingredients. |
| Note under the grid | What each herb is used for is told as tradition, from Chinese and Miao medicine. It is not a claim about what it does in this plaster. |

Six of the lines follow the standard Chinese materia medica. The two vines are folk herbs with thinner sources, so
their lines stay general: nine-dragon vine (Bauhinia championii) is a traditional plant of southern China used for
aching, stiff joints, notably by the She people (PubMed Central PMC6304658, said on the page as "wind and damp", the
Chinese-medicine words, never a disease name); five-fragrance blood vine is one of the Kadsura vines, whose folk uses
in south China are recorded as moving qi and blood and dispelling wind and damp (the review "Genus Kadsura, a good
source with considerable characteristic chemical constituents and potential bioactivities", indexed in FAO AGRIS). **To confirm with the maker:** the botanical name
of the vine he uses for 五香血藤, since several Kadsura species share the name. The page does not call either one a
Miao herb until that is confirmed. Check every line against your own references and tell us if you would word it
differently.

**What each line says about you, so you can check it is true:**

- 4: you have treated aching backs in that city for that many years; at that age your own lower back began to ache,
  then your knees. Say it the way it happened: if it was your knees first, we write that.
- 6 and 7: you were born and raised in California; your family comes from that place in China; on family visits to
  China you saw elders of about eighty still climbing hill steps every day. If it was your grandmother's village, or
  you were born in China and came over as a child, we write that.
- 10 and 12: you flew to the Miao mountains of Guizhou to learn from the masters; the trip lasted that long; you were
  with a Miao master healer, in that month and year.
- 14: the masters showed you the eleven botanicals kept together, and taught you that the know-how, not one hidden
  ingredient, is the secret.
- 16: you met the maker in Qiandongnan (Qiandongnan Miao and Dong Autonomous Prefecture, Guizhou) who makes the
  plaster.
- 19 and 20: does not say you invented the plaster; it says you brought the old way home in it. If you took part in
  making it, tell us how, and we say so plainly.
- 21: the quote is yours. The sample wording is only there to show the length and the tone:
  *"At forty my own back began to ache, and I finally understood my patients. In Guizhou the old healers treat an
  ache right where it sits. I brought that home, without the wok and the fire."* Rewrite it in your own words, about
  20 to 35 words, and follow the rules in A6.
- The herb lines in step 8: each is what the tradition holds. None says what a herb does in the plaster, and none
  says it cures anything.

**What the page never says about you:** that your back is "fixed", "cured" or "like new"; that you stopped any
medicine; that the elders stay well "because of" the plaster or any herb. Your own ache is told as the reason you
went looking, not as a result.

**If part of the story is not true for you**, say which part. For example: you learned from a Miao master in the US,
not in Guizhou; you have not met the maker; you went for one week, not three; your family is from Taiwan, or you
were born in China and moved to California as a child. We rewrite that act to what really happened, or remove your part of it.
We never soften a line into something vaguer that is still untrue.

### A4 · The facts we need from you, in writing

| Field | Example | Where it shows | Rule |
| --- | --- | --- | --- |
| `doctor_name` | Dr. David Chen | Act 1, signature, portrait alt text | Your name as it appears on your licence. Use "Dr." only if you hold a doctoral degree and your state lets you use the title in advertising (see A6) |
| `doctor_short` | Dr. Chen | Acts 2, 4, 7 and the final act, captions, photo alt text | The short form readers will see again and again |
| `doctor_credential` | DACM, L.Ac. | Act 1, signature | Exactly as licensed or awarded; no credential you do not hold |
| `doctor_licence` | L.Ac., California, AC-12345 | Signature | Licence type, state and number. Zed checks it on the state board's public lookup (B2) |
| `doctor_city` | San Gabriel, California | Act 1, the final act, signature | City and state of your practice |
| `doctor_roots` | Guangdong | Act 2 | Where in China your family comes from: a province, a city or a county, as you would say it. It follows "in a family from" |
| `doctor_age` | 40 | Act 1 | A number only: how old you were when your own back began to ache. Leave that line out if it never did |
| `doctor_years` | 22 | Act 1 | A number only. Years you have treated patients, counted from your first licence |
| `doctor_trip_date` | May 2026 | Caption of photo 5 | Month and year of the trip to Guizhou |
| `doctor_trip_length` | Three weeks | Act 4 | Starts with a capital letter, as it begins the sentence |
| `doctor_quote` | (your words) | Under your portrait | Your own words, 20 to 35 words, rules in A6 |
| `doctor_disclosure` | Dr. Chen is a paid adviser to Norolax. | Note under the story | How you are connected to Norolax: paid, adviser, shares, free product, commission. Required by law (A6) |
| `doctor_photo_note` | The photos are from Dr. Chen's own trip to Guizhou, a family visit to Guangdong and his clinic. | Note under the story | Say where the photos come from; if any were re-created, say which (A5) |

The examples are made up; they are not a real person. No square brackets may be left in any field: the store refuses
to show your version until they are all gone.

### A5 · The eleven photos

**Real photos only. Your face is never generated, edited onto another body or "improved" with AI.** Ordinary colour
and exposure correction is fine. The sample photos show the moment and the framing we want; yours do not have to match
them, only tell the same moment.

All photos: at least 2000 px on the long side, sharp, natural light, JPEG at full quality straight from the camera or
phone, no filters, no text, no watermark, no date stamp. Send the originals, not screenshots or messenger copies (they
lose the size).

The page crops every photo to the shape in "Shown as", so **keep the subject in the centre half of the frame** and
leave some space around it. Photos sit in story order; the Shopify picker carries the same number.

| # | Act | Shopify picker | Moment | Setting | You wear | Framing | Shoot as | Shown as | Sample to look at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | Doctor photo, 1 ache 4:5 | **Your own ache:** half up from your desk chair in your clinic, one hand on your own lower back | Your own clinic or consulting room | What you really wear at work | Waist up, side on or three quarters, your face visible; a real moment, not a grimace for the camera | 3:4 portrait | 4:5 | `assets/photo/src/sample-dr-clinic.jpg` |
| 2 | 2 | Doctor photo, 2 roots 4:3 | **Two worlds:** you as a child with family in a California kitchen, jars of dried Chinese herbs on the counter | A real family photo, or a family kitchen today | Then: whatever you wore | A family-album photo from your childhood, scanned at full size; or, if none exists, a re-creation, and the photo note says so | 3:2 landscape | 4:3 | `sample-dr-roots.jpg` |
| 3 | 2 | Doctor photo, 3 elders 4:3 | **The elders:** an elder of about eighty climbing hill steps in China, you beside or just behind | A hillside village or town in China, on a family visit | Everyday clothes | Full figure or three quarters, the steps and the hillside behind; the elder's face only with a signed release | 3:2 landscape | 4:3 | `sample-dr-elders.jpg` |
| 4 | 4 | Doctor photo, 4 Guizhou 4:3 | You walking up into a Miao village (stone steps, stilt houses, mountains) | Guizhou, on the trip | Travel clothes, a bag | Full figure or three quarters, the village behind you, your face turned so it can be seen | 3:2 landscape | 4:3 | `sample-dr-journey.jpg` |
| 5 | 4 | Doctor photo, 5 master 4:3 | You learning from a Miao master healer: he shows you a root, you take notes | A wooden house in a Miao village, dried herbs, a table of roots and bark | Your own travel clothes | Both of you at the table, faces visible, eyes on the root | 3:2 landscape | 4:3 | `sample-dr-master.jpg` |
| 6 | 5 | Doctor photo, 6 herbs 3:2 | **The eleven herbs:** you at a table with the eleven botanicals in small heaps, a real Norolax plaster in one hand, pointing to one herb | Your clinic, your study or the maker's workshop; plain wood or linen | What you really wear at work | You from the waist up on one side, the eleven heaps across the table, each one visible | 3:2 landscape | 3:2 | `sample-dr-herbs.jpg` |
| 7 | 7 | Doctor photo, 7 maker 3:2 | You with the maker, weighing roots and bark on a hand scale | The maker's workshop in Qiandongnan | Travel clothes | You and the maker side by side over the herbs, hands and scale in frame | 3:2 landscape | 3:2 | `sample-dr-maker.jpg` |
| 8 | 7 | Doctor photo, 8 holding 1:1 | You holding up one **real Norolax plaster**, still on its liner, toward the camera | Your consulting room | What you really wear at work (the sample: a white coat) | Waist up, the plaster at chest height in the centre, your face visible, a calm look | 1:1 square, or 4:5 with room to crop | 1:1, beside "The old way, made new." | `sample-dr-hold.jpg` |
| 9 | Final | Doctor photo, 9 home 4:3 | **Home:** you at home in California, a **real Norolax plaster** in your hands, the box on the table | Your own home, a window behind | What you wear at home | Waist up at a table, the plaster in the centre, your face visible | 3:2 landscape | 4:3 | `sample-dr-home.jpg` |
| 10 | Final | Doctor photo, 10 new way 4:3 | You pressing a **real Norolax plaster** onto a lower back | Your clinic | What you really wear at work | Your hands and the plaster on the lower back in the centre, your face visible | 3:2 landscape | 4:3 | `sample-dr-apply.jpg` |
| 11 | Final | Doctor photo, 11 portrait 3:4 | Your portrait | Your consulting room, a soft window light | What you really wear at work | Head and shoulders, looking at the camera, a calm half smile | 3:4 portrait | 3:4 | `sample-dr-portrait.jpg` |

**The plaster in photos 6, 8, 9 and 10 is always a real Norolax plaster in its real shape:** wide and rounded,
25 × 17 cm, with a broad dome at the top and bottom, a shallow notch either side of each dome and a round
lobe at each end, white Miao flowers on deep indigo cloth. Never a square or
round patch.

Web copies of every sample, for phones: `assets/web/photo/sample-dr-*-800.webp`. (`sample-dr-study` is the v7
stand-in for the old stop 02, "the question"; the page no longer uses it.)

**Who else is in the photos.**

- **Patients (photo 10):** use a member of staff or a model, never a real patient, unless that patient signs a written
  HIPAA authorization for marketing use. A bare back counts as a person: the model signs a release.
- **People in China (photos 3, 4, 5, 7):** the master, the maker, the elder and anyone else whose face can be seen
  sign a photo release in Chinese. Without one, their face stays out of the frame. They are not named on the page
  unless they ask to be. If the elder in photo 3 is your own grandparent or relative, they sign too. The family in
  photo 2 signs too, or is not recognisable.
- **Photos 4, 5 and 7 must be from your trip, photo 3 from a real family visit.** If you have none, tell Zed: the
  photo can be taken on a later visit (the note under the chapter then says so), or that stop gets a classical
  painting tagged Illustration instead. It is never faked.
- **Photo 1 is a re-creation by nature** (nobody photographs the day their back began to ache): it is shot in your
  real clinic, and the photo note says it was re-created. Photo 2 is a real childhood photo, or a re-creation the
  photo note names.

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

- your own story: your own ache at {doctor_age}, the elders you saw in China, what you saw in Guizhou, what you asked,
  what you learned, why the outside way interested you; said as your experience, never as a result of the plaster;
- what the tradition holds, said as tradition ("the Miao healers treat an ache from the outside");
- what each of the eleven botanicals has been used for in Chinese and Miao medicine, said as tradition ("in Chinese
  medicine, eucommia bark is a classic herb for the lower back"), exactly as in step 8;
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

**The ingredients, as tradition, relief never cure.** In act 5 you sit at the table of the eleven botanicals, and
step 8 names them. Each line says
what Chinese or Miao medicine has used the herb for. It never says what the herb does in this plaster, never that it
treats or cures anything, and never that the plaster works "because of" one herb. Camphor and menthol are the US
active ingredients, and the plaster's claim is the label claim: temporary relief of minor aches and pains of muscles
and joints.

**Safety stays on the page.** Step 10, 14 and 19 carry the line: leg weakness, numbness around the groin, or changes
in bladder or bowel control mean see a doctor today. Nothing in your story may contradict it.

### A7 · You in public: the persona beyond the page

Step 6 makes you the hero of the page. This part makes you the same person everywhere else Norolax speaks: the
bios, your story told in full, how you sound, how you look, where you appear and what to film. **It is all sample
wording, written to show you the shape.** The `{braces}` are your facts (A4, plus three more for the bios below);
the rest you rewrite until every sentence is true for you and sounds like you. Nothing here goes out until you have
signed it word for word (B1).

**Three more facts, for the bios only** (they do not appear in step 6):

| Field | Example | Rule |
| --- | --- | --- |
| `doctor_education` | a doctorate in acupuncture and Chinese medicine (DACM) | Degree and school as awarded |
| `doctor_practice` | The Chen Clinic | The name of your clinic as patients know it |
| `doctor_role` | advises Norolax on the formula and how it is worn | What you really do for Norolax, in plain words |

#### A7.1 · Who you are, in one line

> {doctor_name}, {doctor_credential}, a California doctor from a family from {doctor_roots}, has treated aching
> backs in {doctor_city} for {doctor_years} years, and went back to the Miao mountains of Guizhou to learn the old
> outside way from the masters.

This is the idea every other line serves: **a working clinician who went back to his roots, and to the source.**
Not a celebrity, not a scientist, not a mystic: an American who grew up between two cultures, sees aching backs
every day, felt one himself, and took the trouble to go and learn.

#### A7.2 · Your bio, in three lengths

**One line** (ad byline, social profile, podcast listing; under 140 characters; the disclosure travels with it):

> {doctor_credential} · Born in California, roots in {doctor_roots} · {doctor_years} years treating aching backs ·
> Learned the Miao outside way in Guizhou

**Short, about 70 words** (emails, the step 12 card if used, a press note):

> {doctor_name}, {doctor_credential}, was born and raised in California, in a family from {doctor_roots}, and has
> treated aching backs in {doctor_city} for {doctor_years} years. When his own back began to ache at {doctor_age}, he
> remembered the elders he had seen in China, still climbing at eighty. In {doctor_trip_date} {doctor_short} went to
> the Miao mountains of Guizhou to learn the old outside way (外治) from the masters. Today {doctor_short}
> {doctor_role}. {doctor_disclosure}

**Long, about 170 words** (an About page, a press kit, a podcast introduction):

> {doctor_name}, {doctor_credential}, was born and raised in California, in a family from {doctor_roots}. He earned
> {doctor_education} and has treated aching backs at {doctor_practice} in {doctor_city} for {doctor_years} years.
> Many of the people {doctor_short} sees sit all day, stand all day or lift for a living, and many had tried pills
> that wore off long before the day was done.
>
> At {doctor_age} his own lower back began to ache, and then his knees. He thought of the grandparents he had seen on
> family visits to China, still climbing the hill steps every day at eighty, and of an old question: why did the
> oldest masters treat an ache from the outside, right where it sits? In {doctor_trip_date} {doctor_short} went to
> the Miao mountains of Guizhou, where the outside way has passed from master to apprentice by memory, never in a
> book. {doctor_trip_length} in the villages ended in Qiandongnan, with the maker who still keeps the eleven
> botanicals whole.
>
> Today {doctor_short} {doctor_role}: the gāoyào that carries the old formula in a form you peel, press and wear for
> up to 24 hours. {doctor_disclosure}

Check before you sign: "many of the people you see", "pills that wore off", your own ache and the elders must match
your own life and practice.

#### A7.3 · Your story, told in full

For the welcome email, a video, an interview or a podcast: the same story as step 6, at the length of a
conversation. **First person, sample wording, about 400 words.** Eight beats; keep the beats, rewrite the words.

| Beat | What it does | Sample wording |
| --- | --- | --- |
| 1 · Two worlds | Who you are | "I was born and raised in California. My family is from {doctor_roots}. At home we had two kinds of medicine: the pharmacy down the street, and the jar of herbs my grandmother kept on the shelf." |
| 2 · The clinic | Where you stand: every day, real backs | "For {doctor_years} years I have treated aching backs in {doctor_city}. Teachers, nurses, drivers, people who sit all day and people who lift all day. So many told me the same thing: the pill in the morning was worn off by the afternoon." |
| 3 · My own ache | Why it became personal | "Then, at {doctor_age}, my own lower back began to ache, and my knees after it. Getting out of the car slowly. Thinking twice before I bent down. For the first time I really understood my patients." |
| 4 · The elders | The question that sent you | "I kept thinking of my family's visits to China. Grandparents of eighty, climbing the hill steps every day with a basket on their back. What did they know that we had forgotten?" |
| 5 · The road and the master | What was handed to you | "In {doctor_trip_date} I flew to Guizhou and went up into the Miao mountains, the last part on foot. The master had no book. He had his hands, his memory and a table of roots and bark. He showed me which herbs are kept together, and why they are held on the skin, right where the ache is." |
| 6 · The eleven | What the masters showed you, as tradition | "Eucommia bark, in Chinese medicine a classic herb for the lower back and the knees. Notoginseng, prized for moving blood that has stopped. Dragon's blood, for after a strain. Eleven in all. The secret was never one herb. It was the know-how: which ones, together, and how to wear them." |
| 7 · The maker and the new way | What changed and what did not | "In Qiandongnan I met the maker who still weighs them by hand. The old plasters were cooked over a fire and warmed before you wore them. Norolax keeps the formula and leaves out the wok and the fire. You peel it, press it on and get on with your day, for up to 24 hours." |
| 8 · Why my name is on it | The honest stake | "I won't tell you it does more than it does. It is for the temporary relief of minor aches and pains of muscles and joints. If you ever have leg weakness, numbness around the groin, or changes in bladder or bowel control, see a doctor today. For the everyday ache of a back that works hard, this is the old way, made new. [Your connection to Norolax, in your own words, for example: Norolax pays me as an adviser.]" |

Beats 1, 3, 4, 5 and 7 describe real people and real moments: change every detail that did not happen (A3). Beat 6
tells the herbs as tradition, never as what they do in the plaster. Beat 8 keeps the label claim, the safety line and
the disclosure, always. Never say your own ache "went away" or was "fixed" by the plaster.

#### A7.4 · How you sound

- **A teacher, not a salesman.** Calm, plain, curious. You explain; you never push.
- **Two cultures, one voice.** You can say a Chinese word and explain it in the same breath (外治, the outside way;
  膏药, gāoyào, the herbal plaster). Never as an exotic flourish.
- **Short sentences, real things:** roots, bark, cloth, steps, hands, a back at the end of the day.
- **"I saw, I asked, I learned"**, never "studies show". Your experience is the authority; you do not borrow one.
- **Respect for the masters, the maker and the elders.** They are your teachers and your family, never props, never
  "exotic", never "ancient secrets the experts don't want you to know".
- **Words you use:** the old way, the outside way, the masters, the maker, the elders, an ache, a back that works
  hard, a gāoyào, peel, press, wear.
- **Words you never use:** everything in A6, plus miracle, breakthrough, guaranteed, game changer, "doctors hate",
  "big pharma", and "patch" for the Norolax plaster. No fear, no hype, no countdowns.

#### A7.5 · How you look

- **You, as you are.** The clothes you really wear at work, the clothes you really travelled in. No costume, no
  borrowed traditional dress.
- **Colours that sit with the brand:** indigo, navy, white, undyed linen, warm wood. No loud patterns or other brands'
  logos.
- **Light:** natural window light, soft and warm, the calm of the porcelain photos on the page (docs/06).
- **Places:** your clinic, your family's town in China, the village, the maker's workshop. Real places only.
- **Props, real only:** your own books, a real Norolax box or plaster, the real herbs. A white coat or a stethoscope
  only if you really use them. No diplomas you do not hold. No lab, no test tubes (they suggest testing that was not
  done).
- **Never:** an AI-made or AI-edited face, stock photos, a re-staged trip shown as the real trip.

#### A7.6 · Where you appear

| Place | What you do there | Rule |
| --- | --- | --- |
| Sales page, step 6 | The whole story, act by act, and the eleven herbs (A3) | Built; goes live with the switch (B2) |
| Sales page, step 12 (optional) | A practitioner card with a different line from step 6 | `toggles.practitioner`; never the same words twice |
| Welcome email | Your story in full (A7.3), signed by you | The disclosure in the email itself |
| A letter in the box (optional) | The short bio and how to wear it, about 120 words | Reviewed and signed like the page |
| Ads (Meta, TikTok, Google) | The 4:5 still and the 60-second video (A7.7, A7.8) | Only after B1; disclosure in the ad text; never the sample photos; each platform's health ad rules |
| Your own social accounts, interviews | The bios and the story | You disclose too: the platform's paid partnership label or "#ad" |

#### A7.7 · Extra photos and video for the persona (optional, same shoot day)

Shot on the same day as photos 1, 8, 10 and 11, in your clinic. Same rules as A5.

| # | What | Moment | Framing | Size |
| --- | --- | --- | --- | --- |
| 12 | Headshot | Same as photo 11, framed square | Head and shoulders, centred, looking at the camera | 1:1, at least 2000 × 2000 |
| 13 | Ad still | You in your consulting room holding a real Norolax box, looking at the camera | Waist up, the box at chest height, its front readable | 4:5, at least 1600 × 2000 |
| 14 | Video to camera | You telling the story (A7.8), seated, in soft window light | Chest up, eyes to the lens, a clip-on microphone | 9:16 vertical, 4K or 1080p, 60 seconds plus a 30-second cut |
| 15 | B-roll from the trips | The family visit, the village, the master's hands with a root, the maker's scale | Whatever you filmed | Any; only real footage |

#### A7.8 · Sample video script, "Meet {doctor_short}" (60 seconds)

| Time | Picture | You say |
| --- | --- | --- |
| 0:00 | You, to camera | "I was born in California. My family is from {doctor_roots}. For {doctor_years} years I've treated aching backs." |
| 0:07 | Your clinic (photo 1 or footage) | "Then, at {doctor_age}, my own back began to ache. And I finally understood my patients." |
| 0:14 | The elders on the hill steps (photo 3 or footage) | "On family visits to China I'd seen grandparents of eighty climbing the hill steps every day." |
| 0:21 | The stone steps of the village; the master's hands and a root | "So I went to the Miao mountains of Guizhou. A master showed me the old way: no book, just his hands and his memory." |
| 0:32 | The eleven herbs on the table (photo 6) | "Eleven botanicals, kept together. Eucommia bark, in Chinese medicine a classic for the lower back. Notoginseng. Dragon's blood." |
| 0:42 | You pressing the plaster onto a lower back | "Norolax is that old gāoyào, made new. No wok, no fire. Peel, press, and wear it for up to 24 hours." |
| 0:52 | You, to camera | "For the temporary relief of minor aches and pains of muscles and joints. The old way, made new." |
| On screen | Throughout the last 10 seconds | {doctor_name}, {doctor_credential} · {doctor_disclosure} · "Model" on the back in the press shot · "Dramatization" on any re-created moment (the ache in photo 1 always) |

The 30-second cut keeps 0:00, 0:07, 0:21, 0:42 and 0:52. Any footage that is not from the trip is labelled as a
later visit or left out.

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
- [ ] **Written sign-off on the final story, word for word,** with his facts filled in (export step 6, the nine
      acts, and step 8's herb lines from `docs/03-copy.md` after `npm run copy`), dated. That includes the eight herb lines, told as tradition.
- [ ] **Disclosure line agreed** (`doctor_disclosure`).
- [ ] **Releases** from every person whose face is in a photo (A5); in Chinese for the people in China; a HIPAA
      marketing authorization for any real patient.
- [ ] **Proof of the story** kept on file: the original photos with their dates, tickets or the visa page; his
      family roots and his age at the start of the ache as he states them in writing. If an ad
      platform, a payment provider or a regulator asks, the story can be shown to be true.
- [ ] **Ads:** Meta, TikTok and Google review health products and expert claims strictly; run ads with his name or
      face only once the above is done, and never use the sample photos in any ad. The ad still and the video are in A7.7.

### B2 · How it goes live

**Shopify (theme 169965224155, the duplicate; you publish):**

1. Online Store → Themes → "NX TCM sales page (Zed publishes)" → Customize → the product page with the `tcm`
   template → section **TCM 06 problem** (since v9 the whole story is step 6).
2. Under **6 · The doctor (real doctor only)**: fill in every field (A4). Upload the eleven photos into the eleven
   pickers named "Doctor photo, 1 ache … 11 portrait (never generated)", in story order (A5). The alt text is built in from his short name (the picker's
   own alt field is not used).
3. Tick **Show 6 as the doctor's story (real doctor only)**.
4. The theme editor shows the doctor's story as soon as it is ticked (empty slots show as cards named "Real photo:
   …"). The **storefront** shows it only when every field has no [brackets] and all eleven photos are chosen; until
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
own words and the disclosure. Use it only if he says something different from step 6; the same words twice read as
padding.

### B4 · What is built and tested

| What | Where |
| --- | --- |
| The story (either/or with the founder) | `site/sections/06-problem.html` (v9): nine acts, `#act-0` to `#act-8`; in acts 1, 2, 4, 5, 7 and the final act, `<template data-toggle-off="doctor">` holds the founder's part and `<template data-toggle="doctor">` the doctor's; the other acts are shared. Step 8's `#herbs` is the brand's own voice in both |
| Facts and photo slots | `config/page.config.json` → `doctor`, `toggles.doctor` (false) |
| Sample photos | `assets/photo/src/sample-dr-*.jpg` (11 in use, plus the retired `sample-dr-study`), `assets/web/photo/sample-dr-*.webp`, `assets/photo/photos.json` (kind `sample`) |
| Review build | `npm run build:preview-doctor` → `site/preview-doctor.html` (not committed) |
| Prototype tests | `tools/test_page.mjs`: the live page keeps the founder and has no doctor; the sample build shows the nine acts with the doctor's headlines and his eleven photos in story order, every sample photo tagged "Sample photo · replace"; with real facts and photos no sample, no bracket and no tag is left |
| Shopify port | `tools/port_shopify.py`: the facts become settings, the photos eleven image pickers on `tcm-06-problem`; a Liquid guard (`tcm_doctor_ok`) checks the switch, every field for brackets and all eleven photos. Since v7 the stamped sample photos are theme assets that render **only on an unpublished or development theme** with "Preview theme only: show the SAMPLE parts" ticked (`tcm_preview`); an empty slot otherwise stays a card |
| Shopify tests | `tools/test_shopify.mjs`: the guard (off by default, off with any bracket or any photo missing, on in the theme editor); on the live theme (role main) no SAMPLE part in six render modes; on a preview theme the doctor and his eleven stand-ins in step 6 and frame 2 of the gallery; eleven editor slots on the live theme; the real render (alt text, order, no horizontal scroll) |

### B5 · The doctors wall (v10, SAMPLE)

Zed, 11 Dec 2026: "used by hundreds of doctors in USA now, and put different doctor images, make sure to be super
realistic. Put a sample on that… just put a small title… a small element with sample on it."

**Where:** step 8, right after the doctor (8e+, `#doctors`), then the video reviews (`#videos`). Review builds and the
unpublished preview theme only, behind `sample`; never on the live store.

**What it shows:** "Used by [N] doctors in the USA." Three points: "Physicians, chiropractors and physical
therapists" · "In [N] states, coast to coast" · "Each one named, licensed and on the record". Eight cards: an AI
stand-in photo (`sample-docus-1` to `-8`, stamped SAMPLE in the pixels, tagged Sample on the page), "Dr. [Last name],
MD / DO / DC / DPT", the specialty (family medicine, physical medicine and rehabilitation, sports medicine,
osteopathic medicine, orthopedic surgery, chiropractic, physical therapy, integrative medicine) and "[City, State]".

**The words.** Always "used by" or "recommended by", never "approved", "endorsed" or "certified" (docs/08; a test
fails on any of them). The wall counts chiropractors and physical therapists: the real line should read "Used by [N]
doctors, chiropractors and physical therapists in the USA", or count licensed physicians (MD, DO) only.

**Before it goes live, for every person on it:**
1. a real, licensed practitioner who uses or recommends the plaster to patients, by their own choice;
2. their licence checked on the state board's public lookup (name, licence type, state, active), kept on file;
3. a signed release for their name, photo, title, specialty and city, for web, email and ads, two years, revocable
   for future use; their own photo, never an AI one;
4. any payment, free product or affiliate link disclosed on the card ("Received free product", FTC 16 CFR 255);
5. [N] is a count of the people who signed, not an estimate; "hundreds" only when it is true.

**How it goes live.** Like the paperwork: real-only settings (photo, name, credential, specialty, city) on step 8 with
a Liquid guard that shows the wall only when every card is filled without brackets and the count is a number. About
two hours of work once the first eight are signed.

---

## Part C · The sample persona (never published)

Made with AI on 10 Dec 2026 (re-made for v8 and v9 the same day) so Zed and the doctor can see the story finished. **It is
not a person, it is never published, and it never goes in an ad.** Every sample image carries a small SAMPLE
badge in its pixels (v10; until v9 a diagonal watermark and a band reading "SAMPLE · AI stand-in, not a real doctor ·
replace with a real photo"), plus a "Sample photo · replace" tag on the page and "AI stand-in" in its alt text. On the store the stamped files render only on an unpublished or
development theme with the preview box ticked, and a test checks that the live theme never shows one.

| | |
| --- | --- |
| The doctor | A Chinese-American man in his forties, born and raised in California: short black hair, thin metal glasses. In the clinic: a white coat over an indigo shirt. On the trips: a navy linen shirt, a backpack |
| His story | Family roots `[Where in China the family comes from]`; his back began to ache at `[40]`; the rest of his facts are the [bracketed] placeholders in `config/page.config.json` → `doctor` |
| Photo 1, his ache | In his California clinic, half up from the desk chair, a hand pressed to his own lower back |
| Photo 2, two worlds | A family-album look: the doctor as a boy in a 1980s California kitchen with his grandmother, jars of dried Chinese herbs on the counter, palm trees in the window |
| Photo 3, the elders | An elderly grandmother with a bamboo basket on her back climbing steep stone steps in a hillside village in China, the doctor climbing beside her |
| The master (photo 5) | An elderly Miao man in an indigo turban, showing a root across a table of dried herbs |
| The maker (photo 7) | A Miao woman weighing roots and bark on a brass hand scale |
| The guide (photo 4) | A young Miao guide in an indigo jacket, pointing the way up the stone steps |
| Photo 6, the herbs | The doctor at a table of eleven small heaps of dried botanicals, holding a plaster in its real shape and pointing to the red dragon's blood resin |
| Photo 9, home | The doctor at a table at home in California, a hillside in the window, holding one plaster up beside its box |
| Photo 10, the new way | In his clinic, pressing one plaster onto the lower back of a male patient in his fifties, seen from behind |
| Files | `sample-dr-master` (2048 × 1152), `sample-dr-clinic`, `sample-dr-elders`, `sample-dr-portrait` (1536 × 2048), `sample-dr-journey`, `sample-dr-maker`, `sample-dr-apply`, `sample-dr-herbs`, `sample-dr-roots`, `sample-dr-home` (2048 × 1360), `sample-dr-hold` (2048 × 2048; also the last frame of the gallery in the samples build). `sample-dr-study` (1536 × 2048) is the retired v7 stop 02 and is no longer on the page |

The real doctor does not need to look like him, be a man, be born in California or wear a white coat. If the real
doctor's story differs (born in China and moved as a child, a woman, a different city, a back that never ached), the
chapter is rewritten to fit the real story, not the other way round.

Once the real photos are in, the sample files can stay in the repo as the mock, or be deleted; the page no longer
uses them either way.
