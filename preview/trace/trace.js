/* Span labels, on every trace of the site: the full name inside its bar if it fits, else the short name, else either
   name beside the bar where its lane is free, else none (the selection panel and the link's name still carry it).
   No label is ever cut. */
window.traceFitLabels = function () {
  document.querySelectorAll('.tgrid .sl').forEach(function (s) {
    var sp = s.querySelector('span'); if (!sp) return;
    if (!sp.hasAttribute('data-full')) sp.setAttribute('data-full', sp.textContent);
    var full = sp.getAttribute('data-full'), short = s.getAttribute('data-sl'), r = s.getBoundingClientRect();
    s.classList.remove('out', 'outr', 'nolab', 'tight'); sp.textContent = full;
    if (r.width < 1) { s.classList.add('nolab'); return; }
    function fits() { return sp.scrollWidth <= sp.clientWidth + 0.5; }
    if (fits()) return;
    if (short) { sp.textContent = short; if (fits()) return; }
    s.classList.add('tight'); sp.textContent = full; if (fits()) return;
    if (short) { sp.textContent = short; if (fits()) return; }
    s.classList.remove('tight'); sp.textContent = full;
    var lane = s.parentNode, lr = lane.getBoundingClientRect(), ln = s.style.getPropertyValue('--ln');
    var room = r.left - lr.left, roomR = lr.right - r.right;
    lane.querySelectorAll('.sl').forEach(function (o) {
      var q = o.getBoundingClientRect();
      if (o === s || o.style.getPropertyValue('--ln') !== ln || q.width < 1) return;
      if (q.right <= r.left + 1) room = Math.min(room, r.left - q.right);
      if (q.left >= r.right - 1) roomR = Math.min(roomR, q.left - r.right - (o.classList.contains('out') ? o.querySelector('span').getBoundingClientRect().width + 8 : 0));
    });
    var tries = short ? [full, short] : [full];
    for (var k = 0; k < 2; k++) for (var i = 0; i < tries.length; i++) {
      var cls = k ? 'outr' : 'out';
      sp.textContent = tries[i]; s.classList.add('out'); if (k) s.classList.add('outr');
      if (sp.getBoundingClientRect().width + 8 <= (k ? roomR : room)) return;
      s.classList.remove('out', 'outr');
    }
    sp.textContent = full; s.classList.add('nolab');
  });
};
(function () { var t; window.traceFitLabels(); addEventListener('resize', function () { clearTimeout(t); t = setTimeout(window.traceFitLabels, 120); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(window.traceFitLabels); })();

/* The career trace: a selection panel filled on hover and focus, one tab stop with arrow keys along and between
   tracks, and three time ranges. Without JavaScript every span is still a plain link to its row below. */
(function () {
  var grid = document.getElementById('tgrid'), view = document.getElementById('tview');
  if (!grid) return;
  var AREA = { perf: 'Performance engineering', hpc: 'HPC and MPI', mt: 'Multithreading', teach: 'Teaching', edu: 'Education', org: '' };
  var fitLabels = window.traceFitLabels;
  var $ = function (id) { return document.getElementById(id); };
  var tracks = Array.prototype.map.call(grid.querySelectorAll('.trk'), function (t) {
    var items = Array.prototype.slice.call(t.querySelectorAll('.sl, .pi, .hi'));
    items.sort(function (a, b) { return lo(a) - lo(b) || lane(a) - lane(b); });
    return items;
  });
  var all = [].concat.apply([], tracks);
  function num(el, v) { return parseFloat(el.style.getPropertyValue(v)); }
  function lo(el) { return el.classList.contains('sl') ? num(el, '--s') : num(el, '--y') + 0.5; }
  function hi(el) { return el.classList.contains('sl') ? num(el, '--e') : num(el, '--y') + 0.5; }
  function lane(el) { return el.classList.contains('sl') ? num(el, '--ln') : (num(el, '--st') || 0); }
  function range() { return [parseFloat(grid.style.getPropertyValue('--r0')), parseFloat(grid.style.getPropertyValue('--r1'))]; }
  function visible(el) { var r = range(); return hi(el) > r[0] && lo(el) < r[1]; }
  function mid(el) { return (Math.max(lo(el), range()[0]) + Math.min(hi(el), range()[1])) / 2; }

  var current = grid.querySelector('[data-default]') || all[0];
  all.forEach(function (el) { el.setAttribute('tabindex', '-1'); });
  // the track names stay links for the mouse; the keyboard reaches each section through the spans and the site nav
  grid.querySelectorAll('a.th').forEach(function (h) { h.setAttribute('tabindex', '-1'); });
  current.setAttribute('tabindex', '0');

  function show(el) {
    var a = el.getAttribute('data-a'), sw = $('sel-sw');
    var k = el.getAttribute('data-k');
    $('sel-k').textContent = k;
    $('sel-a').textContent = AREA[a] || '';
    sw.className = 'sw' + (a in AREA ? ' a-' + a : '');
    sw.style.background = a === 'pub' ? 'var(--ink)' : (a === 'hon' ? 'var(--ink)' : '');
    $('sel-t').textContent = el.getAttribute('data-t');
    $('sel-o').textContent = el.getAttribute('data-o');
    $('sel-d').textContent = el.getAttribute('data-d');
    $('sel-r').textContent = el.getAttribute('data-r');
    $('sel-u').textContent = el.getAttribute('data-u');
  }
  function select(el) {
    all.forEach(function (x) { x.classList.remove('is-sel'); });
    el.classList.add('is-sel');
    current.setAttribute('tabindex', '-1'); el.setAttribute('tabindex', '0'); current = el;
    show(el);
  }
  select(current);

  grid.addEventListener('mouseover', function (e) {
    var el = e.target.closest && e.target.closest('.sl, .pi, .hi'); if (el) show(el);
  });
  grid.addEventListener('mouseleave', function () { show(current); });
  grid.addEventListener('focusin', function (e) {
    var el = e.target.closest && e.target.closest('.sl, .pi, .hi'); if (el) select(el);
  });
  grid.addEventListener('keydown', function (e) {
    var el = e.target.closest && e.target.closest('.sl, .pi, .hi'); if (!el) return;
    var ti = tracks.findIndex(function (t) { return t.indexOf(el) >= 0; }), t = tracks[ti].filter(visible), i = t.indexOf(el), next = null;
    if (e.key === 'ArrowRight') next = t[i + 1];
    else if (e.key === 'ArrowLeft') next = t[i - 1];
    else if (e.key === 'Home') next = t[0];
    else if (e.key === 'End') next = t[t.length - 1];
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      var d = e.key === 'ArrowDown' ? 1 : -1, m = mid(el);
      for (var j = ti + d; j >= 0 && j < tracks.length && !next; j += d) {
        var c = tracks[j].filter(visible);
        c.forEach(function (x) { if (!next || Math.abs(mid(x) - m) < Math.abs(mid(next) - m)) next = x; });
      }
    } else return;
    e.preventDefault();
    if (next) next.focus();
  });

  // time ranges: the spans are placed by CSS from --r0/--r1, so a range is two custom properties
  var btns = Array.prototype.slice.call(document.querySelectorAll('.zoom button'));
  function setRange(b, anim) {
      var n = btns.indexOf(b);
      grid.classList.toggle('anim', anim !== false);
      grid.style.setProperty('--r0', b.getAttribute('data-r0'));
      grid.style.setProperty('--r1', b.getAttribute('data-r1'));
      grid.setAttribute('data-z', n);
      btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      if (!visible(current)) {
        var r = range(), best = null;
        all.filter(visible).forEach(function (x) { if (!best || Math.abs(mid(x) - r[1]) < Math.abs(mid(best) - r[1])) best = x; });
        if (best) select(best);
      }
      all.forEach(function (x) { if (!visible(x)) x.setAttribute('aria-hidden', 'true'); else x.removeAttribute('aria-hidden'); });
  }
  btns.forEach(function (b) { b.addEventListener('click', function () { setRange(b); }); });

  // below 820 px the whole range does not fit: open on 2016-2026, which does, and press its button
  if (matchMedia('(max-width: 820px)').matches) setRange(btns[1], false);
  btns.forEach(function (b) { b.addEventListener('click', function () { setTimeout(fitLabels, 420); }); });
  fitLabels();

  // a jump to a row inside a closed <details> opens it
  function openTarget() {
    var id = decodeURIComponent(location.hash.slice(1)), t = id && document.getElementById(id);
    if (!t) return;
    var d = t.closest('details'); if (d && !d.open) { d.open = true; t.scrollIntoView(); }
    if (t.tagName === 'DETAILS' && !t.open) t.open = true;
  }
  addEventListener('hashchange', openTarget); openTarget();
})();
