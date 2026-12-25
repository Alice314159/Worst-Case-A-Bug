/* worstCaseAbug Expo: Abu walks to the hall you pick and its placard opens.
   First click on a hall (map or pin) shows the placard; the placard's button enters the hall.
   Without this script every hall is a plain link. */
(function () {
  var map = document.querySelector('[data-expo]');
  if (!map) return;
  /* With WebGL the 3D hall (js/expo3d.js) takes over; it hands back with "expo3d-fail". */
  var gl = false;
  try { var c = document.createElement('canvas'); gl = !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) {}
  // ES modules are blocked on file:// URLs. Show the illustrated visit map
  // immediately in that case instead of hiding it during a failed 3D load.
  if (gl && location.protocol !== 'file:' && !/[?&]flat\b/.test(location.search)) {
    document.documentElement.classList.add('expo-3d-on');
    var started = false, run = function () { if (started) return; started = true; document.documentElement.classList.remove('expo-3d-on'); init(); };
    document.addEventListener('expo3d-fail', run);
    /* If the 3D script never arrives (slow or blocked), show the 2.5D map. */
    setTimeout(function () { var d = document.querySelector('[data-expo3d]'); if (d && d.hidden) run(); }, 8000);
    return;
  }
  init();
  function init() {
  var data = JSON.parse(map.getAttribute('data-lines'));
  var size = data._size;
  var abu = map.querySelector('[data-abu]');
  var bubble = abu.querySelector('[data-bubble]');
  var cards = document.querySelector('[data-cards]');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lang = function () { return document.documentElement.getAttribute('data-lang') === 'en' ? 'en' : 'zh'; };
  cards.setAttribute('data-hint', lang() === 'en' ? 'Choose a work on the gallery map to read its story.' : '在展馆图上点一件作品，看看它背后的故事。');

  var here = data._gate.stand.slice();
  var at = '_gate';
  var walking = null;

  function place(p) { abu.style.left = (p[0] / size[0] * 100) + '%'; abu.style.top = (p[1] / size[1] * 100) + '%'; }
  function say(key) {
    var d = data[key];
    bubble.innerHTML = '';
    var s = document.createElement('span');
    s.textContent = d[lang()];
    bubble.appendChild(s);
  }
  function route(to) {
    var pts = [here];
    if (at !== '_hub' && to !== '_hub' && at !== to) pts.push(data._hub.stand);
    pts.push(data[to].stand);
    return pts;
  }
  function walk(to, done) {
    if (walking) cancelAnimationFrame(walking);
    var pts = route(to);
    if (reduce || at === to) { here = pts[pts.length - 1]; place(here); at = to; done(); return; }
    var segs = [], total = 0;
    for (var i = 1; i < pts.length; i++) {
      var dx = pts[i][0] - pts[i - 1][0], dy = pts[i][1] - pts[i - 1][1], len = Math.hypot(dx, dy);
      segs.push([pts[i - 1], pts[i], len]); total += len;
    }
    var ms = Math.min(1400, Math.max(500, total * 2.6)), t0 = null;
    abu.classList.add('is-walking');
    function frame(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2, d = e * total;
      for (var j = 0; j < segs.length; j++) {
        if (d <= segs[j][2] || j === segs.length - 1) {
          var f = segs[j][2] ? Math.min(1, d / segs[j][2]) : 1, a = segs[j][0], b = segs[j][1];
          here = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
          break;
        }
        d -= segs[j][2];
      }
      place(here);
      if (k < 1) walking = requestAnimationFrame(frame);
      else { walking = null; at = to; abu.classList.remove('is-walking'); done(); }
    }
    walking = requestAnimationFrame(frame);
  }
  function mark(key) {
    map.classList.toggle('has-active', !!key);
    document.querySelectorAll('.expo-hall, .expo-pin').forEach(function (el) { el.classList.toggle('is-active', el.getAttribute('data-hall') === key); });
  }
  function show(key) {
    cards.querySelectorAll('[data-card]').forEach(function (c) { c.hidden = c.getAttribute('data-card') !== key; });
    cards.classList.toggle('has-card', !!key);
    cards.classList.toggle('is-left', key === 'build' || key === 'think');
  }
  function open(key) {
    mark(key); show(null);
    walk(key, function () { say(key); show(key); if (window.matchMedia('(max-width: 1000px)').matches && window.innerWidth > 640) cards.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' }); });
  }
  function close() { mark(null); show(null); walk('_hub', function () { say('_gate'); }); }

  document.querySelectorAll('.expo-hall, .expo-pin').forEach(function (el) {
    el.addEventListener('click', function (ev) {
      var key = el.getAttribute('data-hall');
      if (el.classList.contains('is-active') && at === key) return; /* second click enters the hall */
      ev.preventDefault();
      open(key);
    });
  });
  cards.addEventListener('click', function (ev) { if (ev.target.closest('[data-close]')) close(); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && cards.classList.contains('has-card')) close(); });
  /* Re-say the current line when the language toggle flips. */
  new MutationObserver(function () {
    say(at in data && data[at].zh ? at : '_gate');
    cards.setAttribute('data-hint', lang() === 'en' ? 'Choose a work on the gallery map to read its story.' : '在展馆图上点一件作品，看看它背后的故事。');
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-lang'] });
  say('_gate');
  /* expo.html#hall-build opens a hall directly. */
  var m = /^#hall-(\w+)$/.exec(location.hash);
  if (m && data[m[1]]) open(m[1]);
  }
})();
