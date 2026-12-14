/* publications.html: search, kind and language filters (the Monograph contract: .year li[data-kind][data-ru], #q,
   #kind button[data-v], #en, #count), plus an empty-state line (#empty). Everything stays visible without JavaScript. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty');
  var kindBtns = Array.prototype.slice.call(document.querySelectorAll('#kind button')), kind = 'all';
  var items = Array.prototype.slice.call(document.querySelectorAll('.year li'));
  function apply() {
    var s = (q.value || '').toLowerCase().trim(), n = 0;
    items.forEach(function (li) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        (!s || li.textContent.toLowerCase().indexOf(s) >= 0);
      li.hidden = !ok; if (ok) n++;
    });
    document.querySelectorAll('.year').forEach(function (y) { y.hidden = !y.querySelector('li:not([hidden])'); });
    count.textContent = n + ' of ' + items.length;
    if (empty) empty.hidden = n > 0;
  }
  kindBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      kind = b.getAttribute('data-v');
      kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      apply();
    });
  });
  q.addEventListener('input', apply); en.addEventListener('change', apply); apply();
})();
