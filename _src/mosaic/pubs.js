/* publications.html: search, kind, area and language filters; everything stays visible without JavaScript.
   The poster above the list follows the filters: a paper filtered out of the list dims in the poster. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty'), clear = document.getElementById('clear');
  var items = Array.prototype.slice.call(document.querySelectorAll('.year li'));
  var cells = {};
  document.querySelectorAll('.poster .cell').forEach(function (c) { cells[c.getAttribute('data-n')] = c; });
  var state = { kind: 'all', area: 'all' };
  var segs = ['kind', 'area'].map(function (id) {
    var btns = Array.prototype.slice.call(document.querySelectorAll('#' + id + ' button'));
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-v');
        set(id, id === 'area' && state.area === v ? 'all' : v); apply();   // an area button toggles back to every area
      });
    });
    return { id: id, btns: btns };
  });
  function set(id, v) {
    state[id] = v;
    segs.forEach(function (s) {
      if (s.id === id) s.btns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === v ? 'true' : 'false'); });
    });
  }
  function apply() {
    var s = (q.value || '').trim().toLowerCase(), n = 0;
    items.forEach(function (li) {
      var ok = (state.kind === 'all' || li.getAttribute('data-kind') === state.kind) &&
        (state.area === 'all' || li.getAttribute('data-area') === state.area) &&
        (!en.checked || li.getAttribute('data-ru') === '0') &&
        (!s || li.querySelector('.t').textContent.toLowerCase().indexOf(s) >= 0);   // title, authors and venue only, not the tags
      li.hidden = !ok; if (ok) n++;
      var c = cells[li.getAttribute('data-n')];
      if (c) c.classList.toggle('off', !ok);
    });
    document.querySelectorAll('.year').forEach(function (y) { y.hidden = !y.querySelector('li:not([hidden])'); });
    count.textContent = n + ' of ' + items.length;
    empty.hidden = n > 0;
  }
  clear.addEventListener('click', function () { q.value = ''; en.checked = false; set('kind', 'all'); set('area', 'all'); apply(); q.focus(); });
  q.addEventListener('input', apply); en.addEventListener('change', apply); apply();
})();
