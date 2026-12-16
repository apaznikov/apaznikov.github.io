/* publications.html: search, kind and language filters, an empty state; everything stays visible without JavaScript. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var none = document.getElementById('none'), reset = document.getElementById('reset');
  var kindBtns = Array.prototype.slice.call(document.querySelectorAll('#kind button')), kind = 'all';
  var items = Array.prototype.slice.call(document.querySelectorAll('.year li'));
  var years = Array.prototype.slice.call(document.querySelectorAll('.year'));
  items.forEach(function (li) { li.setAttribute('data-s', li.textContent.toLowerCase().replace(/\s+/g, ' ')); });
  function setKind(v) {
    kind = v;
    kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === v ? 'true' : 'false'); });
  }
  function apply() {
    var s = (q.value || '').toLowerCase().replace(/\s+/g, ' ').trim(), n = 0;
    items.forEach(function (li) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        (!s || li.getAttribute('data-s').indexOf(s) >= 0);
      li.hidden = !ok; if (ok) n++;
    });
    years.forEach(function (y) { y.hidden = !y.querySelector('li:not([hidden])'); });
    none.hidden = n > 0;
    count.textContent = n + ' of ' + items.length;
  }
  kindBtns.forEach(function (b) { b.addEventListener('click', function () { setKind(b.getAttribute('data-v')); apply(); }); });
  reset.addEventListener('click', function () { q.value = ''; en.checked = false; setKind('all'); apply(); q.focus(); });
  q.addEventListener('input', apply); en.addEventListener('change', apply); apply();
})();
