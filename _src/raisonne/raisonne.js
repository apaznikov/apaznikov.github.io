/* Raisonné: the three-state theme control (Light / Dark remembered under "home-theme", the key every variant reads;
   Auto removes it, so the system setting decides) and, on the home page,
   the plate beside the index. Without this script every entry keeps its own plate inline. */
(function () {
  var root = document.documentElement, KEY = 'home-theme';
  var btns = Array.prototype.slice.call(document.querySelectorAll('.theme button'));
  function stored() { var t = 'auto'; try { t = localStorage.getItem(KEY) || 'auto'; } catch (e) {} return t === 'light' || t === 'dark' ? t : 'auto'; }
  function mark(t) { btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-t') === t ? 'true' : 'false'); }); }
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.getAttribute('data-t');
      if (t === 'auto') root.removeAttribute('data-theme'); else root.setAttribute('data-theme', t);
      try { if (t === 'auto') localStorage.removeItem(KEY); else localStorage.setItem(KEY, t); } catch (e) {}
      mark(t);
    });
  });
  mark(stored());
  addEventListener('beforeprint', function () { document.querySelectorAll('details').forEach(function (d) { d.setAttribute('data-was', d.open ? '1' : '0'); d.open = true; }); });
  addEventListener('afterprint', function () { document.querySelectorAll('details[data-was]').forEach(function (d) { d.open = d.getAttribute('data-was') === '1'; }); });

  var top = document.querySelector('.top'), lastY = scrollY;
  if (top) {
    addEventListener('scroll', function () {
      var y = scrollY, d = y - lastY;
      if (Math.abs(d) < 6) return;
      top.classList.toggle('away', d > 0 && y > 240 && !top.contains(document.activeElement));
      lastY = y;
    }, { passive: true });
    top.addEventListener('focusin', function () { top.classList.remove('away'); });
  }

  var stage = document.querySelector('.stage');
  if (!stage) return;
  var entries = Array.prototype.slice.call(document.querySelectorAll('.en'));
  var mq = matchMedia('(min-width: 1000px) and (hover: hover) and (pointer: fine)');
  var active = null, href = '';
  function show(li) {
    if (!root.classList.contains('staged') || li === active) return;
    if (active) active.classList.remove('on');
    active = li; li.classList.add('on');
    var pl = li.querySelector('.plate').cloneNode(true);
    pl.classList.add('in');
    stage.replaceChildren(pl);
    clamp(pl);
    var a = li.querySelector('a.en-t'); href = a ? a.href : '';
    stage.style.cursor = href ? 'pointer' : 'default';
  }
  // the pointer moves the plate only when it really moves: a page scrolled by the keyboard slides entries under a
  // resting pointer, and that must not take the plate away from the focused entry
  var px = -1, py = -1;
  entries.forEach(function (li) {
    li.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse' || (e.clientX === px && e.clientY === py)) return;
      px = e.clientX; py = e.clientY; show(li);
    });
    li.addEventListener('focusin', function () { show(li); });
  });
  // a line's newest titles: as many whole titles as fit above its chart, never one cut mid-line
  function clamp(pl) {
    var art = pl.querySelector('.pl-chart'), lis = pl.querySelectorAll('.pl-list li');
    if (!art) return;
    lis.forEach(function (x) { x.hidden = false; });
    for (var i = lis.length - 1; i >= 0 && art.scrollHeight > art.clientHeight + 1; i--) lis[i].hidden = true;
  }
  addEventListener('resize', function () { var pl = stage.querySelector('.plate'); if (pl) clamp(pl); });
  // while scrolling: a focused entry in view keeps the plate; else the entry under the pointer; else the entry on the
  // reading line (a third down the window), so the plate never stays behind on an entry scrolled away
  var ticking = false, mx = null, my = null;
  document.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') { mx = e.clientX; my = e.clientY; } }, { passive: true });
  document.documentElement.addEventListener('pointerleave', function () { mx = my = null; });
  addEventListener('scroll', function () {
    if (ticking || !root.classList.contains('staged')) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var f = document.activeElement && document.activeElement.closest && document.activeElement.closest('.en');
      if (f) { var fr = f.getBoundingClientRect(); if (fr.bottom > 0 && fr.top < innerHeight) return; }
      if (mx !== null) { var u = document.elementFromPoint(mx, my), ue = u && u.closest('.en'); if (ue) { show(ue); return; } }
      var line = innerHeight / 3, pick = null;
      for (var i = 0; i < entries.length; i++) {
        var r = entries[i].getBoundingClientRect();
        if (r.top <= line) pick = entries[i]; else break;
      }
      show(pick || entries[0]);
    });
  }, { passive: true });
  stage.addEventListener('click', function () { if (href) location.href = href; });
  function mode() {
    var on = mq.matches;
    root.classList.toggle('staged', on);
    // an entry without a link is reachable by keyboard through its heading (a role and a name), so its plate can show
    document.querySelectorAll('.en-h').forEach(function (h) { if (h.querySelector('a')) return; if (on) h.setAttribute('tabindex', '0'); else h.removeAttribute('tabindex'); });
    if (on) { var a = active; active = null; show(a || entries[0]); }
  }
  if (mq.addEventListener) mq.addEventListener('change', mode); else if (mq.addListener) mq.addListener(mode);
  mode();
})();
