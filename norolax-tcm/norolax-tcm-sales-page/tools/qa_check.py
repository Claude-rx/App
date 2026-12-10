#!/usr/bin/env python3
"""qa_check.py PAGE.html [--config config/page.config.json] [--on TOGGLE ...]   (--on: a review build made with the same flags)

Static checks for the Norolax TCM sales page, 20-step Long Landing Page Structure (stdlib only). Exit code 1 if any ERROR.
Checks: section order, CTA count, banned words, dashes, retired names, placeholders,
img alt, Chinese lang attributes, single h1, raw hex outside tokens, red-flag line placement."""
import json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

ORDER = ['01-hero', '02-headline', '03-summary', '04-benefits', '05-cta-offer', '06-problem', '07-problem-mechanism',
         '08-solution-mechanism', '09-others-fall-short', '10-why-effective', '11-before-after', '12-proof', '13-big-promise',
         '14-usage', '15-guarantee', '16-offer', '17-scarcity', '18-reviews', '19-faq', '20-customer-service']
TOGGLED = {'18-reviews': 'reviews_wall'}
BANNED = [r'\bcountdown\b', r'\bhurry\b', r'\bcure[sd]?\b', r'\bheals?\b(?!ers)', r'\bhealing\b', r'\bfix(es|ed)?\b', r'\brepair', r'\brebuild', r'\breverse[sd]?\b',
          r'\bpermanent', r'\bdetox', r'\bapproved\b', r'\bFDA[- ]cleared\b', r'\bclinically\b', r'\bsciatica\b', r'\barthritis\b',
          r'\bstenosis\b', r'\bherniat', r'\bfibromyalgia\b', r'\bneuropathy\b', r'\bmiracle\b', r'guaranteed results',
          r'\bonly \d+ left\b', r'\bselling out\b', r'\bends (tonight|today|in)\b']
RETIRED = [r'mifang']   # the retired brand name; the word 秘方 may appear only inside 祖传秘方-style heritage copy
RED_FLAG = re.compile(r'numbness around the groin', re.I)
RED_FLAG_SECTIONS = {'10-why-effective', '14-usage', '19-faq'}
CJK = re.compile(r'[一-鿿]')


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []            # (tag, attrs, lang, section)
        self.sections = []
        self.ctas = []
        self.imgs = []
        self.h1 = 0
        self.text = []             # (section, text, lang)
        self.style_blocks = []
        self._in_style = self._in_script = False

    def cur(self, key):
        for t in reversed(self.stack):
            if t[key]:
                return t[key]
        return None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        sec = a.get('data-section')
        if sec:
            self.sections.append(sec)
        if a.get('data-cta'):
            self.ctas.append(a['data-cta'])
        if tag == 'img':
            self.imgs.append(a)
        if tag == 'h1':
            self.h1 += 1
        if tag == 'style':
            self._in_style = True
        if tag == 'script':
            self._in_script = True
        void = tag in ('img', 'br', 'hr', 'meta', 'link', 'input', 'source', 'wbr')
        if not void:
            self.stack.append({'tag': tag, 'lang': a.get('lang'), 'section': sec})

    def handle_endtag(self, tag):
        if tag == 'style':
            self._in_style = False
        if tag == 'script':
            self._in_script = False
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                del self.stack[i:]
                break

    def handle_data(self, d):
        if self._in_style:
            self.style_blocks.append(d); return
        if self._in_script or not d.strip():
            return
        self.text.append((self.cur('section'), d, self.cur('lang')))


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    page = sys.argv[1]
    cfg_path = sys.argv[sys.argv.index('--config') + 1] if '--config' in sys.argv else os.path.join(ROOT, 'config', 'page.config.json')
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    toggles = dict(cfg.get('toggles', {}))
    for i, a in enumerate(sys.argv):                                   # --on x: a review build made with the same flag
        if a == '--on' and i + 1 < len(sys.argv):
            toggles[sys.argv[i + 1]] = True
    html = open(page, encoding='utf-8').read()
    p = P(); p.feed(html)
    errors, warns = [], []

    expected = [s for s in ORDER if not (s in TOGGLED and not toggles.get(TOGGLED[s], False))]
    got = [s for s in p.sections if s in ORDER]
    if got != expected:
        errors.append(f'section order: expected {len(expected)} sections\n    expected: {expected}\n    found:    {got}')
    unknown = [s for s in p.sections if s not in ORDER]
    if unknown:
        warns.append(f'data-section values not in the structure: {unknown}')

    if p.ctas.count('primary') != 1 or p.ctas.count('sticky') != 1 or len(p.ctas) != 2:
        errors.append(f'CTAs: need exactly one data-cta="primary" and one data-cta="sticky", found {p.ctas}')

    visible = ' '.join(t for _, t, _ in p.text)
    for pat in BANNED:
        for m in re.finditer(pat, visible, re.I):
            ctx = visible[max(0, m.start() - 40): m.end() + 40].replace('\n', ' ')
            errors.append(f'banned word "{m.group(0)}": ...{ctx}...')
    for ch, name in (('—', 'em dash'), ('–', 'en dash')):
        n = visible.count(ch)
        if n:
            errors.append(f'{n} {name}(es) in visible text')
    for pat in RETIRED:
        if re.search(pat, html, re.I):
            errors.append(f'retired name found: {pat}')
    ph = set(re.findall(r'\{[a-z_0-9]+\}', visible))
    if ph:
        errors.append(f'unresolved placeholders: {sorted(ph)}')
    if '[strength from COA]' in visible:
        warns.append('active strengths are still placeholders (expected until the label exists)')

    for im in p.imgs:
        if 'alt' not in im:
            errors.append(f'img without alt: {im.get("src", "")[:80]}')
    if p.h1 != 1:
        errors.append(f'expected exactly one <h1>, found {p.h1}')

    bad_lang = [t.strip()[:20] for _, t, lang in p.text if CJK.search(t) and not (lang or '').lower().startswith('zh')]
    if bad_lang:
        warns.append(f'{len(bad_lang)} Chinese text runs without lang="zh-Hans" (first: {bad_lang[:5]})')

    flagged = {s for s, t, _ in p.text if RED_FLAG.search(t)}
    missing = sorted(RED_FLAG_SECTIONS - flagged)
    if missing:
        errors.append(f'red-flag line missing in: {missing}')

    css = '\n'.join(p.style_blocks)
    css_file = os.path.join(os.path.dirname(page), 'page.css')
    if os.path.exists(css_file):
        css += open(css_file, encoding='utf-8').read()
    hexes = set(re.findall(r'#[0-9a-fA-F]{6}\b', re.sub(r'url\([^)]*\)', '', css)))
    if hexes:
        warns.append(f'raw hex colours in page CSS (use tokens): {sorted(hexes)[:12]}')

    for w in warns:
        print('WARN ', w)
    for e in errors:
        print('ERROR', e)
    print(f'\n{len(errors)} error(s), {len(warns)} warning(s) · sections {len(got)}/{len(expected)} · ctas {p.ctas}')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
