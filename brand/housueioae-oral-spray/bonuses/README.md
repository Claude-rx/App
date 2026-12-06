# Housueioae bonus PDFs

Four downloadable bonuses for the Housueioae Pet Tooth Cleaning Spray sales page. All are digital PDFs, US Letter, built from one script. None carries a dollar value.

## Files

| File | What it is | Pages | Tier that earns it |
|---|---|---|---|
| `housueioae-no-fight-spray-method.pdf` | The No-Fight Spray Method. A 14-day plan from first sniff to the 10-second ritual: why dogs resist, five golden rules, four stages day by day, side-spray diagram, troubleshooting table, when to stop, the No-Fight Help promise and a printable 14-day checklist. | 11 | 1 bottle and up |
| `housueioae-30-day-kiss-test-tracker.pdf` | The 30-Day Kiss Test Tracker. How to use it, the 1 to 5 Kiss Test scale (a personal comfort score, not a medical measure), the AVMA signs to call your vet, and a printable 30-day grid. Prints well in black and white. | 3 | 3 bottles and up |
| `housueioae-vet-visit-ready-card.pdf` | The Vet-Visit Ready Card. The 30-second lip-lift check with a gumline diagram, the AVMA signs to see your vet, where the spray fits, questions for the next dental exam, the ingredient list and a cut-out "My dog's mouth" log card. | 4 | 3 bottles and up |
| `housueioae-reward-kitchen.pdf` | The Reward Kitchen, the mystery bonus. How to pair a reward with the spray, kitchen rules, the ASPCA do-not-feed list, 10 one-to-three-ingredient dog-safe rewards with small and big dog portions and storage, and a pantry list. | 9 | 5 bottles |

Tiers: 1 bottle gets the No-Fight Spray Method. 3 bottles add the 30-Day Kiss Test Tracker and the Vet-Visit Ready Card. 5 bottles add the Reward Kitchen mystery bonus.

`covers/<name>.png` holds each PDF's cover at 1200 x 1553 (US Letter ratio), for product mockups on the sales page.

`src/<name>.html` is the self-contained source of each PDF (Poppins and the logo are inlined). `src/render.js` is the Playwright renderer the build calls. Don't edit these by hand; they are regenerated.

## Rebuild

```
python3 build/bonuses.py
```

Run it from `brand/housueioae-oral-spray/`. It needs Node with Playwright and Chromium, and the Poppins TTFs in `~/.fonts` (`Poppins-400.ttf` to `Poppins-900.ttf`). pypdf and Pillow are optional; with them the script also checks page counts and cover sizes.

The build writes the HTML, renders every PDF and cover, and fails if any page's content overflows its page, if a card or recipe overflows, or if a PDF's page count differs from its HTML. All copy lives in `build/bonuses.py`. Rebuilding unchanged content gives byte-identical files.

## Compliance kept

- The spray "helps freshen breath" and "supports daily oral care". The guides say plainly that it cannot remove hard tartar, and that only a professional cleaning at the vet can. No cure, treat, prevent, heal, kill, whiten or replaces-the-vet claims.
- No statistics, studies, testimonials, ratings, vet endorsements or named vets. Veterinary facts are attributed to the sources below.
- Every PDF includes: "Stop using the spray and call your vet if your dog vomits, has diarrhea, drools a lot, paws at the mouth, or seems unwell." and the cat caution (made with dogs in mind; ask your vet before using on a cat; cats can be sensitive to strong scents like mint).
- The only dose given is 1 to 2 sprays once a day. No age limits are stated.
- Every page footer reads "Housueioae · support@housueioae.com" with the page number. Each PDF ends with the disclaimer: "General information for dog parents, not veterinary advice. Housueioae Pet Tooth Cleaning Spray is a daily oral care product, not a medicine. Ask your vet about your own pet."
- No food in the Reward Kitchen is said to clean teeth or freshen breath.

## Sources

- AVMA, Pet dental care: https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care (signs of dental problems to see a vet for; most dogs and cats show early periodontal disease by age 3; some pets become irritable with dental problems). Used in the No-Fight Spray Method, the Tracker and the Vet-Visit Ready Card.
- AAHA, Healthy mouth, healthy pet: https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/ (daily toothbrushing is the best way to help keep plaque and tartar from building up; plaque starts forming soon after eating). Used in the No-Fight Spray Method and the Vet-Visit Ready Card.
- AAHA, 2019 AAHA Dental Care Guidelines for Dogs and Cats: https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf (home care alongside veterinary oral exams and professional cleanings under anesthesia). Used in the Vet-Visit Ready Card.
- ASPCA Animal Poison Control, People foods to avoid feeding your pets: https://www.aspca.org/pet-care/aspca-poison-control/people-foods-avoid-feeding-your-pets (the do-not-feed list and the Animal Poison Control Center phone number). Used in the Reward Kitchen.
- The treats guideline (no more than about 10 percent of daily calories) is presented as "a common rule of thumb vets use", with no source claimed.
