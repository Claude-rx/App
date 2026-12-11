// render_shopify.mjs: render the Shopify port (shopify/) locally, the way the storefront would, with LiquidJS and
// a mock product built from config/page.config.json. Lets the theme be checked page-for-page against the prototype
// before anything is uploaded (tools/test_shopify.mjs does that).
//
// Run:   node tools/render_shopify.mjs [--out shopify/_preview/index.html] [--toggles-on] [--media]
//   --toggles-on   every real-only / [VERIFY] setting switched on (to see the hidden blocks render)
//   --media        the product has two images and the gallery is set to show them
//   --images-only  the product has two images, the gallery setting stays at its default (kit photos)
//   --unavailable 3-box        that pack is sold out in every style (neck-or-knee:3-box: in one style)
//   --single-style             a one-option product (Pack only), as before the style switch
//   --style-prices neck-or-knee=45,45,135   one style's variant prices, in variant order (the hidden single box first)
//   --scarcity live_inventory  step 17 mode (off | live_inventory | batch_restock)
//   --inventory 42             inventory of the first available variant
//   --prices 1299.95,1299.95,3899.95   override the variant prices, in variant order (long prices, to test the cards never overlap)
//   --design-mode              render as the theme editor does (request.design_mode is true)
//   --founder-real             step 8's signature (8e, who brought it home) holds a test name without brackets, and a photo is chosen
//   --certs-real               step 12's paperwork: every number filled in without brackets
//   --doctor                   switch step 8's hero to the doctor (show_doctor; --toggles-on leaves it off, it replaces the founder)
//   --doctor-real              --doctor, with every doctor fact filled in without brackets and his photo chosen
//   --doctor-blank opt_doctor_quote   leave one doctor setting at its default / empty (with --doctor-real)
//   --role unpublished         theme.role (default main, the live theme): unpublished or development turns on the SAMPLE preview
//   --no-preview               preview_samples unticked in every section (the SAMPLE parts stay off even on a preview theme)
//
// The mock product mirrors the live one: options Patch style (config offer.styles) x Pack (config offer.packs), the
// variants in Shopify's order (style 1's packs, then style 2's). Ids: 50000000000 + 100 x (style - 1) + boxes.
// What it emulates (only what the TCM files use): layout + {% section %}, JSON template order/disabled/blocks,
// {% schema %} defaults, {% render %} snippets, {% liquid %}/echo, product/variant/metafields, routes, and the
// Shopify filters asset_url, money, money_without_trailing_zeros, image_url, image_tag, video_tag.
// Sections are wrapped like Shopify does: <div id="shopify-section-…" class="shopify-section tcm-section">.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const { Liquid } = require(require.resolve('liquidjs', { paths: [ROOT] }));
const SHOP = path.join(ROOT, 'shopify');
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'config', 'page.config.json'), 'utf8'));

const args = process.argv.slice(2);
const opt = (name, dflt) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : dflt; };
const OUT = path.resolve(ROOT, opt('--out', 'shopify/_preview/index.html'));
const TOGGLES_ON = args.includes('--toggles-on');
const MEDIA = args.includes('--media');
const IMAGES = MEDIA || args.includes('--images-only');    // product images, gallery setting left at its default
const UNAVAILABLE = opt('--unavailable', null);
const SCARCITY = opt('--scarcity', null);
const INVENTORY = parseInt(opt('--inventory', '120'), 10);
const PRICES = opt('--prices', null)?.split(',');
const SINGLE = args.includes('--single-style');
const DESIGN_MODE = args.includes('--design-mode');
const ROLE = opt('--role', 'main');                       // theme.role: main is the live theme, so no SAMPLE part may render there
const NO_PREVIEW = args.includes('--no-preview');
const FOUNDER_REAL = args.includes('--founder-real');
const FOUNDER_TEST = { opt_founder_name: 'Test Founder', founder_photo: { src: '../assets/tcm-photo-fd-journey-800.webp', width: 800, height: 531, alt: '' } };
const CERTS_REAL = args.includes('--certs-real');   // step 12's paperwork with every number filled in (test values, no brackets)
const CERTS_TEST = { opt_cert_ndc: 'NDC 12345-678-90', opt_cert_fei: 'FEI 1234567890', opt_cert_facility: 'Test Factory, Kaili, Guizhou',
  opt_cert_gmp: 'Test GMP standard, Test Issuer, No. 0001', opt_cert_iso: 'ISO 9001:2015, Test Issuer, No. 0002', opt_cert_lab: 'Test Lab Inc.', opt_cert_report: 'Report TL-0001, batch 0001' };
const DOCTOR_REAL = args.includes('--doctor-real');
const DOCTOR = DOCTOR_REAL || args.includes('--doctor');
const DOCTOR_BLANK = args.flatMap((a, i) => a === '--doctor-blank' ? [args[i + 1]] : []);
const DR_PHOTO = { src: '../assets/tcm-photo-fd-journey-800.webp', width: 800, height: 531, alt: '' };
const DOCTOR_TEST = { opt_doctor_name: 'Dr. Test Person', opt_doctor_short: 'Dr. Person', opt_doctor_credential: 'DACM, L.Ac.',
  opt_doctor_city: 'Austin, Texas', opt_doctor_roots: 'Guangdong', opt_doctor_age: '40', opt_doctor_years: '22', opt_doctor_trip_date: 'May 2026', opt_doctor_trip_length: 'Three weeks',
  opt_doctor_quote: "A test quote in the doctor's own words.", opt_doctor_licence: 'L.Ac., Texas, AC-0000',
  opt_doctor_disclosure: 'Dr. Person is a paid adviser to Norolax.', opt_doctor_photo_note: 'Photos from the trip and the clinic.',
  ...Object.fromEntries(['clinic', 'roots', 'elders', 'journey', 'hero', 'herbs', 'maker', 'hold', 'home', 'apply', 'portrait'].map(k => [`doctor_photo_${k}`, DR_PHOTO])) };
const STYLE_PRICES = Object.fromEntries(args.flatMap((a, i) => a === '--style-prices' ? [args[i + 1].split('=')] : [])
  .map(([id, list]) => [id, list.split(',')]));

// ---------------------------------------------------------------- mock store data
const cents = s => Math.round(parseFloat(String(s).replace(/[^0-9.]/g, '')) * 100);
const STYLES = SINGLE ? [null] : CFG.offer.styles;
// v6 offer: the store keeps the single box on sale at its regular price (the price that makes "free" true) but off the
// cards (norolax.hide_card), then the deals (norolax.boxes / free_boxes / deal). Configs whose first pack is the single
// box (the v5 offer) need no extra variant.
const PACKS_ALL = (CFG.offer.single_box_price && !CFG.offer.packs.some(p => (p.boxes || parseInt(p.id, 10)) === 1))
  ? [{ id: '1-box', boxes: 1, plasters: CFG.offer.plasters_per_box || 10, price: CFG.offer.single_box_price, hide_card: true, lines: [] }, ...CFG.offer.packs]
  : CFG.offer.packs;
const variants = STYLES.flatMap((st, s) => PACKS_ALL.map((p, i) => {
  const n = p.boxes || parseInt(p.id, 10), pack = `${n} book box${n > 1 ? 'es' : ''}`;
  const off = UNAVAILABLE && (UNAVAILABLE === p.id || UNAVAILABLE === `${st?.id}:${p.id}`);
  const meta = { plasters: { value: p.plasters }, pack_flag: { value: p.flag || '' }, pack_lines: { value: p.lines || [] } };
  if (p.boxes) meta.boxes = { value: p.boxes };
  if (p.free_boxes) meta.free_boxes = { value: p.free_boxes };
  if (p.deal) meta.deal = { value: p.deal };
  if (p.hide_card) meta.hide_card = { value: true };
  return {
    id: 50000000000 + 100 * s + n, title: st ? `${st.name} / ${pack}` : pack, option1: st ? st.name : pack, option2: st ? pack : null,
    price: cents((st && STYLE_PRICES[st.id]?.[i]) ?? PRICES?.[i] ?? p.price), available: !off,
    inventory_quantity: INVENTORY, metafields: { norolax: meta },
  };
}));
const img = (src, alt, w, h) => ({ media_type: 'image', alt, preview_image: { src, width: w, height: h, alt } });
const media = IMAGES ? [img('../assets/tcm-photo-nx-model-back-800.webp', 'Model test image one', 800, 1067),
  img('../assets/tcm-photo-nx-macro-layer-800.webp', 'Test image two, no person', 800, 600)] : [];
const product = {
  options: SINGLE ? ['Pack'] : ['Patch style', 'Pack'],
  title: CFG.product.product_name, handle: CFG.product.shopify_handle, url: `/products/${CFG.product.shopify_handle}`,
  price_min: Math.min(...variants.map(v => v.price)), variants, media, featured_image: media[0]?.preview_image || null,
  selected_variant: null, selected_or_first_available_variant: variants[0], first_available_variant: variants[0],
  // v8: the pack chosen on arrival (product metafield norolax.default_boxes), from config offer.default_pack
  metafields: { norolax: { default_boxes: { value: (p => p && (p.boxes || parseInt(p.id, 10)))(CFG.offer.packs.find(p => p.id === CFG.offer.default_pack)) || 0 } } },
};
const routes = { root_url: '/', cart_url: '/cart', cart_add_url: '/cart/add', all_products_collection_url: '/collections/all' };

// ---------------------------------------------------------------- engine + Shopify filters
// Shopify's global objects reach {% render %} snippets too (theme.role decides the SAMPLE preview in tcm-gallery)
const engine = new Liquid({ root: [path.join(SHOP, 'snippets')], extname: '.liquid', strictFilters: true, ownPropertyOnly: false, globals: { theme: { role: ROLE } } });
const money = v => '$' + (Number(v) / 100).toFixed(2);
const srcOf = v => (v && typeof v === 'object' ? v.src : String(v));
engine.registerFilter('asset_url', name => `../assets/${name}`);
engine.registerFilter('money', money);
engine.registerFilter('money_without_trailing_zeros', v => money(v).replace(/\.00$/, ''));
engine.registerFilter('image_url', (v, ...kw) => srcOf(v));
engine.registerFilter('image_tag', function (src, ...kw) {
  const attrs = Object.fromEntries(kw.filter(Array.isArray));
  const a = Object.entries(attrs).filter(([k]) => !['widths'].includes(k)).map(([k, v]) => ` ${k}="${String(v).replace(/"/g, '&quot;')}"`).join('');
  return `<img src="${src}"${a}>`;
});
engine.registerFilter('handleize', v => String(v).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''));
engine.registerFilter('video_tag', () => '<video class="gal__video" muted loop playsinline></video>');
// Shopify's payment_type_svg_tag draws the store's own icon (38 x 24, a <title> for its name); the mock draws a blank card
engine.registerFilter('payment_type_svg_tag', (type, ...kw) => {
  const cls = (kw.find(k => Array.isArray(k) && k[0] === 'class') || [])[1] || '';
  return `<svg class="${cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 38 24" role="img" aria-labelledby="pi-${type}"><title id="pi-${type}">${type}</title><rect class="pay__card" x=".5" y=".5" width="37" height="23" rx="3"/></svg>`;
});

// ---------------------------------------------------------------- sections
const SCHEMA_RE = /\{%-?\s*schema\s*-?%\}([\s\S]*?)\{%-?\s*endschema\s*-?%\}/;
function loadSection(type) {
  const src = fs.readFileSync(path.join(SHOP, 'sections', `${type}.liquid`), 'utf8');
  const schema = JSON.parse(src.match(SCHEMA_RE)[1]);
  return { body: src.replace(SCHEMA_RE, ''), schema };
}
// An unset picker is nil in Shopify, so `{% if block.settings.image %}` is false; '' would be true in Liquid and render src="".
const NIL_TYPES = ['image_picker', 'video', 'product', 'collection', 'page', 'blog', 'article', 'link_list'];
const defaults = list => Object.fromEntries((list || []).filter(s => s.id).map(s => [s.id, s.default ?? (s.type === 'checkbox' ? false : NIL_TYPES.includes(s.type) ? null : '')]));

async function renderSection(id, type, entry) {
  const { body, schema } = loadSection(type);
  if (!entry) {                                   // static section: Shopify starts from the schema's "default"
    const d = schema.default || {};
    const blocks = Object.fromEntries((d.blocks || []).map((b, i) => [`d${i}`, b]));
    entry = { settings: d.settings || {}, blocks, block_order: Object.keys(blocks) };
  }
  const settings = { ...defaults(schema.settings), ...(entry.settings || {}) };
  if (SCARCITY && 'scarcity_mode' in settings) settings.scarcity_mode = SCARCITY;
  if (MEDIA && 'gallery_source' in settings) settings.gallery_source = 'product';
  if (TOGGLES_ON) {
    for (const s of schema.settings) if (s.type === 'checkbox' && s.id.startsWith('show_') && s.id !== 'show_doctor') settings[s.id] = true;
  }
  if (FOUNDER_REAL) for (const [k, v] of Object.entries(FOUNDER_TEST)) if (k in settings) settings[k] = v;
  if (DOCTOR && 'show_doctor' in settings) settings.show_doctor = true;
  if (NO_PREVIEW && 'preview_samples' in settings) settings.preview_samples = false;
  if (CERTS_REAL) for (const [k, v] of Object.entries(CERTS_TEST)) if (k in settings) settings[k] = v;
  if (DOCTOR_REAL) for (const [k, v] of Object.entries(DOCTOR_TEST)) if (k in settings && !DOCTOR_BLANK.includes(k)) settings[k] = v;
  const blockDefs = Object.fromEntries((schema.blocks || []).map(b => [b.type, b]));
  const blocks = (entry.block_order || []).map(bid => {
    const b = entry.blocks[bid];
    return { id: bid, type: b.type, settings: { ...defaults(blockDefs[b.type]?.settings), ...(b.settings || {}) }, shopify_attributes: '' };
  });
  const section = { id, settings, blocks };
  const html = await engine.parseAndRender(body, ctx({ section }));
  return `<${schema.tag || 'div'} id="shopify-section-${id}" class="shopify-section ${schema.class || ''}">${html}</${schema.tag || 'div'}>`;
}

const ctx = extra => ({
  product, routes, shop: { name: 'Norolax', enabled_payment_types: ['visa', 'master', 'american_express', 'paypal', 'apple_pay', 'google_pay'] },
  request: { locale: { iso_code: 'en' }, design_mode: DESIGN_MODE }, theme: { role: ROLE },
  page_title: CFG.seo.title, page_description: CFG.seo.description, canonical_url: `https://norolax.com${product.url}`,
  content_for_header: '', ...extra,
});

const template = JSON.parse(fs.readFileSync(path.join(SHOP, 'templates', 'product.tcm.json'), 'utf8').replace(/^\/\*[\s\S]*?\*\//, ''));
const parts = [];
for (const key of template.order) {
  const entry = template.sections[key];
  if (entry.disabled && !TOGGLES_ON) continue;
  parts.push(await renderSection(`template--tcm__${key}`, entry.type, entry));
}
let layout = fs.readFileSync(path.join(SHOP, 'layout', `${template.layout}.liquid`), 'utf8');
const statics = {};
for (const m of layout.matchAll(/\{%-?\s*section\s+'([\w-]+)'\s*-?%\}/g)) statics[m[1]] = await renderSection(m[1], m[1]);
layout = layout.replace(/\{%-?\s*section\s+'([\w-]+)'\s*-?%\}/g, (_, n) => `{{ __static['${n}'] }}`);
const page = await engine.parseAndRender(layout, ctx({ content_for_layout: parts.join('\n'), __static: statics }));
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, page);
console.log(`rendered ${parts.length} template sections + ${Object.keys(statics).length} static -> ${path.relative(ROOT, OUT)}${TOGGLES_ON ? ' (toggles on)' : ''}${MEDIA ? ' (with media)' : ''}${PRICES ? ' (prices ' + PRICES.join('/') + ')' : ''}${SINGLE ? ' (single style)' : ` (${STYLES.length} styles, ${variants.length} variants)`}${ROLE !== 'main' ? ` (theme ${ROLE})` : ''}`);
