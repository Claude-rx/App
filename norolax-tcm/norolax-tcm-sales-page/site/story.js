/* Norolax story advertorial (docs/16) · the only script on the page, no dependencies.
   1. Every button goes to the sales page with the ad's own parameters (utm_*, fbclid, gclid...) carried along, so
      the sale is credited to the ad. The theme's own ?view= is never carried.
   2. The slim sticky bar (phones only, CSS hides it from 768 px): it shows once the reader is past the first third
      of the story and hides again while the offer section is on screen. Hidden, it is aria-hidden and unfocusable. */
(() => {
  const params = new URLSearchParams(location.search);
  params.delete('view');
  if ([...params.keys()].length) {
    document.querySelectorAll('a[data-cta]').forEach(a => {
      const u = new URL(a.getAttribute('href'), location.href);
      params.forEach((v, k) => { if (!u.searchParams.has(k)) u.searchParams.set(k, v); });
      a.setAttribute('href', u.origin === location.origin ? u.pathname + u.search + u.hash : u.href);
    });
  }

  const bar = document.getElementById('sticky');
  if (!bar) return;
  const btn = bar.querySelector('a');
  const offer = document.getElementById('offer');
  let offerOn = false, shown = null;
  const set = show => {
    if (show === shown) return;
    shown = show;
    bar.classList.toggle('is-shown', show);
    bar.setAttribute('aria-hidden', show ? 'false' : 'true');
    if (btn) btn.tabIndex = show ? 0 : -1;
    document.body.classList.toggle('has-sticky', show);
  };
  const update = () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    set(max > 0 && scrollY > max / 3 && !offerOn);
  };
  if (offer && 'IntersectionObserver' in window) {
    new IntersectionObserver(es => { offerOn = es[es.length - 1].isIntersecting; update(); }).observe(offer);
  }
  addEventListener('scroll', update, { passive: true });
  addEventListener('resize', update);
  update();
})();
