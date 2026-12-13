/* GAILC store behaviours: drawers, cart, product form, gallery, collection sorting.
   Dependency-free, loaded with defer. Every feature degrades to a plain link or form post without it. */
(function () {
  'use strict';
  var G = window.GAILC || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function money(cents) {
    var fmt = G.moneyFormat || '${{amount}}';
    var n = (cents / 100).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    var noDec = String(Math.round(cents / 100)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return fmt.replace(/\{\{\s*amount_no_decimals\s*\}\}/, noDec).replace(/\{\{\s*amount[a-z_]*\s*\}\}/, n).replace(/<[^>]+>/g, '');
  }

  /* ---------- Drawers (menu, cart): focus trap, Escape, overlay, focus return ---------- */
  var lastFocus = null;
  function focusables(el) {
    return $$('a[href],button:not([disabled]),input:not([disabled]):not([type="hidden"]),select,textarea,summary,[tabindex]:not([tabindex="-1"])', el)
      .filter(function (n) { return n.offsetParent !== null; });
  }
  function openDrawer(id, opener) {
    var d = document.getElementById(id);
    if (!d || !d.hidden) return;
    lastFocus = opener || document.activeElement;
    d.hidden = false;
    document.documentElement.classList.add('g-lock');
    requestAnimationFrame(function () { d.classList.add('is-open'); });
    var panel = $('[role="dialog"]', d);
    if (panel) panel.focus();
    $$('[data-g-drawer-open="' + id + '"]').forEach(function (b) { b.setAttribute('aria-expanded', 'true'); });
  }
  function closeDrawer(d) {
    if (!d || d.hidden) return;
    d.classList.remove('is-open');
    d.hidden = true;
    document.documentElement.classList.remove('g-lock');
    $$('[data-g-drawer-open="' + d.id + '"]').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  document.addEventListener('click', function (e) {
    var o = e.target.closest('[data-g-drawer-open]');
    if (o) { e.preventDefault(); openDrawer(o.getAttribute('data-g-drawer-open'), o); return; }
    var c = e.target.closest('[data-g-drawer-close]');
    if (c) { e.preventDefault(); closeDrawer(c.closest('[data-g-drawer]')); return; }
    var cartOpen = e.target.closest('[data-g-cart-open]');
    if (cartOpen && document.getElementById('g-cart-drawer') && !document.body.classList.contains('g-t-cart')) {
      e.preventDefault(); openDrawer('g-cart-drawer', cartOpen);
    }
  });
  document.addEventListener('keydown', function (e) {
    var open = $('[data-g-drawer]:not([hidden])');
    if (!open) return;
    if (e.key === 'Escape') { closeDrawer(open); return; }
    if (e.key !== 'Tab') return;
    var f = focusables(open);
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && (document.activeElement === first || document.activeElement === $('[role="dialog"]', open))) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  /* Header panels (mega menu, search): one open at a time, click outside closes, search gets focus */
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-g-toggle]');
    $$('.g-site-header [data-g-toggle][aria-expanded="true"]').forEach(function (b) {
      if (b === t) return;
      var p = $(b.getAttribute('data-g-toggle'));
      if (p && !(p.contains(e.target))) { p.hidden = true; b.setAttribute('aria-expanded', 'false'); }
    });
    if (t && t.getAttribute('data-g-toggle') === '#g-search-panel') {
      setTimeout(function () { var i = $('#g-search-input'); if (i && !i.closest('[hidden]')) i.focus(); }, 30);
    }
  });

  /* ---------- Cart ---------- */
  function refreshCart(openAfter) {
    return fetch((G.root || '/') + '?sections=gailc-site-cart', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        var html = data['gailc-site-cart'];
        var drawer = document.getElementById('g-cart-drawer');
        if (!html || !drawer) return;
        var tmp = document.createElement('div');
        tmp.innerHTML = html;
        var fresh = $('#g-cart-drawer', tmp);
        if (!fresh) return;
        var panel = $('.g-cartdrawer', drawer), freshPanel = $('.g-cartdrawer', fresh);
        panel.innerHTML = freshPanel.innerHTML;
        var inner = $('[data-g-cart-inner]', panel);
        setCount(inner ? parseInt(inner.getAttribute('data-count') || '0', 10) : 0);
        $$('[data-g-qty]', panel).forEach(function (w) { w.dispatchEvent(new Event('change')); });
        if (openAfter) openDrawer('g-cart-drawer');
      });
  }
  function setCount(n) {
    $$('[data-g-cart-count]').forEach(function (el) { el.textContent = n; el.hidden = n < 1; });
    $$('[data-g-cart-label]').forEach(function (el) { el.setAttribute('aria-label', 'Cart, ' + n + (n === 1 ? ' item' : ' items')); });
  }
  function post(url, body) {
    return fetch(url, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw j; return j; }); });
  }
  function addToCart(id, qty, extra) {
    var body = { items: [Object.assign({ id: Number(id), quantity: qty || 1 }, extra || {})] };
    return post((G.cartAdd || '/cart/add') + '.js', body);
  }
  function changeLine(key, qty) {
    return post((G.cartChange || '/cart/change') + '.js', { id: key, quantity: qty });
  }
  document.addEventListener('change', function (e) {
    var input = e.target.closest('[data-g-cart-qty]');
    if (!input) return;
    var line = input.closest('[data-key]');
    if (!line) return;
    line.classList.add('is-busy');
    changeLine(line.getAttribute('data-key'), Math.max(0, parseInt(input.value || '0', 10)))
      .then(function () { return onCartChanged(); })
      .catch(function () { line.classList.remove('is-busy'); onCartChanged(); });
  });
  document.addEventListener('click', function (e) {
    var rm = e.target.closest('[data-g-cart-remove]');
    if (rm) {
      var line = rm.closest('[data-key]');
      line.classList.add('is-busy');
      changeLine(line.getAttribute('data-key'), 0).then(onCartChanged, onCartChanged);
      return;
    }
    var quick = e.target.closest('[data-g-quick-add]');
    if (quick) {
      e.preventDefault();
      quick.disabled = true;
      addToCart(quick.getAttribute('data-g-quick-add'), 1)
        .then(function () { return onCartChanged(true); })
        .catch(function () { window.location.href = G.cartUrl || '/cart'; })
        .then(function () { quick.disabled = false; });
    }
  });
  function onCartChanged(open) {
    if (document.body.classList.contains('g-t-cart')) { window.location.reload(); return Promise.resolve(); }
    return refreshCart(open);
  }

  /* ---------- Product form: packs, price, gallery, add to cart ---------- */
  $$('[data-g-product]').forEach(function (root) {
    var dataEl = $('[data-g-product-json]', root);
    var variants = [];
    try { variants = JSON.parse(dataEl.textContent); } catch (err) { variants = []; }
    var form = $('form[data-g-product-form]', root);
    var idInput = form && $('input[name="id"]', form);
    var btn = form && $('[data-g-atc]', form);
    var status = $('[data-g-atc-status]', root);
    var sticky = $('[data-g-sticky-atc]');

    function find(id) { return variants.filter(function (v) { return String(v.id) === String(id); })[0]; }
    var planInput = form && $('[data-g-plan-input]', form);
    function planOf(v) {
      var id = planInput && planInput.value;
      return id && v && v.plans && v.plans[id] ? v.plans[id] : null;
    }
    function priceHtml(v) {
      var pl = planOf(v);
      if (pl && pl[0] > 0) {
        var ph = '<span class="g-price__now">' + money(pl[0]) + '</span><span class="g-price__per">per delivery</span>';
        if (pl[1] > pl[0]) ph += '<s class="g-price__was">' + money(pl[1]) + '</s><span class="g-badge g-badge--yellow g-price__save">Save ' + Math.round((pl[1] - pl[0]) * 100 / pl[1]) + '%</span>';
        return ph;
      }
      if (!v || !(v.price > 0)) return G.preview ? '<span class="g-todo">[CONFIRM: price]</span>' : '';
      var sale = v.compare_at_price && v.compare_at_price > v.price;
      var h = '<span class="g-price__now">' + money(v.price) + '</span>';
      if (sale) {
        var pct = Math.round((v.compare_at_price - v.price) * 100 / v.compare_at_price);
        h += '<s class="g-price__was">' + money(v.compare_at_price) + '</s>';
        if (pct >= 1) h += '<span class="g-badge g-badge--yellow g-price__save">Save ' + pct + '%</span>';
      }
      return h;
    }
    function syncPlans(v) {
      // Show only the plans this variant has; fall back to one-time when the chosen plan does not cover it.
      var fs = $('[data-g-plan]', root);
      if (!fs || !planInput) return;
      var ids = v && v.plans ? Object.keys(v.plans) : [];
      $$('[data-g-plan-opt]', fs).forEach(function (el) { el.hidden = ids.indexOf(el.getAttribute('data-g-plan-opt')) < 0; });
      fs.hidden = ids.length === 0 && !planInput.value;
      if (planInput.value && ids.indexOf(planInput.value) < 0) {
        planInput.value = '';
        var once = $('[data-g-plan-choice][value=""]', fs);
        if (once) once.checked = true;
        fs.hidden = ids.length === 0;
      }
      $$('[data-g-plan-save]', fs).forEach(function (el) {
        var pp = v && v.plans && v.plans[el.getAttribute('data-g-plan-save')];
        el.textContent = pp && pp[1] > pp[0] ? 'Save ' + Math.round((pp[1] - pp[0]) * 100 / pp[1]) + '%' : 'Subscribe';
      });
    }
    function select(v) {
      if (!v) return;
      if (idInput) idInput.value = v.id;
      syncPlans(v);
      $$('[data-g-price-live]', root).concat(sticky ? $$('[data-g-price-live]', sticky) : []).forEach(function (el) { el.innerHTML = priceHtml(v); });
      $$('[data-g-variant-name]', root).forEach(function (el) { el.textContent = v.title; });
      $$('[data-g-plan-once]', root).forEach(function (el) { el.textContent = v.price > 0 ? money(v.price) : ''; });
      $$('[data-g-plan-price]', root).forEach(function (el) {
        var pp = v.plans && v.plans[el.getAttribute('data-g-plan-price')];
        el.textContent = pp && pp[0] > 0 ? money(pp[0]) : '';
      });
      var blocked = !v.available || (!(v.price > 0) && !G.preview);
      $$('[data-g-atc]').forEach(function (b) {
        b.disabled = blocked;
        var label = $('[data-g-atc-label]', b) || b;
        label.textContent = !v.available ? (v.price > 0 ? 'Sold out' : 'Available soon') : (!(v.price > 0) && !G.preview ? 'Available soon' : (b.getAttribute('data-label') || 'Add to cart'));
      });
      if (v.media_id) {
        var slide = $('[data-g-media-id="' + v.media_id + '"]', root);
        if (slide) showSlide(slide);
      }
      if (history.replaceState) {
        var u = new URL(window.location.href);
        u.searchParams.set('variant', v.id);
        history.replaceState({}, '', u.toString());
      }
    }
    root.addEventListener('change', function (e) {
      var r = e.target.closest('[data-g-variant-input]');
      if (r) select(find(r.value));
      var pc = e.target.closest('[data-g-plan-choice]');
      if (pc && planInput) { planInput.value = pc.value; select(find(idInput.value)); }
    });

    // Gallery
    var track = $('[data-g-gallery-track]', root);
    function showSlide(slide) {
      if (!track) return;
      track.scrollTo({ left: slide.offsetLeft - track.offsetLeft, behavior: 'smooth' });
      setActiveThumb(slide.getAttribute('data-g-media-id'));
    }
    function setActiveThumb(id) {
      $$('[data-g-thumb]', root).forEach(function (t) { t.setAttribute('aria-current', String(t.getAttribute('data-g-thumb') === String(id))); });
    }
    root.addEventListener('click', function (e) {
      var t = e.target.closest('[data-g-thumb]');
      if (!t) return;
      var slide = $('[data-g-media-id="' + t.getAttribute('data-g-thumb') + '"]', root);
      if (slide) showSlide(slide);
    });
    if (track && 'IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) setActiveThumb(en.target.getAttribute('data-g-media-id')); });
      }, { root: track, threshold: 0.6 });
      $$('[data-g-media-id]', track).forEach(function (s) { io.observe(s); });
    }

    // Add to cart
    if (form) {
      form.addEventListener('submit', function (e) {
        if (!window.fetch) return;
        e.preventDefault();
        var qty = parseInt(($('input[name="quantity"]', form) || {}).value || '1', 10);
        var plan = $('input[name="selling_plan"]', form);
        var extra = plan && plan.value ? { selling_plan: Number(plan.value) } : null;
        $$('[data-g-atc]').forEach(function (b) { b.setAttribute('aria-busy', 'true'); });
        if (status) { status.hidden = true; status.textContent = ''; }
        addToCart(idInput.value, qty, extra)
          .then(function () { return onCartChanged(true); })
          .catch(function (err) {
            if (status) {
              status.hidden = false;
              status.textContent = (err && (err.description || err.message)) || 'We could not add that. Please try again.';
            }
          })
          .then(function () { $$('[data-g-atc]').forEach(function (b) { b.removeAttribute('aria-busy'); }); });
      });
    }
    // Sticky bar button submits the main form
    if (sticky) {
      var sb = $('[data-g-sticky-submit]', sticky);
      if (sb && form) sb.addEventListener('click', function () { if (form.requestSubmit) form.requestSubmit(); else form.submit(); });
    }
  });

  /* ---------- Collection: sort select ---------- */
  $$('[data-g-sort]').forEach(function (sel) {
    sel.addEventListener('change', function () {
      var u = new URL(window.location.href);
      u.searchParams.set('sort_by', sel.value);
      u.searchParams.delete('page');
      window.location.href = u.toString();
    });
  });

  /* Review filter chips (reviews page): show cards for one product group */
  $$('[data-g-filter-group]').forEach(function (group) {
    group.addEventListener('click', function (e) {
      var b = e.target.closest('[data-g-filter]');
      if (!b) return;
      var val = b.getAttribute('data-g-filter');
      $$('[data-g-filter]', group).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      var scope = document.getElementById(group.getAttribute('data-g-filter-group'));
      $$('[data-g-filter-item]', scope).forEach(function (it) {
        it.hidden = !(val === 'all' || it.getAttribute('data-g-filter-item') === val);
      });
    });
  });

  window.GAILC = Object.assign(G, { openDrawer: openDrawer, refreshCart: refreshCart, addToCart: addToCart });
})();
