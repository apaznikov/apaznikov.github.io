/* publications.html: instant search and filters by line, venue type, year and language. The state lives in the
   address (#line=hpc&kind=journal&year=2019&en=1&q=lock), so the home page can link to one line. Everything stays
   visible without JavaScript; filtering never renumbers. */
(function () {
  function $(s) { return document.querySelector(s); }
  function all(s) { return Array.prototype.slice.call(document.querySelectorAll(s)); }
  var items = all('.plist .pub'), groups = all('.yr-g'), squares = all('.chart .sq i'), cols = all('.chart .col');
  var q = $('#q'), year = $('#year'), en = $('#en'), count = $('#count'), reset = $('#reset'), empty = $('#empty');
  var lineBtns = all('#line button'), kindBtns = all('#kind button');
  var st = { line: 'all', kind: 'all', year: 'all', en: false, q: '' };
  function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' '); }
  // search the paper itself (title, authors, venue), not the line and kind tags under it
  var text = items.map(function (li) { return norm(Array.prototype.map.call(li.querySelectorAll('.pt, .pa, .pv'), function (e) { return e.textContent; }).join(' ')); });
  var byNo = {};
  items.forEach(function (li) { byNo[li.id.slice(1)] = li; });

  function match(li, i, skipYear) {
    var words = norm(st.q).split(' ').filter(Boolean);
    return (st.line === 'all' || li.getAttribute('data-line') === st.line) &&
      (st.kind === 'all' || li.getAttribute('data-kind') === st.kind) &&
      (skipYear || st.year === 'all' || li.getAttribute('data-year') === st.year) &&
      (!st.en || li.getAttribute('data-ru') === '0') &&
      words.every(function (w) { return text[i].indexOf(w) >= 0; });
  }
  function write() {
    var h = [];
    if (st.line !== 'all') h.push('line=' + st.line);
    if (st.kind !== 'all') h.push('kind=' + st.kind);
    if (st.year !== 'all') h.push('year=' + st.year);
    if (st.en) h.push('en=1');
    if (st.q) h.push('q=' + encodeURIComponent(st.q));
    try { history.replaceState(null, '', h.length ? '#' + h.join('&') : location.pathname + location.search); } catch (e) {}
  }
  function apply(fromHash) {
    var n = 0;
    items.forEach(function (li, i) { var ok = match(li, i); li.hidden = !ok; if (ok) n++; });
    groups.forEach(function (g) { g.hidden = !g.querySelector('.pub:not([hidden])'); });
    // the chart dims the papers the other filters exclude; the selected year is outlined
    squares.forEach(function (sq) { var li = byNo[sq.getAttribute('data-n')]; sq.classList.toggle('off', !match(li, items.indexOf(li), true)); });
    cols.forEach(function (c) { c.classList.toggle('sel', c.getAttribute('data-y') === st.year); });
    lineBtns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-v') === st.line ? 'true' : 'false'); });
    kindBtns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-v') === st.kind ? 'true' : 'false'); });
    year.value = st.year; en.setAttribute('aria-pressed', st.en ? 'true' : 'false'); if (q.value !== st.q) q.value = st.q;
    var filtered = n !== items.length || st.q;
    count.textContent = filtered ? n + ' of ' + items.length + ' papers' : 'All ' + items.length + ' papers';
    reset.hidden = !(st.line !== 'all' || st.kind !== 'all' || st.year !== 'all' || st.en || st.q);
    empty.hidden = n > 0;
    if (!fromHash) write();
  }
  function read() {
    st = { line: 'all', kind: 'all', year: 'all', en: false, q: '' };
    location.hash.slice(1).split('&').forEach(function (kv) {
      var p = kv.split('='), k = p[0], v = decodeURIComponent(p.slice(1).join('=') || '');
      if (k === 'line' && lineBtns.some(function (b) { return b.getAttribute('data-v') === v; })) st.line = v;
      if (k === 'kind' && kindBtns.some(function (b) { return b.getAttribute('data-v') === v; })) st.kind = v;
      if (k === 'year' && Array.prototype.some.call(year.options, function (o) { return o.value === v; })) st.year = v;
      if (k === 'en') st.en = v === '1';
      if (k === 'q') st.q = v;
    });
  }
  lineBtns.forEach(function (b) { b.addEventListener('click', function () { st.line = b.getAttribute('data-v'); apply(); }); });
  kindBtns.forEach(function (b) { b.addEventListener('click', function () { st.kind = b.getAttribute('data-v'); apply(); }); });
  year.addEventListener('change', function () { st.year = year.value; apply(); });
  en.addEventListener('click', function () { st.en = !st.en; apply(); });
  q.addEventListener('input', function () { st.q = q.value; apply(); });
  function clear() { st = { line: 'all', kind: 'all', year: 'all', en: false, q: '' }; apply(); q.focus(); }
  reset.addEventListener('click', clear); $('#reset2').addEventListener('click', clear);
  // the chart's columns pick a year on screens with a mouse; elsewhere the year menu does it
  var fine = matchMedia('(hover: hover) and (pointer: fine)');
  cols.forEach(function (c) {
    if (c.hasAttribute('data-empty')) return;
    c.classList.toggle('live', fine.matches);
    c.addEventListener('click', function () { if (!fine.matches) return; var y = c.getAttribute('data-y'); st.year = st.year === y ? 'all' : y; apply(); });
  });
  addEventListener('hashchange', function () { read(); apply(true); });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q && !/input|select|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
  });
  read(); apply(true);
  // arriving with a filter (from a line's plate on the home page): land on the filtered list, not the page top
  if (location.hash.length > 1) { var fw = document.querySelector('.filters-wrap'); if (fw) fw.scrollIntoView(); }
})();
