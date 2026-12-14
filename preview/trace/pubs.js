/* publications.html: search, kind and language filters; everything stays visible without JavaScript.
   The papers-per-year chart dims the marks the filters hide, and an empty result says so. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty'), reset = document.getElementById('reset');
  var kindBtns = Array.prototype.slice.call(document.querySelectorAll('#kind button')), kind = 'all';
  var items = Array.prototype.slice.call(document.querySelectorAll('.year li'));
  var cols = Array.prototype.slice.call(document.querySelectorAll('.hist .pi'));
  function apply() {
    var s = (q.value || '').toLowerCase(), n = 0, per = {};
    items.forEach(function (li) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        (!s || li.textContent.toLowerCase().indexOf(s) >= 0);
      li.hidden = !ok;
      if (ok) {
        n++;
        var y = li.closest('.year').getAttribute('data-year'), k = li.getAttribute('data-kind');
        per[y + k] = (per[y + k] || 0) + 1;
      }
    });
    document.querySelectorAll('.year').forEach(function (y) { y.hidden = !y.querySelector('li:not([hidden])'); });
    count.textContent = n + ' of ' + items.length;
    empty.hidden = n > 0;
    cols.forEach(function (c) {
      var y = c.style.getPropertyValue('--y').trim(), seen = {}, any = false;
      c.querySelectorAll('.pm').forEach(function (m) {
        var k = m.className.match(/k-(\w+)/)[1]; seen[k] = (seen[k] || 0) + 1;
        var on = seen[k] <= (per[y + k] || 0); m.classList.toggle('off', !on); any = any || on;
      });
      c.classList.toggle('dim', true);
      c.setAttribute('aria-disabled', any ? 'false' : 'true');
    });
  }
  kindBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      kind = b.getAttribute('data-v');
      kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      apply();
    });
  });
  reset.addEventListener('click', function () {
    q.value = ''; en.checked = false; kind = 'all';
    kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === 'all' ? 'true' : 'false'); });
    apply(); q.focus();
  });
  q.addEventListener('input', apply); en.addEventListener('change', apply); apply();
  var hv = document.querySelector('.hview'); if (hv && hv.scrollWidth > hv.clientWidth) hv.scrollLeft = hv.scrollWidth;
})();
