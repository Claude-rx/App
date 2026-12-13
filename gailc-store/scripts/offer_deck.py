"""Apply scripts/offer_specs.py to a long-sales-page copy deck (markdown in, markdown out).

Used by make_decks.py for every generated deck, and run directly on hand-kept decks (gailc-dog-dental-water):
  python3 scripts/offer_deck.py products/gailc-dog-dental-water/copy-deck.md

Replaces, idempotently: the 02 headline and subhead, the 13 heading and lead (when the spec has one), the [PLAN]
line in 05, the whole offer body of 16 (stack, plan, offer name), and appends objection FAQs to 19 once.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from offer_specs import O, PLAN_PERKS, PLAN_TODO  # noqa: E402

SEC_RE = re.compile(r"^## (\d{2}) · ", re.M)


def split_sections(text):
    idx = [m.start() for m in SEC_RE.finditer(text)]
    head = text[:idx[0]]
    parts = [text[a:b] for a, b in zip(idx, idx[1:] + [len(text)])]
    return head, {int(p[3:5]): p for p in parts}


def join(head, secs):
    return head + "".join(secs[k] for k in sorted(secs))


def plan_line(spec):
    p = spec.get("plan")
    if not p:
        return ""
    perks = "; ".join(PLAN_PERKS)
    return f"[PLAN: {p['name']} | {p['every']} | {p['ships']} | {p['why']} | {perks} | {PLAN_TODO}]"


def replace_heading_and_lead(sec, heading, lead=None):
    lines = sec.split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith("### "):
            lines[i] = f"### {heading}"
            if lead is not None:
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and not lines[j].startswith(("[", "-", "<!--", "#", "|")) and not re.match(r"^\d+\.", lines[j]):
                    lines[j] = lead
            break
    return "\n".join(lines)


def apply(text, handle):
    spec = O.get(handle)
    if not spec:
        return text
    head, S = split_sections(text)
    # 02
    S[2] = replace_heading_and_lead(S[2], spec["headline"], spec["subhead"])
    # 13
    if spec.get("s13"):
        S[13] = replace_heading_and_lead(S[13], spec["s13"][0], spec["s13"][1])
    # 05: one [PLAN] line, before the CTA
    s5 = re.sub(r"^\[PLAN:.*\]\n", "", S[5], flags=re.M)
    pl = plan_line(spec)
    if pl:
        s5 = re.sub(r"^\[CTA:", pl + "\n[CTA:", s5, count=1, flags=re.M)
    S[5] = s5
    # 16: rebuild the offer body, keeping the [OFFER] notes, urgency, reassure, CTA and todos
    if spec.get("stack"):
        old = S[16]
        title = old.split("\n", 1)[0]
        keep_dir = [ln for ln in old.split("\n") if ln.startswith("<!-- @") and "@offer_name" not in ln]
        offers = [ln for ln in old.split("\n") if ln.startswith("[OFFER:")]
        tail = []
        for ln in old.split("\n"):
            if ln.startswith(("Urgency:", "Reassure:", "[CTA:", "[CONFIRM:", "[DEADLINE:")):
                tail.append(ln)
        stack = [f"[STACK: {k} | {t} | {x}]" for k, t, x in spec["stack"]]
        body = [
            title, "", *keep_dir, f"<!-- @offer_name {spec['offer']} -->", "",
            f"### {spec['offer']}", "",
            spec["lead"], "",
            f"{spec['dream']} The price you see is the price you pay, with no made-up discount.", "",
            *stack, "", *offers, "",
        ]
        if pl:
            body += [pl, ""]
        for ln in tail:
            body += [ln, ""]
        S[16] = "\n".join(body) + "\n"
    # 19: append objection FAQs that are not there yet
    add = [(q, a) for q, a in spec.get("faqs", []) if f"**Q: {q}**" not in S[19]]
    if add:
        S[19] = S[19].rstrip("\n") + "\n\n" + "\n\n".join(f"**Q: {q}**\n{a}" for q, a in add) + "\n\n"
    return join(head, S)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        p = Path(path)
        handle = p.resolve().parent.name
        new = apply(p.read_text(encoding="utf-8"), handle)
        p.write_text(new, encoding="utf-8")
        print(f"applied offer spec to {p}")
