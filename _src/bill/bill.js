/* Bill: the colour-theme control (Auto / Light / Dark) and, on publications.html, the search and filters.
   The theme choice is stored under "home-theme" ("light" or "dark"); Auto removes the key, so the system setting
   applies. The head script applies a stored choice before the first paint. Every storage access is guarded. */
(function () {
  var root = document.documentElement;
  var btns = Array.prototype.slice.call(document.querySelectorAll('.mode button'));
  function mode() { var a = root.getAttribute('data-theme'); return a === 'light' || a === 'dark' ? a : 'auto'; }
  function show() { var m = mode(); btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-mode') === m ? 'true' : 'false'); }); }
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var m = b.getAttribute('data-mode');
      if (m === 'auto') { root.removeAttribute('data-theme'); try { localStorage.removeItem('home-theme'); } catch (e) {} }
      else { root.setAttribute('data-theme', m); try { localStorage.setItem('home-theme', m); } catch (e) {} }
      show();
    });
  });
  show();
  addEventListener('beforeprint', function () { document.querySelectorAll('details').forEach(function (d) { d.open = true; }); });

  // index.html: an area button shows only that area's systems (the others are hidden); pressing it again shows them all
  var aks = Array.prototype.slice.call(document.querySelectorAll('.ak'));
  var works = Array.prototype.slice.call(document.querySelectorAll('#works .w')), pick = document.getElementById('pick');
  aks.forEach(function (b) {
    b.addEventListener('click', function () {
      var on = b.getAttribute('aria-pressed') !== 'true', a = b.getAttribute('data-a');
      aks.forEach(function (x) { x.setAttribute('aria-pressed', on && x === b ? 'true' : 'false'); x.closest('.ar').classList.toggle('dim', on && x !== b); });
      var n = 0;
      works.forEach(function (w) { var off = on && w.getAttribute('data-a') !== a; w.hidden = off; if (!off) n++; });
      if (pick) pick.textContent = on ? n + ' of ' + works.length + ' systems: ' + b.querySelector('.an').textContent : 'All ' + works.length + ' systems';
    });
  });

  var q = document.getElementById('q');
  if (!q) return;
  var en = document.getElementById('en'), count = document.getElementById('count');
  var empty = document.getElementById('empty'), clear = document.getElementById('clear');
  var items = Array.prototype.slice.call(document.querySelectorAll('.yr li'));
  var text = items.map(function (li) { return li.querySelector('.t').textContent.toLowerCase().replace(/\s+/g, ' '); });
  var kbtns = Array.prototype.slice.call(document.querySelectorAll('#kind button'));
  var kind = 'all';
  function setKind(v) { kind = v; kbtns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === v ? 'true' : 'false'); }); }
  function apply() {
    var words = (q.value || '').toLowerCase().split(/\s+/).filter(Boolean), n = 0;
    items.forEach(function (li, i) {
      var ok = (kind === 'all' || li.getAttribute('data-kind') === kind) && (!en.checked || li.getAttribute('data-ru') === '0') &&
        words.every(function (w) { return text[i].indexOf(w) >= 0; });
      li.hidden = !ok; if (ok) n++;
    });
    document.querySelectorAll('.yr').forEach(function (y) { y.hidden = !y.querySelector('li:not([hidden])'); });
    count.textContent = n === items.length ? n + ' of ' + items.length : n + ' of ' + items.length + ' shown';
    empty.hidden = n > 0;
  }
  kbtns.forEach(function (b) { b.addEventListener('click', function () { setKind(b.getAttribute('data-v')); apply(); }); });
  clear.addEventListener('click', function () { q.value = ''; en.checked = false; setKind('all'); apply(); q.focus(); });
  q.addEventListener('input', apply); en.addEventListener('change', apply);
  addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q && !/input|textarea|select/i.test((document.activeElement || {}).tagName || '')) { e.preventDefault(); q.focus(); }
  });
  apply();
})();
