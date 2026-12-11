#!/usr/bin/env python3
"""build_story.py: the story advertorial (the prelander, docs/16). site/story/*.html -> site/story.html.

Ads land on the story; the story tells the whole journey in nine short chapters and every button goes to the sales
page (config story.sales_url). It is built through build_sections.py, so both pages read the same config, toggles,
Mustache subset and {placeholders}, and the sales page build stays exactly as it was:

    python3 tools/build_sections.py --page story                                     site/story.html (the founder)
    python3 tools/build_sections.py --page story --on doctor --out site/story-preview-doctor.html
                                                                                     the doctor SAMPLE (never ported)

What the story adds to the sales-page build (all of it lives here, none of it in build_sections.py):
- <template data-photo="name"> keeps its body once assets/web/photo/name-800.webp exists (pictures still being made);
  until then an NX TODO comment marks the slot. "a|b" keeps it when either exists. <template data-photo-off="name">
  is the other half: kept while the picture is missing (a fallback). They nest with data-toggle templates.
- <img data-photo-src="name" sizes="..." alt="..."> (other attributes may come first) becomes a full responsive tag: src, a srcset of the widths that
  exist (480 to 1600), width and height read from the WebP file, lazy loading (data-eager: the lead picture).
- The offer reads config offer with the sales page's own pack_view; the prose ("from Buy 1, Get 1 Free, up to three
  boxes free") is computed here, so it stays true whatever the packs are. Gifts are named only while the kit is live
  (toggles.welcome_kit) or in a sample build, exactly as on the sales page.
- CSS ships as site/story.bundle.css (fonts + tokens + components + site/story.css), JS as site/story.js.
"""
import glob, html, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.join(ROOT, 'site')
STORY = os.path.join(SITE, 'story')
PHOTO = os.path.join(ROOT, 'assets', 'web', 'photo')
WIDTHS = (240, 480, 800, 1200, 1600)
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


# ---------------------------------------------------------------- pictures
def photo_exists(name):
    return os.path.exists(os.path.join(PHOTO, f'{name}-800.webp'))


def webp_size(path):
    """Width and height of a WebP file from its header (VP8, VP8L or VP8X), stdlib only."""
    b = open(path, 'rb').read(30)
    assert b[:4] == b'RIFF' and b[8:12] == b'WEBP', f'{path}: not a WebP file'
    kind = b[12:16]
    if kind == b'VP8 ':
        w, h = struct.unpack('<HH', b[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if kind == b'VP8L':
        bits = int.from_bytes(b[21:25], 'little')
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if kind == b'VP8X':
        return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    raise ValueError(f'{path}: unknown WebP chunk {kind!r}')


PHOTO_RE = re.compile(r'<template data-photo(-off)?="([a-z0-9|-]+)">((?:(?!<template).)*?)</template>', re.S)


def apply_photos(text):
    def sub(m):
        off, names, inner = m.group(1), m.group(2).split('|'), m.group(3)
        have = any(photo_exists(n) for n in names)
        if off:
            return '' if have else inner
        if have:
            return inner
        return (f'<!-- NX TODO picture: {" or ".join(names)} (assets/web/photo/{names[0]}-800.webp is not there yet; '
                f'the build puts it here once it is) -->')
    return PHOTO_RE.sub(sub, text)


def resolve(text, B):
    """Toggles and picture slots, innermost first, until nothing changes (they may nest either way)."""
    while True:
        new = B.apply_toggles(apply_photos(text))
        if new == text:
            return text
        text = new


IMG_RE = re.compile(r'<img((?: [a-z-]+(?:="[^"]*")?)*?) data-photo-src="([a-z0-9-]+)"([^>]*?)\s*/?>')


def expand_imgs(text):
    def sub(m):
        pre, name, rest = m.group(1), m.group(2), m.group(3)
        have = [w for w in WIDTHS if os.path.exists(os.path.join(PHOTO, f'{name}-{w}.webp'))]
        assert 800 in have, f'picture {name}: assets/web/photo/{name}-800.webp is missing (wrap it in <template data-photo>)'
        w, h = webp_size(os.path.join(PHOTO, f'{name}-800.webp'))
        eager = ' data-eager' in rest
        rest = rest.replace(' data-eager', '')
        if ' sizes=' not in rest:
            rest = ' sizes="(min-width: 768px) 680px, 100vw"' + rest
        srcset = ', '.join(f'assets/web/photo/{name}-{x}.webp {x}w' for x in have)
        load = ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'
        return (f'<img{pre} src="assets/web/photo/{name}-800.webp" srcset="{srcset}"{rest} width="{w}" height="{h}"{load}>')
    return IMG_RE.sub(sub, text)


# ---------------------------------------------------------------- the offer, from config
def and_list(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1] if xs else ''


def article(s):
    return ('an ' if s[:1].lower() in 'aeiou' else 'a ') + s


def story_view(B):
    cfg = B.cfg
    kit = B.kit_on()
    gifts = [g for g in (cfg['offer'].get('kit') or {}).get('gifts', [])] if kit else []
    packs = []
    for p in B.packs:
        mine = [g for g in gifts if p['n'] >= int(g['unlock_boxes'])]
        packs.append(dict(p, gift_line=('Plus ' + and_list([g['call'] for g in mine])) if mine else '',
                          has_gifts=bool(mine), boxes_line=f"{p['n']} book boxes · {p['plasters']} plasters"))
    deals = [p for p in packs if p.get('free_boxes')]
    max_free = max((int(p['free_boxes']) for p in deals), default=0)
    smallest = min((p['n'] for p in packs), default=0)
    gift_names = and_list([article(g['short'].lower()) for g in gifts])
    later = gifts and min(int(g['unlock_boxes']) for g in gifts) > smallest
    offer_line = ''
    if deals:
        offer_line = f"From {deals[0]['deal']}: up to {WORDS[max_free] if max_free < len(WORDS) else max_free} book boxes free"
        if gift_names:
            offer_line += f", plus {gift_names}" + (' on the bigger packs' if later else '')
        offer_line += '.'
    default = next(p for p in packs if p['checked'])
    return dict(sales_url=cfg['story']['sales_url'], packs=packs, offer_line=offer_line, has_offer=bool(deals),
                first_deal=deals[0]['deal'] if deals else '', default_img=default['img'], kit=kit)


# ---------------------------------------------------------------- CSS bundle (same rules as the sales page bundle)
IMPORT_RE = re.compile(r'@import\s+url\((["\']?).*?\1\)\s*;', re.S)


def minify_css(css):
    """The sales page's minifier (build_sections.py): drop the spaces CSS does not need around { } ; , : and >
    outside quoted strings and url(), and the last ; of a block."""
    out, i, n = [], 0, len(css)
    seg = []
    def flush():
        t = ''.join(seg)
        t = re.sub(r'\s+', ' ', t)
        t = re.sub(r'\s*([{};,>])\s*', r'\1', t)
        t = re.sub(r':\s+', ':', t)
        t = t.replace(';}', '}')
        out.append(t); seg.clear()
    while i < n:
        c = css[i]
        if c in '"\'':
            flush(); j = i + 1
            while j < n and css[j] != c:
                j += 2 if css[j] == '\\' else 1
            out.append(css[i:j + 1]); i = j + 1; continue
        if css.startswith('url(', i):
            flush(); j = css.index(')', i); out.append(css[i:j + 1]); i = j + 1; continue
        seg.append(c); i += 1
    flush()
    return ''.join(out)


def css_text(font_prefix="assets/fonts/"):
    """fonts.css + tokens.css + components.css + site/story.css, comment-free and minified. font_prefix is where the
    font files live (the Shopify port passes its own)."""
    read = lambda *pp: open(os.path.join(ROOT, *pp), encoding='utf-8').read()
    fonts = read('assets', 'fonts', 'fonts.css')
    if callable(font_prefix):
        fonts = re.sub(r"url\('(nx-[^']+)'\)", lambda m: f"url('{font_prefix(m.group(1))}')", fonts)
    else:
        fonts = fonts.replace("url('nx-", f"url('{font_prefix}nx-")
    body = '\n'.join([fonts, IMPORT_RE.sub('', read('design', 'tokens.css')), IMPORT_RE.sub('', read('design', 'components.css')),
                      read('site', 'story.css')])
    body = re.sub(r'/\*.*?\*/', '', body, flags=re.S)
    body = '\n'.join(ln.strip() for ln in body.splitlines() if ln.strip())
    return minify_css(body)


def font_preloads(B):
    faces = json.load(open(os.path.join(ROOT, 'assets', 'fonts', 'fonts.json'), encoding='utf-8'))['faces']
    out = []
    for fam in B.first_screen_families():
        f = next((x for x in faces if x['family'] == fam and x['style'] == 'normal' and x['subset'] == 'latin'), None)
        if f and f['file'] not in out:
            out.append(f['file'])
    return out


# ---------------------------------------------------------------- assemble
def render_body(B, keep_fixed=False):
    """The story's <body> content, fully rendered (used by the build and by tools/port_story.py, which keeps the
    data-fixed marks: those lines stay in code, never in theme-editor settings)."""
    sv = story_view(B)
    parts = [open(f, encoding='utf-8').read() for f in sorted(glob.glob(os.path.join(STORY, '*.html')))]
    assert parts, 'site/story/ holds no sections'
    body = '\n'.join(parts)
    body = resolve(body, B)
    body = B.render(body, [dict(B.ctx_root, sv=sv)])
    flat = dict(B.flat, sales_url=sv['sales_url'], story_offer_line=sv['offer_line'], story_default_img=sv['default_img'])
    body = re.sub(r'\{([a-z_0-9]+)\}', lambda m: flat.get(m.group(1)) if flat.get(m.group(1)) is not None else m.group(0), body)
    body = resolve(body, B)
    body = expand_imgs(body)
    assert 'data-photo-src' not in body, 'an <img data-photo-src> was not expanded'
    body = re.sub(r'<!--(?!\s*NX).*?-->\n?', '', body, flags=re.S)
    if not keep_fixed:
        body = body.replace(' data-fixed', '')
    return body


def main(B):
    out_path = B.arg('--out', os.path.join(SITE, 'story.html'))
    if B.PREVIEW_ON:
        assert os.path.abspath(out_path) != os.path.join(SITE, 'story.html'), '--on needs its own --out (never site/story.html)'
    for name in ('assets', 'design'):
        link = os.path.join(SITE, name)
        if not os.path.exists(link):
            os.symlink(os.path.join('..', name), link)
    body = render_body(B)
    head_css = ('/* Generated by tools/build_story.py from assets/fonts/fonts.css, design/tokens.css, design/components.css '
                'and site/story.css. Edit those, then rebuild. */')
    open(os.path.join(SITE, 'story.bundle.css'), 'w', encoding='utf-8').write(head_css + '\n' + css_text() + '\n')
    lead = re.search(r'<img [^>]*fetchpriority="high"[^>]*>', body)
    attr = lambda a: (re.search(r'\s%s="([^"]*)"' % a, lead.group(0)) or [None, ''])[1] if lead else ''
    preload = (f'<link rel="preload" as="image" href="{attr("src")}" imagesrcset="{attr("srcset")}" '
               f'imagesizes="{attr("sizes")}" fetchpriority="high">\n') if lead else ''
    preload += ''.join(f'<link rel="preload" as="font" type="font/woff2" href="assets/fonts/{f}" crossorigin>\n' for f in font_preloads(B))
    st = B.cfg['story']
    og = attr('src').replace('-800.webp', '-1200.webp') if lead else ''
    head = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(st['story_title'])}</title>
<meta name="description" content="{html.escape(st['story_description'], quote=True)}">
<meta name="robots" content="{html.escape(st.get('story_robots', 'noindex,follow'), quote=True)}">
<meta name="theme-color" content="#1F3552">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(st['story_title'], quote=True)}">
<meta property="og:description" content="{html.escape(st['story_description'], quote=True)}">
<meta property="og:image" content="{og}">
<link rel="icon" href="assets/brand/logo/png/favicon.ico">
<link rel="apple-touch-icon" href="assets/brand/logo/png/norolax-seal-180.png">
{preload}<link rel="stylesheet" href="story.bundle.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="story-page">
'''
    out = head + body + '\n<script src="story.js" defer></script>\n</body>\n</html>\n'
    open(out_path, 'w', encoding='utf-8').write(out)
    left = sorted(set(re.findall(r'\{\{?[#^/]?[a-z_0-9.]+\}?\}', body)))
    todo = re.findall(r'<!-- NX TODO picture: ([^ ]+)', body)
    print('wrote', os.path.relpath(out_path, ROOT), len(out), 'bytes', '| unresolved:', left or 'none',
          '| pictures still to come:', ', '.join(todo) or 'none')


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    import build_sections
    main(build_sections)
