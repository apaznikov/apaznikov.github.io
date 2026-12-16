/* publications.html: search, kind and language filters, kept in the address (?q=&kind=&en=1) so a search can be
   shared; "/" focuses the search, Esc clears it. The record above the list lights the papers that match, and a tap on
   a year column goes to that year. Everything stays visible without JavaScript. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty'), strip = document.getElementById('strip');
  var kindBtns = [].slice.call(document.querySelectorAll('#kind button')), kind = 'all';
  var items = [].slice.call(document.querySelectorAll('.year li'));
  var years = [].slice.call(document.querySelectorAll('.year'));
  var cells = {};
  [].slice.call(document.querySelectorAll('#strip .cell')).forEach(function (c) { cells[c.getAttribute('data-n')] = c; });
  var hay = items.map(function (li) { return (li.textContent + ' ' + (li.getAttribute('data-year') || '')).toLowerCase().replace(/\s+/g, ' '); });
  function apply(push) {
    var terms = (q.value || '').toLowerCase().split(/\s+/).filter(Boolean), n = 0;
    items.forEach(function (li, i) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        terms.every(function (t) { return hay[i].indexOf(t) >= 0; });
      li.hidden = !ok; if (ok) n++;
      var c = cells[li.getAttribute('data-n')];
      if (c) c.classList.toggle('off', !ok);
    });
    years.forEach(function (y) {
      var shown = y.querySelectorAll('li:not([hidden])').length;
      y.hidden = !shown;
      var m = y.querySelector('.yc .m'); if (m) m.textContent = shown;
    });
    count.textContent = n + ' of ' + items.length;
    empty.hidden = n > 0;
    if (push !== false) {
      var p = new URLSearchParams();
      if (q.value) p.set('q', q.value);
      if (kind !== 'all') p.set('kind', kind);
      if (en.checked) p.set('en', '1');
      var s = p.toString();
      try { history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash); } catch (e) {}
    }
  }
  function setKind(v) {
    kind = v;
    kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === v ? 'true' : 'false'); });
  }
  kindBtns.forEach(function (b) { b.addEventListener('click', function () { setKind(b.getAttribute('data-v')); apply(); }); });
  q.addEventListener('input', apply); en.addEventListener('change', apply);
  q.addEventListener('keydown', function (e) { if (e.key === 'Escape' && q.value) { q.value = ''; apply(); } });
  document.addEventListener('keydown', function (e) {
    var a = document.activeElement, typing = a && (a.isContentEditable || /TEXTAREA|SELECT/.test(a.tagName) ||
      (a.tagName === 'INPUT' && !/checkbox|radio|button|submit/.test(a.type)));
    if (e.key === '/' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault(); q.focus(); q.select();
    }
  });
  document.getElementById('clear').addEventListener('click', function () { q.value = ''; en.checked = false; setKind('all'); apply(); q.focus(); });
  if (strip) strip.addEventListener('click', function (e) {
    var best = null, bd = Infinity, a = e.target.closest('a');
    if (a) { e.preventDefault(); best = a.parentNode; }
    else [].slice.call(strip.querySelectorAll('.col')).forEach(function (c) {
      var r = c.getBoundingClientRect(), d = Math.max(r.left - e.clientX, 0, e.clientX - r.right);
      if (d < bd && !c.classList.contains('zero')) { bd = d; best = c; }
    });
    if (!best) return;
    var y = document.getElementById('y' + best.getAttribute('data-y'));
    if (y && y.hidden) { q.value = ''; en.checked = false; setKind('all'); apply(); }
    if (y) { if (a) { y.setAttribute('tabindex', '-1'); y.focus({ preventScroll: true }); } y.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
  });
  /* a year scrolled to lands below the sticky instrument row, however many lines it wraps to */
  var band = document.querySelector('.filters-band');
  function pad() {
    var cs = getComputedStyle(band);
    document.documentElement.style.scrollPaddingTop = cs.position === 'sticky' ? (parseFloat(cs.top) + band.offsetHeight + 16) + 'px' : '';
  }
  addEventListener('resize', pad); pad();
  var p = new URLSearchParams(location.search);
  if (p.get('q')) q.value = p.get('q');
  if (/^(journal|conference|preprint)$/.test(p.get('kind') || '')) setKind(p.get('kind'));
  if (p.get('en') === '1') en.checked = true;
  apply(false);
})();
