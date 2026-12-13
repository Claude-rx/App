#!/usr/bin/env python3
"""Compile a 20-section copy deck into a Shopify product template.

  python3 scripts/build_sales_page.py products/<handle>/copy-deck.md
      -> theme/templates/product.<handle>.json     (set the product's template suffix to <handle>)

The deck is the long-sales-page skill format (validate it first with the skill's validate_copy.py), plus a few
conventions this builder reads.  Nothing here invents copy: every setting comes from a line of the deck.

Deck conventions
  <!-- @key value -->        builder directive for the section it sits in.  Keys: eyebrow, surface (page|soft|card|dark),
                             layout (points|flow|promise), photo (product photo number), asset, alt, caption, dramatization,
                             media (left|right), ratio, us, cols (Category 1 | Category 2 | Category 3), icon defaults.
                             01: gallery (theme image names, comma separated), badge (environment|skin|stomach).
                             18: photos (buyer photo names, comma separated), photo_alts (| separated), photo_heading,
                                 review_products (handles, comma separated: show those listings' reviews instead of this one's).
                             01 (page-level): display_name, pet_label, hide_variants (see the gailc-pdp schema).
  ### Heading                the section heading (section 02: the headline).
  first paragraph            the lead (02: sub-headline, 03: summary).  Later paragraphs: the body.
  "Note: ..."                small print under the block.     "Reassure: ..." (16) line under the button.
  "Urgency: ..." (16)        the real reason to order now.     Section 17's paragraph is the scarcity text.
  - {icon} **Title** — text  a point (06, 07, 08, 10, 13).     1. **Title** — text    a numbered step (07, 08, 14).
  - kind | figure or {icon} | title | text | source            a proof card (12); kind is fact or reviews.
  - {icon} | title | text | link label | target                a service card (20); target is an email, help, contact or a URL.
  | row | yes | no | text |   comparison row (09); the header row names the columns.
  [BEFORE: ...] [AFTER: ...] one line each (11).               [CTA: label] the button of that section.
  [OFFER: name | price | compare | note | badge]  (05, 16)     only the note is used: prices come live from Shopify.
  **Q: ...** + answer        an FAQ (19).
  [CONFIRM: ...] [PROOF NEEDED: ...] [REAL B/A NEEDED: ...] [IMAGE NEEDED: ...] [LEGAL CHECK: ...]    never shown to shoppers: they become preview-only markers.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lsp_deck import TODO_INLINE_RE, TOKEN_LINE_RE, parse, split_fields  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def asset_file(name, where):
    """Theme asset file name as gailc-img needs it.  A bare stem ("g-odor-ugc-dog-5") gets ".webp" when that file
    exists: without the extension Shopify answers with its grey "No image" picture and nothing flags it as broken.
    A name that matches no file in theme/assets stops the build."""
    name = name.strip()
    assets = ROOT / "theme" / "assets"
    if not Path(name).suffix and (assets / f"{name}.webp").exists():
        name = f"{name}.webp"
    if not (assets / name).exists():
        sys.exit(f"{where}: theme asset {name!r} not found in theme/assets")
    return name
DISCLAIMER = "Not intended to diagnose, treat, cure or prevent any disease. Ask your veterinarian about health concerns."
DIRECTIVE_RE = re.compile(r"<!--\s*@(\w+)\s+(.*?)\s*-->")
SECTION_RE = re.compile(r"^##\s+(\d{1,2})\s*[·\-–—.|:]")
ICON_RE = re.compile(r"^\{([a-z-]+)\}\s*")
KIND = {"CONFIRM": "CONFIRM", "PROOF NEEDED": "PROOF NEEDED", "REAL B/A NEEDED": "IMAGE NEEDED", "IMAGE NEEDED": "IMAGE NEEDED",
        "REAL REVIEW NEEDED": "REAL REVIEW NEEDED", "LEGAL CHECK": "LEGAL CHECK"}


def directives(raw):
    """section number -> {key: value} from <!-- @key value --> comments (the skill parser drops comments)."""
    out, cur = {}, 0
    for ln in raw.splitlines():
        m = SECTION_RE.match(ln)
        if m:
            cur = int(m.group(1))
        for k, v in DIRECTIVE_RE.findall(ln):
            out.setdefault(cur, {})[k] = v
    return out


def split_todos(text):
    """-> (text without placeholders, [(kind, what)])."""
    todos = [(KIND.get(k, "CONFIRM"), w.strip()) for k, w in TODO_INLINE_RE.findall(text)]
    clean = re.sub(r"\s{2,}", " ", TODO_INLINE_RE.sub("", text)).strip()
    return re.sub(r"\s+([.,;:])", r"\1", clean), todos


def plain(text):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", text).replace("*", "").strip()


def rich(paras):
    """paragraphs -> Shopify richtext."""
    out = []
    for p in paras:
        t = html.escape(p, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        out.append(f"<p>{t}</p>")
    return "".join(out)


class Sec:
    """One deck section, read into typed parts."""

    def __init__(self, section, d):
        self.n, self.d = section.number, d
        self.heading, self.paras, self.bullets, self.steps, self.rows = "", [], [], [], []
        self.tokens, self.todos, self.faqs, self.labelled = [], [], [], {}
        para, faq = [], None

        def flush():
            nonlocal para
            if para:
                text, todos = split_todos(" ".join(para))
                if faq is not None:
                    faq["a"].append(text) if text else None
                    faq["todos"] += todos
                else:
                    self.todos += todos
                    m = re.match(r"^(Note|Reassure|Urgency|Care):\s*(.*)$", text)
                    if m:
                        self.labelled[m.group(1).lower()] = m.group(2)
                    elif text:
                        self.paras.append(text)
                para = []

        for ln in section.lines:
            s = ln.strip()
            if not s:
                flush(); continue
            tm = TOKEN_LINE_RE.match(s)
            if tm:
                flush()
                name, content = tm.group(1), tm.group(2).strip()
                if name in KIND:
                    (faq["todos"] if faq is not None else self.todos).append((KIND[name], content))
                else:
                    self.tokens.append((name, content))
            elif s.startswith("### "):
                flush(); self.heading = plain(s[4:])
            elif re.match(r"^\*\*\s*Q\s*:", s):
                flush()
                faq = {"q": plain(re.sub(r"^\*\*\s*Q\s*:\s*", "", s)), "a": [], "todos": []}
                self.faqs.append(faq)
            elif s.startswith(">"):
                flush()                                   # quoted reference material (section 18): not page copy
            elif s.startswith("|"):
                flush()
                cells = [c.strip() for c in s.strip("|").split("|")]
                if not set("".join(cells)) <= set("-: "):
                    self.rows.append(cells)
            elif re.match(r"^[-*•]\s+", s):
                flush(); self.bullets.append(re.sub(r"^[-*•]\s+", "", s))
            elif re.match(r"^\d+\.\s+", s):
                flush(); self.steps.append(re.sub(r"^\d+\.\s+", "", s))
            else:
                para.append(s)
        flush()

    def tok(self, name):
        return [c for n, c in self.tokens if n == name]

    def todo(self):
        """the section-level marker: (kind, joined text)."""
        if not self.todos:
            return {}
        return {"todo_kind": self.todos[0][0], "todo": "; ".join(w for _, w in self.todos)}

    def base(self, default_surface):
        s = {"sp": f"{self.n:02d}", "heading": self.heading, "surface": self.d.get("surface", default_surface)}
        if self.d.get("eyebrow"):
            s["eyebrow"] = self.d["eyebrow"]
        return s

    def media(self):
        s, d = {}, self.d
        if d.get("photo"):
            s["photo"] = int(d["photo"])
        for k in ("asset", "alt", "caption", "ratio"):
            if d.get(k):
                s[k] = d[k]
        if s.get("asset"):
            s["asset"] = asset_file(s["asset"], f"section {self.n:02d}")
        if d.get("dramatization", "").lower() in ("yes", "true", "1"):
            s["dramatization"] = True
        if d.get("media"):
            s["media_right"] = d["media"] != "left"
        for content in self.tok("IMAGE"):
            f = split_fields(content)
            if f and f[0].lower() == "needed" and len(f) > 1:
                s["image_todo"] = f[1]
        return s

    def cta(self):
        c = self.tok("CTA")
        return {"cta_label": split_fields(c[0])[0]} if c else {}


def point(text, default_icon="check-circle"):
    """'{icon} **Title** — text' -> point block settings (+ todos)."""
    icon = default_icon
    m = ICON_RE.match(text)
    if m:
        icon, text = m.group(1), text[m.end():]
    text, todos = split_todos(text)
    m = re.match(r"^\*\*(.+?)\*\*\s*(?:[—–:-]\s*)?(.*)$", text)
    title, body = (m.group(1), m.group(2)) if m else (text, "")
    return {"icon": icon, "title": plain(title), "text": plain(body)}, todos


def story(sec, default_surface, default_layout):
    s = sec.base(default_surface)
    if sec.paras:
        s["lead"] = plain(sec.paras[0])
    if len(sec.paras) > 1:
        s["body"] = rich(sec.paras[1:])
    s["layout"] = sec.d.get("layout", default_layout)
    if sec.labelled.get("note"):
        s["note"] = sec.labelled["note"]
    blocks = []
    for item in (sec.steps if s["layout"] == "flow" and sec.steps else sec.bullets):
        b, todos = point(item, sec.d.get("icon", "check-circle"))
        sec.todos += todos
        blocks.append(("point", b))
    s.update(sec.media()); s.update(sec.cta()); s.update(sec.todo())
    return "gailc-sp-story", s, blocks


def compare(sec):
    s = sec.base("soft")
    if sec.paras:
        s["lead"] = plain(sec.paras[0])
    if len(sec.paras) > 1:
        s["body"] = rich(sec.paras[1:])
    if sec.labelled.get("note"):
        s["note"] = sec.labelled["note"]
    blocks = []
    if sec.rows:
        head = sec.rows[0]
        s["us"] = head[1] if len(head) > 1 else "GAILC"
        for i, name in enumerate(head[2:5], 1):
            s[f"col{i}"] = name

        def cell(v):
            v = v.strip()
            low = v.lower()
            if low in ("yes", "✓", "y"):
                return "yes", ""
            if low in ("no", "✗", "n", "-", "—"):
                return "no", ""
            m = re.match(r"^(yes|no)\s*[:(]\s*(.*?)\)?$", v, re.I)
            if m:
                return m.group(1).lower(), m.group(2)
            return "text", v

        for row in sec.rows[1:]:
            b = {"label": plain(row[0])}
            for key, v in zip(("us", "c1", "c2", "c3"), row[1:5]):
                b[key], note = cell(v)
                if note:
                    b[f"{key}_note"] = note
            blocks.append(("row", b))
    s.update(sec.cta()); s.update(sec.todo())
    return "gailc-sp-compare", s, blocks


def before_after(sec):
    s = sec.base("card")
    if sec.paras:
        s["lead"] = plain(sec.paras[0])
    s["before"] = "\n".join(plain(split_fields(c)[0]) for c in sec.tok("BEFORE"))
    s["after"] = "\n".join(plain(split_fields(c)[0]) for c in sec.tok("AFTER"))
    if sec.labelled.get("note"):
        s["note"] = sec.labelled["note"]
    s.update(sec.todo())
    return "gailc-sp-ba", s, None


def proof(sec):
    s = sec.base("soft")
    if sec.paras:
        s["lead"] = plain(sec.paras[0])
    if sec.labelled.get("note"):
        s["note"] = sec.labelled["note"]
    blocks = []
    for item in sec.bullets:
        f = [x.strip() for x in item.split("|")]
        f += [""] * (5 - len(f))
        b = {"kind": f[0] if f[0] in ("fact", "reviews") else "fact", "label": plain(f[2]), "text": plain(f[3])}
        m = ICON_RE.match(f[1])
        if m:
            b["icon"] = m.group(1)
        elif f[1]:
            b["figure"] = f[1]
        if f[4]:
            b["source"] = plain(f[4])
        blocks.append(("card", b))
    for kind, what in sec.todos:                      # each missing proof is its own dashed card on preview
        blocks.append(("card", {"kind": "pending", "label": "Proof still needed", "text": what}))
    return "gailc-sp-proof", s, blocks


def usage(sec):
    s = sec.base("card")
    if sec.paras and not sec.steps:
        s["lead"] = plain(sec.paras[0])
    blocks = []
    for item in sec.steps:
        b, todos = point(item)
        blk = {"title": b["title"], "text": b["text"]}
        if todos:
            blk["todo"] = "; ".join(w for _, w in todos)
        blocks.append(("step", blk))
    care = [p for p in sec.paras]
    if sec.labelled.get("care"):
        care.append(sec.labelled["care"])
    if care:
        s["care"] = rich(care)
    s.update(sec.media()); s.update(sec.todo())
    return "gailc-sp-steps", s, blocks


def guarantee(sec):
    s = {"sp": "15", "surface": sec.d.get("surface", "soft"), "heading": sec.heading, "days": int(sec.d.get("days", 0))}
    if sec.d.get("eyebrow"):
        s["eyebrow"] = sec.d["eyebrow"]
    if sec.d.get("pending_heading"):
        s["heading_pending"] = sec.d["pending_heading"]
    if sec.paras:
        s["body_pending" if s["days"] == 0 else "body"] = rich(sec.paras)
        if s["days"] == 0:
            s["body"] = rich([sec.labelled["note"]]) if sec.labelled.get("note") else rich(sec.paras)
    s.update(sec.cta())
    return "gailc-sp-guarantee", s, [("term", {"text": plain(b)}) for b in sec.bullets]


def offer(sec, scarcity):
    s = sec.base("page")
    if sec.paras:
        s["lead"] = plain(sec.paras[0])
    if len(sec.paras) > 1:
        s["body"] = rich(sec.paras[1:])
    notes = [(split_fields(c) + [""] * 4)[3] for c in sec.tok("OFFER")]
    if any(notes):
        s["packs"] = "\n".join(notes)
    if sec.labelled.get("urgency"):
        s["urgency"] = sec.labelled["urgency"]
        if sec.todos:
            s["urgency_todo"] = "; ".join(w for _, w in sec.todos)
    for c in sec.tok("DEADLINE"):
        f = split_fields(c)
        s["deadline"] = f[0][:10]
        if len(f) > 1 and f[1]:
            s["deadline_text"] = f[1]
    if sec.labelled.get("reassure"):
        s["reassure"] = sec.labelled["reassure"]
    s.update(sec.cta())
    if scarcity.paras:
        s["scarcity"] = " ".join(plain(p) for p in scarcity.paras)
    if scarcity.todos:
        s["scarcity_todo"] = "; ".join(w for _, w in scarcity.todos)
    s["show_stock"] = True
    if sec.d.get("offer_name"):
        s["offer_name"] = sec.d["offer_name"]
    s.update(plan_settings(sec))
    blocks = []
    for c in sec.tok("STACK"):
        f = (split_fields(c) + ["", "", ""])[:3]
        text, todos = split_todos(f[2])
        b = {"kind": f[0] if f[0] in ("included", "bonus", "perk") else "included", "title": plain(f[1]), "text": plain(text)}
        if todos:
            b["todo"] = "; ".join(w for _, w in todos)
        blocks.append(("item", b))
    return "gailc-sp-offer", s, blocks or None


def plan_settings(sec):
    """[PLAN: name | every N weeks | what ships | why | perk; perk | todo] -> subscribe-and-save settings."""
    p = sec.tok("PLAN")
    if not p:
        return {}
    f = (split_fields(p[0]) + [""] * 6)[:6]
    out = {"plan_name": plain(f[0]), "plan_every": int(f[1] or 0), "plan_ships": plain(f[2]), "plan_why": plain(split_todos(f[3])[0]),
           "plan_perks": "\n".join(plain(x) for x in f[4].split(";") if x.strip())}
    todos = [w for _, w in split_todos(f[3])[1]] + [w for _, w in split_todos(f[5])[1]]
    if todos:
        out["plan_todo"] = "; ".join(todos)
    return out


def reviews(sec):
    s = {"sp": "18", "heading": sec.heading or "What buyers say", "mode": "product", "per_product": 6,
         "surface": sec.d.get("surface", "soft"), "btn_label": "Read reviews for every product"}
    if sec.d.get("eyebrow"):
        s["eyebrow"] = sec.d["eyebrow"]
    if sec.paras:
        s["text"] = plain(sec.paras[0])
    if sec.d.get("review_products"):                  # one page for several listings: show each listing's reviews
        s["mode"], s["products"] = "picked", [h.strip() for h in sec.d["review_products"].split(",") if h.strip()][:6]
    return "gailc-reviews", s, None


def faq(sec):
    s = {"sp": "19", "heading": sec.heading or "Questions, answered", "schema": True, "surface": sec.d.get("surface", "card"),
         "btn_label": "More help"}
    if sec.d.get("eyebrow"):
        s["eyebrow"] = sec.d["eyebrow"]
    blocks = []
    for f in sec.faqs:
        b = {"q": f["q"], "a": rich(f["a"])}
        if f["todos"]:
            b["todo"] = "; ".join(w for _, w in f["todos"])
        blocks.append(("qa", b))
    return "gailc-faq", s, blocks


def service(sec):
    s = sec.base("soft")
    if sec.paras:
        s["lead"] = plain(sec.paras[0])
    blocks = []
    for item in sec.bullets:
        f = [x.strip() for x in item.split("|")]
        f += [""] * (5 - len(f))
        m = ICON_RE.match(f[0])
        text, todos = split_todos(f[2])
        b = {"icon": m.group(1) if m else "mail", "title": plain(f[1]), "text": plain(text)}
        if todos:
            b["todo"] = "; ".join(w for _, w in todos)
        if f[3]:
            b["link_label"] = f[3]
            if "@" in f[4]:
                b["email"] = f[4]
            elif f[4] in ("help", "contact", "reviews", "about"):
                b["to"] = f[4]
            elif f[4]:
                b["url"] = f[4]
        blocks.append(("card", b))
    return "gailc-sp-service", s, blocks


def build(deck_path):
    raw = Path(deck_path).read_text(encoding="utf-8")
    deck = parse(raw)
    if len(deck.sections) != 20:
        sys.exit(f"{deck_path}: expected 20 sections, found {len(deck.sections)}. Run validate_copy.py first.")
    D = directives(raw)
    S = {s.number: Sec(s, D.get(s.number, {})) for s in deck.sections}
    fm = deck.frontmatter
    handle = fm.get("handle") or Path(deck_path).resolve().parent.name

    # 01-05: the buy box.  01 is the product gallery (live product photos); prices and options are live product data.
    main = {"headline": S[2].heading, "cta_label": (S[5].cta().get("cta_label") or fm.get("cta_label") or "Add to cart"),
            "pack_notes": True, "show_details": False, "guarantee_days": int(D.get(4, {}).get("days", 0))}
    d1 = D.get(1, {})
    if d1.get("gallery"):
        main["gallery"] = "\n".join(x.strip() for x in d1["gallery"].split(",") if x.strip())
    if d1.get("badge"):
        main["badge"] = "gailc-badge-" + d1["badge"].strip()
    for k in ("display_name", "pet_label", "hide_variants"):
        if d1.get(k):
            main[k] = d1[k].strip()
    if S[2].paras:
        main["subhead"] = plain(S[2].paras[0])
    if S[3].paras:
        main["summary"] = " ".join(plain(p) for p in S[3].paras)
    if S[4].bullets:
        main["benefits"] = "\n".join(plain(split_todos(b)[0]) for b in S[4].bullets)
    g = S[4].tok("GUARANTEE")
    if g and main["guarantee_days"] > 0:
        main["guarantee_title"] = split_todos(g[0])[0]
    notes5 = [(split_fields(c) + [""] * 4)[3] for c in S[5].tok("OFFER")]
    if any(notes5):
        main["packs"] = "\n".join(notes5)
    if S[5].paras:
        main["safety"] = " ".join(plain(p) for p in S[5].paras)
    main.update(plan_settings(S[5]))
    assure = [("assure", {"icon": "lock", "text": "Secure checkout"}),
              ("assure", {"icon": "mail", "text": "Questions? Email support@gailcpet.com"}),
              ("assure", {"icon": "truck", "text": "Shipping cost is shown at checkout before you pay",
                          "todo": "US shipping zone, cost and delivery time"})]

    sections = [
        ("main", "gailc-pdp", main, assure),
        ("sp06",) + story(S[6], "page", "points"),
        ("sp07",) + story(S[7], "soft", "flow"),
        ("sp08",) + story(S[8], "card", "flow"),
        ("sp09",) + compare(S[9]),
        ("sp10",) + story(S[10], "page", "points"),
        ("sp11",) + before_after(S[11]),
        ("sp12",) + proof(S[12]),
        ("sp13",) + story(S[13], "dark", "promise"),
        ("sp14",) + usage(S[14]),
        ("sp15",) + guarantee(S[15]),
        ("sp16",) + offer(S[16], S[17]),
        ("sp18",) + reviews(S[18]),
    ]
    d18 = D.get(18, {})
    if d18.get("photos"):
        stems = [x.strip() for x in d18["photos"].split(",") if x.strip()]
        alts = [x.strip() for x in d18.get("photo_alts", "").split("|")]
        sections.append(("sp18p", "gailc-ugc", {"eyebrow": "Buyer photos", "heading": d18.get("photo_heading", "From buyers' homes"),
                         "photo_source": "Buyer photos from GAILC's Tmall store, China. Shown as posted; not paired with the reviews above.",
                         "quotes": 0}, [("photo", {"cut": st, "alt": (alts[i] if i < len(alts) and alts[i] else f"A buyer's photo, {i + 1} of {len(stems)}")})
                                         for i, st in enumerate(stems[:12])]))
    sections += [
        ("sp19",) + faq(S[19]),
        ("sp20",) + service(S[20]),
        ("related", "gailc-product-grid", {"eyebrow": "Goes well with", "heading": "More from GAILC", "collection_handle": "shop-all",
                                           "limit": 4, "cols": "4", "chips": False, "skip_current": True, "surface": "page"}, None),
    ]
    if main.get("hide_variants"):                     # the offer section lists the same options as the buy box
        for key, typ, settings, blocks in sections:
            if typ == "gailc-sp-offer":
                settings["hide_variants"] = main["hide_variants"]
    out = {"layout": "gailc", "sections": {}, "order": []}
    for key, typ, settings, blocks in sections:
        sec = {"type": typ, "settings": {k: v for k, v in settings.items() if v not in ("", None)}}
        if blocks:
            sec["blocks"], sec["block_order"] = {}, []
            for i, (btype, bset) in enumerate(blocks, 1):
                bid = f"{btype}-{i}"
                sec["blocks"][bid] = {"type": btype, "settings": {k: v for k, v in bset.items() if v not in ("", None)}}
                sec["block_order"].append(bid)
        out["sections"][key] = sec
        out["order"].append(key)
    dest = ROOT / "theme" / "templates" / f"product.{handle}.json"
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    n_todo = len(re.findall(r'"(?:todo|image_todo|urgency_todo|scarcity_todo)":', dest.read_text()))
    print(f"wrote {dest.relative_to(ROOT)}  ({len(out['order'])} sections, {n_todo} open points)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        build(p)
