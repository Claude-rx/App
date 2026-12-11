#!/usr/bin/env python3
"""Build the curated review set for each Shopify product from the A9 master sheet.

Source of truth: 00_ALL_REVIEWS_MASTER_Tmall_1688.xlsx, sheet "All Reviews" (real buyer reviews, English column).
Nothing is written, reworded or invented here: a review is either shown word for word or left out.

A review is left out when it:
  - is a default (no text) review, is too short to say anything, or is very long
  - makes a health, disease, germ or safety claim (Part 6: a testimonial is still a claim)
  - talks about the Chinese shop rather than the product (delivery, gifts, price, coupons, service)
  - mentions the other pet on a single-pet page (dog pages show dogs only, cat pages cats only)

Critical reviews that pass the same filter are kept (up to MAX_NEG per product), so the set is not cherry-picked.

Usage:  python3 scripts/build_reviews.py <reviews.xlsx> [out.json]
Output: products/_reviews/reviews.json  ->  {handle: {"count": n_written_reviews_on_file, "reviews": [{q,d,p,v,o}]}}
"""
import collections
import json
import re
import sys

import openpyxl

MAX_POS, MAX_NEG, MIN_LEN, MAX_LEN = 5, 1, 28, 300

# Shopify handle -> supplier listing IDs (mapping already used by the store's gailc_us.feedback_* metafields,
# narrowed so that single-pet products only draw on their own listing).
LISTINGS = {
    'gailc-dog-odor-spray': ['655893022160', '828800124439'],
    'gailc-refillable-pet-odor-sprayer': ['655893022160', '828800124439'],
    'gailc-pet-odor-mist-sprayer': ['808441580448'],
    'gailc-dog-dental-water': ['663629100403'],
    'gailc-cat-dental-water': ['884932268959'],
    'gailc-pet-dental-water': ['1041956868164', '972137175878', '995722781092', '815543017991'],
    'gailc-pet-toothpaste-and-brush-set': ['728120404479'],
    'gailc-pet-oral-care-spray': ['1008698773065'],
    'gailc-pet-ear-cleaner': ['809885582436'],
    'gailc-waterless-bath-spray': ['993528369841'],
    'gailc-pocket-grooming-wipes': ['669887848572'],
    'gailc-liquid-probiotic-for-pets': ['828762774212'],
    'gailc-pet-bowl-cleaning-mousse': ['987048189659'],
    'gailc-dog-shampoo-and-conditioner': ['796115371675'],
    'gailc-dog-pee-pads': ['736072176452', '828821377843'],
    'gailc-folding-litter-box': ['694162454342', '829044280457'],
    'gailc-mineral-clumping-cat-litter': ['676902116816'],
}
DOG_ONLY = {'gailc-dog-odor-spray', 'gailc-dog-dental-water', 'gailc-dog-shampoo-and-conditioner', 'gailc-dog-pee-pads'}
CAT_ONLY = {'gailc-refillable-pet-odor-sprayer', 'gailc-cat-dental-water', 'gailc-folding-litter-box', 'gailc-mineral-clumping-cat-litter'}

# Claims a testimonial may not make for us (Part 6.2), plus health talk in general.
CLAIMS = re.compile(
    r"germ|bacteri|virus|viral|fung|yeast|mold|mould|mite|allerg|disinfect|saniti|steril|antibacterial|antimicrobial|"
    r"\bsafe|safety|non-?toxic|toxic|harmless|\bvet\b|\bvets\b|veterinar|doctor|hospital|clinic|medic|drug|"
    r"\bkill|eliminat|inhibit|99|100%|"
    r"disease|infect|inflam|gingiv|periodont|stomatitis|ulcer|tartar|plaque|calculus|cavity|decay|tooth loss|bleed|"
    r"diarrh|vomit|constipat|stool|digest|stomach|gut\b|intestin|appetite|urinary|kidney|"
    r"\bsick|\bill\b|illness|\bcure|\bheal|recover|treatment|symptom|itch|rash|dermat|skin problem|ear infection|"
    r"parasit|flea|\btick|worm|pregnan|baby|babies|child|kid\b|kids\b|human|immun|probiotic[s]? (?:work|help)|"
    r"chemical|ingredient|natural|organic|formaldehyde|alcohol|"
    # absolute or superiority claims, and use that contradicts the label ("Mist surfaces, not pets")
    r"whiten|whiter|white teeth|scam|scratch|instant|immediately|completely|all gone|totally|forever|permanent|\bbest\b|miracle|magic|"
    r"\bwhite\b|yellow|tummy|edible|swallow|irritat|anymore|stain|most effective|seconds|directly|into (?:his|her|their|the|your|my) (?:\w+ )?mouth|"
    r"guarantee|saved my life|life-?sav|purif|\bgums?\b|reassur|came with|on (?:the |my )?(?:dog|cat|pet|puppy|kitten)\b|on (?:him|her|them)\b|"
    r"spray(?:ed|ing)? (?:the |my )?(?:dog|cat|pet)s?\b|body odor|on (?:his|her|their) (?:body|fur|coat)",
    re.I)
# Chinese-shop context that does not carry over to the US store.
SHOP = re.compile(
    r"deliver|logistic|shipping|shipped|arrived|courier|express|package|packag|parcel|customer service|seller|merchant|shop\b|store\b|"
    r"price|cheap|expensive|afford|discount|coupon|promotion|sale\b|deal\b|gift|free\b|freebie|bonus|sample|worth|yuan|rmb|¥|\$|"
    r"double 11|618|live ?stream|tmall|taobao|jd\b|1688|repurchase|restock|stock up|bought again|buy again|order again|"
    r"review|rating|stars?\b|recommend(ed)? by|influencer|xiaohongshu|douyin|brand|"
    r"stocked|reorder|\bdated\b|sent me|expir|received|ordered|video|haven'?t used|not used (?:it )?yet|will follow up|"
    r"value|purchase|repeat customer|bought (?:it )?(?:many|several|again|a lot)|second (?:time|bottle|order|box)|third (?:time|bottle|order)",
    re.I)
NOTE = re.compile(r"\(likely|\(probably|\[.*?\]|\(translator", re.I)
NEG_HINT = re.compile(r"not (?:very |that |so )?(?:good|great|useful|effective|obvious)|no (?:effect|use|difference)|doesn'?t work|didn'?t work|"
                      r"useless|disappoint|so-so|average|just ok|waste|leak|broke|broken|too (?:strong|small|big|thin|weak)|"
                      r"hard to|difficult|unfortunately|however|but\b", re.I)
SPECIFIC = re.compile(r"smell|odor|odour|scent|fragran|fresh|spray|mist|nozzle|bottle|refill|absorb|clump|dust|track|fold|"
                      r"brush|bristle|foam|lather|rinse|coat|fur|soft|wipe|pad|size|sturdy|thick|leak|easy|convenient|"
                      r"breath|mouth|teeth|drink|water|bowl|taste|lick|ear|sofa|couch|carpet|floor|litter|pee|urine|room|house|home", re.I)
DOG = re.compile(r"\bdog|\bpupp|\bpup\b|corgi|poodle|teddy|retriever|husky|shiba|bulldog|labrador|samoyed|pomeranian|bichon|schnauzer", re.I)
CAT = re.compile(r"\bcat\b|\bcats\b|kitten|kitty|\bkitt|ragdoll|shorthair|litter", re.I)
BAD_VARIANT = re.compile(r"free|gift|worth|yuan|¥|coupon|bonus|sample|trial price|pick|\[|\]|【|\d+\s*(?:jin|斤)", re.I)


def clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def owner(text):
    d, c = bool(DOG.search(text)), bool(re.search(r"\bcat\b|\bcats\b|kitten|kitty", text, re.I))
    if d and not c:
        return 'Dog owner'
    if c and not d:
        return 'Cat owner'
    return 'GAILC buyer'


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else 'products/_reviews/reviews.json'
    ws = openpyxl.load_workbook(src, read_only=True)['All Reviews']
    rows = list(ws.iter_rows(values_only=True))
    ix = {h: i for i, h in enumerate(rows[0])}
    by_listing = collections.defaultdict(list)
    for r in rows[1:]:
        by_listing[clean(r[ix['Listing ID']])].append(r)

    result, report = {}, []
    for handle, listings in LISTINGS.items():
        pool = [r for l in listings for r in by_listing.get(l, [])]
        written = [r for r in pool if clean(r[ix['Review type']]).lower().startswith('written') and clean(r[ix['Review (English)']])]
        seen, pos, neg, dropped = set(), [], [], collections.Counter()
        for r in written:
            text = clean(r[ix['Review (English)']])
            key = text.lower()
            if key in seen:
                dropped['duplicate'] += 1
                continue
            seen.add(key)
            if not (MIN_LEN <= len(text) <= MAX_LEN):
                dropped['length'] += 1
                continue
            if NOTE.search(text):
                dropped['translator note'] += 1
                continue
            if CLAIMS.search(text):
                dropped['claim'] += 1
                continue
            if SHOP.search(text):
                dropped['shop context'] += 1
                continue
            if handle in DOG_ONLY and CAT.search(text):
                dropped['other pet'] += 1
                continue
            if handle in CAT_ONLY and DOG.search(text):
                dropped['other pet'] += 1
                continue
            variant = clean(r[ix['Purchased variant (English)']])
            if (handle in DOG_ONLY and CAT.search(variant)) or (handle in CAT_ONLY and DOG.search(variant)):
                dropped['other pet'] += 1
                continue
            if not variant or len(variant) > 46 or BAD_VARIANT.search(variant) or CLAIMS.search(variant):
                variant = ''
            date = clean(r[ix['Date']])[:10]
            item = {'q': text, 'd': date, 'p': clean(r[ix['Platform']]), 'v': variant, 'o': owner(text)}
            score = len(SPECIFIC.findall(text)) * 3 + (2 if 60 <= len(text) <= 240 else 0)
            flagged = bool(clean(r[ix['Flag']])) or bool(NEG_HINT.search(text))
            (neg if flagged else pos).append((score, date, item))
        pos.sort(key=lambda t: (t[0], t[1]), reverse=True)
        neg.sort(key=lambda t: (t[0], t[1]), reverse=True)
        chosen_pos = [t[2] for t in pos[:MAX_POS]]
        chosen_neg = [t[2] for t in neg[:MAX_NEG]]
        # put one critical review inside the first three so it is visible, not buried
        chosen = chosen_pos[:2] + chosen_neg[:1] + chosen_pos[2:] + chosen_neg[1:]
        result[handle] = {'count': len(written), 'reviews': chosen}
        report.append((handle, len(pool), len(written), len(chosen_pos), len(chosen_neg), dict(dropped)))

    with open(out, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(f"{'handle':44} rows written  pos neg  dropped")
    for h, n, w, p, ng, d in report:
        print(f"{h:44} {n:4} {w:7} {p:4} {ng:3}  {d}")
    print('total written reviews on file for mapped listings:', sum(len([r for r in v if clean(r[ix['Review type']]).lower().startswith('written')]) for l, v in by_listing.items() if any(l in ls for ls in LISTINGS.values())))
    print('all written reviews in sheet:', len([r for r in rows[1:] if clean(r[ix['Review type']]).lower().startswith('written')]))


if __name__ == '__main__':
    main()
