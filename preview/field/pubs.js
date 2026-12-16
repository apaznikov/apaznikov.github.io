/* publications.html: search, kind and language filters, kept in the address (?q=&kind=&en=1) so a search can be
   shared; "/" focuses the search, Esc clears it. Without JavaScript every paper stays visible. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty'), clear = document.getElementById('clear');
  if (!q || !en || !count) return;
  var kindBtns = [].slice.call(document.querySelectorAll('#kind button')), kind = 'all';
  var items = [].slice.call(document.querySelectorAll('.year li'));
  var years = [].slice.call(document.querySelectorAll('.year'));
  var hay = items.map(function (li) { return (li.textContent + ' ' + li.getAttribute('data-year')).toLowerCase().replace(/\s+/g, ' '); });
  function apply(push) {
    var terms = (q.value || '').toLowerCase().split(/\s+/).filter(Boolean), n = 0;
    items.forEach(function (li, i) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        terms.every(function (t) { return hay[i].indexOf(t) >= 0; });
      li.hidden = !ok; if (ok) n++;
    });
    years.forEach(function (y) { y.hidden = !y.querySelector('li:not([hidden])'); });
    count.textContent = n + ' of ' + items.length;
    if (empty) empty.hidden = n > 0;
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
    if (e.key === '/' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); q.focus(); q.select(); }
  });
  if (clear) clear.addEventListener('click', function () { q.value = ''; en.checked = false; setKind('all'); apply(); q.focus(); });
  var p = new URLSearchParams(location.search);
  if (p.get('q')) q.value = p.get('q');
  if (/^(journal|conference|preprint)$/.test(p.get('kind') || '')) setKind(p.get('kind'));
  if (p.get('en') === '1') en.checked = true;
  apply(false);
})();
