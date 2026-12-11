import json, re, sys, collections
files = sys.argv[1:]
prods = []
for f in files:
    d = json.load(open(f))
    prods += d['data']['products']['nodes']
print("products:", len(prods))
BANNED = r"\b(mites?|bacteria|bacterial|antibacterial|anti-bacterial|antimicrobial|disinfect\w*|sanitiz\w*|sanitis\w*|fungi|fungus|fungal|yeast|mold|mould|germs?|virus(?:es)?|allergens?|non-?toxic|safe for (?:pets|cats|dogs|kids|children)|safe around|pet-safe|pet safe|vet-approved|vet approved|vet recommended|inhibit\w*|steriliz\w*|kills?|eliminat\w*)\b"
HEALTH = r"\b(periodontal|gingivitis|plaque|tartar|infection\w*|disease\w*|cure[sd]?|treats? (?:bad|gum|ear|skin)|prevent\w*|heal\w*|diarrh\w*|allerg\w*|inflammat\w*|itch\w*|medical|medicine|clinical\w*|FDA|certified|veterinarian|vet\b)"
rx_b = re.compile(BANNED, re.I); rx_h = re.compile(HEALTH, re.I)
def strip(s): return re.sub(r"<[^>]+>", " ", s)
out = []
summary = collections.OrderedDict()
for p in prods:
    h = p['handle']
    fields = [("description", strip(p['descriptionHtml'] or ""))]
    for m in p['metafields']['nodes']:
        fields.append((m['namespace']+"."+m['key'], m['value'] or ""))
    for name, text in fields:
        for kind, rx in (("BANNED", rx_b), ("HEALTH", rx_h)):
            for mt in rx.finditer(text):
                s = max(0, mt.start()-60); e = min(len(text), mt.end()+60)
                ctx = text[s:e].replace("\n", " ")
                out.append((h, name, kind, mt.group(0).lower(), mt.start(), ctx))
                summary.setdefault((h, kind), collections.Counter())[mt.group(0).lower()] += 1
json.dump(out, open("hits.json", "w"), ensure_ascii=False, indent=0)
print("total hits:", len(out))
for (h, kind), c in summary.items():
    print(f"{h} | {kind} | {sum(c.values())} | " + ", ".join(f"{k}×{v}" for k, v in c.most_common(12)))
# metafield inventory
inv = collections.Counter()
for p in prods:
    for m in p['metafields']['nodes']:
        k = re.sub(r"_\d+$", "_N", m['key'])
        inv[m['namespace']+"."+k] += 1
print(dict(inv))
