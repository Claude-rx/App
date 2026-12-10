/* Norolax TCM sales page · behaviour (vanilla, no framework)
   1. Pack selector: step 5 and step 16 radios stay in sync; Add to cart label, sticky bar and the live region follow.
      Patch style switch (when the product has two styles): steps 5 and 16 stay in sync; on Shopify each pack card
      takes that style's variant, price, struck price, per-day figure and stock from window.NX_SHOPIFY.styles.
   2. Add to cart: the prototype logs the pack; on Shopify (window.NX_SHOPIFY) it posts the pack's variant
      (data-variant on the radio, else NX_SHOPIFY.variants) to /cart/add.js and opens the cart.
   3. Sticky bar (second and last CTA): shown once Add to cart has scrolled above the screen, hidden while it is
      on screen; its button scrolls back to step 5 and focuses the selected pack.
   4. Gallery: thumbnails swap the main image; a photo of a person shows the word Model on the main image.
   Respects prefers-reduced-motion. */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- 1 · packs ---------- */
  var radios = $$('.pack__radio');
  var atc = $('#atc');
  var note = $('#buy-note');

  function current() {
    var r = radios.filter(function (x) { return x.checked; })[0] || radios[0];
    if (!r) return null;
    var st = currentStyle();
    return { id: r.value, price: r.dataset.price, title: r.dataset.title, variant: r.dataset.variant,
      style: st ? st.id : null, style_name: st ? st.name : null };
  }

  var styleRadios = $$('.style__radio');
  function currentStyle() {
    var r = styleRadios.filter(function (x) { return x.checked; })[0];
    if (!r) return null;
    var label = r.closest('.style');
    return { id: r.value, name: ((label && label.querySelector('.style__name')) || r).textContent.trim() };
  }

  function select(id, origin) {
    radios.forEach(function (r) {
      var on = r.value === id;
      if (r !== origin) r.checked = on;
      var card = r.closest('.pack');
      if (card) card.classList.toggle('is-on', on);
    });
    var cur = current();
    if (!cur) return;
    $$('[data-bind="price"]').forEach(function (el) { el.textContent = cur.price; });
    $$('[data-bind="title"]').forEach(function (el) { el.textContent = cur.title; });
    $$('[data-bind-sr]').forEach(function (el) { el.textContent = cur.title + ', ' + cur.price; });
    if (note) note.textContent = '';
    var idField = form && form.elements && form.elements.id;   // Shopify: the no-JS fallback field follows the choice
    var vid = cur.variant || (window.NX_SHOPIFY && window.NX_SHOPIFY.variants && window.NX_SHOPIFY.variants[cur.id]);
    if (idField && vid) idField.value = vid;
    document.dispatchEvent(new CustomEvent('nx:pack', { detail: cur }));
  }

  var form = $('#buy-form');
  radios.forEach(function (r) {
    r.addEventListener('change', function () { if (r.checked) select(r.value, r); });
  });

  /* patch style: sync the two switches; on Shopify, re-point every pack card at this style's variants */
  var shopStyles = (window.NX_SHOPIFY && window.NX_SHOPIFY.styles) || [];
  var wasTemplate = $('.pack__was');
  function text(card, sel, value) {
    var el = card.querySelector(sel);
    if (el && value != null) el.textContent = value;
  }
  function setStyle(id, origin) {
    styleRadios.forEach(function (r) {
      var on = r.value === id;
      if (r !== origin) r.checked = on;
      var label = r.closest('.style');
      if (label) label.classList.toggle('is-on', on);
    });
    var data = shopStyles.filter(function (st) { return st.id === id; })[0];
    if (data) {
      radios.forEach(function (r) {
        var p = data.packs[r.value];
        var card = r.closest('.pack');
        if (!p) { r.disabled = true; return; }
        r.dataset.variant = p.variant;
        r.dataset.price = p.price;
        r.disabled = !p.available;
        if (!card) return;
        text(card, '.pack__now', p.price);
        text(card, '.pack__per', p.per);
        var was = card.querySelector('.pack__was');
        if (p.was && !was && wasTemplate) {
          was = wasTemplate.cloneNode(true);
          card.querySelector('.pack__price').appendChild(was);
        }
        if (was) {
          was.hidden = !p.was;
          if (p.was) was.lastChild.textContent = p.was;
        }
      });
      var cur = current();
      if (cur && radios.some(function (r) { return r.checked && r.disabled; })) {
        var free = radios.filter(function (r) { return !r.disabled; })[0];
        if (free) cur = { id: free.value };
      }
      if (cur) select(cur.id);
      return;
    }
    var now = current();
    if (now) select(now.id);
  }
  styleRadios.forEach(function (r) {
    r.addEventListener('change', function () { if (r.checked) setStyle(r.value, r); });
  });

  var start = current();
  if (start) select(start.id);
  var startStyle = currentStyle();          // also corrects a style the browser restored on reload
  if (startStyle && shopStyles.length) setStyle(startStyle.id);

  /* ---------- 2 · add to cart ---------- */
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var cur = current();
      if (!cur) return;
      var shop = window.NX_SHOPIFY;
      var vid = cur.variant || (shop && shop.variants && shop.variants[cur.id]);
      if (shop && vid) {
        atc.disabled = true;
        atc.setAttribute('aria-busy', 'true');
        fetch((window.Shopify && window.Shopify.routes ? window.Shopify.routes.root : '/') + 'cart/add.js', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ items: [{ id: Number(vid), quantity: 1 }] })
        }).then(function (res) {
          if (!res.ok) throw new Error('cart ' + res.status);
          window.location.href = shop.after_add || '/cart';
        }).catch(function () {
          atc.disabled = false;
          atc.removeAttribute('aria-busy');
          if (note) note.textContent = 'Something went wrong. Please try again, or write to us.';
        });
        return;
      }
      // Prototype: no cart here. Log the selection and confirm it on screen.
      if (window.console) console.info('[Norolax prototype] add to cart:', cur);
      if (note) note.textContent = 'Prototype: ' + (cur.style_name ? cur.style_name + ', ' : '') + cur.title + ' (' + cur.price + ') would go to the cart.';
      window.NX_LAST_ADD = cur;
    });
  }

  /* ---------- 3 · sticky bar ---------- */
  var sticky = $('#sticky');
  if (sticky && atc) {
    sticky.hidden = false;
    var shown = null;   // unknown, so the first setShown(false) applies inert and aria-hidden
    var setShown = function (on) {
      if (on === shown) return;
      shown = on;
      sticky.classList.toggle('is-shown', on);
      sticky.setAttribute('aria-hidden', on ? 'false' : 'true');
      if ('inert' in sticky) sticky.inert = !on;
      document.body.classList.toggle('has-sticky', on);
      if (on) document.documentElement.style.setProperty('--sticky-h', sticky.offsetHeight + 'px');
    };
    setShown(false);
    var check = function (rect) {
      var r = rect || atc.getBoundingClientRect();
      // Show only once the Add to cart button is fully above the screen; hide whenever any of it is visible.
      setShown(r.bottom < 0);
    };
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { check(en.boundingClientRect); });
      }, { threshold: [0, 1] }).observe(atc);
    } else {
      window.addEventListener('scroll', function () { check(); }, { passive: true });
    }
    check();
    var btn = $('[data-cta="sticky"]', sticky);
    btn.addEventListener('click', function () {
      var target = $('#buy');
      target.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
      var sel = $('#packs-5 .pack__radio:checked') || $('#packs-5 .pack__radio');
      if (sel) setTimeout(function () { sel.focus({ preventScroll: true }); }, reduce ? 0 : 450);
    });
  }

  /* ---------- 4 · gallery: the first image plays peel, press, wear (two frames fade over it, CSS); the rest are stills ---------- */
  var main = $('.gal__main');
  var img = $('#gal-img');
  var anim = main && $('.gal__anim', main);
  if (anim) {
    // The two frames carry data-src: they load once the page has loaded (the still first frame is the LCP image and
    // keeps the bandwidth), and never for reduced motion, where the still stays. The loop starts when both are in,
    // so it never fades to an empty frame.
    var frames = $$('img', anim);
    var ready = function () { if (frames.every(function (f) { return f.complete && f.naturalWidth > 0; })) main.classList.add('is-ready'); };
    var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var fetchFrames = function () {
      frames.forEach(function (f) {
        f.addEventListener('load', ready);
        if (f.dataset.srcset) f.srcset = f.dataset.srcset;
        if (f.dataset.src) f.src = f.dataset.src;
      });
      ready();
    };
    if (!still) {
      var later = function () { setTimeout(fetchFrames, 1200); };
      if (document.readyState === 'complete') later(); else window.addEventListener('load', later);
    }
  } else if (main) {
    main.classList.remove('is-anim');
  }
  $$('.gal__thumb').forEach(function (t) {
    t.addEventListener('click', function () {
      $$('.gal__thumb').forEach(function (o) { o.classList.toggle('is-on', o === t); o.setAttribute('aria-pressed', o === t ? 'true' : 'false'); });
      if (t.dataset.srcset) { img.srcset = t.dataset.srcset; } else { img.removeAttribute('srcset'); }
      img.src = t.dataset.src;
      img.alt = t.dataset.alt || '';
      main.classList.toggle('is-anim', !!anim && t.dataset.anim === '1');
      main.classList.toggle('is-contain', t.dataset.fit === 'contain');
      main.classList.toggle('is-model', t.dataset.model === '1');   // the word Model shows on the main image too (docs/08)
    });
  });

  /* ---------- 5 · review aid: add ?steps to the address to see the 20 steps of the structure labelled ---------- */
  if (/[?&]steps\b/.test(location.search)) {
    var NAMES = ['', 'Hero image or GIF: product in action', 'Headline: problem, promise, dream outcome', 'Summary: unique solution mechanism',
      'Key benefits with guarantee', 'Call to action with offer', 'State the problem', 'Problem mechanism: the root cause',
      'Solution mechanism: how it uniquely solves it', 'Why other solutions fall short', 'Why our solution is effective',
      'Before and after', 'Proof elements', 'Big promise and dream outcome', 'Usage instructions', 'Ironclad guarantee',
      'Irresistible offer with urgency', 'Scarcity', 'Customer reviews with images', 'FAQs', 'Customer service options'];
    document.documentElement.classList.add('show-steps');
    $$('[data-section]').forEach(function (el) {
      var n = parseInt(el.dataset.section, 10);
      if (!NAMES[n]) return;
      var b = document.createElement('span');
      b.className = 'stepmark';
      b.setAttribute('aria-hidden', 'true');
      b.textContent = 'STEP ' + n + ' · ' + NAMES[n];
      el.insertBefore(b, el.firstChild);
    });
    $$('[data-stepmark]').forEach(function (el) {   // a chapter inside a step that carries its own label (8e, the founder)
      var b = document.createElement('span');
      b.className = 'stepmark';
      b.setAttribute('aria-hidden', 'true');
      b.textContent = 'STEP ' + el.dataset.stepmark;
      el.insertBefore(b, el.firstChild);
    });
    var faq = $('[data-section="19-faq"]');
    if (faq && !$('[data-section="18-reviews"]')) {
      var m = document.createElement('p');
      m.className = 'stepmark stepmark--missing';
      m.textContent = 'STEP 18 · ' + NAMES[18] + ': hidden until real reviews exist (toggles.reviews_wall)';
      faq.parentNode.insertBefore(m, faq);
    }
  }
})();
