/* mosaic.js: the poster. Hover or focus a cell to read its paper in the panel; click opens it. One tab stop for
   the whole record, arrow keys move between cells (by year and by stack, following the layout on screen (below 760 px the years run down, newest first)). On a touch
   screen the first tap selects, the second opens. The area buttons in the key highlight one stratum.
   Without JavaScript every cell is still a plain link with its paper's name, and the panel shows the latest paper. */
(function () {
  var touch = matchMedia('(hover: none)'), narrow = matchMedia('(max-width: 760px)');
  document.querySelectorAll('.poster').forEach(function (poster) {
    var cells = [].slice.call(poster.querySelectorAll('.cell'));
    var years = [].slice.call(poster.querySelectorAll('.yr'));
    var panel = poster.querySelector('.panel');
    if (!cells.length || !panel) return;
    var total = cells.length, latest = cells[cells.length - 1], sel = null, shown = null;
    var q = function (s) { return panel.querySelector(s); };
    function area(c) { var m = c.className.match(/\ba-(\w+)/); return m ? m[1] : ''; }
    function show(c, label) {
      if (shown) shown.classList.remove('on');
      shown = c; c.classList.add('on');
      panel.className = 'panel a-' + area(c);
      q('.ro-g').innerHTML = '<span class="g ' + c.className.replace(/\b(cell|on|off)\b/g, '').trim() + '" aria-hidden="true"></span>';
      q('.ro-lab').textContent = label || ('No. ' + c.getAttribute('data-n') + ' of ' + total);
      q('.ro-y').textContent = c.getAttribute('data-y');
      q('.ro-m').textContent = c.getAttribute('data-k') + ' · ' + c.getAttribute('data-a') + (c.getAttribute('data-ru') === '1' ? ' · in Russian' : '');
      q('.ro-t').textContent = c.getAttribute('data-ti');
      q('.ro-v').textContent = c.getAttribute('data-v');
      q('.ro-au').textContent = c.getAttribute('data-au');
      var go = q('.ro-go');
      go.setAttribute('href', c.getAttribute('href'));
      go.firstChild.nodeValue = c.getAttribute('data-go') + ' ';
      years.forEach(function (y) { y.classList.toggle('cur', y.getAttribute('data-c') === c.getAttribute('data-c')); });
    }
    function rest() { if (sel) show(sel); else show(latest, 'Latest paper'); }
    cells.forEach(function (c) { c.tabIndex = -1; });
    latest.tabIndex = 0;
    rest();
    function move(from, to) { from.tabIndex = -1; to.tabIndex = 0; to.focus(); }
    function col(n) { return cells.filter(function (c) { return +c.getAttribute('data-c') === n; }); }
    function step(c, dYear, dStack) {
      var n = +c.getAttribute('data-c'), i = +c.getAttribute('data-i');
      if (dStack) return col(n)[i + dStack] || null;
      for (var k = n + dYear; k >= 1 && k <= years.length; k += dYear) {
        var cs = col(k);
        if (cs.length) return cs[Math.min(i, cs.length - 1)];
      }
      return null;
    }
    poster.addEventListener('keydown', function (e) {
      var c = e.target.closest('.cell'); if (!c) return;
      var turned = narrow.matches, t = null;
      switch (e.key) {
        case 'ArrowRight': t = turned ? step(c, 0, 1) : step(c, 1, 0); break;
        case 'ArrowLeft': t = turned ? step(c, 0, -1) : step(c, -1, 0); break;
        case 'ArrowUp': t = turned ? step(c, 1, 0) : step(c, 0, 1); break;      // turned: newest year on top
        case 'ArrowDown': t = turned ? step(c, -1, 0) : step(c, 0, -1); break;
        case 'Home': t = cells[0]; break;
        case 'End': t = latest; break;
        default: return;
      }
      e.preventDefault();
      if (t) move(c, t);
    });
    poster.addEventListener('mouseover', function (e) { var c = e.target.closest('.cell'); if (c && c !== shown) show(c); });
    poster.addEventListener('mouseleave', function () { if (!poster.contains(document.activeElement)) rest(); });
    poster.addEventListener('focusin', function (e) {
      var c = e.target.closest('.cell'); if (!c) return;
      cells.forEach(function (x) { x.tabIndex = x === c ? 0 : -1; });
      show(c);
    });
    poster.addEventListener('focusout', function (e) { if (!poster.contains(e.relatedTarget)) rest(); });
    poster.addEventListener('click', function (e) {
      var c = e.target.closest('.cell'); if (!c) return;
      if (touch.matches && sel !== c) { e.preventDefault(); sel = c; show(c); }
    });
    // the key's area buttons: hover or focus previews a stratum, a press keeps it
    var key = document.querySelector('.key[data-for="' + poster.getAttribute('data-page') + '"]');
    if (!key) return;
    var btns = [].slice.call(key.querySelectorAll('.ak'));
    var kept = null;
    function hl(a) { if (a) poster.setAttribute('data-hl', a); else poster.removeAttribute('data-hl'); }
    btns.forEach(function (b) {
      var a = b.getAttribute('data-a');
      b.addEventListener('mouseenter', function () { hl(a); });
      b.addEventListener('focus', function () { hl(a); });
      b.addEventListener('mouseleave', function () { hl(kept); });
      b.addEventListener('blur', function () { hl(kept); });
      b.addEventListener('click', function () {
        kept = kept === a ? null : a;
        btns.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-a') === kept ? 'true' : 'false'); });
        hl(kept);
      });
    });
  });
})();
