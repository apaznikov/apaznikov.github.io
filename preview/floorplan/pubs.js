/* publications.html: search (every word must match at a word start, matches highlighted), kind and language filters, ?q= in the URL.
   Without JavaScript the full list is shown and the controls stay hidden. */
(function () {
  var q = document.getElementById('q'), en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty');
  var kindBtns = Array.prototype.slice.call(document.querySelectorAll('[data-kind-btn]')), kind = 'all';
  var items = Array.prototype.slice.call(document.querySelectorAll('.pub'));
  var groups = Array.prototype.slice.call(document.querySelectorAll('.yg'));
  var orig = items.map(function (li) { return li.querySelector('.pt').innerHTML; });
  var hay = items.map(function (li) { return li.textContent.toLowerCase().replace(/\s+/g, ' '); });
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function mark(el, words) {
    if (!words.length) return;
    var re = new RegExp('(?:^|(?<=[^a-z0-9\u00c0-\u024f]))(' + words.map(esc).join('|') + ')', 'gi');
    var walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), nodes = [], n;
    while ((n = walk.nextNode())) nodes.push(n);
    nodes.forEach(function (t) {
      if (!re.test(t.nodeValue)) return; re.lastIndex = 0;
      var frag = document.createDocumentFragment(), s = t.nodeValue, last = 0, m;
      while ((m = re.exec(s))) {
        frag.appendChild(document.createTextNode(s.slice(last, m.index)));
        var mk = document.createElement('mark'); mk.textContent = m[0]; frag.appendChild(mk); last = m.index + m[0].length;
      }
      frag.appendChild(document.createTextNode(s.slice(last))); t.parentNode.replaceChild(frag, t);
    });
  }
  function apply() {
    var words = (q.value || '').toLowerCase().split(/\s+/).filter(Boolean), n = 0;
    items.forEach(function (li, i) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        words.every(function (w) { return (' ' + hay[i]).search(new RegExp('[^a-z0-9\u00c0-\u024f]' + esc(w))) >= 0; });
      li.hidden = !ok; if (ok) n++;
      var pt = li.querySelector('.pt'); pt.innerHTML = orig[i]; if (ok) mark(pt, words);
    });
    groups.forEach(function (g) {
      var k = g.querySelectorAll('.pub:not([hidden])').length; g.hidden = !k;
      var c = g.querySelector('.yc'); if (c) c.textContent = k;
    });
    count.textContent = n === items.length ? 'All ' + n : n + ' of ' + items.length;
    if (empty) empty.hidden = n > 0;
    try {
      var u = new URL(location.href);
      if (q.value) u.searchParams.set('q', q.value); else u.searchParams.delete('q');
      history.replaceState(null, '', u);
    } catch (e) {}
  }
  kindBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      kind = b.getAttribute('data-v');
      kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      apply();
    });
  });
  var reset = document.getElementById('reset');
  if (reset) reset.addEventListener('click', function () {
    q.value = ''; en.checked = false; kind = 'all';
    kindBtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === 'all' ? 'true' : 'false'); });
    apply(); q.focus();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
  });
  try { var p = new URL(location.href).searchParams.get('q'); if (p) q.value = p; } catch (e) {}
  q.addEventListener('input', apply); en.addEventListener('change', apply); apply();
})();
