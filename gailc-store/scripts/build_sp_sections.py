#!/usr/bin/env python3
"""Write the sales-page section files (sections 06 to 20 of the fixed 20-section structure).

  python3 scripts/build_sp_sections.py

One generator so the shared settings (picture, background, icon list, section number) stay identical in every file.
Sections 01 to 05 live in sections/gailc-pdp.liquid, 18 in gailc-reviews.liquid, 19 in gailc-faq.liquid.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "theme" / "sections"

ICONS = ["check-circle", "shield-check", "flask", "droplets", "droplet", "leaf", "wind", "sun", "home", "heart", "smile", "paw", "dog",
         "cat", "bone", "spray", "refill", "recycle", "clock", "timer", "calendar", "truck", "returns", "package-check", "mail", "chat",
         "phone", "award", "eye", "sparkles", "hand", "ban", "info", "alert", "bath", "layers", "ruler", "cookie", "lock"]
ICON_OPTS = [{"value": i, "label": i.replace("-", " ").capitalize()} for i in ICONS]
SURFACES = [{"value": "page", "label": "Warm white"}, {"value": "soft", "label": "Cream"}, {"value": "card", "label": "White"},
            {"value": "dark", "label": "Ink"}]


def base(sp, heading, surface="page"):
    return [
        {"type": "text", "id": "sp", "label": "Sales-page section number", "default": sp},
        {"type": "text", "id": "eyebrow", "label": "Eyebrow"},
        {"type": "text", "id": "heading", "label": "Heading", "default": heading},
        {"type": "textarea", "id": "lead", "label": "Lead paragraph"},
        {"type": "select", "id": "surface", "label": "Background", "default": surface, "options": SURFACES},
    ]


MEDIA = [
    {"type": "header", "content": "Picture"},
    {"type": "image_picker", "id": "image", "label": "Image"},
    {"type": "range", "id": "photo", "label": "Or product photo number", "min": 0, "max": 12, "step": 1, "default": 0,
     "info": "0 = none. 1 = the first product photo."},
    {"type": "text", "id": "asset", "label": "Or a theme asset file name"},
    {"type": "text", "id": "alt", "label": "Image description (alt text)"},
    {"type": "text", "id": "caption", "label": "Caption"},
    {"type": "checkbox", "id": "dramatization", "label": "Label as Dramatization (AI-made or staged scene)", "default": False},
    {"type": "text", "id": "image_todo", "label": "Image still needed (shows on preview only)"},
    {"type": "checkbox", "id": "media_right", "label": "Picture on the right", "default": True},
    {"type": "select", "id": "ratio", "label": "Image shape", "default": "1 / 1",
     "options": [{"value": "1 / 1", "label": "Square"}, {"value": "4 / 5", "label": "Portrait 4:5"}, {"value": "5 / 4", "label": "Landscape 5:4"}, {"value": "auto", "label": "Natural shape of the picture"}]},
]
CTA = [
    {"type": "header", "content": "Button"},
    {"type": "text", "id": "cta_label", "label": "Button label", "info": "Blank: no button. The button jumps to the buy box."},
]

OPEN = ('{%- assign s = section.settings -%}\n'
        '<section class="g-section g-sp {% if s.surface == \'dark\' %}g-on-dark{% else %}g-surface-{{ s.surface }}{% endif %}" '
        'data-g-sp="{{ s.sp }}" aria-labelledby="sp-{{ section.id }}">\n  <div class="g-container">\n')
CLOSE = '  </div>\n</section>\n'
BTN = ('{%- if s.cta_label != blank -%}<p class="g-sp__cta"><a class="g-btn {% if s.surface == \'dark\' %}g-btn--primary{% else %}g-btn--ink{% endif %} g-btn--lg" '
       'href="#buy">{{ s.cta_label | escape }}</a></p>{%- endif -%}')
TODO = '{%- if s.todo != blank -%}<p>{% render \'gailc-todo\', kind: s.todo_kind, text: s.todo %}</p>{%- endif -%}'
TODO_SET = [
    {"type": "header", "content": "Open point (preview only)"},
    {"type": "select", "id": "todo_kind", "label": "Kind", "default": "CONFIRM",
     "options": [{"value": k, "label": k} for k in ("CONFIRM", "PROOF NEEDED", "REAL REVIEW NEEDED", "IMAGE NEEDED", "LEGAL CHECK")]},
    {"type": "text", "id": "todo", "label": "What is still missing"},
]


def schema(name, settings, blocks=None, max_blocks=None):
    d = {"name": name, "settings": settings}
    if blocks:
        d["blocks"] = blocks
        if max_blocks:
            d["max_blocks"] = max_blocks
    d["presets"] = [{"name": name}]
    return "{% schema %}\n" + json.dumps(d, indent=2, ensure_ascii=False) + "\n{% endschema %}\n"


def write(name, comment, body, sch):
    (OUT / f"{name}.liquid").write_text("{%- comment -%} " + comment + " {%- endcomment -%}\n" + body + sch, encoding="utf-8")
    print("wrote", name)


# ---------------------------------------------------------------- story: 06 problem · 07 problem mechanism · 08 solution mechanism · 10 why ours · 13 big promise
story = OPEN + '''    {%- liquid
      assign has_media = false
      if s.image != blank or s.asset != blank or s.photo > 0
        assign has_media = true
      endif
      assign center = false
      if s.layout == 'promise' and has_media == false
        assign center = true
      endif
    -%}
    <div class="{% if has_media %}g-split{% if s.media_right %} g-split--media-right{% endif %}{% elsif center %}g-sp-promise{% else %}g-sp__solo{% endif %}">
      {%- if has_media -%}{%- render 'gailc-sp-media', s: s, product: product -%}{%- endif -%}
      <div class="g-stack g-stack--6{% if center %} g-sp-promise__in{% endif %}">
        {%- render 'gailc-sp-head', s: s, id: section.id, center: center -%}
        {%- if s.body != blank -%}<div class="g-sp__body g-rte">{{ s.body }}</div>{%- endif -%}
        {%- unless has_media -%}{%- render 'gailc-sp-media', s: s, product: product -%}{%- endunless -%}
        {%- if section.blocks.size > 0 -%}
          {%- case s.layout -%}
            {%- when 'flow' -%}
              <ol class="g-sp-flow{% unless has_media %} g-sp-flow--row{% endunless %}" style="--g-flow-n: {{ section.blocks.size | at_most: 4 }}" role="list">
                {%- for block in section.blocks -%}
                  <li class="g-sp-flow__step" {{ block.shopify_attributes }}><p class="g-sp-point__title">{{ block.settings.title | escape }}</p>{% if block.settings.text != blank %}<p class="g-small">{{ block.settings.text | escape }}</p>{% endif %}</li>
                {%- endfor -%}
              </ol>
            {%- when 'promise' -%}
              <ul class="g-ticks" role="list">
                {%- for block in section.blocks -%}
                  <li class="g-tick" {{ block.shopify_attributes }}>{% render 'gailc-icon', name: 'check' %}<span>{% if block.settings.title != blank %}<strong>{{ block.settings.title | escape }}</strong>{% if block.settings.text != blank %}. {% endif %}{% endif %}{{ block.settings.text | escape }}</span></li>
                {%- endfor -%}
              </ul>
            {%- else -%}
              <ul class="g-sp-points{% unless has_media %} g-sp-points--{% if section.blocks.size == 2 or section.blocks.size == 4 %}2{% else %}3{% endif %}{% endunless %}" role="list">
                {%- for block in section.blocks -%}
                  <li class="g-sp-point" {{ block.shopify_attributes }}>
                    <span class="g-icon-disc">{% render 'gailc-icon', name: block.settings.icon %}</span>
                    <div class="g-stack g-stack--2"><p class="g-sp-point__title">{{ block.settings.title | escape }}</p>{% if block.settings.text != blank %}<p class="g-small">{{ block.settings.text | escape }}</p>{% endif %}</div>
                  </li>
                {%- endfor -%}
              </ul>
          {%- endcase -%}
        {%- endif -%}
        {%- if s.note != blank -%}<p class="g-legal">{{ s.note | escape }}</p>{%- endif -%}
        ''' + TODO + '''
        ''' + BTN + '''
      </div>
    </div>
''' + CLOSE
write("gailc-sp-story",
      "Sales page story block. Used for 06 the problem, 07 why it happens, 08 how the product works, 10 why it works, 13 the outcome.",
      story,
      schema("GAILC sales: story", base("06", "The problem") + [
          {"type": "richtext", "id": "body", "label": "Body"},
          {"type": "select", "id": "layout", "label": "Blocks show as", "default": "points",
           "options": [{"value": "points", "label": "Icon cards"}, {"value": "flow", "label": "Numbered chain"}, {"value": "promise", "label": "Centred promise with ticks"}]},
          {"type": "textarea", "id": "note", "label": "Small print under the block"},
      ] + MEDIA + CTA + TODO_SET, blocks=[{"type": "point", "name": "Point", "settings": [
          {"type": "select", "id": "icon", "label": "Icon", "default": "check-circle", "options": ICON_OPTS},
          {"type": "text", "id": "title", "label": "Title", "default": "Title"},
          {"type": "textarea", "id": "text", "label": "Text"}]}], max_blocks=8))

# ---------------------------------------------------------------- 09 why other solutions fall short (categories only, never brands)
compare = OPEN + '''    {%- render 'gailc-sp-head', s: s, id: section.id -%}
    {%- if s.body != blank -%}<div class="g-sp__body g-rte">{{ s.body }}</div>{%- endif -%}
    {%- liquid
      assign cols = ''
      if s.col1 != blank
        assign cols = cols | append: '1'
      endif
      if s.col2 != blank
        assign cols = cols | append: '2'
      endif
      if s.col3 != blank
        assign cols = cols | append: '3'
      endif
    -%}
    {%- if section.blocks.size > 0 -%}
    <div class="g-compare-wrap g-sp__table" tabindex="0" role="group" aria-label="Comparison table: {{ s.heading | escape }}">
      <table class="g-compare">
        <thead><tr><th scope="col"><span class="g-sr">What matters</span></th><th scope="col" class="is-us">{{ s.us | escape }}</th>
          {%- if cols contains '1' -%}<th scope="col">{{ s.col1 | escape }}</th>{%- endif -%}
          {%- if cols contains '2' -%}<th scope="col">{{ s.col2 | escape }}</th>{%- endif -%}
          {%- if cols contains '3' -%}<th scope="col">{{ s.col3 | escape }}</th>{%- endif -%}
        </tr></thead>
        <tbody>
          {%- for block in section.blocks -%}
            {%- assign b = block.settings -%}
            <tr {{ block.shopify_attributes }}><th scope="row">{{ b.label | escape }}</th>
              <td class="is-us">{% if b.us == 'yes' %}{% render 'gailc-icon', name: 'check', label: 'Yes' %}{% elsif b.us == 'no' %}{% render 'gailc-icon', name: 'minus', class: 'g-compare__no', label: 'No' %}{% endif %}{% if b.us_note != blank %}<span class="g-compare__note">{{ b.us_note | escape }}</span>{% endif %}</td>
              {%- if cols contains '1' -%}<td>{% if b.c1 == 'yes' %}{% render 'gailc-icon', name: 'check', label: 'Yes' %}{% elsif b.c1 == 'no' %}{% render 'gailc-icon', name: 'minus', class: 'g-compare__no', label: 'No' %}{% endif %}{% if b.c1_note != blank %}<span class="g-compare__note">{{ b.c1_note | escape }}</span>{% endif %}</td>{%- endif -%}
              {%- if cols contains '2' -%}<td>{% if b.c2 == 'yes' %}{% render 'gailc-icon', name: 'check', label: 'Yes' %}{% elsif b.c2 == 'no' %}{% render 'gailc-icon', name: 'minus', class: 'g-compare__no', label: 'No' %}{% endif %}{% if b.c2_note != blank %}<span class="g-compare__note">{{ b.c2_note | escape }}</span>{% endif %}</td>{%- endif -%}
              {%- if cols contains '3' -%}<td>{% if b.c3 == 'yes' %}{% render 'gailc-icon', name: 'check', label: 'Yes' %}{% elsif b.c3 == 'no' %}{% render 'gailc-icon', name: 'minus', class: 'g-compare__no', label: 'No' %}{% endif %}{% if b.c3_note != blank %}<span class="g-compare__note">{{ b.c3_note | escape }}</span>{% endif %}</td>{%- endif -%}
            </tr>
          {%- endfor -%}
        </tbody>
      </table>
    </div>
    {%- endif -%}
    {%- if s.note != blank -%}<p class="g-legal g-compare-note">{{ s.note | escape }}</p>{%- endif -%}
    ''' + TODO + '''
    ''' + BTN + '''
''' + CLOSE
MARK = [{"value": "yes", "label": "Yes"}, {"value": "no", "label": "No"}, {"value": "text", "label": "Note only"}]
write("gailc-sp-compare", "Sales page 09: why other approaches fall short. Compare categories, never named brands.", compare,
      schema("GAILC sales: comparison", base("09", "Why the usual fixes fall short", "soft") + [
          {"type": "richtext", "id": "body", "label": "Body"},
          {"type": "text", "id": "us", "label": "Our column", "default": "GAILC"},
          {"type": "text", "id": "col1", "label": "Category 1"}, {"type": "text", "id": "col2", "label": "Category 2"},
          {"type": "text", "id": "col3", "label": "Category 3"},
          {"type": "textarea", "id": "note", "label": "Small print under the table"},
      ] + CTA + TODO_SET, blocks=[{"type": "row", "name": "Row", "settings": [
          {"type": "text", "id": "label", "label": "What matters", "default": "Row"},
          {"type": "select", "id": "us", "label": "Ours", "default": "yes", "options": MARK}, {"type": "text", "id": "us_note", "label": "Ours: note"},
          {"type": "select", "id": "c1", "label": "Category 1", "default": "no", "options": MARK}, {"type": "text", "id": "c1_note", "label": "Category 1: note"},
          {"type": "select", "id": "c2", "label": "Category 2", "default": "no", "options": MARK}, {"type": "text", "id": "c2_note", "label": "Category 2: note"},
          {"type": "select", "id": "c3", "label": "Category 3", "default": "no", "options": MARK}, {"type": "text", "id": "c3_note", "label": "Category 3: note"}]}],
          max_blocks=8))

# ---------------------------------------------------------------- 11 before and after (written scenarios; real photos only when supplied)
ba = OPEN + '''    {%- render 'gailc-sp-head', s: s, id: section.id -%}
    {%- liquid
      assign before = s.before | newline_to_br | split: '<br />'
      assign after = s.after | newline_to_br | split: '<br />'
    -%}
    <div class="g-sp-ba">
      <div class="g-sp-ba__col g-sp-ba__col--before">
        <p class="g-badge g-badge--line">{{ s.before_label | escape }}</p>
        {%- if s.before_image != blank -%}<div class="g-media__frame" style="--g-media-ratio: 5 / 4">{% render 'gailc-img', image: s.before_image, alt: s.before_alt %}</div>{%- endif -%}
        <ul class="g-sp-ba__list" role="list">{%- for line in before -%}{%- assign t = line | strip -%}{%- if t != blank -%}<li>{% render 'gailc-icon', name: 'minus' %}<span>{{ t | escape }}</span></li>{%- endif -%}{%- endfor -%}</ul>
      </div>
      <div class="g-sp-ba__col g-sp-ba__col--after">
        <p class="g-badge g-badge--ink">{{ s.after_label | escape }}</p>
        {%- if s.after_image != blank -%}<div class="g-media__frame" style="--g-media-ratio: 5 / 4">{% render 'gailc-img', image: s.after_image, alt: s.after_alt %}</div>{%- endif -%}
        <ul class="g-sp-ba__list" role="list">{%- for line in after -%}{%- assign t = line | strip -%}{%- if t != blank -%}<li>{% render 'gailc-icon', name: 'check' %}<span>{{ t | escape }}</span></li>{%- endif -%}{%- endfor -%}</ul>
      </div>
    </div>
    {%- if s.note != blank -%}<p class="g-legal g-sp-ba__note">{{ s.note | escape }}</p>{%- endif -%}
    ''' + TODO + '''
''' + CLOSE
write("gailc-sp-ba", "Sales page 11: before and after. Written day-in-the-life scenarios; photos only when they are real and from the same place.", ba,
      schema("GAILC sales: before/after", base("11", "Before and after") + [
          {"type": "text", "id": "before_label", "label": "Before label", "default": "Before"},
          {"type": "textarea", "id": "before", "label": "Before", "info": "One line per point."},
          {"type": "image_picker", "id": "before_image", "label": "Before photo (real only)"}, {"type": "text", "id": "before_alt", "label": "Before photo description"},
          {"type": "text", "id": "after_label", "label": "After label", "default": "After"},
          {"type": "textarea", "id": "after", "label": "After", "info": "One line per point."},
          {"type": "image_picker", "id": "after_image", "label": "After photo (real only)"}, {"type": "text", "id": "after_alt", "label": "After photo description"},
          {"type": "textarea", "id": "note", "label": "Small print", "default": "A typical routine, described in words. Results vary by pet and by home."},
      ] + TODO_SET))

# ---------------------------------------------------------------- 12 proof
proof = OPEN + '''    {%- render 'gailc-sp-head', s: s, id: section.id -%}
    {%- assign n_reviews = product.metafields.gailc_page.review_count.value | default: 0 -%}
    <ul class="g-sp-proof{% if section.blocks.size == 3 or section.blocks.size > 4 %} g-sp-proof--3{% endif %}" role="list">
      {%- for block in section.blocks -%}
        {%- assign b = block.settings -%}
        {%- if b.kind == 'pending' -%}
          {%- if theme.role != 'main' or request.design_mode -%}
            <li class="g-sp-proof__card g-sp-proof__card--pending" {{ block.shopify_attributes }}><p class="g-label">{{ b.label | escape }}</p><p>{% render 'gailc-todo', kind: 'PROOF NEEDED', text: b.text %}</p></li>
          {%- endif -%}
        {%- elsif b.kind == 'reviews' -%}
          {%- if n_reviews > 0 -%}
            <li class="g-sp-proof__card" {{ block.shopify_attributes }}>
              <p class="g-stat__num">{{ n_reviews }}</p><p class="g-sp-point__title">{{ b.label | escape }}</p>
              {%- if b.text != blank -%}<p class="g-small">{{ b.text | escape }}</p>{%- endif -%}
              <p><a class="g-link g-small" href="#reviews">Read a selection</a></p>
            </li>
          {%- endif -%}
        {%- else -%}
          <li class="g-sp-proof__card" {{ block.shopify_attributes }}>
            {%- if b.figure != blank -%}<p class="g-stat__num">{{ b.figure | escape }}</p>{%- else -%}<span class="g-icon-disc">{% render 'gailc-icon', name: b.icon %}</span>{%- endif -%}
            <p class="g-sp-point__title">{{ b.label | escape }}</p>
            {%- if b.text != blank -%}<p class="g-small">{{ b.text | escape }}</p>{%- endif -%}
            {%- if b.source != blank -%}<p class="g-legal">{{ b.source | escape }}</p>{%- endif -%}
          </li>
        {%- endif -%}
      {%- endfor -%}
    </ul>
    {%- if s.note != blank -%}<p class="g-legal g-compare-note">{{ s.note | escape }}</p>{%- endif -%}
    ''' + TODO + '''
''' + CLOSE
write("gailc-sp-proof", "Sales page 12: proof. Only facts on file: review counts from the review sheet, lab results with the report number, plain product facts. Missing proof shows as a marker on preview and as nothing on the live theme.", proof,
      schema("GAILC sales: proof", base("12", "What we can show you", "soft") + [
          {"type": "textarea", "id": "note", "label": "Small print"}] + TODO_SET,
          blocks=[{"type": "card", "name": "Proof card", "settings": [
              {"type": "select", "id": "kind", "label": "Kind", "default": "fact",
               "options": [{"value": "fact", "label": "Fact or figure"}, {"value": "reviews", "label": "Review count on file (automatic)"}, {"value": "pending", "label": "Proof still needed (preview only)"}]},
              {"type": "text", "id": "figure", "label": "Figure", "info": "For example 94%. Blank: an icon."},
              {"type": "select", "id": "icon", "label": "Icon", "default": "check-circle", "options": ICON_OPTS},
              {"type": "text", "id": "label", "label": "Title", "default": "Title"},
              {"type": "textarea", "id": "text", "label": "Text"},
              {"type": "text", "id": "source", "label": "Source line"}]}], max_blocks=6))

# ---------------------------------------------------------------- 14 usage
steps = OPEN + '''    {%- liquid
      assign has_media = false
      if s.image != blank or s.asset != blank or s.photo > 0
        assign has_media = true
      endif
    -%}
    <div class="{% if has_media %}g-split{% if s.media_right %} g-split--media-right{% endif %}{% endif %}">
      {%- if has_media -%}{%- render 'gailc-sp-media', s: s, product: product -%}{%- endif -%}
      <div class="g-stack g-stack--6">
        {%- render 'gailc-sp-head', s: s, id: section.id -%}
        <ol class="g-steps g-sp-steps" role="list">
          {%- for block in section.blocks -%}
            <li class="g-step" {{ block.shopify_attributes }}><span class="g-step__num" aria-hidden="true"></span><div class="g-step__body"><p class="g-step__title">{{ block.settings.title | escape }}</p>{% if block.settings.text != blank %}<p class="g-small g-muted">{{ block.settings.text | escape }}</p>{% endif %}{% if block.settings.todo != blank %}<p>{% render 'gailc-todo', text: block.settings.todo %}</p>{% endif %}</div></li>
          {%- endfor -%}
        </ol>
        {%- unless has_media -%}{%- render 'gailc-sp-media', s: s, product: product -%}{%- endunless -%}
        {%- if s.care != blank -%}<div class="g-alert g-alert--note g-sp-care">{% render 'gailc-icon', name: 'info' %}<div class="g-rte">{{ s.care }}</div></div>{%- endif -%}
        ''' + TODO + '''
      </div>
    </div>
''' + CLOSE
write("gailc-sp-steps", "Sales page 14: how to use it. Steps come from the label on file; the care note carries the use and storage lines.", steps,
      schema("GAILC sales: how to use", base("14", "How to use it", "card") + [
          {"type": "richtext", "id": "care", "label": "Care and safety note"}] + MEDIA + TODO_SET,
          blocks=[{"type": "step", "name": "Step", "settings": [
              {"type": "text", "id": "title", "label": "Step", "default": "Step"}, {"type": "textarea", "id": "text", "label": "Detail"},
              {"type": "text", "id": "todo", "label": "Open point (preview only)"}]}], max_blocks=6))

# ---------------------------------------------------------------- 15 guarantee
guar = OPEN + '''    <div class="g-sp-guarantee">
      {%- if s.days > 0 -%}
        <div class="g-guarantee__seal" aria-hidden="true"><span>{{ s.days }}<small>days</small></span></div>
        <div class="g-stack g-stack--4">
          {%- render 'gailc-sp-head', s: s, id: section.id -%}
          {%- if s.body != blank -%}<div class="g-sp__body g-rte">{{ s.body }}</div>{%- endif -%}
      {%- else -%}
        <span class="g-icon-disc g-icon-disc--lg">{% render 'gailc-icon', name: 'shield-check' %}</span>
        <div class="g-stack g-stack--4">
          <header class="g-section-head">
            {%- if s.eyebrow != blank -%}<p class="g-eyebrow">{{ s.eyebrow | escape }}</p>{%- endif -%}
            <h2 class="g-h2" id="sp-{{ section.id }}">{{ s.heading_pending | escape }}</h2>
          </header>
          {%- if s.body_pending != blank -%}<div class="g-sp__body g-rte">{{ s.body_pending }}</div>{%- endif -%}
          <p>{% render 'gailc-todo', text: 'guarantee name, number of days and terms (A10). The full guarantee copy is written and switches on when the days are set.' %}</p>
      {%- endif -%}
          {%- if section.blocks.size > 0 and s.days > 0 -%}
            <ul class="g-ticks" role="list">{%- for block in section.blocks -%}<li class="g-tick" {{ block.shopify_attributes }}>{% render 'gailc-icon', name: 'check' %}<span>{{ block.settings.text | escape }}</span></li>{%- endfor -%}</ul>
          {%- endif -%}
          ''' + BTN + '''
        </div>
    </div>
''' + CLOSE
write("gailc-sp-guarantee", "Sales page 15: the guarantee. Shows the full promise only when the real number of days is set; until then an honest contact line.", guar,
      schema("GAILC sales: guarantee", [
          {"type": "text", "id": "sp", "label": "Sales-page section number", "default": "15"},
          {"type": "text", "id": "eyebrow", "label": "Eyebrow", "default": "Our promise"},
          {"type": "range", "id": "days", "label": "Guarantee days (0 = not confirmed yet)", "min": 0, "max": 120, "step": 5, "default": 0},
          {"type": "text", "id": "heading", "label": "Heading", "default": "Try it at home. If it is not right, you get your money back."},
          {"type": "textarea", "id": "lead", "label": "Lead paragraph"},
          {"type": "richtext", "id": "body", "label": "Guarantee terms"},
          {"type": "text", "id": "heading_pending", "label": "Heading while the terms are not confirmed", "default": "If something is not right, write to us"},
          {"type": "richtext", "id": "body_pending", "label": "Text while the terms are not confirmed",
           "default": "<p>Email support@gailcpet.com with your order number. A person reads every message and will put it right.</p>"},
          {"type": "select", "id": "surface", "label": "Background", "default": "soft", "options": SURFACES},
      ] + CTA, blocks=[{"type": "term", "name": "Term", "settings": [{"type": "text", "id": "text", "label": "Term", "default": "Term"}]}], max_blocks=5))

# ---------------------------------------------------------------- 16 offer with urgency + 17 scarcity (real prices, real stock, real dates only)
offer = OPEN + '''    {%- liquid
      assign priced = false
      for variant in product.variants
        if variant.price > 0
          assign priced = true
        endif
      endfor
      assign pack_lines = s.packs | newline_to_br | split: '<br />'
      assign deadline_ok = false
      if s.deadline != blank
        assign now_s = 'now' | date: '%s' | plus: 0
        assign end_s = s.deadline | date: '%s' | plus: 0
        if end_s > now_s
          assign deadline_ok = true
        endif
      endif
    -%}
    <div class="g-sp-offer">
      {%- render 'gailc-sp-head', s: s, id: section.id -%}
      {%- if s.body != blank -%}<div class="g-sp__body g-rte">{{ s.body }}</div>{%- endif -%}
      <div class="g-sp-offer__rows">
        {%- for variant in product.variants -%}
          <div class="g-sp-offer__row">
            <div class="g-stack g-stack--2">
              <p class="g-sp-offer__name">{% if product.has_only_default_variant %}{{ product.title | escape }}{% else %}{{ variant.title | escape }}{% endif %}</p>
              {%- assign note = pack_lines[forloop.index0] | strip -%}
              {%- if note != blank -%}<p class="g-small g-muted">{{ note | escape }}</p>{%- endif -%}
            </div>
            <div>{%- if variant.price > 0 -%}{% render 'gailc-price', price: variant.price, compare_at_price: variant.compare_at_price %}{%- else -%}{% render 'gailc-todo', text: 'price' %}{%- endif -%}</div>
          </div>
        {%- endfor -%}
      </div>
      {%- if deadline_ok and s.deadline_text != blank -%}
        <p class="g-sp-scarcity" data-g-sp-deadline>{% render 'gailc-icon', name: 'calendar' %}<span>{{ s.deadline_text | escape }} <strong>{{ s.deadline | date: '%B %-d, %Y' }}</strong>.</span></p>
      {%- endif -%}
      {%- if s.urgency != blank -%}<p class="g-sp-scarcity">{% render 'gailc-icon', name: 'truck' %}<span>{{ s.urgency | escape }}{% if s.urgency_todo != blank %} {% render 'gailc-todo', text: s.urgency_todo %}{% endif %}</span></p>{%- endif -%}
      <div data-g-sp="17">
        {%- if s.scarcity != blank -%}<p class="g-sp-scarcity">{% render 'gailc-icon', name: 'package' %}<span>{{ s.scarcity | escape }}{% if s.scarcity_todo != blank %} {% render 'gailc-todo', text: s.scarcity_todo %}{% endif %}</span></p>{%- endif -%}
        {%- if s.show_stock -%}
          {%- assign v0 = product.selected_or_first_available_variant -%}
          {%- if v0.inventory_management == 'shopify' and v0.inventory_policy == 'deny' and v0.inventory_quantity > 0 and v0.inventory_quantity <= s.low_stock -%}
            <p class="g-sp-scarcity">{% render 'gailc-icon', name: 'alert' %}<span>{{ v0.inventory_quantity }} left in stock right now.</span></p>
          {%- endif -%}
        {%- endif -%}
      </div>
      <div class="g-sp-offer__cta">
        <a class="g-btn g-btn--primary g-btn--lg" href="#buy">{{ s.cta_label | default: 'Choose your pack' | escape }}</a>
        {%- if s.reassure != blank -%}<p class="g-small g-muted">{{ s.reassure | escape }}</p>{%- endif -%}
      </div>
      {%- unless priced -%}<p>{% render 'gailc-todo', text: 'prices are 0 in Shopify. Shoppers see no price and cannot buy until they are set (gate 2).' %}</p>{%- endunless -%}
    </div>
''' + CLOSE
write("gailc-sp-offer", "Sales page 16 and 17: the offer, with urgency and scarcity. Prices and stock are read live from Shopify. A deadline shows only while its real date is in the future. No timers, no invented stock.", offer,
      schema("GAILC sales: offer", base("16", "Choose your pack", "page") + [
          {"type": "richtext", "id": "body", "label": "Body"},
          {"type": "textarea", "id": "packs", "label": "One note per option", "info": "Line 1 is for the first option, line 2 for the second."},
          {"type": "header", "content": "Urgency (real reasons only)"},
          {"type": "text", "id": "urgency", "label": "Reason to order now", "info": "For example a real dispatch cut-off. Blank: nothing shows."},
          {"type": "text", "id": "urgency_todo", "label": "Open point on that reason (preview only)"},
          {"type": "text", "id": "deadline", "label": "Real offer end date", "info": "Format 2027-01-31. Shows only while the date is in the future."},
          {"type": "text", "id": "deadline_text", "label": "Deadline sentence", "default": "This offer ends on"},
          {"type": "header", "content": "Scarcity (section 17, real reasons only)"},
          {"type": "textarea", "id": "scarcity", "label": "Why supply is limited"},
          {"type": "text", "id": "scarcity_todo", "label": "Open point on that reason (preview only)"},
          {"type": "checkbox", "id": "show_stock", "label": "Show the real stock count when it is low", "default": True,
           "info": "Only when Shopify tracks stock and does not oversell."},
          {"type": "range", "id": "low_stock", "label": "Low stock means at most", "min": 1, "max": 50, "step": 1, "default": 10},
          {"type": "header", "content": "Button"},
          {"type": "text", "id": "cta_label", "label": "Button label", "default": "Choose your pack"},
          {"type": "text", "id": "reassure", "label": "Line under the button"},
      ]))

# ---------------------------------------------------------------- 20 customer service
service = OPEN + '''    {%- render 'gailc-sp-head', s: s, id: section.id -%}
    <ul class="g-sp-service" role="list">
      {%- for block in section.blocks -%}
        {%- assign b = block.settings -%}
        <li class="g-sp-service__card" {{ block.shopify_attributes }}>
          <span class="g-icon-disc">{% render 'gailc-icon', name: b.icon %}</span>
          <div class="g-stack g-stack--2">
            <p class="g-sp-point__title">{{ b.title | escape }}</p>
            {%- if b.text != blank -%}<p class="g-small">{{ b.text | escape }}{% if b.todo != blank %} {% render 'gailc-todo', text: b.todo %}{% endif %}</p>{%- endif -%}
            {%- if b.link_label != blank -%}<p><a class="g-link g-small" href="{% if b.email != blank %}mailto:{{ b.email }}{% elsif b.url != blank %}{{ b.url }}{% else %}{% render 'gailc-links', to: b.to %}{% endif %}">{{ b.link_label | escape }}</a></p>{%- endif -%}
          </div>
        </li>
      {%- endfor -%}
    </ul>
''' + CLOSE
write("gailc-sp-service", "Sales page 20: customer service. Real channels only.", service,
      schema("GAILC sales: service", base("20", "Real people, here to help", "soft"),
             blocks=[{"type": "card", "name": "Service card", "settings": [
                 {"type": "select", "id": "icon", "label": "Icon", "default": "mail", "options": ICON_OPTS},
                 {"type": "text", "id": "title", "label": "Title", "default": "Email us"},
                 {"type": "textarea", "id": "text", "label": "Text"},
                 {"type": "text", "id": "todo", "label": "Open point (preview only)"},
                 {"type": "text", "id": "link_label", "label": "Link label"},
                 {"type": "text", "id": "email", "label": "Email address (makes a mail link)"},
                 {"type": "select", "id": "to", "label": "Or link to", "default": "help",
                  "options": [{"value": "help", "label": "Help"}, {"value": "contact", "label": "Contact"}, {"value": "reviews", "label": "Reviews"}, {"value": "about", "label": "Our story"}]},
                 {"type": "url", "id": "url", "label": "Or a custom link"}]}], max_blocks=3))
