#!/usr/bin/env python3
"""port_story.py: port the story advertorial (docs/16) to the Shopify theme files. Repo files only: never uploads.

The sales page port (tools/port_shopify.py) rewrites shopify/ from scratch, so run this after it (npm run port:story;
npm run check does). It writes only its own files and adds them to shopify-manifest.json:

  shopify/sections/tcm-story.liquid       the whole story in one section. Every line of copy is a setting whose id is
                                          t_ + 7 hex of its text's SHA-1 (as on the sales page, so a re-port never
                                          moves text edited in the theme editor). Fixed in code, never settings: the
                                          Advertisement label, the honesty chips on the pictures, the red-flag line,
                                          the disclosure, the use line and the label claim (docs/08). Every button
                                          goes to one setting, sales_url. The Welcome Offer cards and the offer line are
                                          drawn from the product's variants (metafields norolax.boxes, free_boxes, deal,
                                          plasters, pack_flag, hide_card; docs/11), so a price is never typed.
  shopify/layout/tcm-story.liquid         a light layout: no store header, cart or sales-page script
  shopify/templates/page.tcm-story.json   assign it to a page, or preview any page with ?view=tcm-story
  shopify/assets/tcm-story.css, .js       fonts + tokens + components + site/story.css, and site/story.js
  shopify/assets/tcm-photo-*, tcm-logo-*, tcm-font-*   what the story uses (same names and files as the sales port)

Only the live version is ported: the founder's story. The doctor version stays a prototype until a real, licensed
doctor signs (docs/14, docs/16). Run: python3 tools/port_story.py"""
import hashlib, html, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'shopify')
sys.argv = sys.argv[:1]                     # the live build: no --on, no --out
sys.path.insert(0, HERE)
import build_sections as B                  # noqa: E402
import build_story as S                     # noqa: E402
from bs4 import BeautifulSoup, NavigableString, Comment, Tag   # noqa: E402
from bs4.formatter import HTMLFormatter   # noqa: E402


class AsWritten(HTMLFormatter):
    """Attributes in the order the section files write them (bs4 sorts them by default), void tags without a slash."""
    def attributes(self, tag):
        return list(tag.attrs.items())

INLINE = {'b', 'strong', 'em', 'i', 's'}
TEXT_TAGS = {'h1', 'h2', 'h3', 'p', 'li', 'figcaption', 'a', 'dt', 'dd'}
WORD = re.compile(r'[A-Za-z]{2}')
CHAPTERS = {'0': 'The lead', '1': 'Chapter 1 · The ache', '2': 'Chapter 2 · The root', '3': 'Chapter 3 · The question',
            '4': 'Chapter 4 · The other way', '5': 'Chapter 5 · The journey', '6': 'Chapter 6 · The mountain',
            '7': 'Chapter 7 · Handed down', '8': 'Chapter 8 · The shift', '9': 'Chapter 9 · Home', 'offer': 'The offer'}
FILES = []                                  # written by this port (for the manifest)
ASSETS = {}                                 # theme asset name -> source path


def asset_name(path):
    """assets/web/photo/x-800.webp -> tcm-photo-x-800.webp (the sales port's names, so both share one file)."""
    p = path.split('assets/', 1)[1]
    for a, b in (('web/photo/', 'photo-'), ('brand/logo/png/', 'logo-'), ('brand/logo/', 'logo-'), ('fonts/', 'font-')):
        if p.startswith(a):
            name = 'tcm-' + b + p[len(a):]
            ASSETS[name] = os.path.join(ROOT, path)
            return name
    raise ValueError(f'no theme name for {path}')


def liquid_url(val):
    if ',' in val or re.search(r'\s\d+w', val):
        return ', '.join(' '.join([("{{ '%s' | asset_url }}" % asset_name(b[0])) if b[0].startswith('assets/') else b[0]] + b[1:])
                         for b in (part.strip().split() for part in val.split(',')))
    v = val.strip()
    return "{{ '%s' | asset_url }}" % asset_name(v) if v.startswith('assets/') else val


class Settings:
    def __init__(self):
        self.list, self.ids = [], {}

    def header(self, text):
        self.list.append({'type': 'header', 'content': text[:50]})

    def add(self, kind, default):
        sid = 't_' + hashlib.sha1(default.encode('utf-8')).hexdigest()[:7]
        if sid not in self.ids:
            label = re.sub(r'<[^>]+>', '', html.unescape(default))
            label = label if len(label) <= 52 else label[:50].rstrip() + '...'
            self.ids[sid] = kind
            self.list.append({'type': kind, 'id': sid, 'label': label, 'default': default})
        assert self.ids[sid] == kind, f'one text, two kinds: {default}'
        return '⟦%s⟧' % sid


def fixed(el):
    """Copy that stays in code: compliance lines, honesty chips, Chinese-only and number-only text."""
    for e in [el] + list(el.parents):
        if isinstance(e, Tag) and (e.has_attr('data-fixed') or 'ph__tag' in (e.get('class') or [])):
            return True
    return False


def only_inline(el):
    return all(t.name in INLINE and not t.attrs or (t.name == 'span' and set(t.attrs) == {'lang'}) for t in el.find_all(True))


def kind_of(el):
    tags = el.find_all(True)
    if not tags:
        return 'textarea' if len(el.get_text()) > 140 else 'text'
    return 'html' if any(t.name not in ('b', 'i', 'em', 'strong') for t in tags) else 'inline_richtext'


def convert(node, st):
    for child in list(node.children):
        if isinstance(child, Comment):
            child.extract()
            continue
        if isinstance(child, Tag):
            if child.name in ('svg', 'script', 'style', 'img') or fixed(child):
                continue
            if child.has_attr('data-chapter'):
                st.header(CHAPTERS.get(child['data-chapter'], 'Story'))
            if child.name == 'footer':
                st.header('The end')
            if child.name in TEXT_TAGS and only_inline(child) and WORD.search(child.get_text()):
                k = kind_of(child)
                inner = re.sub(r'\s+', ' ', child.get_text() if k in ('text', 'textarea') else child.decode_contents()).strip()
                child.clear()
                child.append(NavigableString(st.add(k, inner)))
                continue
            convert(child, st)
    # loose text beside tags: each run of text (and plain inline tags) between other tags is one setting
    run = []
    def flush():
        if not run:
            return
        text = ''.join(str(x) for x in run)
        plain = ''.join(x.get_text() if isinstance(x, Tag) else str(x) for x in run)
        if WORD.search(plain) and not fixed(node):
            lead = plain[:len(plain) - len(plain.lstrip())]
            trail = plain[len(plain.rstrip()):]
            k = 'inline_richtext' if any(isinstance(x, Tag) for x in run) else 'text'
            core = re.sub(r'\s+', ' ', text if k == 'inline_richtext' else plain).strip()
            mark = NavigableString(lead + st.add(k, core) + trail)
            run[0].replace_with(mark)
            for x in run[1:]:
                x.extract()
        run.clear()
    for child in list(node.children):
        if isinstance(child, NavigableString) and not isinstance(child, Comment) and '⟦' not in child:
            run.append(child)
        elif isinstance(child, Tag) and child.name in INLINE and not child.attrs and '⟦' not in child.decode_contents():
            run.append(child)
        else:
            flush()
    flush()


OFFER = """{%- liquid
  assign tcm_p = all_products[section.settings.product_handle]
  assign tcm_multi = false
  if tcm_p.options.size > 1
    assign tcm_multi = true
  endif
  assign tcm_words = 'no,one,two,three,four,five,six,seven,eight,nine,ten' | split: ','
  assign tcm_def = tcm_p.metafields.norolax.default_boxes.value | default: 0
  assign tcm_n = 0
  assign tcm_shown = 0
  assign tcm_max = 0
  assign tcm_first = ''
-%}
{%- capture tcm_cards -%}
{%- for v in tcm_p.variants -%}
  {%- if tcm_multi and v.option1 != tcm_p.variants.first.option1 -%}{%- continue -%}{%- endif -%}
  {%- assign tcm_n = tcm_n | plus: 1 -%}
  {%- if tcm_n == 1 -%}{%- assign tcm_single = v.price -%}{%- endif -%}
  {%- if v.metafields.norolax.hide_card.value == true -%}{%- continue -%}{%- endif -%}
  {%- assign free = v.metafields.norolax.free_boxes.value | default: 0 -%}
  {%- assign deal = v.metafields.norolax.deal.value -%}
  {%- if free < 1 or deal == blank or tcm_shown >= 3 -%}{%- continue -%}{%- endif -%}
  {%- liquid
    assign tcm_shown = tcm_shown | plus: 1
    if tcm_first == ''
      assign tcm_first = deal
    endif
    if free > tcm_max
      assign tcm_max = free
    endif
    assign boxes = v.metafields.norolax.boxes.value | default: tcm_n
    assign plasters = v.metafields.norolax.plasters.value | default: 0
    if plasters == 0
      assign plasters = boxes | times: 10
    endif
    assign was = tcm_single | times: boxes
    assign flag = v.metafields.norolax.pack_flag.value
    assign img = 'nx-pack-' | append: boxes
  -%}
  <li class="pk{% if boxes == tcm_def %} pk--on{% endif %}">
    {%- if tcm_pack_imgs contains img %}<img class="pk__img" src="{{ 'tcm-photo-' | append: img | append: '-480.webp' | asset_url }}" srcset="{{ 'tcm-photo-' | append: img | append: '-240.webp' | asset_url }} 240w, {{ 'tcm-photo-' | append: img | append: '-480.webp' | asset_url }} 480w" sizes="88px" alt="" width="800" height="800" loading="lazy" decoding="async">{% endif -%}
    <div class="pk__tx">
      {%- if flag != blank %}<p class="pk__flag">{{ flag | escape }}</p>{% endif %}
      <p class="pk__deal">{{ deal | escape }}</p>
      <p class="pk__meta">{{ boxes }} book boxes · {{ plasters }} plasters</p>
    </div>
    <p class="pk__price"><span class="pk__now">{{ v.price | money_without_trailing_zeros }}</span>{% if boxes > 1 and was > v.price %}<span class="pk__was">As single boxes <s>{{ was | money_without_trailing_zeros }}</s></span><span class="pk__save">You save {{ was | minus: v.price | money_without_trailing_zeros }}</span>{% endif %}</p>
  </li>
{%- endfor -%}
{%- endcapture -%}
{%- if tcm_shown > 0 -%}
<p class="welcome__line">From {{ tcm_first | escape }}: up to {{ tcm_words[tcm_max] | default: tcm_max }} book boxes free{% if section.settings.gifts_phrase != blank %}, plus {{ section.settings.gifts_phrase | escape }}{% endif %}.</p>
<ul class="packs">{{ tcm_cards }}</ul>
{%- endif -%}"""


def layout(fonts, lead):
    st = B.cfg['story']
    pre = ''
    if lead:
        pre = ('<link rel="preload" as="image" href="%s" imagesrcset="%s" imagesizes="%s" fetchpriority="high">\n'
               % (liquid_url(lead['src']), liquid_url(lead['srcset']), lead['sizes']))
    pre += ''.join("<link rel=\"preload\" as=\"font\" type=\"font/woff2\" href=\"{{ '%s' | asset_url }}\" crossorigin>\n"
                   % asset_name('assets/fonts/' + f) for f in fonts)
    og = asset_name(lead['src'].replace('-800.webp', '-1200.webp')) if lead else ''
    return """{%- comment -%}
  The story advertorial's layout (docs/16): written by tools/port_story.py. No store header, cart or sales-page script:
  the story leads to the sales page through its buttons (the section setting "Where every button goes").
{%- endcomment -%}
<!doctype html>
<html lang="{{ request.locale.iso_code | default: 'en' }}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{{ page_title }}{% unless page_title contains shop.name %} · {{ shop.name }}{% endunless %}</title>
{%- if page_description %}<meta name="description" content="{{ page_description | escape }}">{% endif %}
<meta name="robots" content="%ROBOTS%">
<link rel="canonical" href="{{ canonical_url }}">
<meta name="theme-color" content="#1F3552">
<meta property="og:type" content="article">
<meta property="og:title" content="{{ page_title | escape }}">
<meta property="og:description" content="{{ page_description | escape }}">
<meta property="og:url" content="{{ canonical_url }}">
<meta property="og:image" content="https:{{ '%OG%' | asset_url }}">
<link rel="icon" href="{{ 'tcm-logo-favicon.ico' | asset_url }}">
<link rel="apple-touch-icon" href="{{ 'tcm-logo-norolax-seal-180.png' | asset_url }}">
""".replace('%ROBOTS%', html.escape(st.get('story_robots', 'noindex,follow'), quote=True)).replace('%OG%', og) + pre + """<link rel="stylesheet" href="{{ 'tcm-story.css' | asset_url }}">
<script>document.documentElement.classList.add('js')</script>
{{ content_for_header }}
</head>
<body class="story-page">
{{ content_for_layout }}
<script src="{{ 'tcm-story.js' | asset_url }}" defer></script>
</body>
</html>
"""


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)
    FILES.append(rel)


def main():
    body = S.render_body(B, keep_fixed=True)
    body = re.sub(r'<!-- NX port:offer -->.*?<!-- NX /port:offer -->', '<tcm-offer></tcm-offer>', body, flags=re.S)
    body = re.sub(r'<!--.*?-->\n?', '', body, flags=re.S)
    soup = BeautifulSoup(body, 'html.parser')
    st = Settings()
    st.header('Links')
    st.list.append({'type': 'text', 'id': 'sales_url', 'label': 'Where every button goes (the sales page)',
                    'default': B.cfg['story']['sales_url'],
                    'info': 'A link on this store, for example /products/norolax-contour-patches. The reader\'s ad parameters (utm_ and click ids) are carried along.'})
    st.list.append({'type': 'text', 'id': 'product_handle', 'label': 'Product for the offer cards (its handle)',
                    'default': B.cfg['product']['shopify_handle'],
                    'info': "Prices, deals and the struck single-box price come from this product's variants (metafields norolax.boxes, free_boxes, deal). With no deal variant the cards stay hidden."})
    st.list.append({'type': 'text', 'id': 'gifts_phrase', 'label': 'Gifts in the offer line (real gifts only)',
                    'info': 'For example: a free ebook and a mystery gift on the bigger packs. Leave empty until every gift is real and in stock (config offer.kit, docs/16).'})
    lead = None
    for img in soup.find_all('img'):
        if img.get('fetchpriority') == 'high' and lead is None:
            lead = {'src': img['src'], 'srcset': img.get('srcset', ''), 'sizes': img.get('sizes', '')}
        for a in ('src', 'srcset'):
            if img.has_attr(a):
                img[a] = liquid_url(img[a])
    for a in soup.find_all('a', attrs={'data-cta': True}):
        a['href'] = '⟦sales_url⟧'
    convert(soup, st)
    for t in soup.find_all(attrs={'data-fixed': True}):
        del t['data-fixed']
    out = soup.decode(formatter=AsWritten(void_element_close_prefix=''))
    out = out.replace('<tcm-offer></tcm-offer>', OFFER)
    for k, v in (('viewbox=', 'viewBox='), ('preserveaspectratio=', 'preserveAspectRatio=')):
        out = out.replace(k, v)
    out = out.replace('⟦sales_url⟧', '{{ section.settings.sales_url | escape }}')
    kinds = {s['id']: s['type'] for s in st.list if s.get('id', '').startswith('t_')}
    out = re.sub(r'⟦(t_[0-9a-f]{7})⟧', lambda m: '{{ section.settings.%s%s }}' % (m.group(1), ' | escape' if kinds[m.group(1)] in ('text', 'textarea') else ''), out)
    assert '⟦' not in out, re.findall(r'⟦[^⟧]*⟧', out)[:3]
    packs = sorted({f'nx-pack-{p["n"]}' for p in B.packs if S.photo_exists(f'nx-pack-{p["n"]}')})
    for name in packs:
        for w in (240, 480):
            asset_name(f'assets/web/photo/{name}-{w}.webp')
    prelude = ("{%- comment -%}\n  The story advertorial (docs/16), written by tools/port_story.py from site/story/ (the live build: the founder).\n"
               "  Edit the words in the theme editor; edit the layout in site/story/ and re-port. Fixed in code on purpose: the\n"
               "  Advertisement label, the honesty chips, the red-flag line, the disclosure, the use line and the label claim.\n{%- endcomment -%}\n"
               "{%- assign tcm_pack_imgs = '" + ','.join(packs) + "' | split: ',' -%}\n")
    schema = {'name': 'TCM story', 'tag': 'div', 'class': 'tcm-section tcm-story', 'settings': st.list}
    write('sections/tcm-story.liquid', prelude + out.strip() + '\n\n{% schema %}\n' + json.dumps(schema, ensure_ascii=False, indent=2) + '\n{% endschema %}\n')
    write('layout/tcm-story.liquid', layout(S.font_preloads(B), lead))
    write('templates/page.tcm-story.json', json.dumps({'layout': 'tcm-story', 'sections': {'story': {'type': 'tcm-story', 'settings': {}}},
                                                       'order': ['story']}, indent=2) + '\n')
    css = S.css_text(font_prefix=lambda f: asset_name('assets/fonts/' + f))
    write('assets/tcm-story.css', '/* Generated by tools/port_story.py from assets/fonts/fonts.css, design/tokens.css, design/components.css and site/story.css. */\n' + css + '\n')
    shutil.copy(os.path.join(ROOT, 'site', 'story.js'), os.path.join(OUT, 'assets', 'tcm-story.js'))
    FILES.append('assets/tcm-story.js')
    for extra in ('assets/brand/logo/png/favicon.ico', 'assets/brand/logo/png/norolax-seal-180.png'):
        asset_name(extra)
    missing = []
    for name, src in sorted(ASSETS.items()):
        if not os.path.exists(src):
            missing.append(src)
            continue
        shutil.copy(src, os.path.join(OUT, 'assets', name))
        FILES.append('assets/' + name)
    assert not missing, f'missing assets: {missing}'
    man_path = os.path.join(ROOT, 'shopify-manifest.json')
    man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else {'files': []}
    man['files'] = sorted(set(man.get('files', [])) | set(FILES))
    json.dump(man, open(man_path, 'w'), indent=1)
    n_copy = sum(1 for s in st.list if s.get('id', '').startswith('t_'))
    print(f'shopify story written: sections/tcm-story.liquid ({n_copy} copy settings), layout/tcm-story.liquid, '
          f'templates/page.tcm-story.json, assets/tcm-story.css + .js, {len(ASSETS)} pictures, logos and fonts')


if __name__ == '__main__':
    main()
