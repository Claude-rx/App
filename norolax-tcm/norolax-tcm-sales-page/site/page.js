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
    return { id: r.value, price: r.dataset.price, title: r.dataset.title, variant: r.dataset.variant, img: r.dataset.img,
      was: r.dataset.was, save: r.dataset.save, pct: pctOf(r.dataset.was, r.dataset.price),
      boxes: parseInt(r.dataset.boxes, 10) || parseInt(r.dataset.title, 10) || 0,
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
    $$('[data-bind="was"]').forEach(function (el) { el.textContent = cur.was || ''; });
    $$('[data-bind="save"]').forEach(function (el) { el.textContent = cur.save || ''; });
    $$('.stack-v__total').forEach(function (el) { el.hidden = !cur.save; });
    $$('[data-bind-sr]').forEach(function (el) { el.textContent = cur.title + ', ' + cur.price; });
    if (cur.img) $$('[data-bind-img]').forEach(function (img) {   /* step 16: the bundle photo follows the offer */
      var old = img.getAttribute('data-bind-img');                 /* swap the id inside each URL: works for the prototype */
      if (!old || old === cur.img) return;                         /* paths and for Shopify asset URLs alike */
      img.srcset = img.srcset.split(old).join(cur.img);
      img.src = img.getAttribute('src').split(old).join(cur.img);
      var n = parseInt(cur.title, 10);
      if (n) img.alt = img.alt.replace(/^\d+ Norolax book box(es)?/, n + ' Norolax book box' + (n > 1 ? 'es' : ''));
      img.setAttribute('data-bind-img', cur.img);
    });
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
        r.dataset.was = p.was || '';
        r.dataset.save = p.save || '';
        r.disabled = !p.available;
        if (!card) return;
        text(card, '.pack__now', p.price);
        text(card, '.pack__per', p.per);
        var save = card.querySelector('.pack__save');               // v10: the saving in dollars ("Save $78")
        if (save) { save.hidden = !p.save; if (p.save) save.textContent = 'Save ' + p.save; }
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

  /* ==== v10 OFFER ==== the free gifts (step 5) follow the pack: a gift unlocks once the pack holds its box count
     (data-unlock on the tile; "Unlocks at 8 boxes" while locked), a meter fills stop by stop as the pack grows (2, 5,
     8 boxes: what each stop brings), the line under it says what this pack unlocked and what the next one adds, every
     card lists the gifts it brings, and the check under the button and the step 16 value stack name them. The gifts
     are on the page only in sample builds, or once they are real (toggles.welcome_kit; on Shopify the section switch or
     the preview theme). A gift with a "worth" value (struck price on its tile, "$25+" = at least $25) adds to the
     stack's total; without one it just says Free. Same words as tools/build_sections.py (kit_line). */
  function num(s) { var n = parseFloat(String(s || '').replace(/[^\d.]/g, '')); return isNaN(n) ? 0 : n; }
  function money(like, v) {          // the symbol of the shop's own prices: "$78" and 72 give "$72"
    var pre = (String(like || '').match(/^[^\d]*/) || [''])[0] || '$';
    return pre + (Math.abs(v - Math.round(v)) < 0.005 ? Math.round(v).toLocaleString('en-US') : v.toFixed(2));
  }
  function pctOf(was, price) {       // "Save 50%": computed from the struck single-box price, never typed
    var w = num(was), p = num(price);
    return w > p && p > 0 ? Math.round((w - p) * 100 / w) + '%' : '';
  }
  function andList(xs) { return xs.length < 2 ? (xs[0] || '') : xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1]; }
  var kit = $('#kit-5');
  var gifts = kit ? $$('.kit__g', kit).map(function (g) {
    var v = $('.kit__val s', g), t = v ? v.textContent.trim() : '', nm = $('.kit__name', g);
    var name = nm ? nm.textContent.trim() : '';
    return { el: g, unlock: parseInt(g.getAttribute('data-unlock'), 10) || 0, name: name, short: g.getAttribute('data-short') || name,
      call: g.getAttribute('data-call') || name, value: num(t), plus: t.indexOf('+') > -1, text: t };
  }).sort(function (a, b) { return a.unlock - b.unlock; }) : [];
  function giftsFor(boxes) { return gifts.filter(function (g) { return boxes >= g.unlock; }); }
  function kitLine(boxes) {
    var mine = giftsFor(boxes).map(function (g) { return g.call; });
    var next = gifts.filter(function (g) { return boxes < g.unlock; })[0];
    if (!gifts.length) return '';
    if (!mine.length) return 'Choose ' + next.unlock + ' boxes to unlock ' + next.call + '.';
    if (next) return 'You unlocked ' + andList(mine) + '. Choose ' + next.unlock + ' boxes to add ' + next.call + '.';
    return 'You unlocked ' + andList(mine) + '.';
  }
  var packStops = radios.filter(function (r) { return r.name === 'pack'; }).map(function (r) {
    return { boxes: parseInt(r.dataset.boxes, 10) || 0, free: parseInt(r.dataset.free, 10) || 0 };
  });
  var meter = kit && $('.kit__meter', kit);
  if (gifts.length) {
    kit.classList.add('is-live');                                   // locked tiles grey out only once the script runs
    kit.style.setProperty('--gifts', gifts.length);
    if (meter && packStops.length) {                                // one stop per pack (Shopify: from the variants)
      meter.textContent = '';
      packStops.forEach(function (p) {
        var k = giftsFor(p.boxes).length, li = document.createElement('li'), dot = document.createElement('span'),
          at = document.createElement('b'), get = document.createElement('span');
        li.className = 'kit__stop';
        li.setAttribute('data-at', p.boxes);
        dot.className = 'kit__dot';
        at.className = 'kit__at';
        at.textContent = p.boxes + ' boxes';
        get.className = 'kit__get';
        get.textContent = (p.free ? p.free + ' free' : 'no box free') + (k ? ' + ' + k + ' gift' + (k > 1 ? 's' : '') : '');
        li.appendChild(dot); li.appendChild(at); li.appendChild(get);
        meter.appendChild(li);
      });
    }
    radios.forEach(function (r) {                                   // the gift chips on each card
      var card = r.closest('.pack'), box = card && card.querySelector('.pack__gifts');
      var mine = giftsFor(parseInt(r.dataset.boxes, 10) || 0);
      if (!box) return;
      box.textContent = '';
      if (!mine.length) return;
      var lead = document.createElement('span');
      lead.className = 'vh';
      lead.textContent = 'Free gifts: ';
      box.appendChild(lead);
      mine.forEach(function (g) {
        var c = document.createElement('span');
        c.className = 'pack__gift';
        c.textContent = g.short;
        box.appendChild(c);
      });
    });
    var all = gifts.filter(function (g) { return g.value; });
    $$('[data-kit-worth]').forEach(function (el) {
      el.textContent = money(radios[0] && radios[0].dataset.price, all.reduce(function (a, g) { return a + g.value; }, 0));
    });
  }
  var stack = $('[data-stack]');
  function offerFollow(cur) {
    var mine = giftsFor(cur.boxes);
    gifts.forEach(function (g) {
      var on = cur.boxes >= g.unlock, lock = $('.kit__lock', g.el);
      g.el.classList.toggle('is-on', on);
      if (lock) lock.textContent = on ? '' : 'Unlocks at ' + g.unlock + ' boxes';
    });
    if (meter) {
      var stops = $$('.kit__stop', meter), at = 0;
      stops.forEach(function (li, i) {
        var on = (parseInt(li.getAttribute('data-at'), 10) || 0) <= cur.boxes;
        li.classList.toggle('is-on', on);
        if (on) at = i;
      });
      meter.style.setProperty('--stops', stops.length || 1);
      meter.style.setProperty('--fill', stops.length > 1 ? +(at / (stops.length - 1)).toFixed(3) : 1);
    }
    var now = andList(mine.map(function (g) { return g.call; }));
    $$('[data-kit-sum]').forEach(function (el) { el.textContent = kitLine(cur.boxes); });
    $$('[data-kit-now]').forEach(function (el) { el.textContent = now; });
    $$('[data-kit-check]').forEach(function (el) { el.hidden = !now; });
    $$('[data-bind="pct"]').forEach(function (el) { el.textContent = cur.pct; });
    $$('[data-pct-row]').forEach(function (el) { el.hidden = !cur.pct; });
    if (stack) {                                                    // step 16: one row per gift this pack brings
      $$('.stack-v__gift', stack).forEach(function (li) { li.parentNode.removeChild(li); });
      var after = stack.firstElementChild;
      mine.forEach(function (g) {
        var li = document.createElement('li'), t = document.createElement('span'), b = document.createElement('b'),
          v = document.createElement(g.text ? 's' : 'b');
        li.className = 'stack-v__gift';
        t.appendChild(document.createTextNode('Free gift: '));
        b.textContent = g.name;
        t.appendChild(b);
        v.className = 'stack-v__v';
        v.textContent = g.text || 'Free';
        li.appendChild(t);
        li.appendChild(document.createTextNode(' '));   // read as "... Guide $19", not "Guide$19"
        li.appendChild(v);
        if (after) after.parentNode.insertBefore(li, after.nextSibling); else stack.appendChild(li);
        after = li;
      });
    }
    var boxes = cur.was || cur.price, giftsV = mine.reduce(function (a, g) { return a + g.value; }, 0);
    $$('[data-bind="boxval"]').forEach(function (el) { el.textContent = boxes; });
    var plus = mine.some(function (g) { return g.plus; }) ? '+' : '', total = num(boxes) + giftsV;
    $$('[data-bind="total"]').forEach(function (el) { el.textContent = money(cur.price, total) + plus; });
    $$('.stack-v__total [data-bind="save"]').forEach(function (el) {   // the stack's saving: its total value less today's price
      el.textContent = total > num(cur.price) ? money(cur.price, total - num(cur.price)) + plus : '';
    });
    $$('.stack-v__total').forEach(function (el) { el.hidden = !(total > num(cur.price)); });
    $$('.stack-v__save').forEach(function (el) { el.hidden = !(total > num(cur.price)); });
  }
  document.addEventListener('nx:pack', function (e) { offerFollow(e.detail); });

  var start = current();
  if (start) select(start.id);
  var startStyle = currentStyle();          // also corrects a style the browser restored on reload
  if (startStyle && shopStyles.length) setStyle(startStyle.id);

  /* ==== v10 BEFORE / AFTER ==== step 11: on phones each pair is one big frame. A tap on Before / After shows that half;
     while a frame is on screen it flips on its own every 2.8 s (never with reduced motion, and not after a tap). From
     768 px both halves are side by side and nothing flips. */
  $$('[data-bax]').forEach(function (c) {
    var btns = $$('.bax__btn', c), timer = null, held = false, wide = window.matchMedia('(min-width: 768px)');
    function show(v) {
      c.classList.toggle('is-after', v === 'a');
      btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-v') === v ? 'true' : 'false'); });
    }
    function stop() { clearInterval(timer); timer = null; }
    function play() {
      if (reduce || held || timer || wide.matches) return;
      timer = setInterval(function () { show(c.classList.contains('is-after') ? 'b' : 'a'); }, 2800);
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () { held = true; stop(); show(b.getAttribute('data-v')); });
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) play(); else stop(); });
      }, { threshold: 0.6 }).observe(c);
    }
  });

  /* ==== v10 ROOT PROBLEM LOOP ==== act 1: the four drawings play in turn while the loop is on screen (a step every
     3.4 s), the matching step lights, a bar runs under the picture. A tap on a step shows its picture and holds it for
     8 s. Reduced motion: no autoplay; the steps still switch the picture. */
  $$('[data-cycle]').forEach(function (c) {
    var frames = $$('.cycle__f', c), btns = $$('.cycle__btn', c), bar = $('.cycle__bar', c);
    var i = 0, timer = null, hold = null, seen = false, DUR = 3400;
    if (frames.length < 2) return;
    c.style.setProperty('--cycle-dur', DUR / 1000 + 's');
    function runBar() {
      if (!bar) return;
      bar.classList.toggle('is-run', false);
      void bar.offsetWidth;                                         // restart the bar's animation
      if (timer) bar.classList.toggle('is-run', true);
    }
    function show(n) {
      i = n;
      frames.forEach(function (f, k) { f.classList.toggle('is-on', k === n); });
      btns.forEach(function (b, k) {
        b.setAttribute('aria-pressed', k === n ? 'true' : 'false');
        b.parentNode.classList.toggle('is-on', k === n);
      });
      runBar();
    }
    function play() {
      if (reduce || timer || !seen) return;
      timer = setInterval(function () { show((i + 1) % frames.length); }, DUR);
      c.classList.toggle('is-playing', true);
      runBar();
    }
    function stop() {
      clearInterval(timer);
      timer = null;
      c.classList.toggle('is-playing', false);
      runBar();
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        stop();
        show(parseInt(b.getAttribute('data-i'), 10) || 0);
        clearTimeout(hold);
        hold = setTimeout(play, 8000);
      });
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) { seen = e.isIntersecting; if (seen) play(); else stop(); });
      }, { threshold: 0.35 }).observe(c);
    }
  });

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
  var thumbs = $$('.gal__thumb');
  var strip = $('.gal__thumbs');
  var count = main && $('.gal__count', main);
  var at = function () { for (var i = 0; i < thumbs.length; i++) if (thumbs[i].classList.contains('is-on')) return i; return 0; };
  var show = function (t) {
    thumbs.forEach(function (o) { o.classList.toggle('is-on', o === t); o.setAttribute('aria-pressed', o === t ? 'true' : 'false'); });
    if (t.dataset.srcset) { img.srcset = t.dataset.srcset; } else { img.removeAttribute('srcset'); }
    img.src = t.dataset.src;
    img.alt = t.dataset.alt || '';
    main.classList.toggle('is-anim', !!anim && t.dataset.anim === '1');
    main.classList.toggle('is-contain', t.dataset.fit === 'contain');
    main.classList.toggle('is-model', t.dataset.model === '1');   // the word Model shows on the main image too (docs/08)
    main.classList.toggle('is-slide', t.dataset.slide === '1');   // a story slide: its own words, no chip or badge over it
    main.classList.toggle('is-sample', t.dataset.sample === '1'); // review builds only: says SAMPLE on the main image too
    if (count) count.textContent = (thumbs.indexOf(t) + 1) + ' / ' + thumbs.length;
    if (strip) {                                                  // keep the chosen thumb in view: the strip scrolls, never the page
      var r = t.getBoundingClientRect(), sr = strip.getBoundingClientRect();
      if (r.left < sr.left || r.right > sr.right) strip.scrollBy({ left: r.left - sr.left - (sr.width - r.width) / 2, behavior: reduce ? 'auto' : 'smooth' });
      if (r.top < sr.top || r.bottom > sr.bottom) strip.scrollBy({ top: r.top - sr.top - (sr.height - r.height) / 2, behavior: reduce ? 'auto' : 'smooth' });   // the desktop rail scrolls down
    }
  };
  var go = function (d) { if (thumbs.length > 1) show(thumbs[(at() + d + thumbs.length) % thumbs.length]); };
  thumbs.forEach(function (t) {
    t.addEventListener('click', function () { show(t); });
    t.addEventListener('keydown', function (e) {                  // left and right arrows walk the strip
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      e.preventDefault();
      go(e.key === 'ArrowRight' ? 1 : -1);
      thumbs[at()].focus({ preventScroll: true });
    });
  });
  if (main && thumbs.length > 1) {
    $$('.gal__nav', main).forEach(function (b) {
      b.hidden = false;
      b.addEventListener('click', function () { go(b.classList.contains('gal__nav--next') ? 1 : -1); });
    });
    if (count) { count.hidden = false; count.textContent = (at() + 1) + ' / ' + thumbs.length; }
    // swipe: a mostly sideways drag of 40 px or more on a touch screen or pen; a mouse uses the arrows
    var x0 = null, y0 = 0;
    main.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') { x0 = e.clientX; y0 = e.clientY; } });
    main.addEventListener('pointerup', function (e) {
      if (x0 === null) return;
      var dx = e.clientX - x0, dy = e.clientY - y0;
      x0 = null;
      if (Math.abs(dx) >= 40 && Math.abs(dx) > Math.abs(dy) * 1.5) go(dx < 0 ? 1 : -1);
    });
    main.addEventListener('pointercancel', function () { x0 = null; });
  }

  /* ---------- 5 · review aid: add ?steps to the address to see the 20 steps of the structure labelled ---------- */
  /* ==== v8 PROOF ==== */
  (function () {   // its own scope: the page script shares one function, and names like "shown" are taken
    /* 12 · the paperwork viewer: each document opens larger in one <dialog> (Esc, Close or a tap outside closes it;
       focus goes back to the document). Only the SAMPLE build and the preview theme have .doc__open buttons. */
    var docBtns = $$('.doc__open');
    if (docBtns.length) {
      var dv, dvImg, dvCap, dvTag, dvClose, dvFrom;
      var buildViewer = function () {
        dv = document.createElement('dialog');
        dv.className = 'docview';
        dv.setAttribute('aria-label', 'Document, larger');
        dv.innerHTML = '<button class="docview__close" type="button" aria-label="Close"></button>' +
          '<figure class="docview__fig"><div class="docview__ph"><img class="docview__img" alt="" width="1200" height="1600" decoding="async">' +
          '<span class="ph__tag ph__tag--sample"></span></div><figcaption class="docview__cap"></figcaption></figure>';
        document.body.appendChild(dv);
        dvImg = $('.docview__img', dv); dvCap = $('.docview__cap', dv); dvTag = $('.ph__tag', dv); dvClose = $('.docview__close', dv);
        dvClose.addEventListener('click', function () { dv.close ? dv.close() : dv.removeAttribute('open'); });
        dv.addEventListener('click', function (e) {   // a tap on the backdrop, outside the white frame
          var r = dv.getBoundingClientRect();
          if (e.target === dv && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) dv.close();
        });
        dv.addEventListener('close', function () { if (dvFrom) dvFrom.focus(); });
      };
      docBtns.forEach(function (b) {
        b.addEventListener('click', function () {
          if (!dv) buildViewer();
          dvFrom = b;
          var doc = b.closest('.doc'), im = $('img', b), tag = $('.ph__tag', b) || (doc && $('.doc__stamp', doc));
          dvImg.src = b.getAttribute('data-src') || (im && (im.currentSrc || im.src)) || '';
          dvImg.alt = im ? im.alt : '';
          dvTag.textContent = tag ? tag.textContent : '';
          dvTag.hidden = !tag;
          dvCap.textContent = '';
          ['.doc__k', '.doc__t', '.doc__n', '.doc__s'].forEach(function (sel) {
            var src = doc && $(sel, doc);
            if (!src) return;
            var p = document.createElement('p');
            p.className = src.className;
            p.textContent = src.textContent;
            dvCap.appendChild(p);
          });
          if (dv.showModal) dv.showModal(); else dv.setAttribute('open', '');
          dvClose.focus();
        });
      });
    }

    /* 8 · video reviews (v10): a muted clip plays while half of it is on screen and pauses when it leaves; the button plays
       or pauses it (a pause by hand sticks). Never plays by itself for reduced motion. preload="none": nothing loads before. */
    $$('.vid').forEach(function (card) {
      var v = $('.vid__v', card), btn = $('.vid__play', card);
      if (!v || !btn) return;
      var set = function () {
        var on = !v.paused;
        card.classList.toggle('is-playing', on);
        btn.setAttribute('aria-label', (on ? 'Pause' : 'Play') + ' the sample video');
      };
      var play = function () { var r = v.play(); if (r && r.catch) r.catch(function () {}); };
      v.addEventListener('play', set);
      v.addEventListener('pause', set);
      btn.addEventListener('click', function () {
        if (v.paused) { card.removeAttribute('data-held'); play(); } else { card.setAttribute('data-held', ''); v.pause(); }
      });
      if (!reduce && 'IntersectionObserver' in window) {
        new IntersectionObserver(function (es) {
          es.forEach(function (en) {
            if (en.isIntersecting && !card.hasAttribute('data-held')) play();
            else if (!en.isIntersecting && !v.paused) v.pause();
          });
        }, { threshold: 0.5 }).observe(card);
      }
    });

    /* 18 · review filters: All, With photos, 5 stars, and the plaster style. Hides the cards that do not match and says
       how many are shown (live region). Stars are read from the aria-label, the style from the card's own text. */
    var wall = $('#rvw');
    if (wall) {
      var chips = $$('.rvw__chip', wall), cards = $$('.rvc', wall), lists = $$('.rvw__grid, .rvw__more', wall);
      var count = $('.rvw__count', wall), none = $('.rvw__empty', wall), all = $('.rvw__all', wall);
      /* v11: the wall opens short, the first four reviews, then "Show all 12 reviews"; any filter shows them all */
      var full = function () { wall.classList.remove('is-short'); if (all) all.hidden = true; };
      if (all && cards.length > 4) {
        wall.classList.add('is-short'); all.hidden = false;
        if (count) count.textContent = 'Showing 4 of ' + cards.length + ' reviews';
        all.addEventListener('click', function () {
          full();
          if (count) count.textContent = 'Showing ' + cards.length + ' reviews';
          var next = cards[4] && $('.rvc__t', cards[4]);
          if (next) { next.setAttribute('tabindex', '-1'); next.focus({ preventScroll: true }); }
        });
      }
      var rating = function (c) {
        var s = $('.stars', c), m = s && /Rated (\d+(?:\.\d+)?)/.exec(s.getAttribute('aria-label') || '');
        return m ? parseFloat(m[1]) : 0;
      };
      var styleOf = function (c) { var s = $('.rvc__style', c); return s ? s.textContent.toLowerCase() : ''; };
      var match = function (c, f) {
        if (f === 'all') return true;
        if (f === 'photo') return !!$('img', c);
        if (/^\d$/.test(f)) return rating(c) === +f;
        return styleOf(c).indexOf(f) > -1;
      };
      chips.forEach(function (chip) {
        chip.addEventListener('click', function () {
          var f = (chip.getAttribute('data-filter') || 'all').toLowerCase(), n = 0;
          full();
          chips.forEach(function (x) { x.setAttribute('aria-pressed', x === chip ? 'true' : 'false'); });
          cards.forEach(function (c) { var ok = match(c, f); c.hidden = !ok; if (ok) n++; });
          lists.forEach(function (l) { l.hidden = !$$('.rvc', l).some(function (c) { return !c.hidden; }); });
          if (none) none.hidden = n > 0;
          if (count) count.textContent = 'Showing ' + n + (n === 1 ? ' review' : ' reviews');
        });
      });
    }
  })();
  /* ==== /v8 PROOF ==== */

  /* ==== v11 SWIPE ROWS ==== on a phone the proof and the before and after scroll sideways ([data-rail], page.css .rail).
     Under each row: Previous, "2 / 8", Next. Shown only while the row really overflows; smooth unless reduced motion. */
  $$('[data-rail]').forEach(function (rail) {
    var items = rail.children, n = items.length;
    if (n < 2) return;
    var name = rail.getAttribute('aria-label') || 'cards';
    var nav = document.createElement('div');
    nav.className = 'rail__nav'; nav.hidden = true;
    nav.innerHTML = '<button class="rail__btn rail__btn--prev" type="button"></button><span class="rail__count" aria-hidden="true"></span><button class="rail__btn rail__btn--next" type="button"></button>';
    rail.parentNode.insertBefore(nav, rail.nextSibling);
    var prev = nav.children[0], cnt = nav.children[1], next = nav.children[2];
    prev.setAttribute('aria-label', 'Previous: ' + name);
    next.setAttribute('aria-label', 'Next: ' + name);
    var step = function () { return Math.max(1, items[1].offsetLeft - items[0].offsetLeft); };
    var raf = 0;
    var update = function () {
      raf = 0;
      var max = rail.scrollWidth - rail.clientWidth, over = max > 4;
      nav.hidden = !over;
      if (!over) return;
      var x = rail.scrollLeft, i = x >= max - 4 ? n - 1 : Math.min(n - 1, Math.round(x / step()));
      cnt.textContent = (i + 1) + ' / ' + n;
      prev.disabled = x <= 4;
      next.disabled = x >= max - 4;
    };
    var go = function (d) { rail.scrollBy({ left: d * step(), behavior: reduce ? 'auto' : 'smooth' }); };
    prev.addEventListener('click', function () { go(-1); });
    next.addEventListener('click', function () { go(1); });
    rail.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(update); }, { passive: true });
    window.addEventListener('resize', function () { if (!raf) raf = requestAnimationFrame(update); });
    update();
  });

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
