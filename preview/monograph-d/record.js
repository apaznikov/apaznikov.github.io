/* The publication record on the home page: one square per paper. Pointing, tapping or dragging along the record, the
   arrow keys, or the two buttons bring a paper into the card; the strip is a single slider, so the squares need not
   be touch targets themselves. Without JavaScript the card shows the newest paper. */
(function () {
  var s = document.getElementById('strip'), list = document.getElementById('cards');
  if (!s || !list) return;
  var cells = [].slice.call(s.querySelectorAll('.cell')), cards = {}, byN = {}, max = 0, cur = 0, drag = false;
  [].slice.call(list.children).forEach(function (li) { cards[li.getAttribute('data-n')] = li; });
  cells.forEach(function (c) { var n = +c.getAttribute('data-n'); byN[n] = c; if (n > max) max = n; });
  function text(li) {
    var t = li.querySelector('.rc-t') || li.querySelector('.rc-v');
    return t ? t.textContent.replace(/\s+/g, ' ').trim() : '';
  }
  function sel(n) {
    n = Math.max(1, Math.min(max, n));
    if (n === cur) return;
    if (cur) { byN[cur].classList.remove('on'); byN[cur].parentNode.parentNode.classList.remove('on'); cards[cur].classList.remove('on'); }
    cur = n;
    var c = byN[n], li = cards[n];
    c.classList.add('on'); c.parentNode.parentNode.classList.add('on'); li.classList.add('on');
    s.setAttribute('aria-valuenow', n);
    s.setAttribute('aria-valuetext', n + ', ' + c.parentNode.parentNode.getAttribute('data-y') + ': ' + text(li));
    document.getElementById('older').disabled = n <= 1;
    document.getElementById('newer').disabled = n >= max;
  }
  function pick(e) {
    var best = 0, bd = Infinity;
    cells.forEach(function (c) {
      var r = c.getBoundingClientRect();
      var dx = Math.max(r.left - e.clientX, 0, e.clientX - r.right), dy = Math.max(r.top - e.clientY, 0, e.clientY - r.bottom);
      var d = dx * dx * 6 + dy * dy;
      if (d < bd) { bd = d; best = +c.getAttribute('data-n'); }
    });
    if (best) sel(best);
  }
  s.addEventListener('pointerdown', function (e) {
    drag = true; try { s.setPointerCapture(e.pointerId); } catch (x) {}
    pick(e);
  });
  s.addEventListener('pointermove', function (e) { if (drag || e.pointerType === 'mouse') pick(e); });
  function end() { drag = false; }
  s.addEventListener('pointerup', end); s.addEventListener('pointercancel', end);
  s.addEventListener('keydown', function (e) {
    var k = e.key, n = cur;
    if (k === 'ArrowLeft' || k === 'ArrowDown') n = cur - 1;
    else if (k === 'ArrowRight' || k === 'ArrowUp') n = cur + 1;
    else if (k === 'PageDown') n = cur - 5;
    else if (k === 'PageUp') n = cur + 5;
    else if (k === 'Home') n = 1;
    else if (k === 'End') n = max;
    else return;
    e.preventDefault(); sel(n);
  });
  document.getElementById('older').addEventListener('click', function () { sel(cur - 1); });
  document.getElementById('newer').addEventListener('click', function () { sel(cur + 1); });
  var first = list.querySelector('li.on');
  if (first) first.classList.remove('on');
  sel(max);
})();
