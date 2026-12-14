/* The address-space strip: marks the region of the section in view (aria-current) and moves the capability bracket
   over it; the small pointer on the bracket is how far through the section the reader is. Without JavaScript the
   strip is a plain list of links with the same bounds in their labels. */
(function () {
  var map = document.querySelector('.map'); if (!map) return;
  var links = Array.prototype.slice.call(map.querySelectorAll('a.reg'));
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  var ol = map.querySelector('ol'), cap = map.querySelector('.cap'), ptr = map.querySelector('.ptr');
  var cur = -1, queued = false;
  function live(i) { return secs[i] && !secs[i].hidden && !links[i].parentNode.classList.contains('void'); }
  function update() {
    queued = false;
    var vh = window.innerHeight, ref = vh * 0.32, idx = -1, frac = 0, i, r;
    for (i = 0; i < secs.length; i++) {
      if (!live(i)) continue;
      r = secs[i].getBoundingClientRect();
      if (idx < 0) { idx = i; frac = 0; }
      if (r.top <= ref) { idx = i; frac = r.height ? (ref - r.top) / r.height : 0; }
    }
    var doc = document.documentElement;
    if (window.scrollY + vh >= doc.scrollHeight - 2) {            // at the bottom: the last section, read to its end
      for (i = secs.length - 1; i >= 0; i--) if (live(i)) { idx = i; frac = 1; break; }
    }
    if (idx < 0) { cap.style.opacity = '0'; return; }
    cap.style.opacity = '';
    frac = Math.max(0, Math.min(1, frac));
    var a = links[idx], row = getComputedStyle(ol).flexDirection === 'row';
    if (idx !== cur) {
      links.forEach(function (l, k) { if (k === idx) l.setAttribute('aria-current', 'location'); else l.removeAttribute('aria-current'); });
      cur = idx;
      if (row) requestAnimationFrame(queue);   // the current chip widens to show its name: place the bracket again
    }
    var li = a.parentNode;
    if (row) { cap.style.left = li.offsetLeft + 'px'; cap.style.width = li.offsetWidth + 'px'; }
    else { cap.style.top = li.offsetTop + 'px'; cap.style.height = li.offsetHeight + 'px'; }
    ptr.style.top = (frac * 100).toFixed(2) + '%';
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  // address ticks closer than one label height to the one above are hidden (they stay in the link's name)
  function ticks() {
    var last = -1e9, ts = Array.prototype.slice.call(map.querySelectorAll('.reg .t')), end = map.querySelector('.t-end');
    ts.forEach(function (t) { t.classList.remove('off'); });
    links.forEach(function (l) { l.classList.toggle('tight', l.offsetHeight < 19); });
    if (getComputedStyle(ol).flexDirection === 'row') return;
    var endTop = end ? end.getBoundingClientRect().top : 1e9;
    ts.forEach(function (t) {
      var y = t.getBoundingClientRect().top;
      if (y - last < 14 || endTop - y < 14) t.classList.add('off'); else last = y;
    });
  }
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', function () { cur = -1; ticks(); queue(); });
  ticks();
  document.addEventListener('toggle', queue, true);
  document.addEventListener('addrspace:refresh', function () { cur = -1; queue(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { cur = -1; ticks(); queue(); });
  update();
})();
