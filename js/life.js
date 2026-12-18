// Life page: map pins turn over one postcard at a time; photo/illustration flip.
(function () {
  var wrap = document.querySelector('[data-postcards]');
  if (!wrap) return;
  var cards = Array.prototype.slice.call(wrap.querySelectorAll('.life-postcard'));
  var pins = Array.prototype.slice.call(document.querySelectorAll('.life-pin[data-place], .life-pc-tab'));
  wrap.classList.add('is-single');
  function show(key, focus) {
    var found = false;
    cards.forEach(function (c) { var on = c.dataset.place === key; c.hidden = !on; if (on) found = true; });
    if (!found) return false;
    pins.forEach(function (p) { p.classList.toggle('is-active', p.dataset.place === key); });
    if (focus) wrap.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    return true;
  }
  pins.forEach(function (p) {
    p.addEventListener('click', function (e) {
      e.preventDefault();
      show(p.dataset.place, true);
      history.replaceState(null, '', '#pc-' + p.dataset.place);
    });
  });
  var fromHash = location.hash.indexOf('#pc-') === 0 && show(location.hash.slice(4), false);
  if (!fromHash) show(cards[0].dataset.place, false);
  wrap.addEventListener('click', function (e) {
    var btn = e.target.closest('.life-pc-flip');
    if (!btn) return;
    var figs = btn.parentNode.querySelectorAll('figure');
    var showing = btn.parentNode.querySelector('figure:not([hidden])');
    figs.forEach(function (f) { f.hidden = f === showing; });
    var next = btn.parentNode.querySelector('figure:not([hidden])').dataset.kind;
    btn.innerHTML = next === 'photo'
      ? '<span data-l="zh">换成插画记忆</span><span data-l="en">Show the illustrated memory</span>'
      : '<span data-l="zh">换回真实照片</span><span data-l="en">Back to the photo</span>';
  });
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var b = document.querySelector('.life-bugi'); if (b) b.remove();
  }
})();
