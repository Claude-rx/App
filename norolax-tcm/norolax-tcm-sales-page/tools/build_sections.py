#!/usr/bin/env python3
"""build_sections.py: assemble site/sections/*.html into site/index.html.

- Sections are included in filename order (00-header, 01-05-first-screen, 06-problem ... 20-customer-service, 99-footer).
- Steps switched off in config.toggles are skipped entirely (18-reviews -> reviews_wall).
- Real-only blocks inside a step: wrap them in <template data-toggle="name">. The block is unwrapped when
  config.toggles[name] is true and removed from the build when it is false (never hidden with CSS).
  <template data-toggle-off="name"> is the other half of an either/or: kept while the toggle is off (blocks may nest).
  data-toggle="cutoff" follows urgency.cutoff_enabled; data-toggle="offer_end" follows urgency.offer_end_date;
  data-toggle="gifts" follows offer.gifts; data-toggle="scarcity_<mode>" renders only for that scarcity.mode.
- Loops: a small Mustache subset. {{#packs}}...{{/packs}} repeats for each pack, {{#herbs}} / {{#cooling}} for the
  ingredients; {{#key}}...{{/key}} also renders once when a value is truthy, {{^key}}...{{/key}} when it is falsy;
  {{key}} prints an HTML-escaped value from the current item, then from the config (dotted names allowed).
- Then {key} placeholders are replaced from the flattened config (e.g. {product_name}, {guarantee_name}, {price_1}).
- CSS ships as one file, site/page.bundle.css (self-hosted fonts from tools/make_fonts.py + tokens + components + page).
- window.NX_CONFIG (public offer data only: product, currency, default pack, packs) and window.NX_INGREDIENTS are
  injected as JSON for page.js. The full config holds internal notes (needs_confirmation, unconfirmed lines,
  report numbers) and is never shipped to the browser.

Run: python3 tools/build_sections.py            (writes site/index.html)
     python3 tools/build_sections.py --on narrator --out site/preview-founder.html
     python3 tools/build_sections.py --on doctor --out site/preview-doctor.html
                                                  (a review build with a real-only block switched on: never shipped,
                                                   never ported; npm run build:preview)
     python3 tools/build_sections.py --config other.json --out site/other.html
     python3 tools/build_sections.py --page story   (the story advertorial: site/story/*.html -> site/story.html,
                                                  built by tools/build_story.py with this config, the toggles and the
                                                  Mustache subset; the sales page build is untouched. docs/16)"""
import glob, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def first_screen_families():
    """The first family of --font-display and --font-text in design/tokens.css: the headline and body fonts of the
    first screen, preloaded so the hero text never swaps late. Read from the tokens, so a type change needs no edit here."""
    tokens = open(os.path.join(ROOT, 'design', 'tokens.css'), encoding='utf-8').read()
    return [re.search(r'--font-%s:\s*"([^"]+)"' % k, tokens).group(1) for k in ('display', 'text')]
SITE = os.path.join(ROOT, 'site')


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


CFG_PATH = arg('--config', os.path.join(ROOT, 'config', 'page.config.json'))
OUT_PATH = arg('--out', os.path.join(SITE, 'index.html'))
cfg = json.load(open(CFG_PATH, encoding='utf-8'))
PREVIEW_ON = [sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == '--on']
for _name in PREVIEW_ON:                          # review builds only: the port and the live build never see this flag
    assert _name in cfg['toggles'], f'--on {_name}: no such toggle'
    assert os.path.abspath(OUT_PATH) != os.path.join(SITE, 'index.html'), '--on needs its own --out (never site/index.html)'
    cfg['toggles'][_name] = True
ingredients = json.load(open(os.path.join(ROOT, 'config', 'ingredients.json'), encoding='utf-8'))
TOGGLED = {'18-reviews': 'reviews_wall'}
NUMERALS = '一二三四五六七八九十'


# ---------- flattened {placeholders} ----------
flat = {}
def walk(d):
    for k, v in d.items():
        if isinstance(v, dict):
            walk(v)
        elif not isinstance(v, list) and v is not None and not k.startswith('_'):
            flat[k] = str(v)
walk(cfg)
for i, pk in enumerate(cfg['offer']['packs'], 1):
    flat[f'price_{i}'] = pk['price']
    flat[f'per_day_{i}'] = pk['per_day']
    flat[f'per_day_value_{i}'] = re.sub(r'\s*a day$', '', pk['per_day'])   # "$3.45" for copy that already says "a day"
    if pk.get('compare_at'):
        flat[f'compare_{i}'] = pk['compare_at']
if not cfg['urgency'].get('cutoff_enabled'):
    flat['urgency_cutoff_line'] = ''
if not cfg['urgency'].get('offer_end_date'):
    flat['offer_end_line'] = ''
sel = next(p for p in cfg['offer']['packs'] if p['id'] == cfg['offer']['default_pack'])
flat['selected_price'] = sel['price']
flat['selected_title'] = None  # filled below


# ---------- loop data ----------
def money(s):
    return float(re.sub(r'[^\d.]', '', s)) if s else 0.0


def fmt_money(v):
    return f"${v:,.0f}" if abs(v - round(v)) < 0.005 else f"${v:,.2f}"


def kit_on():
    """v8: the free Welcome Kit shows in sample builds, and live only once toggles.welcome_kit is on (real gifts, real values)."""
    return bool(cfg['toggles'].get('welcome_kit') or cfg['toggles'].get('sample'))


def pack_view(i, pk):
    # v6: a pack can say how many boxes it holds and how many of them are free (Buy 1, get 1 free); older configs
    # only had the leading number of the id ("2-box")
    n = int(pk.get('boxes') or re.match(r'\d+', pk['id']).group(0))
    title = f"{n} book box" + ('es' if n > 1 else '')
    free = int(pk.get('free_boxes') or 0)
    img = pk.get('image') or f'nx-bundle-{min(max(n, 1), 6)}'
    save = money(pk.get('compare_at')) - money(pk['price']) if pk.get('compare_at') else 0
    pct = round(save * 100 / money(pk['compare_at'])) if save > 0 else 0
    # v8: with the Welcome Kit on, the largest pack's flag can say what is true then ("Most gifts"), else its own flag
    flag = pk.get('kit_flag') if pk.get('kit_flag') and kit_on() else pk.get('flag')
    plasters = int(pk.get('plasters') or n * 10)
    # v10 · the gift meter's stop for this pack: "2 free + 1 gift" (the gifts this many boxes unlock)
    k = len([g for g in (cfg['offer'].get('kit') or {}).get('gifts', []) if n >= int(g['unlock_boxes'])])
    kit_get = (f"{free} free" if free else 'no box free') + (f" + {k} gift{'s' if k > 1 else ''}" if k else '')
    return dict(pk, idx=i, n=n, title=title, checked=pk['id'] == cfg['offer']['default_pack'], flag=flag or '', kit_get=kit_get,
                meta=f"{title} · {plasters} plasters",
                pct=f'{pct}%' if pct else '', has_pct=pct > 0,
                has_compare=bool(pk.get('compare_at')), has_flag=bool(flag),
                has_deal=bool(pk.get('deal')), has_free=free > 0,
                free_label=f"+{free} free", img=img,
                img_alt=f"{n} Norolax book box{'es' if n > 1 else ''} on a walnut table",
                has_save=save > 0, saving=fmt_money(save) if save > 0 else '')


packs = [pack_view(i, p) for i, p in enumerate(cfg['offer']['packs'], 1)]
flat['selected_title'] = next(p['title'] for p in packs if p['checked'])
_selp = next(p for p in packs if p['checked'])
flat['default_img'] = _selp['img']
flat['default_img_alt'] = _selp['img_alt']
flat['selected_was'] = _selp.get('compare_at') or ''
flat['selected_save'] = _selp['saving']
_WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six']
_free = [p for p in packs if p.get('free_boxes')]
flat['first_deal'] = _free[0]['deal'] if _free else ''      # the announcement bar: "Buy 1, Get 1 Free"
flat['selected_pct'] = _selp['pct']
flat['free_boxes_line'] = (f"Up to {_WORDS[max(int(p['free_boxes']) for p in _free)]} book boxes free: " +
                           ', '.join(f"{_WORDS[int(p['free_boxes'])]} with {p['deal'].split(',')[0]}" for p in _free)) if _free else ''


def ing_view(i, it, group_index):
    meaning = it['meaning']
    active = it['us_label_role'] == 'active'
    return dict(it, num=NUMERALS[group_index] if group_index < len(NUMERALS) else str(group_index + 1),
                no=f'{group_index + 1:02d}', active=active,
                meaning_line=('Active ingredient, ' + meaning[0].lower() + meaning[1:]) if active else meaning,
                img480=f"assets/web/photo/{it['photo']}-480.webp",   # v4: still-life photos (assets/photo/photos.json)
                img240=f"assets/web/photo/{it['photo']}-240.webp",
                # v10 (Zed: "more images in the Chinese traditional medicine style"): each herb's painted plate (pt-*),
                # the dried herb as a small round photo on it. The cooling three keep their photo.
                plate480=f"assets/web/photo/{it['plate']}-480.webp" if it.get('plate') else '',
                plate800=f"assets/web/photo/{it['plate']}-800.webp" if it.get('plate') else '')

herbs = [ing_view(i, it, n) for n, (i, it) in enumerate([(i, it) for i, it in enumerate(ingredients) if it['group'] == 'herb'])]
cooling = [ing_view(i, it, n) for n, (i, it) in enumerate([(i, it) for i, it in enumerate(ingredients) if it['group'] == 'cooling'])]
# patch styles (Shopify option 1): a switch above the pack cards when there is more than one
styles = [dict(st, checked=st['id'] == cfg['offer'].get('default_style')) for st in cfg['offer'].get('styles', [])]
# v8 · the free Welcome Kit (offer.kit): one tile per gift, unlocked by the chosen pack's box count (page.js); the
# totals ("worth up to $97", "3 free gifts worth $72") are computed here for the first paint and by page.js after
# v10 (Zed: "if he buys the second offer, a gift like an ebook; the last offer, the ebook plus the mystery gift"): the
# gifts unlock by box count, shown as a meter that fills as the pack grows; the line under it says what this pack
# unlocks and what the next one adds. A gift has a "worth" value only once it is real (value null: the tile says Free).
# page.js says the same after every change of pack, with the same words (kit_line).
kit_gifts = [dict(g, unlock=int(g['unlock_boxes']), value=g.get('value') or '', call=g.get('call') or g['name'],
                  lock='' if _selp['n'] >= int(g['unlock_boxes']) else f"Unlocks at {int(g['unlock_boxes'])} boxes")
             for g in (cfg['offer'].get('kit') or {}).get('gifts', [])]
def and_list(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1] if xs else ''
def kit_line(boxes):
    mine = [g['call'] for g in kit_gifts if boxes >= g['unlock']]
    nxt = sorted((g for g in kit_gifts if boxes < g['unlock']), key=lambda g: g['unlock'])
    if not kit_gifts:
        return ''
    if not mine:
        return f"Choose {nxt[0]['unlock']} boxes to unlock {nxt[0]['call']}."
    if nxt:
        return f"You unlocked {and_list(mine)}. Choose {nxt[0]['unlock']} boxes to add {nxt[0]['call']}."
    return f"You unlocked {and_list(mine)}."
_vals = [g for g in kit_gifts if g['value']]
flat['kit_worth'] = (fmt_money(sum(money(g['value']) for g in _vals)) if _vals else '')
flat['kit_now'] = and_list([g['call'] for g in kit_gifts if _selp['n'] >= g['unlock']])
flat['kit_sum'] = kit_line(_selp['n'])
flat['kit_count'] = str(len(kit_gifts) or 1)
_stops = [p['n'] for p in packs]
flat['kit_fill'] = f"{_stops.index(_selp['n']) / (len(_stops) - 1):.3g}" if len(_stops) > 1 else '1'
flat['kit_stops'] = str(len(_stops))
for p in packs:
    p['kit_on'] = p['n'] <= _selp['n']
ctx_root = dict(cfg, packs=packs, herbs=herbs, cooling=cooling, ingredients=ingredients, flat=flat, kit_gifts=kit_gifts,
                styles=styles, has_styles=len(styles) > 1, kit_values=bool(_vals), kit_now_on=bool(flat['kit_now']))
public_cfg = {
    'product_name': cfg['product']['product_name'],
    'shopify_handle': cfg['product']['shopify_handle'],
    'currency': cfg['offer']['currency'],
    'default_pack': cfg['offer']['default_pack'],
    'packs': [{'id': p['id'], 'title': p['title'], 'price': p['price'], 'plasters': p['plasters'], 'boxes': p['n'],
               'deal': p.get('deal'), 'img': p['img']} for p in packs],
    'default_style': cfg['offer'].get('default_style'),
    'styles': [{'id': st['id'], 'name': st['name']} for st in styles],
}


# ---------- toggles ----------
def toggle_on(name):
    if name == 'cutoff':
        return bool(cfg['urgency'].get('cutoff_enabled'))
    if name == 'offer_end':
        return bool(cfg['urgency'].get('offer_end_date'))
    if name == 'free_boxes':
        return bool(flat.get('free_boxes_line'))
    if name == 'gifts':
        return bool(cfg['offer'].get('gifts'))
    if name == 'welcome_kit':                     # v8: the free Welcome Kit shows in sample builds, live once it is real
        return kit_on()
    if name.startswith('scarcity_'):
        return cfg['scarcity'].get('mode') == name[len('scarcity_'):]
    if name.startswith('verify'):
        return False                              # [VERIFY] lines stay off until Zed confirms
    return bool(cfg['toggles'].get(name, False))


# innermost first (the body holds no other <template>), so blocks can nest: data-toggle="x" keeps its body when x is on,
# data-toggle-off="x" keeps it when x is off (the other half of an either/or, for example 8f: the doctor or the founder)
TEMPLATE_RE = re.compile(r'<template data-toggle(-off)?="([a-z_0-9]+)">((?:(?!<template).)*?)</template>', re.S)
def apply_toggles(text):
    while True:
        new = TEMPLATE_RE.sub(lambda m: m.group(3) if toggle_on(m.group(2)) != bool(m.group(1)) else '', text)
        if new == text:
            return text
        text = new


# ---------- mustache subset ----------
def lookup(stack, name):
    if name == '.':
        top = stack[-1]
        return top['.'] if isinstance(top, dict) and '.' in top else top
    for scope in reversed(stack):
        cur, ok = scope, True
        for part in name.split('.'):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                ok = False
                break
        if ok:
            return cur
    return None


SECTION_RE = re.compile(r'\{\{([#^])([\w.]+)\}\}(.*?)\{\{/\2\}\}', re.S)
VAR_RE = re.compile(r'\{\{\{?([\w.]+)\}?\}\}')
def render(text, stack):
    def sec(m):
        kind, name, inner = m.groups()
        val = lookup(stack, name)
        if kind == '^':
            return render(inner, stack) if not val else ''
        if isinstance(val, list):
            return ''.join(render(inner, stack + [item if isinstance(item, dict) else {'.': item}]) for item in val)
        if val:
            return render(inner, stack + [val] if isinstance(val, dict) else stack)
        return ''
    text = SECTION_RE.sub(sec, text)

    def var(m):
        raw = m.group(0).startswith('{{{')
        val = lookup(stack, m.group(1))
        if val is None:
            return m.group(0)
        if isinstance(val, bool):
            val = 'true' if val else ''
        return str(val) if raw else html.escape(str(val), quote=True)
    return VAR_RE.sub(var, text)


def main():
    # ---------- assets: site/assets -> ../assets, site/design -> ../design ----------
    for name in ('assets', 'design'):
        link = os.path.join(SITE, name)
        if not os.path.exists(link):
            try:
                os.symlink(os.path.join('..', name), link)
            except OSError:
                import shutil; shutil.copytree(os.path.join(ROOT, name), link)


    # ---------- assemble ----------
    parts = []
    for f in sorted(glob.glob(os.path.join(SITE, 'sections', '*.html'))):
        name = os.path.basename(f)[:-5]
        if name in TOGGLED and not cfg['toggles'].get(TOGGLED[name], False):
            print('skip', name, '(toggle', TOGGLED[name] + ' is off)')
            continue
        parts.append(open(f, encoding='utf-8').read())
    body = '\n'.join(parts)
    body = apply_toggles(body)
    body = render(body, [ctx_root])
    body = re.sub(r'\{([a-z_0-9]+)\}', lambda m: flat.get(m.group(1)) if flat.get(m.group(1)) is not None else m.group(0), body)
    body = re.sub(r'<!--(?!\s*NX).*?-->\n?', '', body, flags=re.S)           # strip authoring comments
    # v10: no indentation or blank lines in the shipped page (about 8 KB of the first-screen budget). The sections keep
    # theirs. The page has no <pre> or pre-wrap text, so only source whitespace goes, never a rendered space.
    body = re.sub(r'\n[ \t]+', '\n', body)
    body = re.sub(r'\n{2,}', '\n', body)

    # ---------- CSS: one bundle (self-hosted fonts + tokens + components + page), no Google Fonts @import chain ----------
    IMPORT_RE = re.compile(r'@import\s+url\((["\']?).*?\1\)\s*;', re.S)
    def minify_css(css):
        """Drop the spaces CSS does not need around { } ; , : and > outside quoted strings and url(), and the last ;
        of a block. Spaces between words (descendant selectors, shorthand values) are kept."""
        out, i, n = [], 0, len(css)
        seg = []
        def flush():
            t = ''.join(seg)
            t = re.sub(r'\s+', ' ', t)
            t = re.sub(r'\s*([{};,>])\s*', r'\1', t)
            t = re.sub(r':\s+', ':', t)          # "color: red" and "(min-width: 768px)"; never touches "a :hover" (no space after)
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
    def css_bundle():
        """site/page.bundle.css = assets/fonts/fonts.css + design/tokens.css + design/components.css + site/page.css.
        The design files stay the source of truth; only their Google Fonts @import lines are dropped, because
        tools/make_fonts.py self-hosts the same families as subset WOFF2 (one request instead of a blocking chain)."""
        fonts_path = os.path.join(ROOT, 'assets', 'fonts', 'fonts.css')
        read = lambda *pp: open(os.path.join(ROOT, *pp), encoding='utf-8').read()
        parts = ['/* Generated by tools/build_sections.py from assets/fonts/fonts.css, design/tokens.css, design/components.css '
                 'and site/page.css. Edit those, then rebuild. */']
        preload = []
        if os.path.exists(fonts_path):
            parts.append(read('assets', 'fonts', 'fonts.css').replace("url('nx-", "url('assets/fonts/nx-"))
            faces = json.load(open(os.path.join(ROOT, 'assets', 'fonts', 'fonts.json'), encoding='utf-8'))['faces']
            for fam in first_screen_families():          # headline and body: the first-screen fonts
                f = next((x for x in faces if x['family'] == fam and x['style'] == 'normal' and x['subset'] == 'latin'), None)
                if f and f['file'] not in preload:
                    preload.append(f['file'])
            google = ''
        else:
            print('note: assets/fonts/fonts.css missing (run tools/make_fonts.py); falling back to Google Fonts')
            google = IMPORT_RE.search(read('design', 'tokens.css')).group(0)
            parts.append(google)
        parts += [IMPORT_RE.sub('', read('design', 'tokens.css')), IMPORT_RE.sub('', read('design', 'components.css')), read('site', 'page.css')]
        # v8: the bundle ships without comments, indentation or blank lines (about 22 KB of the first-screen budget);
        # the sources keep them. Only /* */ comments and whitespace at line edges are touched, never a value.
        head, body = parts[0], '\n'.join(parts[1:])
        body = re.sub(r'/\*.*?\*/', '', body, flags=re.S)
        body = '\n'.join(ln.strip() for ln in body.splitlines() if ln.strip())
        body = minify_css(body)
        open(os.path.join(SITE, 'page.bundle.css'), 'w', encoding='utf-8').write(head + '\n' + body + '\n')
        # v10: the SAMPLE-only styles (site/samples.css) ship apart, linked only by builds with toggles.sample on, so the
        # live page never downloads them (about 15 KB of its first screen). Same minifying as the bundle.
        smp = re.sub(r'/\*.*?\*/', '', read('site', 'samples.css'), flags=re.S)
        smp = minify_css('\n'.join(ln.strip() for ln in smp.splitlines() if ln.strip()))
        open(os.path.join(SITE, 'samples.bundle.css'), 'w', encoding='utf-8').write(
            '/* Generated by tools/build_sections.py from site/samples.css: SAMPLE-only styles, never on the live page. */\n' + smp + '\n')
        return ''.join(f'<link rel="preload" as="font" type="font/woff2" href="assets/fonts/{f}" crossorigin>\n' for f in preload)

    font_preloads = css_bundle()

    def hero_preload_tag():
        """Preload the first-screen image (#gal-img) with its own src, srcset and sizes, so the preload can never
        point at a different photo than the one the page shows."""
        tag = re.search(r'<img [^>]*id="gal-img"[^>]*>', body)
        if not tag:
            return ''
        attr = lambda a: (re.search(r'\s%s="([^"]*)"' % a, tag.group(0)) or [None, ''])[1]
        return (f'<link rel="preload" as="image" href="{attr("src")}" imagesrcset="{attr("srcset")}" '
                f'imagesizes="{attr("sizes")}" fetchpriority="high">\n')
    hero_preload = hero_preload_tag()
    seo = cfg['seo']
    samples_css = '\n<link rel="stylesheet" href="samples.bundle.css">' if cfg['toggles'].get('sample') else ''
    head = f'''<!doctype html>
    <html lang="en">
    <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <title>{html.escape(seo['title'])}</title>
    <meta name="description" content="{html.escape(seo['description'], quote=True)}">
    <meta name="robots" content="{seo.get('robots', 'index,follow')}">
    <meta name="theme-color" content="#1F3552">
    <meta property="og:type" content="product">
    <meta property="og:title" content="{html.escape(seo['title'], quote=True)}">
    <meta property="og:description" content="{html.escape(seo['description'], quote=True)}">
    <meta property="og:image" content="assets/web/photo/nx-still-duo-1200.webp">
    <link rel="icon" href="assets/brand/logo/png/favicon.ico">
    <link rel="apple-touch-icon" href="assets/brand/logo/png/norolax-seal-180.png">
    {hero_preload}{font_preloads}<link rel="stylesheet" href="page.bundle.css">{samples_css}
    <script>document.documentElement.classList.add('js');window.NX_CONFIG={json.dumps(public_cfg, ensure_ascii=False)};window.NX_INGREDIENTS={json.dumps(ingredients, ensure_ascii=False)};</script>
    </head>
    <body>
    '''
    out = head + body + '\n<script src="page.js" defer></script>\n</body>\n</html>\n'
    open(OUT_PATH, 'w', encoding='utf-8').write(out)
    left = sorted(set(re.findall(r'\{\{?[#^/]?[a-z_0-9.]+\}?\}', body)))
    print('wrote', os.path.relpath(OUT_PATH, ROOT), len(out), 'bytes', '| unresolved:', left or 'none')


PAGE = arg('--page', 'sales')    # 'story': the advertorial prelander (docs/16), assembled by tools/build_story.py


if __name__ == '__main__':
    if PAGE == 'story':
        import build_story
        build_story.main(sys.modules[__name__])
    else:
        main()
