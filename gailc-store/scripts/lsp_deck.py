"""Shared parser for long-sales-page copy decks (stdlib only).

A deck = frontmatter + strategy block + 20 `## NN · Title` sections.
See references/copy-deck-format.md.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

SECTION_TITLES = [
    "Hero Image or GIF",
    "Headline",
    "Summary",
    "Key Benefits with Guarantee",
    "Call to Action with Offer",
    "State the Problem Clearly",
    "Explain the Problem Mechanism",
    "Detail the Solution Mechanism",
    "Clarify Why Other Solutions Fall Short",
    "Explain Why Your Solution is Effective",
    "Include Before and After Scenarios",
    "Proof Elements",
    "Big Promise and Dream Outcome",
    "Usage Instructions",
    "Feature an Ironclad Guarantee",
    "Highlight an Irresistible Offer with Urgency",
    "Emphasize Scarcity",
    "Incorporate Customer Reviews with Images",
    "Address FAQs",
    "Highlight Customer Service Options",
]

ABOVE_THE_FOLD = {1, 2, 3, 4, 5}

REQUIRED_FRONTMATTER = [
    "brand", "product", "language", "direction",
    "cta_url", "cta_label", "primary_color", "accent_color",
]

# Tokens that occupy a whole line: [NAME: content]
BLOCK_TOKENS = {
    "IMAGE", "GIF", "VIDEO", "CTA", "GUARANTEE", "OFFER", "DEADLINE", "STOCK",
    "RATING", "TRUST", "BEFORE", "AFTER", "REVIEW",
}
TODO_TOKENS = {"REAL REVIEW NEEDED", "PROOF NEEDED", "REAL B/A NEEDED", "CONFIRM"}

SECTION_RE = re.compile(r"^##\s+(\d{1,2})\s*[·\-–—.|:]\s*(.+?)\s*$")
TOKEN_LINE_RE = re.compile(r"^\[([A-Z][A-Z /]*?)\s*:\s*(.*)\]\s*$")
TODO_INLINE_RE = re.compile(r"\[(REAL REVIEW NEEDED|PROOF NEEDED|REAL B/A NEEDED|IMAGE NEEDED|LEGAL CHECK|CONFIRM)\s*:\s*([^\[\]]*)\]")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


@dataclass
class Section:
    number: int
    title: str
    lines: list[str] = field(default_factory=list)
    line_no: int = 0

    @property
    def body(self) -> str:
        return "\n".join(self.lines).strip()

    @property
    def expected_title(self) -> str | None:
        if 1 <= self.number <= len(SECTION_TITLES):
            return SECTION_TITLES[self.number - 1]
        return None

    def tokens(self, name: str | None = None) -> list[tuple[str, str]]:
        out = []
        for ln in self.lines:
            m = TOKEN_LINE_RE.match(ln.strip())
            if m and (name is None or m.group(1) == name):
                out.append((m.group(1), m.group(2).strip()))
        return out


@dataclass
class Deck:
    frontmatter: dict[str, str]
    strategy: str
    sections: list[Section]
    raw: str
    frontmatter_found: bool = True

    def section(self, n: int) -> Section | None:
        for s in self.sections:
            if s.number == n:
                return s
        return None


def strip_comments(text: str) -> str:
    return COMMENT_RE.sub("", text)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, bool]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, False
    fm: dict[str, str] = {}
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            body = "\n".join(lines[i + 1:])
            return fm, body, True
        ln = lines[i]
        if not ln.strip() or ln.lstrip().startswith("#") or ":" not in ln:
            continue
        k, v = ln.split(":", 1)
        v = v.split(" #", 1)[0].strip()  # allow trailing comments
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        fm[k.strip()] = v
    return {}, text, False


def parse(text: str) -> Deck:
    fm, body, found = parse_frontmatter(text)
    body = strip_comments(body)
    sections: list[Section] = []
    strategy_lines: list[str] = []
    current: Section | None = None
    fm_offset = (len(text.splitlines()) - len(body.splitlines())) if found else 0
    for idx, ln in enumerate(body.splitlines()):
        m = SECTION_RE.match(ln)
        if m:
            current = Section(int(m.group(1)), m.group(2), [], idx + 1 + fm_offset)
            sections.append(current)
            continue
        if current is None:
            strategy_lines.append(ln)
        else:
            current.lines.append(ln)
    return Deck(fm, "\n".join(strategy_lines).strip(), sections, text, found)


def split_fields(content: str) -> list[str]:
    """Split a token's content on top-level pipes (ignores pipes inside [..])."""
    parts, depth, buf = [], 0, []
    for ch in content:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        if ch == "|" and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf).strip())
    return parts


def find_todos(text: str) -> list[tuple[str, str]]:
    return [(m.group(1), m.group(2).strip()) for m in TODO_INLINE_RE.finditer(text)]
