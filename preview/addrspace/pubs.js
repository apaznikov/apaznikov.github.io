/* publications.html: search, kind and language filters, with an empty state; everything stays visible without
   JavaScript. Years the filters empty are hidden, and their regions in the strip are drawn unmapped. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty'), clear = document.getElementById('clear');
  var kindBtns = Array.prototype.slice.call(document.querySelectorAll('#kind button')), kind = 'all';
  var items = Array.prototype.slice.call(document.querySelectorAll('.year li'));
  function apply() {
    var s = (q.value || '').trim().toLowerCase(), n = 0;
    items.forEach(function (li) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        (!s || li.textContent.toLowerCase().indexOf(s) >= 0);
      li.hidden = !ok; if (ok) n++;
    });
    document.querySelectorAll('.year').forEach(function (y) {
      var off = !y.querySelector('li:not([hidden])');
      y.hidden = off;
      var a = document.querySelector('.map a[href="#' + y.id + '"]');
      if (a) { a.parentNode.classList.toggle('void', off); if (off) a.setAttribute('tabindex', '-1'); else a.removeAttribute('tabindex'); }
    });
    count.textContent = n + ' of ' + items.length;
    empty.hidden = n > 0;
    document.dispatchEvent(new CustomEvent('addrspace:refresh'));
  }
  kindBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      kind = b.getAttribute('data-v');
      kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      apply();
    });
  });
  clear.addEventListener('click', function () {
    q.value = ''; en.checked = false; kind = 'all';
    kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === 'all' ? 'true' : 'false'); });
    apply(); q.focus();
  });
  q.addEventListener('input', apply); en.addEventListener('change', apply); apply();
})();
