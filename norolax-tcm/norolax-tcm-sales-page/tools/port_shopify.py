#!/usr/bin/env python3
"""port_shopify.py: turn the static prototype (site/sections/*.html) into Shopify theme files in shopify/.

    python3 tools/port_shopify.py            -> shopify/ (layout, sections, snippets, template, assets) + report

What it produces (docs/11 phase 2)
  layout/tcm.liquid                 own layout for the page: Seal House header and footer, no store header with the
                                    retired logo, one stylesheet and one script, both only on this template.
  sections/tcm-header.liquid        announcement bar + header (static section in the layout)
  sections/tcm-NN-id.liquid         one section per step (steps 1 to 5 as one), 16 in the template
  sections/tcm-footer.liquid        footer + the sticky bar (the second and last CTA)
  snippets/tcm-packs.liquid         pack cards from the product's variants (price, title, availability live)
  snippets/tcm-gifts.liquid         v8: the free Welcome Kit tiles of step 5, one per "Gift" block of the first-screen section
  snippets/tcm-styles.liquid        patch style switch (option 1 of a two-option product), synced in tcm-page.js
  snippets/tcm-per-day.liquid       price per plaster ("a day"), from the variant price and plaster count
  snippets/tcm-gallery.liquid       product media when Zed adds photos, else the packaging composition
  templates/product.tcm.json        the 20 steps in order (18 renders nothing on the live theme until show_reviews_wall is ticked)
  assets/tcm-*                      CSS bundle (fonts + tokens + components + page), page.js, images, fonts

Editing in the theme editor
  Every copy line is its own setting, default = the docs/03 copy, so the page renders correctly on first install
  and Zed can reword any line. Runs of identical items (FAQ, cards, steps, timeline rows, herbs, checks) become
  blocks that can be reordered, removed or added. Content images get an image picker with the engraving as
  fallback. Real-only blocks are checkboxes, off by default; [VERIFY] blocks are checkboxes labelled so.
  Chinese art text, SVG figures and separators stay in code (design, not copy).

Prices are never copied from the config: packs, the Add to cart label, the sticky bar and the per-day figures
read the product's variants (variant metafields norolax.plasters / pack_flag / pack_lines carry the rest; v8: the
product metafield norolax.default_boxes, an integer, picks the pack chosen on arrival)."""
import glob, hashlib, html, json, os, re, shutil, sys
from bs4 import BeautifulSoup, NavigableString, Comment, Tag

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def first_screen_families():
    """The first family of --font-display and --font-text in design/tokens.css: the headline and body fonts of the
    first screen, preloaded so the hero text never swaps late. Read from the tokens, so a type change needs no edit here."""
    tokens = open(os.path.join(ROOT, 'design', 'tokens.css'), encoding='utf-8').read()
    return [re.search(r'--font-%s:\s*"([^"]+)"' % k, tokens).group(1) for k in ('display', 'text')]
OUT = os.path.join(ROOT, 'shopify')
sys.argv = sys.argv[:1]
sys.path.insert(0, HERE)
import build_sections as B          # noqa: E402  (config, flat placeholders, mustache render, packs, toggles)

TEXT_TAGS = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'dt', 'dd', 'summary', 'figcaption', 'th', 'td', 'blockquote', 'caption', 'legend'}
INLINE_OK = {'b', 'strong', 'em', 'i'}
NO_UNIT = {'img', 'svg', 'input', 'button', 'select', 'video', 'picture', 'form', 'fieldset', 'details'}
MARK = re.compile(r'⟦[^⟧]*⟧')
HAS_WORD = re.compile(r'[A-Za-z0-9]')
CJK = re.compile(r'[㐀-鿿]')
REAL_TOGGLES = set(B.cfg['toggles'])
report = {'sections': {}, 'assets': set(), 'warnings': []}


# ------------------------------------------------------------------ assets
def asset_name(path):
    """assets/web/engravings/05-pills-charcoal-320.webp -> tcm-eng-05-pills-charcoal-320.webp"""
    p = path.split('assets/', 1)[1]
    for a, b in (('web/engravings/', 'eng-'), ('web/herbs/', 'herb-'), ('web/hero/', 'hero-'), ('web/photo/', 'photo-'), ('brand/logo/png/', 'logo-'),
                 ('brand/logo/', 'logo-'), ('print/', 'print-'), ('patterns/', 'pattern-'), ('scenes/', 'scene-'),
                 ('packaging/', 'pack-'), ('key-visual/', 'kv-'), ('fonts/', 'font-'), ('engravings/', 'eng-')):
        if p.startswith(a):
            p = b + p[len(a):]
            break
    name = 'tcm-' + p.replace('/', '-')
    name = re.sub(r'^tcm-(herb|logo|print|pattern|scene|pack|kv)-\1-', r'tcm-\1-', name)   # herb-herb-x -> herb-x
    report['assets'].add((path, name))
    return name


def liquid_asset(path):
    return "{{ '%s' | asset_url }}" % asset_name(path)


def convert_url_attr(val):
    if 'assets/' not in val:
        return val
    if ',' in val or re.search(r'\s\d+w', val):                      # srcset
        parts = []
        for part in val.split(','):
            bits = part.strip().split()
            parts.append(' '.join([('⟦asset:%s⟧' % bits[0]) if bits[0].startswith('assets/') else bits[0]] + bits[1:]))
        return ', '.join(parts)
    return '⟦asset:%s⟧' % val.strip() if val.strip().startswith('assets/') else val


# ------------------------------------------------------------------ pre-render (source -> marked HTML)
TPL_RE = re.compile(r'<template data-toggle(-off)?="([a-z_0-9]+)">((?:(?!<template).)*?)</template>', re.S)   # -off: kept while x is off
SPECIAL = {'{price_1}': '⟦price_min⟧', '{selected_price}': '⟦sel_price⟧', '{selected_title}': '⟦sel_title⟧',
           '{per_day_value_2}': '⟦perday_v2⟧', '{per_day_value_1}': '⟦perday_v2⟧', '{inventory}': '⟦inventory⟧',
           '/products/{shopify_handle}': '⟦product_url⟧', '{selected_was}': '⟦sel_was⟧', '{selected_save}': '⟦sel_save⟧',
           '{free_boxes_line}': '⟦free_line⟧', '{first_deal}': '⟦first_deal⟧', '{selected_pct}': '⟦sel_pct⟧',
           # v8 · the Welcome Kit's sums ("worth up to $97", "3 free gifts worth $72"): tcm-page.js adds up the Gift blocks
           '{kit_worth}': '', '{kit_now}': '',
           # v10 · the gift meter and its line ("You unlocked the free ebook..."): tcm-page.js, from the cards and the Gift blocks
           '{kit_sum}': '', '{kit_fill}': '0', '{kit_stops}': '3', '{kit_count}': '2'}


OPT_DEFAULTS = {'urgency_cutoff_line': B.cfg['urgency'].get('urgency_cutoff_line') or ''}   # real line, shown only behind its toggle
OPT_LABELS = {'urgency_cutoff_line': 'Shipping cutoff line (confirm the time first)', 'gift_lines': 'Gift line (real gift only)',
              'offer_end_line': 'Offer end line (real end date only)'}
# 6 (8c in v8, 8f before) · the founder's signature (config.founder): since v5 the hero's story is always on the page, in the third person and
# without a name; only the signature is real-only. The name is a text setting, its default the config value ([brackets]
# until the founder confirms it), and the portrait is an image_picker. tcm_founder_ok keeps the signature off the storefront
# until the name is filled in without brackets and a photo is chosen; the theme editor always shows it (to fill it in).
FOUNDER = {k: v for k, v in B.cfg.get('founder', {}).items() if not k.startswith('_') and k != 'founder_photo'}
FOUNDER_PHOTO = 'founder_photo'
OPT_DEFAULTS.update(FOUNDER)
OPT_LABELS.update({'founder_name': "Founder's name (as they sign it)"})
# 6 (8c in v8, 8f before) · the doctor (config.doctor, docs/14): Zed's chosen hero, a SAMPLE until a real, licensed doctor signs off. Every fact is
# a text setting whose default is its [bracketed] placeholder; the eleven photos are image pickers (the prototype's SAMPLE
# stand-ins never reach the theme: each picker's empty state is a placeholder card). tcm_doctor_ok shows the doctor's version
# only when the switch is on, every fact is filled in without [brackets] and all eleven real photos are chosen; otherwise the
# founder's version shows (data-toggle-off="doctor"). The theme editor shows the doctor's version as soon as the switch is on.
# v8: the doctor is Chinese-American (doctor_roots, doctor_age). v9: the whole story is told in step 6, in acts (Act 0 to the
# final act), so the doctor's settings live on tcm-06-problem; two photos joined (roots, home): eleven in all.
# v10: the journey moved to the story page (site/story/); on the sales page the founder or the doctor is one block in
# step 8 (8e, who brought it home), so these settings live on tcm-08-solution-mechanism: the facts it shows and one photo.
DOCTOR_ALL = B.cfg.get('doctor', {})
DOCTOR = {k: v for k, v in DOCTOR_ALL.items() if not k.startswith('_') and (not k.startswith('doctor_photo_') or k == 'doctor_photo_note')}
DOCTOR_PHOTOS = [k for k in DOCTOR_ALL if k.startswith('doctor_photo_') and k != 'doctor_photo_note']
OPT_DEFAULTS.update(DOCTOR)
# 12 · the paperwork (config.certificates, v6): each number a text setting whose default is its [bracketed] placeholder.
# tcm_certs_ok shows the panel on the storefront only when the switch is on and no number is blank or [bracketed].
CERTS = {k: v for k, v in B.cfg.get('certificates', {}).items() if not k.startswith('_')}
OPT_DEFAULTS.update(CERTS)
OPT_LABELS.update({'cert_ndc': 'NDC from the FDA drug listing, e.g. NDC 12345-678-90', 'cert_fei': 'FEI number of the registered facility',
                   'cert_facility': 'Factory name and place', 'cert_gmp': 'GMP standard, issuer and certificate number',
                   'cert_iso': 'ISO standard, issuer and certificate number',
                   'cert_lab': 'Independent lab name', 'cert_report': 'Lab report number and batch'})
OPT_LABELS.update({'doctor_name': "Doctor's full name, as on the licence", 'doctor_short': 'Short name, e.g. Dr. Last',
                   'doctor_credential': 'Credential, e.g. DACM, L.Ac. or MD', 'doctor_city': 'City and state of the practice',
                   'doctor_roots': 'Where in China the family comes from', 'doctor_age': "Age when the doctor's own back began to ache",
                   'doctor_years': 'Years in practice (a number)', 'doctor_trip_date': 'When the trip to Guizhou was (month and year)',
                   'doctor_trip_length': 'How long the trip was, e.g. Three weeks', 'doctor_quote': "The doctor's own words, agreed in writing",
                   'doctor_licence': 'Licence: type, state and number', 'doctor_disclosure': 'Disclosure: how the doctor is connected to Norolax',
                   'doctor_photo_note': 'Photo note: real or re-created'})
OPT_TEXTAREA = {'doctor_quote', 'doctor_disclosure', 'doctor_photo_note'}
PICKER_LABELS = {'founder_photo': "Founder's photo (a real photo, never generated)"}
DOCTOR_SHOTS = {   # v9: story order, act by act; the ratio is how the page crops it (docs/14 A5)
    'doctor_photo_clinic': ('act 1, his own ache', '4:5', '1 ache'), 'doctor_photo_roots': ('act 2, the family kitchen', '4:3', '2 roots'),
    'doctor_photo_elders': ('act 2, the elders', '4:3', '3 elders'), 'doctor_photo_journey': ('act 4, Guizhou', '4:3', '4 Guizhou'),
    'doctor_photo_hero': ('act 4, with a Miao master', '4:3', '5 master'), 'doctor_photo_herbs': ('act 5, the eleven herbs', '3:2', '6 herbs'),
    'doctor_photo_maker': ('act 7, Qiandongnan', '3:2', '7 maker'), 'doctor_photo_hold': ('step 8, holding the plaster', '3:4', 'holding'),
    'doctor_photo_home': ('final act, home', '4:3', '9 home'), 'doctor_photo_apply': ('final act, the new way', '4:3', '10 new way'),
    'doctor_photo_portrait': ('final act, portrait', '3:4', '11 portrait')}
for _k, (_what, _ratio, _short) in DOCTOR_SHOTS.items():        # labels stay short: Shopify refused 75-character ones
    PICKER_LABELS[_k] = f'Doctor photo, {_short} {_ratio} (never generated)'
# Preview theme only (11 Dec 2026, Zed: "I didn't see any doctor"): while THIS theme is unpublished and preview_samples is
# on, the review build's SAMPLE parts render: the doctor's story with its stamped stand-ins, the paperwork with its stamps,
# the SAMPLE gallery frames. Liquid reads theme.role, which is 'main' on the live theme, so they can never show there,
# whatever the switch says; a real fact or photo always wins over its sample.
PREVIEW = ('doctor', 'certificates', 'sample', 'reviews_wall', 'welcome_kit')
PREVIEW_SETTING = {'type': 'checkbox', 'id': 'preview_samples', 'label': 'Preview theme only: show the SAMPLE parts', 'default': True,
                   'info': 'The SAMPLE doctor, paperwork and frames show while this theme is unpublished, for review. Never on the '
                           'live theme: they switch off by themselves once it is published.'}


def preview_head():
    return ('{%- liquid\n'
            '  # SAMPLE parts: preview theme only. theme.role is main on the live theme, so they never show there.\n'
            '  assign tcm_preview = false\n'
            '  if section.settings.preview_samples\n'
            "    if theme.role == 'unpublished' or theme.role == 'development'\n"
            '      assign tcm_preview = true\n'
            '    endif\n'
            '  endif\n'
            '-%}\n')


# an image picker's <img>: alt ({placeholders} become the matching settings), sizes, widths, largest width
IMG_SPECS = {'founder_photo': {'alt': 'The founder of Norolax', 'sizes': '(min-width: 768px) 420px, 100vw', 'widths': '400, 700, 1000', 'width': 1000}}


def prerender(src, toggles, opts=None, slots=None, pickers=None):
    opts = [] if opts is None else opts
    slots = {} if slots is None else slots
    pickers = [] if pickers is None else pickers
    # the founder's portrait: a real photo picked in the theme editor, else the placeholder card
    def photo(m):
        pickers.append(FOUNDER_PHOTO)
        return '⟦ifimg:%s⟧⟦imgtag:%s⟧⟦elseimg⟧%s⟦endimg⟧' % (FOUNDER_PHOTO, FOUNDER_PHOTO, m.group(1))
    src = re.sub(r'\{\{#founder\.founder_photo\}\}.*?\{\{/founder\.founder_photo\}\}\{\{\^founder\.founder_photo\}\}(.*?)\{\{/founder\.founder_photo\}\}',
                 photo, src, flags=re.S)
    # the doctor's photos: a real photo picked in the theme editor; else, on the preview theme only, the prototype's SAMPLE
    # stand-in (the {{^doctor.x}} branch, stamped and tagged); else a placeholder card.
    def dr_photo(m):
        key, real, sample = m.group(1), m.group(2), m.group(3)
        assert key in DOCTOR_SHOTS, f'no shot label for {key}'
        pickers.append(key)
        ri, si = BeautifulSoup(real, 'html.parser').img, BeautifulSoup(sample, 'html.parser').img
        ws = sorted(int(x.split()[-1][:-1]) for x in si['srcset'].split(','))
        IMG_SPECS[key] = {'alt': ri['alt'], 'sizes': si['sizes'], 'widths': ', '.join(map(str, ws)), 'width': ws[-1]}
        opts.extend(re.findall(r'\{([a-z_0-9]+)\}', ri['alt']))
        card = ('<div class="bridge__empty"><img src="assets/brand/logo/norolax-seal.svg" alt="" width="56" height="56" loading="lazy">'
                '<span class="mono">Real photo: %s</span></div>' % DOCTOR_SHOTS[key][0])
        return '⟦ifimg:%s⟧⟦imgtag:%s⟧⟦elsesample⟧%s⟦elseimg⟧%s⟦endimg⟧' % (key, key, sample, card)
    src = re.sub(r'\{\{#doctor\.(doctor_photo_[a-z]+)\}\}(.*?)\{\{/doctor\.\1\}\}\{\{\^doctor\.\1\}\}(.*?)\{\{/doctor\.\1\}\}', dr_photo, src, flags=re.S)
    # a comment inside a real-only block is a content slot (for example the practitioner card): an empty HTML setting
    def slot(m):
        name, body = m.group(1), m.group(2)
        if name == 'sample':                                            # a SAMPLE block holds no content slot
            return m.group(0)
        def one(c):
            slots[name] = re.sub(r'\s+', ' ', c.group(1)).strip()
            return '⟦slot:%s⟧' % name
        return '<template data-toggle="%s">%s</template>' % (name, re.sub(r'<!--\s*(.*?)\s*-->', one, body, flags=re.S))
    src = re.sub(r'<template data-toggle="([a-z_0-9]+)">((?:(?!<template).)*?)</template>', slot, src, flags=re.S)
    src = re.sub(r'<!--(?!\s*NX).*?-->', '', src, flags=re.S)
    # SAMPLE marks (<template data-toggle="sample">) stay: TPL_RE makes them preview-theme-only blocks (liquid_cond)
    # v10 · the gift meter: tcm-page.js builds its stops from the pack cards (the store's own variants), so it starts empty
    src = re.sub(r'(<ol class="kit__meter"[^>]*>).*?(</ol>)', r'\1\2', src, flags=re.S)
    src = re.sub(r'\{\{#packs\}\}.*?\{\{/packs\}\}', '⟦packs⟧', src, flags=re.S)
    src = re.sub(r'\{\{#styles\}\}.*?\{\{/styles\}\}', '⟦styles⟧', src, flags=re.S)
    src = src.replace('{{#has_styles}}', '⟦ifstyles⟧').replace('{{/has_styles}}', '⟦endstyles⟧')
    for k, v in SPECIAL.items():
        src = src.replace(k, v)
    while True:                                                        # innermost <template> first
        new = TPL_RE.sub(lambda m: (toggles.append(m.group(2)) or '') + ('⟦ifnot:%s⟧%s⟦endunless⟧' if m.group(1) else '⟦if:%s⟧%s⟦endif⟧') % (m.group(2), m.group(3)), src)
        if new == src:
            break
        src = new
    src = B.render(src, [B.ctx_root])
    def flat(m):
        k, v = m.group(1), B.flat.get(m.group(1))
        if v is None:
            return m.group(0)
        if k in FOUNDER or k in DOCTOR or k in CERTS:                  # a founder, doctor or certificate fact: always its own line
            opts.append(k)
            return '⟦opt:%s⟧' % k
        if v == '':                                                     # empty in the config: an editable line, empty by default
            opts.append(k)
            return '⟦opt:%s⟧' % k
        return v
    src = re.sub(r'\{([a-z_0-9]+)\}', flat, src)
    left = re.findall(r'\{[a-z_0-9]+\}', src)
    if left:
        report['warnings'].append(f'unresolved placeholders {left}')
    return src


# ------------------------------------------------------------------ settings
class Scope:
    """Collects settings for a section (or a block type).

    Ids: a section's copy lines get an id derived from their own default text (t_ + 7 hex of its SHA-1), so adding,
    removing or moving a line never shifts another line's id, and text Zed edits in the theme editor stays on its
    line after a re-port. Only a line whose default changes gets a new id (and shows the new default). Block fields
    are slots in a repeated item (title, body...), so they stay positional: b001, b002..."""
    def __init__(self, owner, prefix='t'):
        self.owner, self.prefix, self.settings, self.n = owner, prefix, [], 0

    def add(self, kind, default, label, extra=None):
        self.n += 1
        if self.owner == 'section':
            base = f'{self.prefix}_' + hashlib.sha1(default.encode('utf-8')).hexdigest()[:7]
            taken = {x['id'] for x in self.settings}
            sid, k = base, 2
            while sid in taken:                                          # the same line twice in one section
                sid, k = f'{base}_{k}', k + 1
        else:
            sid = f'{self.prefix}{self.n:03d}'
        lab = re.sub(r'\s+', ' ', BeautifulSoup(default, 'html.parser').get_text() if kind in ('html', 'inline_richtext') else default).strip()
        lab = (lab[:52] + '…') if len(lab) > 53 else lab
        s = {'type': kind, 'id': sid, 'label': lab or sid}
        if default != '':
            s['default'] = default
        if extra:
            s.update(extra)
        self.settings.append(s)
        return '⟦set:%s.settings.%s⟧' % (self.owner, sid)


def unit_kind(el):
    inner = el.decode_contents().strip()
    tags = [t.name for t in el.find_all(True)]
    if not tags:
        text = el.get_text()
        return ('textarea' if len(text) > 140 else 'text'), re.sub(r'\s+', ' ', text).strip()
    if all(t in INLINE_OK for t in tags) and not any(t.attrs for t in el.find_all(True)):
        return 'inline_richtext', re.sub(r'\s+', ' ', inner)
    return 'html', re.sub(r'\s+', ' ', inner)


def is_unit(el):
    if el.name not in TEXT_TAGS:
        return False
    if el.find(lambda t: t.name in TEXT_TAGS or t.name in NO_UNIT):
        return False
    txt = el.get_text()
    if MARK.search(el.decode_contents()) or not HAS_WORD.search(txt):
        return False
    return True


def editable_text(s):
    t = MARK.sub('', s)
    return HAS_WORD.search(t) and not (CJK.search(t) and not re.search(r'[A-Za-z]{2}', t))


def extract(root, scope, skip=lambda el: False):
    """Replace copy units and loose text inside root with setting markers, in document order (so the theme
    editor lists the settings in the order they appear on the page)."""
    units, items = set(), []
    for node in root.descendants:
        if isinstance(node, Tag):
            if node.name == 'svg' or node.find_parent('svg') is not None:
                continue
            if is_unit(node) and not skip(node) and not any(id(p) in units for p in node.parents):
                units.add(id(node))
                items.append(('unit', node))
        elif isinstance(node, NavigableString) and not isinstance(node, Comment):
            if node.find_parent(['svg', 'script', 'style']) is not None or any(id(p) in units for p in node.parents):
                continue
            if skip(node.parent) or not editable_text(str(node)):
                continue
            items.append(('text', node))
    for kind, node in items:
        if kind == 'unit':
            k, default = unit_kind(node)
            mark = scope.add(k, default, '')
            node.clear()
            node.append(NavigableString(mark))
        else:
            text, out, pos = str(node), [], 0
            for m in MARK.finditer(text):
                out.append(_seg(text[pos:m.start()], scope))
                out.append(m.group(0))
                pos = m.end()
            out.append(_seg(text[pos:], scope))
            node.replace_with(NavigableString(''.join(out)))


def _seg(seg, scope):
    if not editable_text(seg):
        return seg
    lead = seg[:len(seg) - len(seg.lstrip())]
    trail = seg[len(seg.rstrip()):]
    core = re.sub(r'\s+', ' ', seg.strip())
    return lead + scope.add('text', core, '') + trail


# ------------------------------------------------------------------ blocks
VAR_ATTRS = ('src', 'srcset', 'alt', 'href', 'open', 'data-src', 'data-alt', 'data-pack', 'lang', 'id', 'aria-label', 'style')


def skeleton(el):
    """Structure with text units collapsed and per-instance attributes masked."""
    c = BeautifulSoup(str(el), 'html.parser').find(True)
    for u in [x for x in c.find_all(True) if is_unit(x)]:
        u.clear(); u.append('§')
    for t in [c] + c.find_all(True):
        for a in list(t.attrs):
            if a in VAR_ATTRS:
                t.attrs[a] = '¤'
    for s in c.find_all(string=True):
        if s.strip() and s != '§' and editable_text(str(s)):
            s.replace_with('§')
    return re.sub(r'\s+', ' ', str(c))


def find_groups(root):
    groups = []
    for parent in root.find_all(True):
        if parent.name in ('svg', 'select') or parent.find_parent(['svg']) is not None:
            continue
        kids = [k for k in parent.children if isinstance(k, Tag)]
        if any(MARK.search(str(k)) and str(k).strip().startswith('⟦if') for k in parent.children if isinstance(k, NavigableString)):
            continue
        if any(isinstance(k, NavigableString) and ('⟦if:' in str(k) or '⟦ifnot:' in str(k)) for k in parent.children):
            continue
        sig = lambda k: (k.name, ' '.join(k.get('class', [])))
        by = {}
        for k in kids:
            by.setdefault(sig(k), []).append(k)
        for key, items in by.items():
            if len(items) >= 3 and len(items) == len(kids) and not any(MARK.search(str(i)) for i in items):
                sk = {skeleton(i) for i in items}
                groups.append((parent, items, len(sk) == 1))
    # keep only outermost groups
    keep = []
    for g in groups:
        if not any(g[0] in [x for it in h[1] for x in it.descendants if isinstance(x, Tag)] for h in groups if h is not g):
            keep.append(g)
    return keep


def faq_blocks(parent, items, blocks_out, schema_blocks):
    """<details><summary>Q</summary>answer…</details> runs: one block per question (question, answer, open on load)."""
    btype = 'question'
    schema_blocks[btype] = {'type': btype, 'name': 'Question', 'settings': [
        {'type': 'text', 'id': 'q', 'label': 'Question'},
        {'type': 'html', 'id': 'a', 'label': 'Answer', 'info': 'Keep the p tags. The red-flag line uses p class="redflag".'},
        {'type': 'checkbox', 'id': 'open', 'label': 'Open on load', 'default': False}]}
    for it in items:
        q = re.sub(r'\s+', ' ', it.summary.get_text()).strip()
        it.summary.decompose()
        a = re.sub(r'\s+', ' ', it.decode_contents()).strip()
        blocks_out.append({'type': btype, 'settings': {'q': q, 'a': a, 'open': it.has_attr('open')}})
    schema_blocks[btype]['settings'][0]['default'] = blocks_out[-len(items)]['settings']['q']
    schema_blocks[btype]['settings'][1]['default'] = blocks_out[-len(items)]['settings']['a']
    report.setdefault('block_html', {})[btype] = ('<details data-nx-open="1" data-nx-block="1"><summary>⟦set:block.settings.q⟧</summary>'
                                                  '⟦set:block.settings.a⟧</details>')
    items[0].replace_with(NavigableString('⟦blocks:%s⟧' % btype))
    for it in items[1:]:
        it.decompose()


def block_type_name(parent, item):
    base = (parent.get('class') or [parent.name])[0].split('__')[0] + '-' + ((item.get('class') or [item.name])[0].split('__')[-1])
    return re.sub(r'[^a-z0-9-]', '-', base.lower())[:24].strip('-')


def blockify(root, section_scope, blocks_out, schema_blocks):
    used = 0
    for parent, items, uniform in find_groups(root):
        if used + len(items) > 48:
            continue
        if all(it.name == 'details' and it.find('summary') is not None for it in items):
            faq_blocks(parent, items, blocks_out, schema_blocks)
            used += len(items)
            continue
        if not uniform:
            continue
        btype = block_type_name(parent, items[0])
        base, k = btype, 2
        while btype in schema_blocks:
            btype = f'{base}-{k}'[:24]; k += 1
        bscope = Scope('block', 'b')
        # template from the first item; per-instance values from all items
        tpl = BeautifulSoup(str(items[0]), 'html.parser').find(True)
        per_attr = {}
        for t_i, t in enumerate([tpl] + tpl.find_all(True)):
            for a in VAR_ATTRS:
                vals = []
                for it in items:
                    node = ([it] + it.find_all(True))[t_i]
                    vals.append(node.get(a))
                if len(set(map(str, vals))) > 1:
                    per_attr[(t_i, a)] = vals
        # text units in template order
        instances = []
        for it in items:
            sc = Scope('block', 'b')
            clone = BeautifulSoup(str(it), 'html.parser').find(True)
            extract(clone, sc)
            instances.append(sc.settings)
        nodes = [tpl] + tpl.find_all(True)                               # before extract: it can merge child tags into one text unit,
        extract(tpl, bscope)                                             # which would shift the indices of per_attr
        if any(len(i) != len(bscope.settings) for i in instances):
            continue                                                     # not truly uniform once text is split
        for i, s in enumerate(bscope.settings):                           # widest type wins (text < textarea < inline < html)
            order = ['text', 'textarea', 'inline_richtext', 'html']
            s['type'] = max((inst[i]['type'] for inst in instances), key=order.index)
        attr_settings = []
        img_n = {}                                                       # a block can hold several images (step 11: before and after)

        def nth_id(base):
            n = img_n[base] = img_n.get(base, 0) + 1
            return base if n == 1 else f'{base}_{n}', n
        for (t_i, a), vals in per_attr.items():
            node = nodes[t_i]
            if a == 'open':
                sid = 'open'
                attr_settings.append({'type': 'checkbox', 'id': sid, 'label': 'Open on load', 'default': False})
                del node.attrs['open']
                node.attrs['data-nx-open'] = '1'
                for inst, v in zip(instances, vals):
                    inst.append({'id': sid, 'default': v is not None})
            elif a in ('src', 'data-src') and node.name in ('img', 'button'):
                sid, n = nth_id('img_asset' if a == 'src' else 'img_full')
                nth = '' if n == 1 else f' {n}'
                attr_settings.append({'type': 'text', 'id': sid, 'label': f'Image{nth} file (theme asset)', 'default': asset_name(vals[0]) if vals[0] and 'assets/' in vals[0] else (vals[0] or '')})
                if a == 'src':
                    pick = 'image' if n == 1 else f'image_{n}'
                    attr_settings.append({'type': 'image_picker', 'id': pick, 'label': 'Replace with a photo' if n == 1 else f'Replace image{nth} with a photo'})
                    node.attrs['src'] = '⟦bimg⟧' if n == 1 else f'⟦bimg:{n}⟧'
                    node.attrs.pop('srcset', None)
                else:
                    node.attrs[a] = '⟦bassetfull⟧' if n == 1 else f'⟦bassetfull:{n}⟧'
                for inst, v in zip(instances, vals):
                    inst.append({'id': sid, 'default': asset_name(v) if v and 'assets/' in v else (v or '')})
            elif a == 'srcset':
                node.attrs.pop('srcset', None)
            else:
                sid, n = nth_id('a_' + re.sub(r'[^a-z]', '_', a))         # a second varying alt gets its own setting, never the first's text
                attr_settings.append({'type': 'text', 'id': sid, 'label': a.replace('-', ' ').capitalize() + ('' if n == 1 else f' {n}'), 'default': vals[0] or ''})
                node.attrs[a] = '⟦battr:%s⟧' % sid
                for inst, v in zip(instances, vals):
                    inst.append({'id': sid, 'default': v or ''})
        tpl.attrs['data-nx-block'] = '1'
        schema_blocks[btype] = {'type': btype, 'name': btype.replace('-', ' ').capitalize()[:25], 'settings': bscope.settings + attr_settings}
        for inst in instances:
            blocks_out.append({'type': btype, 'settings': {s['id']: s['default'] for s in inst}})
        marker = NavigableString('⟦blocks:%s⟧' % btype)
        report.setdefault('block_html', {})[btype] = str(tpl)
        items[0].replace_with(marker)
        for it in items[1:]:
            it.decompose()
        used += len(items)


# ------------------------------------------------------------------ section conversion
def toggle_setting(name):
    if name == 'narrator':
        return {'type': 'checkbox', 'id': 'show_narrator', 'label': "Show 8: the founder's signature (real only)", 'default': bool(B.cfg['toggles'][name]),
                'info': 'His real name, his real photo and his own words. The store shows it only once the name below is filled in '
                        'without [brackets] and a real photo is chosen. The theme editor shows it as soon as this is on, so it can be filled in.'}
    if name == 'doctor':
        return {'type': 'checkbox', 'id': 'show_doctor', 'label': "Show 8: the doctor (real doctor only)", 'default': bool(B.cfg['toggles'][name]),
                'info': "Real, licensed doctor and signed release only (docs/14). The store shows him once every doctor field below has no "
                        "[brackets] and his photo is chosen. Until then the founder's card shows."}
    if name == 'certificates':
        return {'type': 'checkbox', 'id': 'show_certificates', 'label': 'Show 12: the paperwork (real documents only)', 'default': False,
                'info': 'Fill in every number below from the real document. The store shows the panel only once none is blank or in '
                        '[brackets]. Never write "FDA approved": registration and listing are not approval.'}
    if name == 'reviews_wall':
        return {'type': 'checkbox', 'id': 'show_reviews_wall', 'label': 'Show step 18: real, verified reviews only', 'default': bool(B.cfg['toggles'][name]),
                'info': "Add the review app's block to this section first (Add block > Apps). Only verified buyers' reviews of this product, "
                        'at every star level. Off: step 18 shows nothing on the live store.'}
    if name in REAL_TOGGLES:
        return {'type': 'checkbox', 'id': f'show_{name}', 'label': f'Show: {name.replace("_", " ")} (real only)', 'default': bool(B.cfg['toggles'][name])}
    if name.startswith('verify'):
        return {'type': 'checkbox', 'id': f'show_{name}', 'label': f'[VERIFY] {name[7:].replace("_", " ")}: only after Zed confirms', 'default': False}
    if name == 'cutoff':
        return {'type': 'checkbox', 'id': 'show_cutoff', 'label': 'Show the shipping cutoff (only if true)', 'default': False}
    if name == 'offer_end':
        return {'type': 'checkbox', 'id': 'show_offer_end', 'label': 'Show the offer end line (real date only)', 'default': False}
    if name == 'gifts':
        return {'type': 'checkbox', 'id': 'show_gifts', 'label': 'Show the gift line', 'default': False}
    if name == 'welcome_kit':
        return {'type': 'checkbox', 'id': 'show_welcome_kit', 'label': 'Show the Welcome Kit (real gifts and values only)',
                'default': bool(B.cfg['toggles'].get('welcome_kit')),
                'info': 'Only once every gift is real and each value is the price Norolax really sells it at (FTC 16 CFR 233). '
                        'Turn it on in the header and in step 5 together. The preview theme shows it anyway.'}
    if name == 'free_boxes':
        return None                                                   # driven by the variants' metafields, not a setting
    return None


def liquid_cond(name):
    if name.startswith('scarcity_'):
        mode = name[len('scarcity_'):]
        c = f"section.settings.scarcity_mode == '{mode}'"
        if mode == 'live_inventory':
            c += " and tcm_inv > 0 and tcm_inv < section.settings.scarcity_threshold"
        return c
    if name == 'narrator':
        return 'tcm_founder_ok'
    if name == 'doctor':
        return 'tcm_doctor_ok or tcm_preview'
    if name == 'sample':
        return 'tcm_preview'
    if name == 'free_boxes':
        return 'tcm_free_line != blank'
    if name == 'certificates':
        return 'tcm_certs_ok or tcm_preview'
    if name in PREVIEW:
        return f'section.settings.show_{name} or tcm_preview'
    return f'section.settings.show_{name}'


def founder_guard():
    """tcm_founder_ok: the switch is on, and (outside the theme editor) the founder's name is real and a photo is chosen."""
    out = ['{%- liquid', '  assign tcm_founder_ok = section.settings.show_narrator', '  unless request.design_mode']
    for k in FOUNDER:
        out += [f"    if section.settings.opt_{k} == blank or section.settings.opt_{k} contains '['", '      assign tcm_founder_ok = false', '    endif']
    out += [f'    if section.settings.{FOUNDER_PHOTO} == blank', '      assign tcm_founder_ok = false', '    endif', '  endunless', '-%}', '']
    return '\n'.join(out)


def certs_guard():
    """tcm_certs_ok: the switch is on, and (outside the theme editor) every number is filled in without brackets."""
    out = ['{%- liquid', '  assign tcm_certs_ok = section.settings.show_certificates', '  unless request.design_mode']
    for k in CERTS:
        out += [f"    if section.settings.opt_{k} == blank or section.settings.opt_{k} contains '['", '      assign tcm_certs_ok = false', '    endif']
    out += ['  endunless', '-%}', '']
    return '\n'.join(out)


def doctor_guard(opts, pickers):
    """tcm_doctor_ok: the switch is on, and (outside the theme editor) every doctor fact this section shows is filled in
    without brackets and every doctor photo it shows is chosen. v10: the doctor moved from the nine acts of step 6 (eleven
    photos) to one block in step 8 (one photo); the licence and the disclosure are always required."""
    facts = [k for k in DOCTOR if k in opts or k in ('doctor_licence', 'doctor_disclosure')]
    photos = [k for k in DOCTOR_PHOTOS if k in pickers]
    assert photos, 'the doctor block shows no photo'
    out = ['{%- liquid', '  assign tcm_doctor_ok = section.settings.show_doctor', '  unless request.design_mode']
    for k in facts:
        out += [f"    if section.settings.opt_{k} == blank or section.settings.opt_{k} contains '['", '      assign tcm_doctor_ok = false', '    endif']
    for k in photos:
        out += [f'    if section.settings.{k} == blank', '      assign tcm_doctor_ok = false', '    endif']
    out += ['  endunless', '-%}', '']
    return '\n'.join(out)


def liquid_str(text):
    """A Liquid expression for text whose {placeholders} are opt_ settings: 'a' | append: section.settings.opt_x | append: 'b'."""
    parts = re.split(r'\{([a-z_0-9]+)\}', text)
    def lit(t):
        q = "'" if "'" not in t else '"'
        assert q not in t, t
        return q + t + q
    expr = [lit(parts[0])]
    for i in range(1, len(parts), 2):
        expr.append('append: section.settings.opt_' + parts[i])
        if parts[i + 1]:
            expr.append('append: ' + lit(parts[i + 1]))
    return ' | '.join(expr)


def imgtag(key):
    sp = IMG_SPECS[key]
    tag = (f"{{{{ section.settings.{key} | image_url: width: {sp['width']} | image_tag: loading: 'lazy', widths: '{sp['widths']}', "
           f"sizes: '{sp['sizes']}', alt: %s }}}}")
    if '{' not in sp['alt']:
        return tag % ("'" + sp['alt'] + "'")
    return '{%- assign tcm_alt = ' + liquid_str(sp['alt']) + ' -%}' + tag % 'tcm_alt'


def finish(liquid, blocks_tpl):
    for btype, h in blocks_tpl.items():
        liquid = liquid.replace('⟦blocks:%s⟧' % btype,
                                "{%- for block in section.blocks -%}{%- if block.type == '" + btype + "' %}" + h + "\n{% endif -%}{%- endfor -%}")
    repl = [
        (r'⟦set:(section|block)\.settings\.([a-z0-9_]+)⟧', r'{{ \1.settings.\2 }}'),
        (r'⟦battr:([a-z_0-9]+)⟧', r'{{ block.settings.\1 | escape }}'),
        (r'⟦bimg⟧', "{% if block.settings.image %}{{ block.settings.image | image_url: width: 640 }}{% else %}{{ block.settings.img_asset | asset_url }}{% endif %}"),
        (r'⟦bimg:([0-9]+)⟧', r"{% if block.settings.image_\1 %}{{ block.settings.image_\1 | image_url: width: 640 }}{% else %}{{ block.settings.img_asset_\1 | asset_url }}{% endif %}"),
        (r'⟦bassetfull⟧', "{{ block.settings.img_full | asset_url }}"),
        (r'⟦bassetfull:([0-9]+)⟧', r"{{ block.settings.img_full_\1 | asset_url }}"),
        (r'⟦if:([a-z_0-9]+)⟧', lambda m: '{% if ' + liquid_cond(m.group(1)) + ' %}'),
        (r'⟦endif⟧', '{% endif %}'),
        (r'⟦ifnot:([a-z_0-9]+)⟧', lambda m: '{% unless ' + liquid_cond(m.group(1)) + ' %}'),
        (r'⟦endunless⟧', '{% endunless %}'),
        (r'⟦opt:([a-z_0-9]+)⟧', r'{{ section.settings.opt_\1 }}'),
        (r'⟦ifimg:([a-z_0-9]+)⟧', r'{% if section.settings.\1 != blank %}'),
        (r'⟦imgtag:([a-z_0-9]+)⟧', lambda m: imgtag(m.group(1))),
        (r'⟦elsesample⟧', '{% elsif tcm_preview %}'),
        (r'⟦elseimg⟧', '{% else %}'),
        (r'⟦endimg⟧', '{% endif %}'),
        (r'⟦slot:([a-z_0-9]+)⟧', r'{{ section.settings.slot_\1 }}'),
        (r'⟦asset:([^⟧]+)⟧', lambda m: liquid_asset(m.group(1))),
        (r'⟦packs⟧', "{%- render 'tcm-packs', product: product, name: tcm_pack_name, default_variant: tcm_dv -%}"),
        (r'⟦styles⟧', "{%- render 'tcm-styles', product: product, name: tcm_style_name, default_variant: tcm_dv -%}"),
        (r'⟦ifstyles⟧', '{%- if product.options.size > 1 -%}'),
        (r'⟦endstyles⟧', '{%- endif -%}'),
        (r'⟦price_min⟧', '{{ product.price_min | money_without_trailing_zeros }}'),
        (r'⟦sel_price⟧', '{{ tcm_dv.price | money_without_trailing_zeros }}'),
        (r'⟦sel_title⟧', '{% if product.options.size > 1 %}{{ tcm_dv.option2 | escape }}{% else %}{{ tcm_dv.title | escape }}{% endif %}'),
        (r'⟦perday_v2⟧', "{% render 'tcm-per-day', variant: tcm_v2 %}"),
        (r'⟦sel_was⟧', '{{ tcm_dv_was }}'),
        (r'⟦sel_save⟧', '{{ tcm_dv_save }}'),
        (r'⟦free_line⟧', '{{ tcm_free_line }}'),
        (r'⟦first_deal⟧', '{{ tcm_first_deal | escape }}'),
        (r'⟦sel_pct⟧', '{{ tcm_dv_pct }}'),
        (r'⟦gifts⟧', "{%- render 'tcm-gifts', section: section -%}"),
        (r'⟦inventory⟧', '{{ tcm_inv }}'),
        (r'⟦sel_id⟧', '{{ tcm_dv.id }}'),
        (r'⟦route:([a-z_]+)⟧', r'{{ routes.\1 }}'),
        (r'⟦product_url⟧', '{{ product.url | default: routes.all_products_collection_url }}'),
        (r'⟦gallery⟧', "{%- render 'tcm-gallery', product: product, section: section -%}"),
        (r'⟦payicons⟧', "{%- for type in shop.enabled_payment_types -%}{{ type | payment_type_svg_tag: class: 'pay__i' }}{%- endfor -%}"),
    ]
    for pat, rep in repl:
        liquid = re.sub(pat, rep, liquid)
    liquid = liquid.replace(' data-nx-open="1"', '{% if block.settings.open %} open{% endif %}').replace(' data-nx-block="1"', ' {{ block.shopify_attributes }}')
    left = MARK.findall(liquid)
    if left:
        report['warnings'].append(f'unconverted markers {sorted(set(left))[:5]}')
    return liquid


PRELUDE = """{%- liquid
  assign tcm_dv = product.selected_variant | default: product.variants[1] | default: product.selected_or_first_available_variant
  comment
    v8: the pack chosen on arrival is the product metafield norolax.default_boxes (4: Buy 2, Get 2 Free), the first
    variant with that many boxes (the first style); without it, the second variant as before.
  endcomment
  assign tcm_db = product.metafields.norolax.default_boxes.value | default: 0
  if product.selected_variant == blank and tcm_db > 0
    for v in product.variants
      if v.metafields.norolax.boxes.value == tcm_db
        assign tcm_dv = v
        break
      endif
    endfor
  endif
  assign tcm_v2 = product.variants[1] | default: product.selected_or_first_available_variant
  assign tcm_inv = product.selected_or_first_available_variant.inventory_quantity | default: 0
  comment
    v6 offer: the default pack's struck price ("as single boxes") and saving, and the free-boxes line of step 16, from
    the variant metafields norolax.boxes, norolax.free_boxes and norolax.deal (docs/11). The single-box price is the
    first variant of the same style (kept on sale at its regular price, so "free" stays true).
  endcomment
  assign tcm_words = 'no,one,two,three,four,five,six' | split: ','
  assign tcm_n = 0
  assign tcm_first = nil
  assign tcm_free_line = ''
  assign tcm_free_max = 0
  assign tcm_dv_was = ''
  assign tcm_dv_save = ''
  assign tcm_dv_pct = ''
  assign tcm_first_deal = ''
  for v in product.variants
    if product.options.size > 1 and v.option1 != tcm_dv.option1
      continue
    endif
    assign tcm_n = tcm_n | plus: 1
    if tcm_n == 1
      assign tcm_first = v.price
    endif
    assign b = v.metafields.norolax.boxes.value | default: tcm_n
    if v.id == tcm_dv.id
      assign single = tcm_first | times: b
      if b > 1 and single > v.price
        assign tcm_dv_was = single | money_without_trailing_zeros
        assign tcm_dv_save = single | minus: v.price | money_without_trailing_zeros
        assign tcm_dv_pct = single | minus: v.price | times: 100.0 | divided_by: single | round | append: '%'
      endif
    endif
    assign f = v.metafields.norolax.free_boxes.value | default: 0
    assign d = v.metafields.norolax.deal.value
    if f > 0 and d != blank and v.metafields.norolax.hide_card.value != true
      if f > tcm_free_max
        assign tcm_free_max = f
      endif
      if tcm_free_line != ''
        assign tcm_free_line = tcm_free_line | append: ', '
      endif
      assign dd = d | split: ',' | first
      assign tcm_free_line = tcm_free_line | append: tcm_words[f] | append: ' with ' | append: dd
      if tcm_first_deal == ''
        assign tcm_first_deal = d
      endif
    endif
  endfor
  if tcm_free_line != ''
    assign tcm_free_line = 'Up to ' | append: tcm_words[tcm_free_max] | append: ' book boxes free: ' | append: tcm_free_line
  endif
-%}
"""


def convert(name, src, sid_name, extra_settings=(), pack_name=None, static=False):
    toggles, opts, slots, pickers = [], [], {}, []
    marked = prerender(src, toggles, opts, slots, pickers)
    if name == '01-05-first-screen':                                    # the gallery is its own snippet (product media)
        fig = re.search(r'<figure class="gal">.*?</figure>', src, flags=re.S).group(0)
        extra_settings = gallery_settings(fig)
        report['gallery'] = gallery_snippet(fig)
        marked = re.sub(r'<figure class="gal">.*?</figure>', '⟦gallery⟧', marked, flags=re.S)
        # payment icons: the store's own enabled methods (Settings > Payments), not the prototype's fixed six
        marked, n = re.subn(r'(<div class="buy__pay"[^>]*>).*?(</div>)', lambda m: m.group(1) + '⟦payicons⟧' + m.group(2), marked, count=1, flags=re.S)
        assert n == 1, 'payment icons not found in step 5'
        # v8 · the Welcome Kit tiles: one "Gift" block each (snippets/tcm-gifts.liquid), defaults from config offer.kit
        marked, n = re.subn(r'(<ul class="kit__row">).*?(</ul>)', lambda m: m.group(1) + '⟦gifts⟧' + m.group(2), marked, count=1, flags=re.S)
        assert n == 1, 'Welcome Kit tiles not found in step 5'
    soup = BeautifulSoup(marked, 'html.parser')
    blocks_out, schema_blocks = [], {}
    scope = Scope('section', 't')
    blockify(soup, scope, blocks_out, schema_blocks)
    if name == '01-05-first-screen':
        schema_blocks['gift'] = GIFT_BLOCK
        blocks_out += gift_blocks()
    extract(soup, scope)
    link_settings = []
    for a in soup.find_all('a', href=True):                              # store links: root and collections by route, pages editable
        h = a['href']
        if h == '/':
            a['href'] = '⟦route:root_url⟧'
        elif h == '/collections/all':
            a['href'] = '⟦route:all_products_collection_url⟧'
        elif h.startswith('/pages/') or h.startswith('/policies/'):
            sid = 'link_' + re.sub(r'[^a-z0-9]+', '_', h.split('/')[-1]).strip('_')
            if not any(x['id'] == sid for x in link_settings):
                link_settings.append({'type': 'text', 'id': sid, 'label': 'Link: ' + h, 'default': h,
                                      'info': 'A page on this store, for example /pages/contact'})
            a['href'] = '⟦set:section.settings.%s⟧' % sid
    if name == '01-05-first-screen':                                     # no-JS fallback posts the default pack
        form = soup.find('form', id='buy-form')
        form['action'] = '⟦route:cart_add_url⟧'
        hidden = soup.new_tag('input', attrs={'type': 'hidden', 'name': 'id', 'value': '⟦sel_id⟧'})
        form.insert(0, hidden)
    for el in soup.find_all(True):
        for a in ('src', 'srcset', 'href', 'poster', 'data-src', 'data-srcset'):
            if el.get(a):
                el[a] = convert_url_attr(el[a])
    body = str(soup)
    body = restore_svg_case(body)
    blocks_tpl = {}
    for btype in [b for b in schema_blocks if b != 'gift']:           # the gift tiles render in their own snippet
        blocks_tpl[btype] = restore_svg_case(convert_block_urls(report['block_html'][btype]))
    liquid = finish(body, blocks_tpl)
    if name == '18-reviews':                                             # real reviews come from a review app block; the SAMPLE cards
        toggles.append('reviews_wall')                                   # show on the preview theme only; live shows nothing until ticked
        liquid = liquid.replace('<ul class="revs" id="reviews-list">', '<div class="revs__app">{%- for block in section.blocks -%}'
                                "{%- if block.type == '@app' -%}{% render block %}{%- endif -%}{%- endfor -%}</div>\n"
                                '    <ul class="revs" id="reviews-list">', 1)
        assert 'revs__app' in liquid, 'step 18: the review list was not found'
        liquid = '{%- if section.settings.show_reviews_wall or tcm_preview -%}\n' + liquid + '\n{%- endif -%}\n'
    if 'narrator' in toggles:
        liquid = founder_guard() + liquid
    if 'doctor' in toggles:
        liquid = doctor_guard(opts, pickers) + liquid
    if 'certificates' in toggles:
        liquid = certs_guard() + liquid
    if any(x in PREVIEW for x in toggles):
        liquid = preview_head() + liquid
    if pack_name:
        liquid = ("{%- assign tcm_pack_name = '" + pack_name + "' -%}\n{%- assign tcm_style_name = '"
                  + pack_name.replace('pack', 'style') + "' -%}\n" + liquid)
    settings = list(extra_settings)
    seen = set()
    if any(x in PREVIEW for x in toggles):                               # every section that reads tcm_preview has the switch
        settings.append(PREVIEW_SETTING)
        seen.add('preview_samples')
    for t in toggles:
        if t.startswith('scarcity_'):
            if 'scarcity_mode' not in seen:
                seen.add('scarcity_mode')
                settings += [{'type': 'select', 'id': 'scarcity_mode', 'label': 'Scarcity (true statements only)', 'default': B.cfg['scarcity']['mode'],
                              'options': [{'value': 'off', 'label': 'Off: origin line only'}, {'value': 'live_inventory', 'label': 'Live inventory (below threshold)'},
                                          {'value': 'batch_restock', 'label': 'Batch restock time (only if true)'}]},
                             {'type': 'number', 'id': 'scarcity_threshold', 'label': 'Show the live count below', 'default': int(B.cfg['scarcity']['threshold'])}]
            continue
        ts = PREVIEW_SETTING if t == 'sample' else toggle_setting(t)
        if ts and ts['id'] not in seen:
            seen.add(ts['id'])
            settings.append(ts)
    founder_head = doctor_head = False
    opts = ([k for k in dict.fromkeys(opts) if k not in FOUNDER and k not in DOCTOR and k not in CERTS] + [k for k in FOUNDER if k in opts]   # facts in story order
            + [k for k in DOCTOR if k in opts] + [k for k in CERTS if k in opts])
    certs_head = False
    for k in opts:
        if k in FOUNDER and not founder_head:
            founder_head = True
            settings.append({'type': 'header', 'content': "8 · The founder's signature (real only)",
                             'info': 'His own name, confirmed by him. [Brackets] mean not confirmed yet.'})
        if k in CERTS and not certs_head:
            certs_head = True
            settings.append({'type': 'header', 'content': '12 · The paperwork (real documents only)',
                             'info': 'Copy each number from the document itself. [Brackets] mean not in hand yet.'})
        if k in DOCTOR and not doctor_head:
            doctor_head = True
            settings.append({'type': 'header', 'content': '8 · The doctor (real doctor only)',
                             'info': "Every fact from the doctor, in writing (docs/14). [Brackets] mean not confirmed yet."})
        st = {'type': 'textarea' if k in OPT_TEXTAREA else 'text', 'id': f'opt_{k}', 'label': OPT_LABELS.get(k, k.replace('_', ' ').capitalize())}
        if OPT_DEFAULTS.get(k):
            st['default'] = OPT_DEFAULTS[k]
        settings.append(st)
    for k in dict.fromkeys(pickers):
        settings.append({'type': 'image_picker', 'id': k, 'label': PICKER_LABELS[k]})
    for k, info in slots.items():
        settings.append({'type': 'html', 'id': f'slot_{k}', 'label': f'{k.replace("_", " ").capitalize()} card (real only)', 'info': info[:200]})
    if scope.settings:
        settings.append({'type': 'header', 'content': 'Copy (docs/03, word for word)'})
    settings += scope.settings
    if link_settings:
        settings.append({'type': 'header', 'content': 'Links'})
        settings += link_settings
    schema = {'name': sid_name[:25], 'tag': 'div', 'class': 'tcm-section', 'settings': settings}
    if schema_blocks:
        schema['blocks'] = list(schema_blocks.values())
        schema['max_blocks'] = 50
        if static:                                                       # static sections take their blocks from here
            schema['default'] = {'blocks': blocks_out}
    if name == '18-reviews':                                             # the review app's own block (Judge.me, Okendo, Shopify reviews)
        schema.setdefault('blocks', []).append({'type': '@app'})
    report['sections'][name] = {'settings': len(scope.settings), 'blocks': len(blocks_out), 'types': list(schema_blocks), 'toggles': toggles}
    out = PRELUDE + liquid + '\n{% schema %}\n' + json.dumps(schema, ensure_ascii=False, indent=1) + '\n{% endschema %}\n'
    return out, blocks_out


SVG_NAMES = ['viewBox', 'preserveAspectRatio', 'gradientUnits', 'gradientTransform', 'textPath', 'startOffset', 'baseFrequency', 'numOctaves',
             'stitchTiles', 'feTurbulence', 'feDisplacementMap', 'feColorMatrix', 'feGaussianBlur', 'feComposite', 'feBlend', 'feMorphology', 'feOffset',
             'feFlood', 'feMerge', 'feMergeNode', 'xChannelSelector', 'yChannelSelector', 'stdDeviation', 'patternUnits', 'patternTransform',
             'clipPath', 'clipPathUnits', 'linearGradient', 'radialGradient', 'markerWidth', 'markerHeight', 'refX', 'refY', 'markerUnits',
             'textLength', 'lengthAdjust', 'maskUnits', 'maskContentUnits', 'primitiveUnits', 'filterUnits', 'xlink:href', 'spreadMethod',
             'pathLength', 'colorInterpolationFilters', 'tableValues', 'kernelMatrix', 'specularExponent', 'surfaceScale', 'diffuseConstant']


def restore_svg_case(text):
    """html.parser lowercases tag and attribute names; SVG needs them in camelCase."""
    def fix(m):
        chunk = m.group(0)
        for n in SVG_NAMES:
            chunk = re.sub(r'(?<=[<\s/])' + n.lower() + r'(?=[\s=>/])', n, chunk)
        return chunk
    return re.sub(r'<svg.*?</svg>', fix, text, flags=re.S)


def convert_block_urls(h):
    soup = BeautifulSoup(h, 'html.parser')
    for el in soup.find_all(True):
        for a in ('src', 'srcset', 'href', 'poster', 'data-src', 'data-srcset'):
            if el.get(a) and '⟦' not in el[a]:
                el[a] = convert_url_attr(el[a])
    return str(soup)


# ------------------------------------------------------------------ snippets, layout, template
SNIP_PACKS = """{%- comment -%}
  Pack cards (steps 5 and 16) from the product's variants, at most three cards.
  Two options (Patch style x Pack): the cards show the default variant's style; tcm-page.js re-points them when the
  style switch changes (window.NX_SHOPIFY.styles). One option: the variants in order.
  Variant metafields (namespace norolax, all optional):
    boxes (integer)       book boxes in the pack, free ones included; default: the variant's place in its style
    free_boxes (integer)  how many of them are free: the +N FREE badge on the photo
    deal (text)           the card's headline, for example "Buy 1, get 1 free"; without it the box count is the headline
    hide_card (boolean)   keep this variant on sale but off the cards (the single box whose price makes "free" true)
    plasters (integer), pack_flag (text), pack_lines (list of text)
  The struck price is the same boxes bought one at a time (that style's first variant price x boxes), shown only when higher;
  the saving is the difference, shown in money ("Save $78", v10: the per-plaster price differs by pack, so the cards show
  no price a day). The photo is the pack shot for that many boxes: tcm-photo-nx-pack-2, -5, -8 (v10: the paid boxes behind,
  the free ones in front, marked FREE), else the bundle shot tcm-photo-nx-bundle-1..6. data-free feeds the gift meter.
  v8: the second line says boxes and plasters ("4 book boxes · 40 plasters"); data-boxes lets
  tcm-page.js put the Welcome Kit chips on each card (the gifts from that many boxes, from the section's Gift blocks).
  pack_flag is the store's own: "Recommended" on the pack we suggest, "Most gifts" on the largest once the kit is live;
  never "best value" or "most popular" without the data.
{%- endcomment -%}
{%- liquid
  assign multi = false
  if product.options.size > 1
    assign multi = true
  endif
  assign n = 0
  assign shown = 0
-%}
{%- for variant in product.variants -%}
  {%- if multi and variant.option1 != default_variant.option1 -%}{%- continue -%}{%- endif -%}
  {%- liquid
    assign n = n | plus: 1
    if n == 1
      assign first_price = variant.price
    endif
  -%}
  {%- if variant.metafields.norolax.hide_card.value == true -%}{%- continue -%}{%- endif -%}
  {%- if shown >= 3 -%}{%- break -%}{%- endif -%}
  {%- liquid
    assign shown = shown | plus: 1
    assign boxes = variant.metafields.norolax.boxes.value | default: n
    assign img_n = boxes
    if img_n > 6
      assign img_n = 6
    endif
    assign img_name = 'nx-bundle-' | append: img_n
    if boxes == 2 or boxes == 5 or boxes == 8
      assign img_name = 'nx-pack-' | append: boxes
    endif
    assign pid = boxes | append: '-box'
    assign vtitle = variant.title
    if multi
      assign vtitle = variant.option2
    endif
    assign checked = false
    if name == 'pack' and variant.id == default_variant.id
      assign checked = true
    endif
    assign flag = variant.metafields.norolax.pack_flag.value
    assign lines = variant.metafields.norolax.pack_lines.value
    assign deal = variant.metafields.norolax.deal.value
    assign free = variant.metafields.norolax.free_boxes.value | default: 0
    assign single = first_price | times: boxes
    assign price = variant.price | money_without_trailing_zeros
    assign was = ''
    assign save = ''
    assign pct = ''
    if boxes > 1 and single > variant.price
      assign was = single | money_without_trailing_zeros
      assign save = single | minus: variant.price | money_without_trailing_zeros
      assign pct = single | minus: variant.price | times: 100.0 | divided_by: single | round | append: '%'
    endif
    assign plasters = variant.metafields.norolax.plasters.value | default: 0
    if plasters == 0
      assign plasters = boxes | times: 10
    endif
    assign img = 'tcm-photo-' | append: img_name
  -%}
  <label class="pack{% if checked %} is-on{% endif %}" data-pack="{{ pid }}">
    <input class="pack__radio" type="radio" name="{{ name }}" value="{{ pid }}" data-price="{{ price }}" data-title="{{ vtitle | escape }}" data-img="{{ img_name }}" data-was="{{ was }}" data-save="{{ save }}" data-boxes="{{ boxes }}" data-free="{{ free }}" data-variant="{{ variant.id }}"{% if checked %} checked{% endif %}{% unless variant.available %} disabled{% endunless %}>
    {%- if flag != blank %}<span class="pack__flag">{{ flag | escape }}</span>{% endif %}
    <span class="pack__img"><img src="{{ img | append: '-240.webp' | asset_url }}" srcset="{{ img | append: '-240.webp' | asset_url }} 240w, {{ img | append: '-480.webp' | asset_url }} 480w" sizes="104px" alt="" width="240" height="240" {% if name == 'pack' %}fetchpriority="low"{% else %}loading="lazy"{% endif %} decoding="async">{% if free > 0 %}<span class="pack__free">+{{ free }} free</span>{% endif %}</span>
    {%- if deal != blank %}<span class="pack__deal">{{ deal | escape }}</span>{% endif %}
    <span class="pack__title">{{ vtitle | escape }} · {{ plasters }} plasters</span>
    <span class="pack__lines">{%- for line in lines -%}<span>{{ line | escape }}</span>{%- endfor -%}</span>
    <span class="pack__gifts"></span>
    <span class="pack__foot"><span class="pack__price"><span class="pack__now">{{ price }}</span>{%- if was != blank -%}<s class="pack__was"><span class="pack__as">As single boxes </span>{{ was }}</s>{%- endif -%}</span><span class="pack__meta"><span class="pack__save"{% if save == blank %} hidden{% endif %}>Save {{ save }}</span></span></span>
  </label>
{%- endfor -%}
"""

# v8 · the free Welcome Kit (step 5): "Gift" blocks of the first-screen section, rendered by snippets/tcm-gifts.liquid.
GIFT_BLOCK = {'type': 'gift', 'name': 'Welcome Kit gift', 'settings': [
    {'type': 'text', 'id': 'name', 'label': 'Gift name', 'info': 'Empty: the gift is not shown.'},
    {'type': 'text', 'id': 'short', 'label': 'Short name (the chip on the pack cards)'},
    {'type': 'text', 'id': 'call', 'label': 'Name in a sentence', 'info': 'For example "the free ebook": "You unlocked the free ebook."'},
    {'type': 'text', 'id': 'value', 'label': 'Worth (struck price), e.g. $19; empty: just Free',
     'info': 'The price Norolax really sells this gift at on its own (FTC 16 CFR 233). $25+ means worth at least $25.'},
    {'type': 'number', 'id': 'unlock', 'label': 'Free from this many book boxes', 'default': 2,
     'info': 'The gift comes free with every pack of at least this many boxes (2, 5 or 8).'},
    {'type': 'image_picker', 'id': 'image', 'label': 'Photo of the gift (square)'},
    {'type': 'text', 'id': 'img_asset', 'label': 'Picture file without a photo (theme asset)', 'default': 'tcm-photo-gift-guide',
     'info': 'The theme picture used until a photo is chosen: name without -240.webp.'},
    {'type': 'text', 'id': 'alt', 'label': 'Picture description (alt text)', 'info': 'Empty: the gift name.'},
    {'type': 'text', 'id': 'tag', 'label': 'Picture label', 'default': 'Illustration',
     'info': 'Illustration until it is a real photo of the real gift; then leave it empty.'},
]}


def gift_blocks():
    """The default Gift blocks: config offer.kit.gifts (their pictures copied as theme assets)."""
    out = []
    for g in (B.cfg['offer'].get('kit') or {}).get('gifts', []):
        for w in (240, 480):
            asset_name(f"assets/web/photo/{g['image']}-{w}.webp")
        out.append({'type': 'gift', 'settings': {'name': g['name'], 'short': g['short'], 'call': g.get('call') or g['name'], 'value': g.get('value') or '', 'unlock': int(g['unlock_boxes']),
                                                 'img_asset': 'tcm-photo-' + g['image'], 'alt': g['alt'], 'tag': 'Illustration'}})
    return out


SNIP_GIFTS = """{%- comment -%}
  The free gifts (step 5; v8 the Welcome Kit, v10 the ebook at 5 boxes and the Mystery gift at 8): one tile per gift block
  of the first-screen section, in block order. tcm-page.js also builds the gift meter (one stop per pack card).
  Each gift: a photo picked in the theme editor (else the theme picture img_asset), name, short name (the chip on the
  pack cards), worth (the struck price: the price Norolax really sells it at, FTC 16 CFR 233; "$25+" = at least $25)
  and the box count from which it is free. tcm-page.js lights the tiles for the chosen pack, puts the chips on the cards,
  adds up "worth up to" and lists the gifts in step 16. The section shows the kit only on the preview theme or once
  "Show the Welcome Kit" is on.
{%- endcomment -%}
{%- for block in section.blocks -%}
  {%- if block.type != 'gift' or block.settings.name == blank -%}{%- continue -%}{%- endif -%}
  <li class="kit__g" data-unlock="{{ block.settings.unlock | default: 2 }}" data-short="{{ block.settings.short | default: block.settings.name | escape }}" data-call="{{ block.settings.call | default: block.settings.name | escape }}" {{ block.shopify_attributes }}>
    <span class="kit__ph">
      {%- if block.settings.image -%}
        <img src="{{ block.settings.image | image_url: width: 480 }}" srcset="{{ block.settings.image | image_url: width: 240 }} 240w, {{ block.settings.image | image_url: width: 480 }} 480w" sizes="(min-width: 768px) 120px, 30vw" alt="{{ block.settings.alt | default: block.settings.name | escape }}" width="240" height="240" loading="lazy" decoding="async">
      {%- else -%}
        <img src="{{ block.settings.img_asset | append: '-240.webp' | asset_url }}" srcset="{{ block.settings.img_asset | append: '-240.webp' | asset_url }} 240w, {{ block.settings.img_asset | append: '-480.webp' | asset_url }} 480w" sizes="(min-width: 768px) 120px, 30vw" alt="{{ block.settings.alt | default: block.settings.name | escape }}" width="240" height="240" loading="lazy" decoding="async">
      {%- endif -%}
      {%- if block.settings.tag != blank %}<span class="kit__tag">{{ block.settings.tag | escape }}</span>{% endif -%}
    </span>
    <span class="kit__txt"><span class="kit__name">{{ block.settings.name | escape }}</span> <span class="kit__val">{% if block.settings.value != blank %}<s>{{ block.settings.value | escape }}</s> {% endif %}<b>Free</b></span> <span class="kit__lock"></span></span>
  </li>
{%- endfor -%}
"""

SNIP_STYLES = """{%- comment -%}
  Patch style switch (steps 5 and 16): one radio per value of the product's first option, in variant order, the
  default variant's style checked. Values are the option value handles; window.NX_SHOPIFY.styles uses the same ids.
{%- endcomment -%}
{%- assign styles = product.variants | map: 'option1' | uniq -%}
{%- for st in styles -%}
  {%- assign on = false -%}{%- if st == default_variant.option1 -%}{%- assign on = true -%}{%- endif -%}
  <label class="style{% if on %} is-on{% endif %}" data-style="{{ st | handleize }}"><input class="style__radio" type="radio" name="{{ name }}" value="{{ st | handleize }}"{% if on %} checked{% endif %}><span class="style__name">{{ st | escape }}</span></label>
{%- endfor -%}
"""

SNIP_PERDAY = """{%- comment -%} Price per plaster (one plaster a day): variant price / norolax.plasters (default 10 per box: norolax.boxes,
  else the boxes passed in, else the number the pack name starts with). {%- endcomment -%}
{%- liquid
  assign plasters = variant.metafields.norolax.plasters.value | default: 0
  if plasters == 0
    assign b = variant.metafields.norolax.boxes.value | default: boxes | default: 0
    if b == 0
      assign pname = variant.option2 | default: variant.title
      assign b = pname | split: ' ' | first | plus: 0
    endif
    if b == 0
      assign b = 1
    endif
    assign plasters = b | times: 10
  endif
  assign cents = variant.price | times: 1.0 | divided_by: plasters | round
  echo cents | money
-%}"""

GALLERY_HEAD = """{%- comment -%}
  Step 1 gallery (generated by tools/port_shopify.py from site/sections/01-05-first-screen.html).
  "Main gallery shows: Product photos" shows the product's images; any image whose alt text contains "Model" carries
  the Model tag (docs/08). The default shows the kit photos: peel, press, wear in action (two frames fade over the
  first; they load after the page and never with reduced motion), then the square story slides (the plaster, the
  24-hour herb layer, the history, the story behind it, the comparison, the offer; tools/make_slides.mjs), the still
  life, the herbal layer close up and two model shots (tagged Model). Thumbnails, the arrows and a swipe swap the main
  image (tcm-page.js). The offer slide prints its prices in the picture, so it shows only while the store sells exactly
  those packs at exactly those prices (tcm_offer_slide_ok, below).
{%- endcomment -%}
{%- if section.settings.gallery_source == 'product' -%}
  {%- assign imgs = product.media | where: 'media_type', 'image' -%}
{%- else -%}
  {%- assign imgs = '' | split: '' -%}
{%- endif -%}
"""

PRODUCT_MAIN = """{%- if section.settings.show_hero_video and section.settings.hero_video != blank -%}
      {{ section.settings.hero_video | video_tag: autoplay: true, loop: true, muted: true, controls: false, playsinline: true, class: 'gal__video', image_size: '1200x' }}
    {%- endif -%}
    {%- if imgs.size > 0 -%}
      {%- assign first = imgs.first -%}
      {{ first.preview_image | image_url: width: 1200 | image_tag: class: 'gal__img', id: 'gal-img', widths: '480, 800, 1200, 1600', sizes: '(min-width: 1024px) 600px, 100vw', fetchpriority: 'high', loading: 'eager', alt: first.alt }}
    {%- else -%}
      %(img)s
    {%- endif -%}"""

PRODUCT_THUMBS = """{%- if imgs.size > 0 -%}
      {%- for m in imgs limit: 5 -%}
        {%- assign is_model = false -%}{%- if m.alt contains 'Model' -%}{%- assign is_model = true -%}{%- endif -%}
        <button type="button" class="gal__thumb{% if forloop.first %} is-on{% endif %}" aria-pressed="{% if forloop.first %}true{% else %}false{% endif %}" data-src="{{ m.preview_image | image_url: width: 1200 }}" data-srcset="{{ m.preview_image | image_url: width: 480 }} 480w, {{ m.preview_image | image_url: width: 800 }} 800w, {{ m.preview_image | image_url: width: 1200 }} 1200w" data-alt="{{ m.alt | escape }}" data-fit="cover"{% if is_model %} data-model="1"{% endif %}>{{ m.preview_image | image_url: width: 240 | image_tag: loading: 'lazy', alt: m.alt, widths: '160, 240', sizes: '(min-width: 1024px) 76px, (min-width: 768px) 12vw, 15vw' }}{% if is_model %}<span class="gal__tag" aria-hidden="true">Model</span>{% endif %}</button>
      {%- endfor -%}
    {%- else -%}
      %(thumbs)s
    {%- endif -%}"""


def offer_slide_guard():
    """tcm_offer_slide_ok: every pack the offer slide shows (config offer.packs), and the single box its struck price is
    worked out from, is on sale in every patch style at the slide's price, read from the variant metafields
    norolax.boxes and norolax.deal (docs/11). Any other price for those box counts, or a missing pack, leaves the slide out."""
    cents = lambda v: int(round(float(str(v).replace('$', '').replace(',', '')) * 100))
    o = B.cfg['offer']
    want = [(1, cents(o['single_box_price']), '')] + [(int(pk['boxes']), cents(pk['price']), pk.get('deal', '')) for pk in o['packs']]
    out = ['{%- liquid', '  # the offer slide shows its prices in the picture: only while the store sells exactly these packs', '  assign tcm_offer_slide_ok = true']
    out += [f'  assign hit_{n} = false' for n, _, _ in want]
    out += ['  for v in product.variants', '    assign b = v.metafields.norolax.boxes.value | default: 0']
    for n, c, d in want:
        cond = f'v.price == {c}' + (f" and v.metafields.norolax.deal.value == '{d}'" if d else '')
        out += [f'    if b == {n}', f'      if {cond}', f'        assign hit_{n} = true', '      else', '        assign tcm_offer_slide_ok = false', '      endif', '    endif']
    out += ['  endfor']
    for n, _, _ in want:
        out += [f'  if hit_{n} == false', '    assign tcm_offer_slide_ok = false', '  endif']
    out += ['-%}']
    return '\n'.join(out) + '\n'


def _liquid_urls(html):
    return re.sub(r'assets/[A-Za-z0-9_./-]+\.(?:webp|png|svg|jpg)', lambda m: "{{ '%s' | asset_url }}" % asset_name(m.group(0)), html)


def gallery_snippet(fig_html):
    """The prototype's gallery figure, with its photos as theme assets and its alt text as section settings."""
    f = re.sub(r'\n {6}', '\n', fig_html)                            # dedent from the section file
    f = re.sub(r'\s*<template data-toggle="hero_video">.*?</template>', '', f, flags=re.S)
    samples = []                                                       # SAMPLE frames and marks: preview theme only, fixed alt

    def keep(m):
        samples.append('{%- if tcm_preview -%}' + _liquid_urls(m.group(1)) + '{%- endif -%}')
        return '⟦gs:%d⟧' % (len(samples) - 1)
    f = re.sub(r'<template data-toggle="sample">(.*?)</template>', keep, f, flags=re.S)
    alts = re.findall(r'data-alt="([^"]*)"', f)
    for i, a in enumerate(alts, 1):                                    # every alt for image i -> its setting
        f = f.replace('data-alt="%s"' % a, 'data-alt="{{ section.settings.gallery_alt_%d | escape }}"' % i, 1)
    main = re.search(r'<img class="gal__img"[^>]*>', f).group(0)
    main_l = re.sub(r'alt="[^"]*"', 'alt="{{ section.settings.gallery_alt_1 | escape }}"', main)
    thumbs = [x for x in re.findall(r'<button type="button" class="gal__thumb.*?</button>|⟦gs:\d+⟧', f, flags=re.S)
              if not x.startswith('⟦') or 'gal__thumb' in samples[int(x[4:-1])]]
    thumbs_l = []
    i = 0
    for t in thumbs:
        if t.startswith('⟦'):                                          # a SAMPLE frame, in its place in the strip
            thumbs_l.append(t)
            continue
        i += 1
        t = re.sub(r'(<img [^>]*?)alt="[^"]*"', r'\1alt="{{ section.settings.gallery_alt_%d | escape }}"' % i, t)
        if 'data-offer-slide' in t:                                    # its prices are in the picture: only while they match
            t = '{%- if tcm_offer_slide_ok -%}' + t + '{%- endif -%}'
        thumbs_l.append(t)
    chip = re.search(r'<span class="gal__chip">.*?</span>', f).group(0)
    f = f.replace(main, PRODUCT_MAIN.replace('%(img)s', _liquid_urls(main_l)))
    f = f.replace(chip, '{%- if section.settings.gallery_chip != blank -%}<span class="gal__chip">{{ section.settings.gallery_chip }}</span>{%- endif -%}')
    tstart = f.index(thumbs[0])
    tend = f.index(thumbs[-1]) + len(thumbs[-1])
    f = f[:tstart] + PRODUCT_THUMBS.replace('%(thumbs)s', '\n      '.join(_liquid_urls(t) for t in thumbs_l)) + f[tend:]
    main_div = re.search(r'<div class="gal__main[^"]*">', f).group(0)
    f = f.replace(main_div, '<div class="gal__main{% unless section.settings.gallery_source == \'product\' %} is-anim{% endunless %}'
                            '{% if imgs.size > 0 and imgs.first.alt contains \'Model\' %} is-model{% endif %}">', 1)
    anim = re.search(r'<div class="gal__anim".*?</ol>\s*</div>', f, flags=re.S)
    if anim:                                                           # peel, press, wear: kit photos only
        f = f.replace(anim.group(0), "{%- unless section.settings.gallery_source == 'product' -%}" + _liquid_urls(anim.group(0)) + '{%- endunless -%}', 1)
    for n, s in enumerate(samples):
        f = f.replace('⟦gs:%d⟧' % n, s)
    assert 'assets/' not in f.replace('| asset_url', ''), 'prototype path left in the gallery'
    outside = re.sub(r'\{%- if tcm_preview -%\}.*?\{%- endif -%\}', '', f, flags=re.S)
    assert 'sample' not in outside.lower(), 'a SAMPLE frame reached the gallery outside the preview-only blocks'
    return GALLERY_HEAD + preview_head() + offer_slide_guard() + f.strip() + '\n'


def gallery_settings(fig_html):
    f = BeautifulSoup(re.sub(r'<template data-toggle="sample">.*?</template>', '', fig_html, flags=re.S), 'html.parser')
    frames = f.select('.gal__thumb')
    alts = [b['data-alt'] for b in frames]
    chip = f.select_one('.gal__chip').get_text(strip=True)
    out = [{'type': 'header', 'content': 'Gallery'},
           {'type': 'select', 'id': 'gallery_source', 'label': 'Main gallery shows', 'default': 'art',
            'options': [{'value': 'art', 'label': 'Kit photos: still life, models, close up'},
                        {'value': 'product', 'label': 'Product photos'}],
            'info': 'Product photos: put the word Model in the alt text of every photo of a person (it shows the Model '
                    'tag) and use photos that match the book-box offer.'},
           {'type': 'text', 'id': 'gallery_chip', 'label': 'Image chip', 'default': chip}]
    names = ('in action: peel, press, wear', 'slide, the plaster', 'slide, the 24-hour herb layer', 'slide, the history',
             'slide, the story behind it', 'slide, the comparison', 'slide, the offer',
             'still life, both shapes', 'herbal layer close up', 'model, neck', 'model, knee',
             'model, nurse before a shift', 'models, a couple')
    assert len(alts) == len(names), f'gallery has {len(alts)} images, the settings name {len(names)}'
    for i, (a, what, b) in enumerate(zip(alts, names, frames), 1):
        st = {'type': 'textarea' if b.get('data-slide') else 'text', 'id': f'gallery_alt_{i}', 'label': f'Alt text: {what}', 'default': a}
        if b.get('data-slide'):
            st['info'] = 'Every word on the slide, so nothing is in the picture only. The slide itself is made by npm run slides.'
        if b.get('data-offer-slide'):
            st['info'] = ('Every word on the slide. Its prices are in the picture: it shows only while the product sells these '
                          'packs at these prices (metafields norolax.boxes, norolax.deal). New prices: npm run slides.')
        out.append(st)
    out.append({'type': 'video', 'id': 'hero_video', 'label': 'Hero video (muted loop, under 1.5 MB)',
                'info': 'Shown only with "Show: hero video" on. Until then the peel, press, wear photos lead.'})
    return out


def layout(fonts, hero_preload):
    seo = B.cfg['seo']
    return """<!doctype html>
<html lang="{{ request.locale.iso_code | default: 'en' }}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{{ page_title }}{% unless page_title contains shop.name %} · {{ shop.name }}{% endunless %}</title>
{%- if page_description %}<meta name="description" content="{{ page_description | escape }}">{% endif %}
<link rel="canonical" href="{{ canonical_url }}">
<meta name="theme-color" content="#1F3552">
<meta property="og:type" content="product">
<meta property="og:title" content="{{ page_title | escape }}">
<meta property="og:description" content="{{ page_description | escape }}">
<meta property="og:url" content="{{ canonical_url }}">
{%- if product.featured_image %}<meta property="og:image" content="https:{{ product.featured_image | image_url: width: 1200 }}">{% else %}<meta property="og:image" content="https:{{ 'tcm-photo-nx-still-duo-1200.webp' | asset_url }}">{% endif %}
<link rel="icon" href="{{ 'tcm-logo-favicon.ico' | asset_url }}">
<link rel="apple-touch-icon" href="{{ 'tcm-logo-norolax-seal-180.png' | asset_url }}">
""" + hero_preload + fonts + """<link rel="stylesheet" href="{{ 'tcm-page.css' | asset_url }}">
{%- comment %} v10: the SAMPLE-only styles (site/samples.css), on an unpublished or development theme only: the live theme
never downloads them, as it never renders the SAMPLE parts (tcm_preview). {% endcomment %}
{%- if theme.role == 'unpublished' or theme.role == 'development' %}
<link rel="stylesheet" href="{{ 'tcm-preview.css' | asset_url }}">
{%- endif %}
<script>
  document.documentElement.classList.add('js');
  window.NX_SHOPIFY = {
    variants: {
    {%- assign n = 0 -%}{%- assign k = 0 -%}
    {%- for v in product.variants -%}
      {%- if product.options.size > 1 and v.option1 != product.variants.first.option1 -%}{%- continue -%}{%- endif -%}
      {%- assign n = n | plus: 1 -%}
      {%- if v.metafields.norolax.hide_card.value == true or k >= 3 -%}{%- continue -%}{%- endif -%}
      {%- assign k = k | plus: 1 -%}
      {%- assign b = v.metafields.norolax.boxes.value | default: n -%}
      {%- if k > 1 %}, {% endif -%}"{{ b }}-box": {{ v.id }}
    {%- endfor -%} },
    styles: [
    {%- if product.options.size > 1 -%}
      {%- assign tcm_styles = product.variants | map: 'option1' | uniq -%}
      {%- for st in tcm_styles -%}
        {%- assign n = 0 -%}{%- assign k = 0 -%}
        { "id": {{ st | handleize | json }}, "name": {{ st | json }}, "packs": {
        {%- for v in product.variants -%}
          {%- if v.option1 != st -%}{%- continue -%}{%- endif -%}
          {%- assign n = n | plus: 1 -%}
          {%- if n == 1 -%}{%- assign first_price = v.price -%}{%- endif -%}
          {%- if v.metafields.norolax.hide_card.value == true or k >= 3 -%}{%- continue -%}{%- endif -%}
          {%- assign k = k | plus: 1 -%}
          {%- assign b = v.metafields.norolax.boxes.value | default: n -%}
          {%- assign single = first_price | times: b -%}
          {%- capture per -%}{% render 'tcm-per-day', variant: v, boxes: b %} a day{%- endcapture -%}
          {%- if k > 1 %}, {% endif -%}
          "{{ b }}-box": { "variant": {{ v.id }}, "available": {{ v.available | json }}, "price": {{ v.price | money_without_trailing_zeros | json }}, "was": {% if b > 1 and single > v.price %}{{ single | money_without_trailing_zeros | json }}{% else %}null{% endif %}, "save": {% if b > 1 and single > v.price %}{{ single | minus: v.price | money_without_trailing_zeros | json }}{% else %}null{% endif %}, "per": {{ per | strip | json }} }
        {%- endfor -%}
        } }{% unless forloop.last %},{% endunless %}
      {%- endfor -%}
    {%- endif -%}
    ],
    after_add: {{ routes.cart_url | json }}
  };
</script>
{{ content_for_header }}
</head>
<body class="tcm">
{% section 'tcm-header' %}
<main id="main">
{{ content_for_layout }}
</main>
{% section 'tcm-footer' %}
<script src="{{ 'tcm-page.js' | asset_url }}" defer></script>
</body>
</html>
"""


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    for d in ('layout', 'sections', 'snippets', 'templates', 'assets'):
        os.makedirs(os.path.join(OUT, d))
    files = sorted(glob.glob(os.path.join(ROOT, 'site', 'sections', '*.html')))
    order, tsections = [], {}
    for f in files:
        name = os.path.basename(f)[:-5]
        src = open(f, encoding='utf-8').read()
        if name == '00-header':
            src = src.replace('<main id="main">', '')
            liquid, _ = convert(name, src, 'TCM header', static=True)
            open(os.path.join(OUT, 'sections', 'tcm-header.liquid'), 'w').write(liquid)
            continue
        if name == '99-footer':
            src = src.replace('</main>', '')
            liquid, _ = convert(name, src, 'TCM footer', static=True)
            open(os.path.join(OUT, 'sections', 'tcm-footer.liquid'), 'w').write(liquid)
            continue
        label = 'TCM ' + name.replace('-', ' ')
        extra = ()
        pack = 'pack' if name == '01-05-first-screen' else ('pack-16' if name == '16-offer' else None)
        liquid, blocks = convert(name, src, label, extra, pack)
        fname = 'tcm-' + name
        open(os.path.join(OUT, 'sections', fname + '.liquid'), 'w').write(liquid)
        key = name.split('-', 1)[1] if not name.startswith('01-05') else 'first-screen'
        key = re.sub(r'[^a-z0-9-]', '-', key)
        entry = {'type': fname, 'settings': {}}
        if blocks:
            entry['blocks'] = {f'b{i:02d}': b for i, b in enumerate(blocks, 1)}
            entry['block_order'] = list(entry['blocks'])
        if name in B.TOGGLED and name != '18-reviews' and not B.cfg['toggles'].get(B.TOGGLED[name], False):
            entry['disabled'] = True                                     # (18 guards itself: show_reviews_wall, or the preview theme)
        tsections[key] = entry
        order.append(key)
    template = {'layout': 'tcm', 'sections': tsections, 'order': order}
    open(os.path.join(OUT, 'templates', 'product.tcm.json'), 'w').write(
        '/*\n * Norolax Herbal Back Plaster: the 20-step TCM sales page (generated by tools/port_shopify.py).\n */\n' + json.dumps(template, ensure_ascii=False, indent=1))
    for n, body in (('tcm-packs', SNIP_PACKS), ('tcm-styles', SNIP_STYLES), ('tcm-per-day', SNIP_PERDAY), ('tcm-gifts', SNIP_GIFTS),
                    ('tcm-gallery', report['gallery'])):
        open(os.path.join(OUT, 'snippets', n + '.liquid'), 'w').write(body)
    # gallery fallback assets referenced from the snippet
    for p in ('assets/brand/logo/png/favicon.ico', 'assets/brand/logo/png/norolax-seal-180.png'):
        asset_name(p)
    # CSS bundle: fonts (renamed) + tokens + components + page, no @import
    imp = re.compile(r'@import\s+url\((["\']?).*?\1\)\s*;', re.S)
    fonts_css = open(os.path.join(ROOT, 'assets', 'fonts', 'fonts.css'), encoding='utf-8').read()
    fonts_css = re.sub(r"url\('(nx-[^']+)'\)", lambda m: "url('%s')" % asset_name('assets/fonts/' + m.group(1)), fonts_css)
    css = '\n'.join(['/* Norolax TCM page: generated by tools/port_shopify.py from assets/fonts/fonts.css, design/tokens.css, design/components.css, site/page.css */',
                     fonts_css, imp.sub('', open(os.path.join(ROOT, 'design', 'tokens.css')).read()),
                     imp.sub('', open(os.path.join(ROOT, 'design', 'components.css')).read()), open(os.path.join(ROOT, 'site', 'page.css')).read(),
                     '/* Shopify: sections are wrapped in div.tcm-section; keep the page flow identical to the prototype */\n.tcm-section { display: contents; }\n'])
    open(os.path.join(OUT, 'assets', 'tcm-page.css'), 'w').write(css)
    # v10: SAMPLE-only styles apart (the layout links them on a preview theme only)
    shutil.copy(os.path.join(ROOT, 'site', 'samples.css'), os.path.join(OUT, 'assets', 'tcm-preview.css'))
    shutil.copy(os.path.join(ROOT, 'site', 'page.js'), os.path.join(OUT, 'assets', 'tcm-page.js'))
    faces = json.load(open(os.path.join(ROOT, 'assets', 'fonts', 'fonts.json')))['faces']
    pre = []
    for fam in first_screen_families():
        f = next(x for x in faces if x['family'] == fam and x['style'] == 'normal' and x['subset'] == 'latin')
        pre.append("<link rel=\"preload\" as=\"font\" type=\"font/woff2\" href=\"{{ '%s' | asset_url }}\" crossorigin>\n" % asset_name('assets/fonts/' + f['file']))
    hero = ("{%- assign tcm_media = product.media | where: 'media_type', 'image' -%}{%- if tcm_media.size == 0 -%}"
            "<link rel=\"preload\" as=\"image\" href=\"{{ 'tcm-photo-nx-use-peel-1200.webp' | asset_url }}\" imagesrcset=\"{{ 'tcm-photo-nx-use-peel-480.webp' | asset_url }} 480w, "
            "{{ 'tcm-photo-nx-use-peel-800.webp' | asset_url }} 800w, {{ 'tcm-photo-nx-use-peel-1200.webp' | asset_url }} 1200w, "
            "{{ 'tcm-photo-nx-use-peel-1600.webp' | asset_url }} 1600w\" imagesizes=\"(min-width: 1024px) 600px, 100vw\" fetchpriority=\"high\">{%- endif %}\n")
    open(os.path.join(OUT, 'layout', 'tcm.liquid'), 'w').write(layout(''.join(pre), hero))
    # the bundle photos (1 to 6 book boxes): tcm-packs.liquid and tcm-page.js name them from a variant's box count,
    # so no page file spells them out
    for nb in range(1, 7):
        for w in (240, 480, 800, 1200):
            asset_name(f'assets/web/photo/nx-bundle-{nb}-{w}.webp')
    for nb in (2, 5, 8):                                               # v10: the pack shots (paid behind, free in front)
        for w in (240, 480, 800, 1200):
            asset_name(f'assets/web/photo/nx-pack-{nb}-{w}.webp')
    # copy every referenced asset
    for path, name in sorted(report['assets']):
        src = os.path.join(ROOT, path)
        if not os.path.exists(src):
            report['warnings'].append(f'missing asset {path}')
            continue
        shutil.copy(src, os.path.join(OUT, 'assets', name))
    # report
    print('shopify/ written')
    for k, v in report['sections'].items():
        print(f"  {k:28s} settings {v['settings']:3d}  blocks {v['blocks']:3d}  types {','.join(v['types']) or '-'}  toggles {','.join(sorted(set(v['toggles']))) or '-'}")
    print(f"  assets: {len(report['assets'])} files, {sum(os.path.getsize(os.path.join(OUT, 'assets', n)) for _, n in report['assets'] if os.path.exists(os.path.join(OUT, 'assets', n))) // 1024} KB (+ css/js)")
    for w in sorted(set(report['warnings'])):
        print('  WARN', w)
    json.dump({'files': sorted(os.path.relpath(os.path.join(dp, f), OUT) for dp, _, fs in os.walk(OUT) for f in fs)},
              open(os.path.join(ROOT, 'shopify-manifest.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
