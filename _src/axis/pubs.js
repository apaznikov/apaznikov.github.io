/* publications.html: search, kind and language filters. Rows that do not match get [hidden] (display: none), a year
   with no row left is hidden with them, and the empty state shows when nothing is left. Without JavaScript the whole
   list stays visible. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty'), clear = document.getElementById('clear');
  var kindBtns = [].slice.call(document.querySelectorAll('#kind button')), kind = 'all';
  var items = [].slice.call(document.querySelectorAll('.year li.pub'));
  var years = [].slice.call(document.querySelectorAll('.year'));
  var text = items.map(function (li) { return li.textContent.toLowerCase().replace(/\s+/g, ' '); });
  function apply() {
    var s = (q.value || '').toLowerCase().replace(/\s+/g, ' ').trim(), n = 0;
    items.forEach(function (li, i) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) &&
        (!en.checked || li.getAttribute('data-ru') === '0') && (!s || text[i].indexOf(s) >= 0);
      li.hidden = !ok; if (ok) n++;
    });
    years.forEach(function (y) { y.hidden = !y.querySelector('li.pub:not([hidden])'); });
    empty.hidden = n > 0;
    count.textContent = n + ' of ' + items.length;
  }
  function setKind(v) {
    kind = v;
    kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === v ? 'true' : 'false'); });
  }
  kindBtns.forEach(function (b) { b.addEventListener('click', function () { setKind(b.getAttribute('data-v')); apply(); }); });
  clear.addEventListener('click', function () { q.value = ''; en.checked = false; setKind('all'); apply(); q.focus(); });
  q.addEventListener('input', apply); en.addEventListener('change', apply); apply();
})();
