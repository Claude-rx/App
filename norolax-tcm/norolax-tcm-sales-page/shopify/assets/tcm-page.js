/* Norolax TCM sales page · behaviour (vanilla, no framework)
   1. Pack selector: step 5 and step 16 radios stay in sync; Add to cart label, sticky bar and the live region follow.
   2. Add to cart: the prototype logs the pack; on Shopify (window.NX_SHOPIFY) it posts the pack's variant
      (data-variant on the radio, else NX_SHOPIFY.variants) to /cart/add.js and opens the cart.
   3. Sticky bar (second and last CTA): shown once Add to cart has scrolled above the screen, hidden while it is
      on screen; its button scrolls back to step 5 and focuses the selected pack.
   4. Gallery: thumbnails swap the main image.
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
    return r ? { id: r.value, price: r.dataset.price, title: r.dataset.title, variant: r.dataset.variant } : null;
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
  var start = current();
  if (start) select(start.id);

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
      if (note) note.textContent = 'Prototype: ' + cur.title + ' (' + cur.price + ') would go to the cart.';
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

  /* ---------- 4 · gallery ---------- */
  var main = $('.gal__main');
  var img = $('#gal-img');
  $$('.gal__thumb').forEach(function (t) {
    t.addEventListener('click', function () {
      $$('.gal__thumb').forEach(function (o) { o.classList.toggle('is-on', o === t); o.setAttribute('aria-pressed', o === t ? 'true' : 'false'); });
      if (t.dataset.srcset) { img.srcset = t.dataset.srcset; } else { img.removeAttribute('srcset'); }
      img.src = t.dataset.src;
      img.alt = t.dataset.alt || '';
      main.classList.toggle('is-contain', t.dataset.fit === 'contain');
    });
  });
})();
