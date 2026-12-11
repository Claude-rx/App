/* GAILC components: small, dependency-free behaviours. Loaded with defer. Everything is progressive:
   the page works without this file (accordions are native <details>, pack cards are native radios). */
(function () {
  'use strict';
  // Quantity stepper
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-g-qty-minus],[data-g-qty-plus]');
    if (!btn) return;
    var wrap = btn.closest('[data-g-qty]');
    var input = wrap && wrap.querySelector('input');
    if (!input) return;
    var min = parseInt(input.min || '1', 10), max = parseInt(input.max || '99', 10);
    var val = parseInt(input.value || String(min), 10) + (btn.hasAttribute('data-g-qty-plus') ? 1 : -1);
    input.value = Math.max(min, Math.min(max, val));
    input.dispatchEvent(new Event('change', { bubbles: true }));
  });
  var syncQty = function (wrap) {
    var input = wrap.querySelector('input');
    var minus = wrap.querySelector('[data-g-qty-minus]'), plus = wrap.querySelector('[data-g-qty-plus]');
    if (!input) return;
    var v = parseInt(input.value || '1', 10);
    if (minus) minus.disabled = v <= parseInt(input.min || '1', 10);
    if (plus) plus.disabled = v >= parseInt(input.max || '99', 10);
  };
  document.querySelectorAll('[data-g-qty]').forEach(function (w) {
    syncQty(w);
    w.addEventListener('change', function () { syncQty(w); });
  });

  // Before / after slider
  document.querySelectorAll('[data-g-ba]').forEach(function (el) {
    var range = el.querySelector('[data-g-ba-range]');
    if (!range) return;
    var set = function () { el.style.setProperty('--g-ba', range.value + '%'); };
    range.addEventListener('input', set);
    set();
  });

  // Sticky add-to-cart: show once the main button has scrolled out of view
  var sticky = document.querySelector('[data-g-sticky-atc]');
  var anchor = document.querySelector('[data-g-atc-anchor]');
  if (sticky && anchor && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var past = !en.isIntersecting && en.boundingClientRect.top < 0;
        sticky.classList.toggle('is-visible', past);
        sticky.setAttribute('aria-hidden', past ? 'false' : 'true');
        sticky.inert = !past;
      });
    }).observe(anchor);
  }

  // Disclosure buttons (mega menu, drawers): [data-g-toggle="#id"], closes on Escape and returns focus
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-g-toggle]');
    if (!t) return;
    var panel = document.querySelector(t.getAttribute('data-g-toggle'));
    if (!panel) return;
    var open = t.getAttribute('aria-expanded') === 'true';
    t.setAttribute('aria-expanded', String(!open));
    panel.hidden = open;
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    document.querySelectorAll('[data-g-toggle][aria-expanded="true"]').forEach(function (t) {
      var panel = document.querySelector(t.getAttribute('data-g-toggle'));
      if (panel) panel.hidden = true;
      t.setAttribute('aria-expanded', 'false');
      t.focus();
    });
  });
})();
